"""Inline dependency graph of the game units: which helper is expanded inside which caller.

    python -B tools/inlinegraph.py [--md OUT.md] [--json OUT.json]

For every function of the game units it lists the same-unit functions its source calls, how many of those call
sites are direct calls in our object (build/verify/UNIT.obj) and in the original, and therefore how many are
inline copies (Watcom -oe). Helpers are ranked by the unmatched callers that carry a copy (directly or through
another inlined helper). Diagnostic only: an inline copy is one more compilation context of the helper's source,
so a helper that is STRICT on its own can still be a wrong text (docs/FINDINGS.md 2026-11-30, EGS; 2026-12-01).
"""
import bisect, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capstone, omf
from image import Image
MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
KEYWORDS = {"if", "while", "for", "switch", "return", "sizeof", "do", "else", "case"}
QUOTES = (chr(34), chr(39))
BACKSLASH = chr(92)


def strip(text):
    """Blank comments, strings and preprocessor lines, keeping the line structure."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j]))
            i = j
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c in QUOTES:
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == BACKSLASH else 1
            out.append(c + " " * (j - i - 1) + c)
            i = j + 1
        else:
            out.append(c)
            i += 1
    kept = []
    continued = False
    for line in "".join(out).split("\n"):
        directive = continued or line.lstrip().startswith("#")
        continued = directive and line.rstrip().endswith(BACKSLASH)
        kept.append("" if directive else line)
    return "\n".join(kept)


def functions(path):
    raw = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
    raw_lines = raw.split("\n")
    text = strip(raw)
    depth = 0
    fns = {}
    i = 0
    n = len(text)
    last_stmt = 0
    while i < n:
        c = text[i]
        if c == "{":
            if depth == 0:
                head = text[last_stmt:i]
                m = re.search(r"([A-Za-z_]\w*)\s*\(([^;{}]*)\)\s*$", head)
                if m and m.group(1) not in KEYWORDS and "=" not in head:
                    j = i
                    d = 0
                    while j < n:
                        if text[j] == "{":
                            d += 1
                        elif text[j] == "}":
                            d -= 1
                            if d == 0:
                                break
                        j += 1
                    first = text.count("\n", 0, last_stmt + len(head) - len(head.lstrip())) + 1
                    last = text.count("\n", 0, j) + 1
                    marks = re.findall(r"COMPILER_STEERED|SYNTHETIC", "\n".join(raw_lines[max(0, first - 4):last]))
                    fns[m.group(1)] = dict(body=text[i:j + 1], first=first, last=last, steer=len(marks))
                    i = j + 1
                    last_stmt = i
                    continue
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                last_stmt = i + 1
        elif c == ";" and depth == 0:
            last_stmt = i + 1
        i += 1
    return fns


def clean(name):
    return name[:-1] if name.endswith("_") else name


def object_calls(objp):
    mod = omf.load(str(objp))[0]
    code_seg = None
    for name, seg, off, _ in mod.publics:
        if name.endswith("_") and mod.segments[seg].size:
            code_seg = seg
            break
    fpubs = sorted((off, clean(name)) for name, seg, off, _ in mod.publics if seg == code_seg)
    seg = mod.segments[code_seg]
    data = bytes(seg.data)
    fx = {}
    for f in mod.fixups:
        if f.seg == code_seg:
            try:
                fx[f.off] = clean(str(mod.target_name(f)))
            except Exception:
                fx[f.off] = "?"
    starts = [o for o, _ in fpubs]
    out = {}
    for k, (o, name) in enumerate(fpubs):
        end = fpubs[k + 1][0] if k + 1 < len(fpubs) else seg.size
        calls = Counter()
        for ins in MD.disasm(data[o:end], o):
            if ins.mnemonic == "call" and ins.size == 5 and ins.bytes[0] == 0xE8:
                if ins.address + 1 in fx:
                    calls[fx[ins.address + 1]] += 1
                else:
                    t = int(ins.op_str, 16)
                    j = bisect.bisect_right(starts, t) - 1
                    if j >= 0 and starts[j] == t:
                        calls[fpubs[j][1]] += 1
        out[name] = calls
    return out


def oracle_calls(img, sym, rev, name, size):
    o, a = sym[name]
    later = [x for (oo, x) in sym.values() if oo == o and x > a]
    code = img.obj[o][a:min(later) if later else a + size]
    calls = Counter()
    for ins in MD.disasm(code, a):
        if ins.mnemonic == "call" and ins.size == 5 and ins.bytes[0] == 0xE8:
            t = int(ins.op_str, 16)
            if (o, t) in rev:
                calls[rev[(o, t)]] += 1
    return calls


def build():
    units = json.load(open(ROOT / "config/units.json", encoding="utf8"))["units"]
    ver = json.load(open(ROOT / "build/verify.json", encoding="utf8"))["units"]
    symj = json.load(open(ROOT / "config/symbols.json", encoding="utf8"))["d3d"]["functions"]
    sym = {k: (int(v["addr"].split(":")[0]), int(v["addr"].split(":")[1], 16)) for k, v in symj.items()}
    rev = {v: k for k, v in sym.items()}
    img = Image()
    G = {}
    for unit, u in units.items():
        if not unit.startswith("game_") or u.get("kind") != "c":
            continue
        src = functions(ROOT / u["source"])
        ours = object_calls(ROOT / "build/verify" / (unit + ".obj"))
        for f in sorted(src, key=lambda x: src[x]["first"]):
            if f not in ver.get(unit, {}):
                continue
            st = ver[unit][f]
            found = re.findall(r"\b([A-Za-z_]\w*)\s*\(", src[f]["body"])
            callees = Counter(m for m in found if m in src and m != f and m in ver[unit])
            oc = oracle_calls(img, sym, rev, f, st["size"]) if f in sym else Counter()
            G[f] = dict(unit=unit, status=st["status"], size=st["size"], steer=src[f]["steer"], line=src[f]["first"],
                        src_calls=dict(callees), our_calls=dict(ours.get(f, {})), oracle_calls=dict(oc))
    for f, g in G.items():
        g["inline"] = {h: n - g["our_calls"].get(h, 0) for h, n in g["src_calls"].items()
                       if n - g["our_calls"].get(h, 0) > 0}
        names = (set(g["our_calls"]) | set(g["oracle_calls"])) & set(sym)
        g["call_delta"] = {h: (g["our_calls"].get(h, 0), g["oracle_calls"].get(h, 0)) for h in names
                           if g["our_calls"].get(h, 0) != g["oracle_calls"].get(h, 0)}

    def closure(f, acc, depth=0):
        if depth > 6:
            return
        for h, n in G[f]["inline"].items():
            if h in G:
                acc[h] = acc.get(h, 0) + n
                closure(h, acc, depth + 1)

    for f in G:
        acc = {}
        closure(f, acc)
        G[f]["carries"] = acc
    return G


def report(G):
    near = [f for f, g in G.items() if g["status"] != "STRICT"]
    helpers = defaultdict(lambda: dict(callers=[], bytes=0, copies=0))
    for f in near:
        for h, n in G[f]["carries"].items():
            helpers[h]["callers"].append(f)
            helpers[h]["bytes"] += G[f]["size"]
            helpers[h]["copies"] += n
    L = ["# Inline dependency graph of the unmatched game functions", "",
         "Generated by `python -B tools/inlinegraph.py --md docs/INLINE_GRAPH.md` from the sources, the build/verify "
         "objects and the original.",
         "Diagnostic only. A copy is a source call site that is not a direct call in our object.", "",
         "## Helpers ranked by the unmatched callers that carry a copy", "",
         "| Helper | Unit | Status | Size | Steering marks | Unmatched callers | Their bytes | Copies | Callers |",
         "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for h, d in sorted(helpers.items(), key=lambda x: (-len(x[1]["callers"]), -x[1]["bytes"])):
        g = G[h]
        L.append(f"| {h} | {g['unit'][5:]} | {g['status']} | {g['size']} | {g['steer']} | {len(d['callers'])} | "
                 f"{d['bytes']} | {d['copies']} | {', '.join(sorted(d['callers']))} |")
    L += ["", "## Unmatched functions", "",
          "| Function | Unit | Size | Steering marks | Inline copies it carries | Direct calls that differ (ours / original) |",
          "|---|---|---:|---:|---|---|"]
    for f in sorted(near, key=lambda x: -G[x]["size"]):
        g = G[f]
        carried = ", ".join(f"{h} x{n}" for h, n in sorted(g["carries"].items())) or "-"
        delta = ", ".join(f"{h} {a}/{b}" for h, (a, b) in sorted(g["call_delta"].items())) or "-"
        L.append(f"| {f} | {g['unit'][5:]} | {g['size']} | {g['steer']} | {carried} | {delta} |")
    odd = [f for f, g in G.items() if g["status"] == "STRICT" and g["call_delta"]]
    L += ["", "## Matched functions whose direct calls differ from the original (should be none)", "",
          ", ".join(odd) or "none"]
    return "\n".join(L) + "\n"


def main(argv):
    G = build()
    text = report(G)
    if "--md" in argv:
        Path(argv[argv.index("--md") + 1]).write_text(text, encoding="utf8", newline="\n")
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(G, indent=1), encoding="utf8")
    print(text)


if __name__ == "__main__":
    main(sys.argv)
