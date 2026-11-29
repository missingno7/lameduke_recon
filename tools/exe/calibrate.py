from layout import R,W,sha as sha256_file
from common import oracle_bytes
from le import LE
from collections import Counter
import json,re,struct

RECORDS = {
    "ps": (176, 17), "sprite": (38, 4096), "sector": (37, 1024),
    "wall": (35, 8192),
}
SCALARS = {
    "randomseed": "I", "randomstash": "H", "lockclock": "I", "totalclock": "I",
    "recstat": "i", "synctics": "B", "reccnt": "I", "numsectors": "H", "numwalls": "H",
    "syncvel": "b", "syncsvel": "b", "syncangvel": "b", "syncbits": "I",
}
IMAGE_DIR = W / "run/d"
MAP_PUBLIC = re.compile(r"([0-9a-f]{4}):([0-9a-f]{8})[+*s ]\s+(\S+)", re.I)


def saved_image(which):
    if which == "original":
        config = json.loads((R / "config/symbols.json").read_text(encoding="utf-8"))["d3d"]
        address = {}
        for group in config.values():
            if isinstance(group, dict):
                for name, entry in group.items():
                    if isinstance(entry, dict) and "addr" in entry:
                        address[name] = tuple(int(part, 16) for part in entry["addr"].split(":"))
        return R / "assets/D3D.EXE", LE(oracle_bytes()), address
    image = IMAGE_DIR / "game.exe"
    comparison = json.loads((W / "run/comparison.json").read_text(encoding="utf-8"))
    if comparison["unresolved"] or comparison["candidate_sha256"] != sha256_file(image):
        raise ValueError("rebuilt EXE must match the resolved link receipt")
    address = {}
    for line in (IMAGE_DIR / "game.map").read_text(encoding="cp437").splitlines():
        if match := MAP_PUBLIC.fullmatch(line):
            obj, offset, name = match.groups()
            address[name.strip("_")] = int(obj, 16), int(offset, 16)
    return image, LE(image), address


def calibrate(which, ram_file):
    image, le, symbols = saved_image(which)
    if sha256_file(image) != json.loads((ram_file.parent / "inputs.json").read_text(
            encoding="utf-8"))["scratch_game_sha256_before_and_after"]["D3D.EXE"]:
        raise ValueError("RAM probe and executable hash differ")
    ram = ram_file.read_bytes()
    obj, start = symbols["domovethings"]
    code = le.obj(obj).data
    fixups = [f for f in le.fixups if f.obj == obj and start <= f.obj_off < start + 96]
    spans = []
    begin = start
    for fix in sorted({f.obj_off: f for f in fixups}.values(), key=lambda f: f.obj_off):
        spans.append((begin, fix.obj_off))
        begin = fix.obj_off + fix.size
    spans.append((begin, start + 96))
    begin, end = max(spans, key=lambda pair: pair[1] - pair[0])
    signature = code[begin:end]
    hit = ram.find(signature)
    if hit < 0 or ram.find(signature, hit + 1) >= 0:
        raise ValueError(f"no unique instruction anchor in {ram_file}")
    code_base = hit - begin
    data_bases = Counter(
        struct.unpack_from("<I", ram, code_base + f.obj_off)[0] - f.target_off
        for f in fixups if f.target_obj == 2 and f.src_type == 7
    )
    if len(data_bases) != 1 or sum(data_bases.values()) < 3:
        raise ValueError(f"inconsistent runtime data base: {data_bases}")
    data_base = next(iter(data_bases))
    bases = {1: code_base, 2: data_base}
    runtime = {name: bases[obj] + off for name, (obj, off) in symbols.items() if obj in bases}
    summary = {name: runtime[name] for name in ["domovethings", "krand", "opendemoread",
               "enterlevel", "prelevel", *RECORDS, *SCALARS]}
    summary["bases"] = bases
    print(f"{which}: code 0x{code_base:x}, data 0x{data_base:x}, "
          f"{data_bases[data_base]} agreeing data fixups, "
          f"recstat in timed probe = {struct.unpack_from('<i', ram, runtime['recstat'])[0]}")
    return image, runtime, summary


