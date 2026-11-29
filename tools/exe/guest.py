"""Run a bounded DOSBox-X session against a private, read-only game base."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from layout import PACKAGE,R,W,ASSETS,OBSERVER,OBSERVER_HASH,sha,dump_json
from calibrate import calibrate

def image(side):
    if side == "original":
        from common import oracle_bytes
        oracle_bytes()
        return ASSETS/"D3D.EXE"
    assert side == "rebuilt"
    p = W/"run/d/game.exe"
    receipt = json.loads((W/"run/comparison.json").read_text())
    assert not receipt["unresolved"] and sha(p) == receipt["candidate_sha256"]
    return p


def prepare(side):
    base = W/"base"/side
    base.mkdir(parents=True, exist_ok=True)
    for p in ASSETS.iterdir():
        if not p.is_file() or p.suffix.lower() == ".zip":
            continue
        src = image(side) if p.name == "D3D.EXE" else p
        dest = base/p.name
        if not dest.exists():
            shutil.copyfile(src, dest)
            dest.chmod(0o444)
        if sha(src) != sha(dest):
            raise ValueError(f"base changed: {dest}")
    return base


def execute(trial, side, args, events, duration, aliases=None, *, network=0, extra="", startup="", obs=None,
            sound=(0,0),cycles=30000,mount_spelling="",base_override=None,dual=False,slots_reserved=False):
    trial.mkdir(parents=True,exist_ok=True)
    if (trial/"actions.txt").exists(): raise ValueError(f"output exists: {trial}")
    base = base_override or W/"base"/side
    ov = trial/"overlay"
    ov.mkdir()
    setup = bytearray((base/"SETUP.DAT").read_bytes())
    setup[1:3] = bytes(sound)
    setup[4] = network
    (ov/"SETUP.DAT").write_bytes(setup)
    for name, src in (aliases or {}).items():
        shutil.copyfile(src, ov/name)
    before = {p.name: sha(p) for p in base.iterdir()}
    if sha(OBSERVER) != OBSERVER_HASH or before["D3D.EXE"] != sha(image(side)):
        raise ValueError("image or observer identity differs")
    runner = OBSERVER
    if obs is not None:
        observer_dir=Path(os.environ.get("LAMEDUKE_EXE_OBSERVER",W/"observer")).resolve()
        runner = observer_dir/"observe.exe"
        if sha(runner) != json.loads((observer_dir/"identity.json").read_text())["exe"]:
            raise ValueError("worker observation executable differs from build receipt")
        (trial/"observer.cfg").write_text(" ".join(f"{v:x}" for v in obs))
    (trial/"actions.txt").write_text("\n".join([*events, f"{duration} exit", ""]), encoding="ascii")
    (trial/"dosbox.conf").write_text(f"""[sdl]
showmenu=false
[dosbox]
working directory option=default
captures={trial}
memsize=32
acceptance script={trial/'actions.txt'}
acceptance log={trial/'actions.log'}
[cpu]
core=normal
cycles=fixed {cycles}
[dos]
automount=false
automountall=false
lfn=true
{extra}
[autoexec]
@echo off
mount d "{base}{mount_spelling}" -ro
mount d "{ov}{mount_spelling}" -t overlay
d:
set dos4g=
set BLASTER=A220 I7 D1 H5 T6
{startup}
d3d {args} > game.log
if errorlevel 1 goto fail
echo OK > return.txt
goto end
:fail
echo ERROR > return.txt
:end
:keepalive
pause > nul
goto keepalive
""", encoding="ascii")
    env = dict(os.environ, TMP=str(trial), TEMP=str(trial), SDL_AUDIODRIVER="dummy", EXEVAL_DIR=str(trial))
    from slots import slot
    from contextlib import nullcontext
    with (nullcontext() if slots_reserved else slot()), (trial/"host.log").open("wb") as log:
        cmd = [str(runner), "-conf", str(trial/"dosbox.conf"), "-silent", "-noconsole"]
        result = subprocess.run(cmd, cwd=trial, env=env, stdout=log, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW, timeout=max(65, duration/400+45))
    if any(sha(base/k) != v for k, v in before.items()):
        raise ValueError("guest base changed")
    dump_json(trial/"inputs.json", dict(side=side, args=args, runner=sha(runner), host_exit=result.returncode,
        scratch_game_sha256_before_and_after=before, aliases={k:sha(p) for k,p in (aliases or {}).items()},
        setup=setup.hex(), overlay_files={p.name:sha(p) for p in ov.iterdir() if p.is_file()}))
    if result.returncode or not (trial/"actions.log").exists():
        raise RuntimeError(f"emulator failed: {trial}")


def prepare_run(side):
    prepare(side)
    trial = W/"cal"/side
    execute(trial, side, "/d", [f"4500 dump 0 600000 {trial/'ram.bin'}"], 4501)
    _, runtime, summary = calibrate(side, trial/"ram.bin")
    dump_json(trial/"layout.json", summary)
    dump_json(trial/"runtime.json", runtime)


if __name__ == "__main__":
    prepare_run(sys.argv[1])
