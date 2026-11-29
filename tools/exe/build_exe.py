"""Fresh canonical source build and ordinary DOS/4GW link. Run from any directory."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from layout import R as ROOT, W as WORK
sys.path.insert(0, str(ROOT / "tools/link"))
import link
from common import dump_json, load_json, sha256_file
from image import Image, parse_addr
import match
import omf
from compare import map_symbols, text_base


def main():
    from verifier_inputs import prepare
    registry=prepare()
    before = link.build_inputs()
    chosen = WORK
    link.WORK = chosen
    link.RUN = chosen / "run"
    link.DRIVE = link.RUN / "d"
    link.OBJ = link.DRIVE / "obj"
    link.setup()
    (link.RUN/"comparison.json").unlink(missing_ok=True)
    for var in ("LAMEDUKE_DOS_MEMSIZE", "LAMEDUKE_WCGMEMORY"):
        os.environ.pop(var, None)
    units = load_json(link.CONFIG / "units.json")["units"]
    stems = {name: link.object_name(name, unit) for name, unit in units.items()}
    template = link.HERE / "game.lnk"
    directives = template.read_text(encoding="ascii")
    if sorted(re.findall(r"^file obj\\(\w+)\.obj", directives, re.M)) != sorted(stems.values()):
        raise ValueError("link inputs do not match the unit registry")
    if "undefsok" in directives.lower():
        raise ValueError("ordinary WLINK required")
    link.build_units(units)
    if before != link.build_inputs():
        raise ValueError("source or configuration changed during compilation")
    _, base = link.wcc.install("wc95b")
    for rel, pin in link.PINS.items():
        link.check(base / rel, pin)
    link.extract_members(base, directives)
    (link.DRIVE / "game.lnk").write_bytes(directives.replace("\n", "\r\n").encode("ascii"))
    manifest = {
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "verified_library_symbols": sha256_file(registry),
        "source_and_config": before, "units": units,
        "tools": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                  [template, link.HERE/"link.py", link.HERE/"compare.py",
                   *(ROOT/"tools"/n for n in ("doshost.py", "masm.py", "wcc.py"))]},
        "tools_and_library_pins": {**link.PINS, **link.doshost.PINS, str(link.VENDOR): link.VENDOR_PIN},
        "install_pins": load_json(link.CONFIG/"toolchain.json")["installs"],
        "header_sha256": {str(p): sha256_file(p) for inst in ("wc95b", "wc100")
                          for p in (link.wcc.install(inst)[1]/"h").rglob("*") if p.is_file()},
        "link_files": {line.split()[1]:sha256_file(link.DRIVE/line.split()[1])
                       for line in directives.splitlines() if line.startswith("file ")},
    }
    dump_json(link.RUN/"inputs.json", manifest)
    ok, undefined = link.attempt(base, "game.lnk", "strict")
    if not ok or undefined:
        raise RuntimeError(f"ordinary link failed: {undefined}")
    exe, mapfile = link.DRIVE/"game.exe", link.DRIVE/"game.map"
    comparison = link.compare(exe, mapfile, stems, link.OBJ, undefined)
    _, modules = map_symbols(mapfile)
    oracle = Image()
    rows = []
    verified = {}
    for unit, stem in stems.items():
        module, = omf.load(link.OBJ/(stem+".obj"))
        start = text_base(module, modules[stem])
        segments = []
        results = match.verify_object(oracle, module, seg_report=segments)
        verified[unit] = dict(sha256=sha256_file(link.OBJ/(stem+".obj")), functions=results, segments=segments)
        for row in results:
            if row.get("oracle") and row["size"]:
                obj, offset = parse_addr(row["oracle"])
                if obj == 1:
                    dest = start + row["seg_offset"] if start is not None else None
                    rows.append(dict(unit=unit, name=row["function"], oracle=offset, linked=dest,
                                     displacement=dest-offset if dest is not None else None,
                                     size=row["size"], object_status=row["status"]))
    dump_json(link.RUN/"placements.json", rows)
    dump_json(link.RUN/"verified-objects.json", verified)
    dump_json(link.RUN/"comparison.json", comparison)
    print(f"{exe}: {len(rows)} placements; {exe.stat().st_size} bytes; {sha256_file(exe)}")


if __name__ == "__main__":
    import argparse
    argparse.ArgumentParser(description=__doc__).parse_args()
    main()
