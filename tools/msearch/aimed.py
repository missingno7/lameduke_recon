"""Evidence-driven additions to msearch's existing body catalogue."""
from collections import defaultdict
from itertools import combinations, product, zip_longest
import re

from body_parser import Source, within_body
from c_subset import Unsupported
from mutate import op
from ops2 import Operators
from transforms import decl_runs, replacement


def two_home_residual(row):
    mapping = row.get("mapping", {})
    return (mapping.get("slot_moves") == 2 and not mapping.get("slot_conflicts")
            and not mapping.get("reg_conflicts") and not mapping.get("reg_map")
            and row.get("frame_diff") == 0 and row.get("fixes") == 0
            and len(row.get("matched", ())) == row.get("blocks") and row.get("diff", 0) > 0)


def home_swaps(fun):
    """Two uninitialized scalar slots of the same type in one declaration run."""
    source = fun.src
    candidates = []
    for run in decl_runs(fun):
        groups = defaultdict(list)
        for decl in run:
            if not re.fullmatch(r"(?:(?:unsigned|signed) )?(?:char|short|int|long)", decl.spec):
                continue
            names = [source.values[i] for i in decl.names]
            if not names or "".join(source.values[decl.stmt.a:decl.stmt.b]) != decl.spec.replace(" ", "") + ",".join(names) + ";":
                continue
            groups[decl.spec].extend((i, decl.stmt.a) for i in decl.names)
        for entries in groups.values():
            for (a, ga), (b, gb) in combinations(entries, 2):
                left, right = source.values[a], source.values[b]
                edit = op("home-exchange", left+" / "+right, replacement(source,a,a+1,right),
                          replacement(source,b,b+1,left))
                candidates.append(((len(entries), ga!=gb, b-a, a), edit))
    for _, edit in sorted(candidates, key=lambda item:item[0])[:8]:
        yield edit


def literal_forms(spelling):
    """Watcom ILP32 integer spellings. A cast may change promotions."""
    s = spelling.strip()
    sign = "-" if s.startswith("-") else ""
    digits = re.sub(r"[uUlL]+$", "", s.removeprefix("-").strip())
    if not re.fullmatch(r"0[xX][0-9a-fA-F]+|0|[1-9][0-9]*", digits):
        raise ValueError(f"unsupported integer literal {spelling!r}")
    value = int(sign + digits, 0)
    if not -(2**31) <= value < 2**32:
        raise ValueError("integer outside the supported ILP32 range")
    candidates = [sign + digits + suffix for suffix in ("U", "", "L", "UL")]
    candidates += [hex(value & 0xffffffff), f"(short)({value})", f"(unsigned short)({value})",
                   f"(long)({value})", f"(unsigned long)({value})"]
    if value == -1:
        candidates.append("~0U")
    return tuple(dict.fromkeys(x for x in candidates if x != spelling))


def literals(fun):
    src = fun.src
    for i in range(fun.body.a + 1, fun.body.b - 1):
        if src.values[i] not in ("==", "!="):
            continue
        a = i + 1
        b = a + (2 if src.values[a] == "-" else 1)
        if src.values[b:b+1] not in ([")"], ["&&"], ["||"], [";"], ["?"]):
            continue
        value = "".join(src.values[a:b])
        if not re.fullmatch(r"-1[uUlL]*|0[xX][fF]{4,8}[uUlL]*", value):
            continue
        for form in literal_forms(value):
            yield op("sentinel-type", f"{value} to {form}", replacement(src, a, b, form))


def clear_loops(fun):
    """Recognize positive-bound unit-stride zeroing loops, with no hidden statements."""
    src = fun.src
    pat = re.compile(r"for\s*\(\s*(\w+)\s*=\s*0\s*;\s*\1\s*<\s*(\w+)\s*;\s*\1\s*\+\+\s*\)\s*(.*)", re.S)
    for node in fun.nodes:
        if node.kind != "for" or node.children[0].kind != "simple" or node.parent.kind != "{":
            continue
        m = pat.fullmatch(src.raw(node.a, node.b))
        if not m:
            continue
        name, bound, body = m.groups()
        if name not in fun.locals or not re.fullmatch(rf"(?:\s*\w+\s*\[\s*{name}\s*\]\s*=\s*)+0\s*;", body):
            continue
        if not (bound.isdecimal() and 0 < int(bound) <= 32767 or bound.isupper()):
            continue
        yield node, name, bound, body


def loops(fun):
    groups = defaultdict(list)
    for item in clear_loops(fun):
        decl, _ = fun.locals[item[1]]
        if fun.src.values[decl.stmt.a] == "short" and not decl.initializer:
            groups[decl.stmt.a].append(item)
    for pos, items in groups.items():
        if len(items) > 4:
            continue
        decl, _ = fun.locals[items[0][1]]
        names = [fun.src.values[i] for i in decl.names]
        if len(names) > 3 or set(names) != {item[1] for item in items}:
            continue
        for counters in product(names, repeat=len(items)):
            for form, narrow in (("do", True), ("for", True), ("do", False)):
                changes = [replacement(fun.src, pos, pos+1, "long")]
                for (node, old, bound, body), name in zip(items, counters):
                    index = f"(short){name}" if narrow else name
                    body = re.sub(rf"\[\s*{old}\s*\]", "["+index+"]", body)
                    cast = "(short)" if narrow else ""
                    if form == "do":
                        rewritten = f"{name} = 0;\n    do {body} while ({cast}++{name} < {bound});"
                    else:
                        rewritten = f"for ({name} = 0; {cast}{name} < {bound}; {name}++) {body}"
                    changes.append(replacement(fun.src, node.a, node.b, rewritten))
                yield op("counter-and-uses", f"{form} narrow={narrow} {','.join(counters)}", *changes)


class Aimed(Operators):
    def extra(self, name, fragment):
        macros, objects, members, expansion, typedefs = self.context
        try:
            fun = Source(fragment, macros, objects, members, expansion, typedefs=typedefs).function(name)
        except Unsupported:
            return []
        return [e for generate in (literals, loops) for e in generate(fun) if within_body(fun, e)]

    def lanes(self, splice, grade, hints=()):
        # Positive effect evidence prioritizes classes, never rules out a neutral site.
        home = any(r.get("mapping", {}).get("slot_moves", 0) for r in grade)
        preferred = ("merge", "inline", "decl-order", "split") if home else ("inline", "merge", "loop", "operand")
        groups = defaultdict(list)
        suspect = {row["name"] for row in grade if two_home_residual(row)}
        for i, (name, body) in enumerate(zip(splice.names, splice.initial)):
            if name in suspect:
                try:
                    fun = Source(body, *self.context[:4], typedefs=self.context[4]).function(name)
                    # An unexplained home exchange identifies no particular two
                    # locals if several type-compatible swaps fit the source.
                    swaps=list(home_swaps(fun))
                    if len(swaps)==1:
                        yield i, swaps[0]
                except Unsupported:
                    pass
            for e in self.extra(name, body):
                groups[0, name, e.kind].append((i,e))
            for e in self.variations(name, body):
                if e.kind == "drop-redundant-parens":
                    continue
                has_hint = any(n == name and (k == e.kind and d == e.detail) for n,k,d in hints)
                priority = 1 if has_hint else 2 if any(word in e.kind for word in preferred) else 3
                groups[priority,name,e.kind].append((i,e))
        # A matching reach witness and the two coordinated classes get a head start.
        for levels in ((0,1),(2,3)):
            active = [v for k,v in sorted(groups.items()) if k[0] in levels]
            for layer in zip_longest(*active):
                yield from (x for x in layer if x is not None)

