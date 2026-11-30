"""Side-by-side listing of one function: ours (object) against the original, aligned on instruction text.

    python -B tools/sbs.py build/verify/UNIT.obj FUNC [--diff]

Diagnostic only (never proof). Fixup targets are named on both sides; --diff prints only differing rows with
three rows of context. Use it to read a NEAR function before editing it.
"""
import sys, json, struct, difflib, bisect
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone, omf
from image import Image, parse_addr
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

def main():
    objp, fn = sys.argv[1], sys.argv[2]
    only_diff = "--diff" in sys.argv
    ctx = 3
    img = Image()
    sym = json.load(open(ROOT + r"\config\symbols.json"))["d3d"]
    faddr = {k: parse_addr(v["addr"]) for k, v in sym["functions"].items()}
    daddr = {k: parse_addr(v["addr"]) for k, v in sym["data"].items()}
    rev = {}
    for k, a in list(faddr.items()) + list(daddr.items()):
        rev.setdefault(a, k)
    dkeys = sorted(a for a in rev)
    def oname(a):
        if a in rev: return rev[a]
        i = bisect.bisect_right(dkeys, a) - 1
        if i >= 0 and dkeys[i][0] == a[0] and a[1] - dkeys[i][1] < 0x40000:
            return f"{rev[dkeys[i]]}+{a[1]-dkeys[i][1]:x}"
        return f"{a[0]}:{a[1]:x}"
    start = faddr[fn]
    starts = sorted(a[1] for a in faddr.values() if a[0] == start[0])
    v = json.load(open(ROOT + r"\build\verify.json"))
    size = None
    for u, d in v["units"].items():
        fs = d.get("functions", d)
        if fn in fs: size = fs[fn]["size"]
    ocode = img.obj[start[0]][start[1]:start[1] + size]
    # oracle fixups
    ofx = {}
    for s in img.sites_in(start[0], start[1], start[1] + size):
        t = img.fixups[(start[0], s)]
        ofx[s - start[1]] = oname((t[1], t[2]))
    mod = omf.load(objp)[0]
    pubs = sorted((o, n, s) for n, s, o, _ in mod.publics)
    cand = [(o, n, s) for o, n, s in pubs if n.rstrip("_") == fn or n == fn + "_" or n == "_" + fn]
    o0, n0, si = cand[0]
    nxt = [o for o, n, s in pubs if s == si and o > o0]
    seg = mod.segments[si]
    cend = nxt[0] if nxt else seg.size
    ccode = bytes(seg.data[o0:cend])
    cfx = {}
    for f in mod.fixups:
        if f.seg == si and o0 <= f.off < cend:
            try: nm = mod.target_name(f)
            except Exception: nm = str(f.target)
            cfx[f.off - o0] = (nm, f)
    def listing(code, fx, isor):
        out = []
        for ins in MD.disasm(code, 0):
            txt = f"{ins.mnemonic} {ins.op_str}"
            names = []
            for off in range(ins.address, ins.address + ins.size):
                if off in fx:
                    if isor: names.append(fx[off])
                    else:
                        nm, f = fx[off]
                        fld = struct.unpack_from("<i", code, off)[0] if not f.self_rel else 0
                        nm = str(nm).strip("_")
                        names.append(nm + (f"+{fld + f.disp:x}" if (fld + f.disp) else ""))
            norm = txt
            if names:
                import re
                norm = re.sub(r"0x[0-9a-f]+|\b0\b", "@", txt, count=0) if False else txt
            if isor and not names and ins.mnemonic == "call" and ins.op_str.startswith("0x"):
                t = (start[0], start[1] + int(ins.op_str, 16))
                if t in rev: names.append(rev[t])
            out.append((ins.address, ins.size, txt, names))
        return out
    A = listing(ccode, cfx, False); B = listing(ocode, ofx, True)
    import re
    def absaddr(nm):
        base, _, off = nm.partition("+")
        a = daddr.get(base) or faddr.get(base)
        if a is None: return nm
        return f"{a[0]}:{a[1] + (int(off,16) if off else 0):x}"
    def key(e, isor):
        txt = e[2]
        if e[3]:
            tgt = absaddr(e[3][0])
            txt = re.sub(r"0x[0-9a-f]+", "@", txt)
            txt = re.sub(r"\[0\]", "[@]", txt)
            txt = re.sub(r", 0$", ", @", txt)
            txt = re.sub(r"^push 0$", "push @", txt)
            txt = re.sub(r" [+-] (@|\d+)\]", "]", txt)
            txt = re.sub(r"\[@\]", "[]", txt)
            if txt.startswith("call") or txt.startswith("j"): txt = txt.split()[0]
            txt += " ;" + tgt
        return txt
    ka = [key(e, False) for e in A]; kb = [key(e, True) for e in B]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    rows = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)):
                rows.append(("  ", A[i], B[j]))
        else:
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                a = A[i1 + k] if i1 + k < i2 else None
                b = B[j1 + k] if j1 + k < j2 else None
                rows.append(("!=", a, b))
    def fmt(e):
        if not e: return ""
        s = f"+{e[0]:04x} {e[2]}"
        if e[3]: s += "  ;" + ",".join(e[3])
        return s
    show = [True] * len(rows)
    if only_diff:
        show = [False] * len(rows)
        for i, r in enumerate(rows):
            if r[0] == "!=":
                for k in range(max(0, i - ctx), min(len(rows), i + ctx + 1)): show[k] = True
    prev = True
    for i, r in enumerate(rows):
        if not show[i]:
            if prev: print("   ...")
            prev = False; continue
        prev = True
        print(f"{r[0]} {fmt(r[1]):62.62s} | {fmt(r[2])}")
    print(f"# ours {len(ccode)} B, oracle {size} B, differing rows {sum(r[0]=='!=' for r in rows)}/{len(rows)}")
main()
