"""Check that the rebuilt executable keeps the data adjacencies the original game's out-of-bounds reads depend on.

The original program reads and writes one element before several global arrays (docs/ORIGINAL_BUGS.md). What those
accesses touch is fixed by the order and spacing of the arrays in the data object, so a faithful rebuild must keep
the same spacing. Run after tools/exe/build_exe.py:  python -B tools/exe/check_layout.py [GAME.MAP]
Exit 0 when every gap equals the original's; 1 otherwise.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# (higher symbol, lower symbol, what the gap means)
PAIRS = [
    ("sector", "sprite", "sector[-1] is the last sprite record plus one byte (4096 sprites of 38 bytes)"),
    ("sprite", "extra", "sprite[-1].ang is extra[4094].tag[0] (4096 extras of 10 bytes)"),
    ("wall", "sector", "wall[-1] is the tail of sector 1023 (1024 sectors of 37 bytes)"),
    ("headspritesect", "oldkeyhandler", "headspritesect[-1] is the selector of the saved keyboard vector"),
]


def original():
    data = json.loads((ROOT / "config/symbols.json").read_text(encoding="utf8"))["d3d"]["data"]
    return {name: int(data[name]["addr"].split(":")[1], 16) for pair in PAIRS for name in pair[:2]}


def rebuilt(path):
    found = {}
    wanted = {"_" + name for pair in PAIRS for name in pair[:2]}
    for line in path.read_text(errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and ":" in parts[0] and parts[-1] in wanted:
            found[parts[-1][1:]] = int(parts[0].split(":")[1].rstrip("*+"), 16)
    return found


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else ROOT / "build/exe/run/d/GAME.MAP"
    orig, ours = original(), rebuilt(path)
    bad = 0
    for high, low, meaning in PAIRS:
        if high not in ours or low not in ours:
            print(f"MISSING {high} or {low} in {path}")
            bad += 1
            continue
        a, b = orig[high] - orig[low], ours[high] - ours[low]
        state = "ok" if a == b else "DIFFERENT"
        bad += a != b
        print(f"{state:9} {high} - {low}: original {a}, rebuilt {b}  ({meaning})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
