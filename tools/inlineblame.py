"""Blame the differing instructions of unmatched game functions on the source function that owns their line.

    python -B tools/inlineblame.py [UNIT ...] [--md OUT.md] [--json OUT.json]

Each game unit is compiled once more with -d1 on the exploration host (the code must stay byte-identical to
build/verify/UNIT.obj, which is checked). Watcom's line records then give a source line for every instruction,
including the instructions of helpers expanded inline. Every unmatched function is aligned with the original
instruction by instruction (as tools/sbs.py does) and each differing row is charged to the function whose text
contains its line: the caller's own body or an inlined helper. Diagnostic only; it shows WHERE the text that
compiles differently lives, not what is wrong with it.
"""
import bisect, difflib, json, os, re, struct, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone, omf
from image import Image
import inlinegraph
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
WORK = ROOT / "build/inlineblame"


def linnum(objp):
    data = objp.read_bytes()
    p = 0
    out = {}
    while p < len(data):
        typ, n = struct.unpack_from("<BH", data, p)
        v = data[p + 3:p + 2 + n]
        p += 3 + n
        if typ in (0x94, 0x95):
            fmt = "<HI" if typ & 1 else "<HH"
            for line, off in struct.iter_unpack(fmt, v[2:]):
                out[off] = line
    return out


def code_segment(mod):
    for name, seg, off, _ in mod.publics:
        if name.endswith("_") and mod.segments[seg].size:
            return seg
    raise SystemExit("no code segment")


def listing(code, fixed):
    """(address, normalised text, is_branch) per instruction; relocated operands and branch targets masked."""
    out = []
    for ins in MD.disasm(code, 0):
        txt = f"{ins.mnemonic} {ins.op_str}"
        branch = ins.mnemonic.startswith("j") or ins.mnemonic in ("call", "loop")
        if branch:
            txt = ins.mnemonic
        elif any(a in fixed for a in range(ins.address, ins.address + ins.size)):
            txt = re.sub(r"0x[0-9a-f]+|\b\d+\b", "R", txt, count=0) if "[" not in txt else re.sub(r"[+-] 0x[0-9a-f]+\]|\[0x[0-9a-f]+\]|\[\w+\*\d \+ 0x[0-9a-f]+\]", "FX]", txt)
        out.append((ins.address, txt))
    return out


def unit_blame(unit, u, ver, sym, img):
    WORK.mkdir(parents=True, exist_ok=True)
    src = ROOT / u["source"]
    d1 = WORK / (unit + "_d1.obj")
    env = dict(os.environ, LAMEDUKE_HOST="nt")
    cmd = [sys.executable, "-B", str(ROOT / "tools/wcc.py"), "--profile", u["profile"], str(src), f"-fo={d1}", "-d1"]
    cmd += [f"-i={ROOT / i}" for i in u.get("include", [])]
    subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    base = omf.load(str(ROOT / "build/verify" / (unit + ".obj")))[0]
    mod = omf.load(str(d1))[0]
    seg = code_segment(mod)
    code = bytes(mod.segments[seg].data)
    same = code == bytes(base.segments[code_segment(base)].data)
    lines = linnum(d1)
    offs = sorted(lines)
    fns = inlinegraph.functions(src)
    spans = sorted((f["first"], f["last"], name) for name, f in fns.items())

    raw_lines = inlinegraph.strip(src.read_bytes().decode("latin-1")).splitlines()
    cue_lines = sorted(set(lines.values()))
    graph = GRAPH

    def owner(line):
        # Watcom labels the instructions of an inlined helper with the line of the call. Charge such a line to
        # the helper named in the statement that starts there (the statement runs to the next line record).
        k = bisect.bisect_right(spans, (line, 1 << 30, "")) - 1
        if not (k >= 0 and spans[k][0] <= line <= spans[k][1]):
            return "?"
        fn = spans[k][2]
        j = bisect.bisect_right(cue_lines, line)
        stop = min(cue_lines[j] if j < len(cue_lines) else line + 1, line + 8, spans[k][1] + 1)
        text = " ".join(raw_lines[line - 1:max(stop - 1, line)])
        carried = graph.get(fn, {}).get("inline", {})
        hit = [h for h in carried if re.search(r"\b" + re.escape(h) + r"\s*\(", text)]
        return hit[0] if hit else fn

    pubs = sorted((off, inlinegraph.clean(name)) for name, s, off, _ in mod.publics if s == seg)
    fixed = {f.off + k for f in mod.fixups if f.seg == seg for k in range(4)}
    names = sorted(v for v in sym.values() if v[0] == 1)
    result = {}
    for k, (o, name) in enumerate(pubs):
        st = ver.get(name)
        if not st or st["status"] == "STRICT" or name not in sym:
            continue
        end = pubs[k + 1][0] if k + 1 < len(pubs) else len(code)
        oo, oa = sym[name]
        nxt = names[bisect.bisect_right(names, (oo, oa))][1]
        ocode = img.obj[oo][oa:nxt]
        ofixed = {s - oa + j for s in img.sites_in(oo, oa, nxt) for j in range(4)}
        A = listing(code[o:end], {x - o for x in fixed if o <= x < end})
        B = listing(ocode, ofixed)
        sm = difflib.SequenceMatcher(None, [t for _, t in A], [t for _, t in B], autojunk=False)
        total = Counter()
        diff = Counter()
        linediff = Counter()

        def line_of(addr):
            j = bisect.bisect_right(offs, o + addr) - 1
            return lines[offs[j]] if j >= 0 else 0

        for a, _ in A:
            total[owner(line_of(a))] += 1
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            rows = range(i1, i2) if i2 > i1 else [min(i1, len(A) - 1)]
            weight = max(i2 - i1, j2 - j1)
            share = weight / len(rows)
            for i in rows:
                ln = line_of(A[i][0])
                diff[owner(ln)] += share
                linediff[ln] += share
        result[name] = dict(size=st["size"], rows=len(A), total=dict(total),
                            diff={k2: round(v, 1) for k2, v in diff.items()},
                            lines={str(k2): round(v, 1) for k2, v in sorted(linediff.items(), key=lambda x: -x[1])[:40]})
    return same, result


GRAPH = {}


def main(argv):
    GRAPH.update(inlinegraph.build())
    units = json.load(open(ROOT / "config/units.json", encoding="utf8"))["units"]
    ver = json.load(open(ROOT / "build/verify.json", encoding="utf8"))["units"]
    symj = json.load(open(ROOT / "config/symbols.json", encoding="utf8"))["d3d"]["functions"]
    sym = {k: (int(v["addr"].split(":")[0]), int(v["addr"].split(":")[1], 16)) for k, v in symj.items()}
    img = Image()
    only = [a for a in argv[1:] if not a.startswith("--") and not a.endswith((".md", ".json"))]
    out = {}
    L = ["# Differing instructions of the unmatched game functions, by owning source function", "",
         "Generated by `python -B tools/inlineblame.py --md docs/INLINE_BLAME.md`. Diagnostic only.",
         "A row is one instruction of our build; differing rows are charged to the function whose source lines produced them.", ""]
    helper_tot = defaultdict(lambda: dict(diff=0.0, rows=0, callers=[]))
    for unit, u in units.items():
        if not unit.startswith("game_") or u.get("kind") != "c" or (only and unit not in only):
            continue
        same, res = unit_blame(unit, u, ver[unit], sym, img)
        if not res:
            continue
        L += [f"## {unit}" + ("" if same else " (WARNING: -d1 changed the code; attribution approximate)"), "",
              "| Function | Rows | Differing rows | In its own text | In inlined helpers (differing / rows) |", "|---|---:|---:|---:|---|"]
        for f, r in sorted(res.items(), key=lambda x: -x[1]["size"]):
            own = r["diff"].get(f, 0)
            helpers = ", ".join(f"{h} {r['diff'].get(h, 0):.0f}/{n}" for h, n in sorted(r["total"].items(), key=lambda x: -r["diff"].get(x[0], 0)) if h != f)
            L.append(f"| {f} | {r['rows']} | {sum(r['diff'].values()):.0f} | {own:.0f} / {r['total'].get(f, 0)} | {helpers or '-'} |")
            for h, n in r["total"].items():
                if h != f:
                    helper_tot[h]["diff"] += r["diff"].get(h, 0)
                    helper_tot[h]["rows"] += n
                    helper_tot[h]["callers"].append(f"{f} {r['diff'].get(h, 0):.0f}/{n}")
        L.append("")
        out[unit] = res
    L += ["## Helpers by differing rows inside their inline copies", "",
          "| Helper | Differing rows | Rows in copies | Share | Callers (differing / rows) |", "|---|---:|---:|---:|---|"]
    for h, d in sorted(helper_tot.items(), key=lambda x: -x[1]["diff"]):
        share = 100 * d["diff"] / d["rows"] if d["rows"] else 0
        L.append(f"| {h} | {d['diff']:.0f} | {d['rows']} | {share:.0f} % | {', '.join(d['callers'])} |")
    text = "\n".join(L) + "\n"
    if "--md" in argv:
        Path(argv[argv.index("--md") + 1]).write_text(text, encoding="utf8", newline="\n")
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(out, indent=1), encoding="utf8")
    print(text)


if __name__ == "__main__":
    main(sys.argv)
