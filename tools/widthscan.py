"""Operand-width screen of every NEAR function: counts of width-revealing instructions, ours minus original.

    python -B tools/widthscan.py

Diagnostic only. A nonzero entry (for example and:hi8+2 and:r32imm-1) can be an allocation artefact or a type
fact: a value the original computes in 32 bits and we narrow (EGS zvel, 2026-11-30). Read the site with
tools/sbs.py before drawing a conclusion. Reads build/verify/*.obj, so run tools/verify.py or the gate first.
"""
import sys, json, re
from collections import Counter
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[1]); sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone, omf
from image import Image, parse_addr
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
img = Image()
sym = json.load(open(ROOT + r"\config\symbols.json"))["d3d"]
v = json.load(open(ROOT + r"\build\verify.json"))
R16 = r"\b(ax|bx|cx|dx|si|di|bp)\b"; R8H = r"\b(ah|bh|ch|dh)\b"
def sig(code):
    c = Counter()
    for ins in MD.disasm(code, 0):
        m, o = ins.mnemonic, ins.op_str
        if m in ("movsx", "movzx", "cwde", "cdq", "cbw"):
            src = "b" if "byte ptr" in o else ("w" if ("word ptr" in o and "dword" not in o) or re.search(R16 + "$", o) else "r")
            c[m + ":" + src] += 1
        elif m in ("and", "or", "xor", "add", "sub", "cmp", "test") :
            ops = o.split(", ")
            if re.fullmatch(R8H[2:-2].join(["(", ")"]) if False else r"(ah|bh|ch|dh)", ops[0]): c[m + ":hi8"] += 1
            elif len(ops) == 2 and re.fullmatch(r"0x[0-9a-f]+|\d+", ops[1]) and re.fullmatch(r"e[a-d]x|e[sd]i|ebp", ops[0]) and m == "and": c["and:r32imm"] += 1
            if ins.bytes[0] == 0x66: c[m + ":op16"] += 1
        elif m == "push":
            c["push:" + ("imm" if re.fullmatch(r"-?(0x[0-9a-f]+|\d+)", o) else "r")] += 0
        elif m in ("imul", "idiv", "div", "shl", "sar", "shr", "neg", "inc", "dec", "lea"):
            if ins.bytes[0] == 0x66: c[m + ":op16"] += 1
        if m == "mov" and ins.bytes[0] == 0x66: c["mov:op16"] += 1
    return c
for unit, d in v["units"].items():
    fs = d.get("functions", d)
    near = [n for n, f in fs.items() if isinstance(f, dict) and f.get("status") == "NEAR_MATCH"]
    if not near or unit.startswith("ass_"): continue
    mod = omf.load(ROOT + rf"\build\verify\{unit}.obj")[0]
    pubs = sorted((o, n, s) for n, s, o, _ in mod.publics)
    for fn in near:
        a = parse_addr(sym["functions"][fn]["addr"]); size = fs[fn]["size"]
        oc = img.obj[a[0]][a[1]:a[1] + size]
        cand = [(o, n, s) for o, n, s in pubs if n.strip("_") == fn]
        if not cand: continue
        o0, n0, si = cand[0]; nxt = [o for o, n, s in pubs if s == si and o > o0]
        cc = bytes(mod.segments[si].data[o0:(nxt[0] if nxt else mod.segments[si].size)])
        so, sc = sig(oc), sig(cc)
        diff = {k: sc[k] - so[k] for k in sorted(set(so) | set(sc)) if sc[k] != so[k]}
        tot = sum(abs(x) for x in diff.values())
        print(f"{fn:20s} {tot:3d}  " + " ".join(f"{k}{v:+d}" for k, v in diff.items()))
