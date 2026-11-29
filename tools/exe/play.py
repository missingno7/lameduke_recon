"""Play the tested current LameDuke build using a persistent private DOS write overlay."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess


def main():
    from guest import W,ASSETS,OBSERVER,OBSERVER_HASH,prepare,sha,dump_json
    from recording import selection
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--map",choices=sorted(f.stem for f in ASSETS.glob("*.MAP")),default="L1")
    p.add_argument("--adlib",action="store_true",help="enable the verified AdLib sound setup")
    p.add_argument("--smoke",action="store_true",help="run a bounded native screenshot check")
    args=p.parse_args()
    board=ASSETS/(args.map+".MAP")
    if int.from_bytes(board.read_bytes()[:4],"little")!=5:
        p.error(f"{args.map} is version 4; the reference and rebuilt loaders require version 5")
    v,l,aliases=selection(args.map)
    base=prepare("rebuilt")
    family=("smoke-" if args.smoke else "")+(args.map if aliases else "game")
    loc=W/"playable"/family
    overlay=loc/"overlay"
    overlay.mkdir(parents=True,exist_ok=True)
    for name,source in aliases.items():shutil.copyfile(source,overlay/name)
    setup=bytearray((base/"SETUP.DAT").read_bytes());setup[1:3]=bytes([3 if args.adlib else 0])*2;setup[4]=0
    (overlay/"SETUP.DAT").write_bytes(setup)
    assert sha(OBSERVER)==OBSERVER_HASH
    actions=""
    if args.smoke:
        actionfile=loc/"actions.txt"
        actionfile.write_text("3000 key f12\n3600 keydown up\n4050 keyup up\n4500 key esc\n4750 key f12\n5100 exit\n")
        actions=f"acceptance script={actionfile}\nacceptance log={loc/'actions.log'}"
    cfg=loc/"dosbox.conf"
    cfg.write_text(f"""[sdl]
showmenu=false
[dosbox]
memsize=32
{actions}
[cpu]
core=normal
cycles=fixed 30000
[dos]
automount=false
automountall=false
lfn=true
[sblaster]
sbtype=sb16
sbbase=220
irq=7
dma=1
hdma=5
oplmode=opl3
[autoexec]
@echo off
mount d "{base}" -ro
mount d "{overlay}" -t overlay
d:
set dos4g=
set BLASTER=A220 I7 D1 H5 T6
d3d /d /v{v} /l{l} /s2
exit
""",encoding="ascii")
    mode=["-silent","-noconsole"] if args.smoke else []
    env=dict(os.environ,TMP=str(loc),TEMP=str(loc))
    if args.smoke:env["SDL_AUDIODRIVER"]="dummy"
    before={f.name:sha(f) for f in overlay.glob("*.PCX")} if args.smoke else {}
    subprocess.run([str(OBSERVER),"-conf",str(cfg),*mode],cwd=loc,env=env,check=True,
                   timeout=65 if args.smoke else None,
                   creationflags=subprocess.CREATE_NO_WINDOW if args.smoke else 0)
    if args.smoke:
        captures={f.name:sha(f) for f in overlay.glob("*.PCX") if before.get(f.name)!=sha(f)}
        if not captures:raise RuntimeError("no new in-game screenshot")
        dump_json(loc/"check.json",dict(map=args.map,game=sha(base/"D3D.EXE"),captures=captures))


if __name__=="__main__":main()
