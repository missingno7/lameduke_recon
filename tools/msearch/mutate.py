"""Source-span mutations. Eligibility is syntactic; Watcom rejects ill-typed edits."""
from collections import Counter
from itertools import combinations

from core import wcc
import permute
from allocation import fresh
from body_parser import Source, typedef_names, within_body
from c_subset import ASSIGN, PRECEDENCE, Unsupported
from object_model import object_model
from transforms import Edit, declaration_insert, declaration_without, replacement


class Catalogue:
    def __init__(self, unit):
        _, install = wcc.install(unit.install)
        macros, _, expansion, paths, storage = permute.macro_context(
            unit.source, unit.includes, install / "H", unit.flags)
        objects, members = object_model(sorted(paths), macros, storage)
        self.context = (macros, objects, members, expansion, typedef_names(paths))

    def neighbours(self, text, names, kind):
        macros, objects, members, expansion, typedefs = self.context
        src = Source(text, macros, objects, members, expansion, typedefs=typedefs)
        supported, excluded = [], {}
        for name in names:
            try:
                src.function(name)
            except Unsupported as error:
                excluded[name] = str(error)
            else:
                supported.append(name)
        if kind == "guarded":
            focus = {name: {"names": None} for name in supported}
            edits = permute.proposals(src, supported, permute.NAMES, focus)
        else:
            def stream(name):
                for edit in unguarded(src.function(name)):
                    if within_body(src.function(name), edit):
                        yield name, edit
            edits = permute.round_robin([stream(name) for name in supported])
        return edits, excluded

    def propose(self, text, names, kind):
        edits, excluded = self.neighbours(text, names, kind)
        unique, labels = {}, Counter()
        for function, edit in edits:
            changed = edit.apply(text)
            if changed != text and changed not in unique:
                unique[changed] = (edit.kind, function, edit.detail)
                labels[edit.kind] += 1
        return unique, dict(labels), excluded


def op(kind, detail, *changes):
    return Edit(kind, detail, frozenset(), changes)


def word_uses(fun, name):
    v = fun.src.values
    return sorted(i for i in fun.uses.get(name, ())
                  if v[i - 1] not in (".", "->") and v[i + 1] != ":")


def assignments(fun, name):
    v = fun.src.values
    return [n for n in fun.nodes if n.kind == "simple" and v[n.a:n.a + 2] == [name, "="]]


def declaration_type(src, decl):
    return src.raw(decl.stmt.a, decl.names[0]).strip()


def simple_locals(fun):
    return {name: (decl, idx, word_uses(fun, name))
            for name, (decl, idx) in fun.locals.items()
            if not any(fun.src.values[i - 1] == "&" for i in word_uses(fun, name))}


def identity(fun, locals_by_name):
    src = fun.src
    v = src.values
    for (a, x), (b, y) in combinations(locals_by_name.items(), 2):
        dx, ix, ux = x
        dy, iy, uy = y
        if dx.ctype != dy.ctype or dx.stmt.parent != dy.stmt.parent:
            continue
        for dropped, di, du, keep, ki in ((dx, ix, ux, b, iy), (dy, iy, uy, a, ix)):
            if dropped.initializer or not any(i != di for i in du) or min(du) < min(di, ki):
                continue
            changes = [remove_decl(fun, dropped, di)]
            changes += [replacement(src, i, i + 1, keep) for i in du if i != di]
            yield op("merge", f"{v[di]} into {keep}", *changes)
    for name, (decl, idx, uses) in locals_by_name.items():
        writes = assignments(fun, name)
        for node in writes:
            if node.parent != decl.stmt.parent or not any(idx < i < node.a for i in uses):
                continue
            later = [i for i in uses if i >= node.a]
            if len(later) < 2:
                continue
            typ = declaration_type(src, decl)
            stem = name + "2"
            new = stem if stem not in fun.uses else fresh(fun, "part")
            insert = declaration_insert(src, node.parent, f"{typ} {new};")
            yield op("split", f"{name} at token {node.a}", insert,
                     *(replacement(src, i, i + 1, new) for i in later))


def materialize(fun, locals_by_name):
    src = fun.src
    v = src.values
    for name, (decl, idx, uses) in locals_by_name.items():
        uses = [i for i in uses if i != idx]
        candidates = []
        if decl.initializer and len(decl.names) == 1 and v[idx + 1] == "=":
            candidates.append((decl.stmt, idx + 2, None))
            value = src.raw(idx + 2, decl.stmt.b - 1)
            if value and not any(t in ("case", "default") for t in v[decl.stmt.a:decl.stmt.b]):
                assign_at = next((n.a for n in decl.stmt.parent.children if n.a >= decl.stmt.b
                                  and not n.decl), None)
                if assign_at is not None:
                    yield op("sink-init", name, replacement(src, idx + 1, decl.stmt.b - 1, ""),
                             statement_before(src, assign_at, f"{name} = {value};"))
        for node in assignments(fun, name):
            candidates.append((node, node.a + 2, node.a))
        for node, a, write in candidates:
            value = src.raw(a, node.b - 1)
            next_write = min((n.a for n in assignments(fun, name) if n.a > node.a),
                             default=fun.b)
            reads = [i for i in uses if node.b <= i < next_write
                     and v[i + 1] not in ASSIGN | {"++", "--"} and v[i - 1] not in {"++", "--"}]
            if value and len(reads) == 1 and all(v[i] != name for i in range(a, node.b - 1)):
                other = [i for i in uses if i != write and i != reads[0]]
                if write is None and other:
                    continue
                changes = [replacement(src, node.a, node.b, ""),
                           replacement(src, reads[0], reads[0] + 1, f"({value})")]
                if write is not None and not other:
                    changes.append(remove_decl(fun, decl, idx))
                yield op("inline", name, *changes)
            if write and not decl.initializer and len(decl.names) == 1 and node.parent == decl.stmt.parent:
                preceding = [n for n in node.parent.children if decl.stmt.b <= n.a < node.a and not n.decl]
                if value and not any(i < node.a for i in uses):
                    yield op("hoist-init", name,
                             replacement(src, decl.stmt.b - 1, decl.stmt.b - 1, f" = {value}"),
                             replacement(src, node.a, node.b, ""))
                    if preceding:
                        yield op("move-init", name, statement_before(src, preceding[0].a, f"{name} = {value};"),
                                 replacement(src, node.a, node.b, ""))


def statement_before(src, index, text):
    return replacement(src, index, index, text + src.nl + src.indent(index))


def remove_decl(fun, decl, index):
    return replacement(fun.src, decl.stmt.a, decl.stmt.b, declaration_without(fun, decl, index))


def expression_spans(src, a, b):
    """Split operands and list elements, retaining the original token spans."""
    v = src.values
    if a >= b:
        return
    yield a, b, "expr"
    if v[a] == "(" and src.pairs[a] == b - 1:
        yield from expression_spans(src, a + 1, b - 1)
        return
    at = list(src.next_top(a, b))
    levels = {**PRECEDENCE, ",": -1, "?": 1.5}
    cuts = [i for i in at if a < i < b - 1 and v[i] in levels
            and v[i - 1] not in levels and not (v[i] in ("+", "-", "*", "&") and v[i - 1] in ("!", "~", ":"))]
    if cuts:
        i = min(cuts, key=lambda i: (levels[v[i]], i if v[i] in ASSIGN else -i))
        if v[i] == "?":
            colon = next((j for j in at if j > i and v[j] == ":"), None)
            if colon:
                yield from expression_spans(src, a, i)
                yield from expression_spans(src, i + 1, colon)
                yield from expression_spans(src, colon + 1, b)
        else:
            if v[i] not in ASSIGN:
                yield from expression_spans(src, a, i)
            yield from expression_spans(src, i + 1, b)
        return
    for i in at:
        if i <= a or v[i] not in ("(", "["):
            continue
        end = src.pairs[i]
        split = [i, *(j for j in src.next_top(i + 1, end) if v[j] == ","), end]
        for x, y in zip(split, split[1:]):
            if x + 1 < y:
                yield x + 1, y, "argument" if v[i] == "(" else "index"
                yield from expression_spans(src, x + 1, y)


def staging(fun, locals_by_name):
    src = fun.src
    v = src.values
    for node in fun.nodes:
        if node.kind not in ("simple", "if", "return") or not node.parent or node.parent.kind != "{":
            continue
        if node.kind == "simple":
            a, b = node.a, node.b - 1
            if v[a] == "return":
                a += 1
        elif node.kind == "return":
            a, b = node.a + 1, node.b - 1
        else:
            a, b = node.parts[0]
        spans = {}
        for x, y, role in expression_spans(src, a, b):
            if y - x > 1 and v[x] not in ("{", "case", "goto") and not set(v[x:y]).intersection(
                    ASSIGN | {"++", "--", ";", "?", ":", "&&", "||", ","}):
                spans.setdefault((x, y), role)
        # Pull only complete subexpressions from a conditional expression. The
        # nested candidates in a short-circuit condition still may change meaning.
        name = fresh(fun, "value")
        for (x, y), role in spans.items():
            value = src.raw(x, y)
            typ = "long" if role == "index" else "int"
            local = fun.locals.get(v[a])
            if local and v[a + 1] in ASSIGN:
                typ = declaration_type(src, local[0])
            kind = "stage-argument" if role == "argument" else "stage"
            yield op(kind, value[:60],
                     declaration_insert(src, node.parent, f"{typ} {name};"),
                     statement_before(src, node.a, f"{name} = {value};"),
                     replacement(src, x, y, name))
            for reuse, (decl, _, uses) in locals_by_name.items():
                if decl.stmt.parent != node.parent or decl.stmt.b > node.a or reuse in v[a:b]:
                    continue
                next_use = next((i for i in uses if i >= node.b), None)
                if next_use is None or v[next_use + 1] == "=":
                    yield op("reuse", f"{reuse} for {value[:42]}",
                             statement_before(src, node.a, f"{reuse} = {value};"),
                             replacement(src, x, y, reuse))
        for i in src.next_top(a, b):
            if v[i] not in ("+", "*", "&", "|", "^", "==", "!=", "<", ">", "<=", ">=") or i <= a or i >= b - 1:
                continue
            left = src.raw(a, i)
            right = src.raw(i + 1, b)
            if set(v[a:i]).intersection(ASSIGN | {",", ";", "return"}) or set(v[i + 1:b]).intersection(ASSIGN | {","}):
                continue
            if any(PRECEDENCE.get(v[j], 99) < PRECEDENCE[v[i]]
                   for j in src.next_top(a, b) if j != i):
                continue
            symbol = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}.get(v[i], v[i])
            yield op("operand", left[:24] + " / " + right[:24],
                     replacement(src, a, b, f"({right}) {symbol} ({left})"))


def branches(fun):
    src = fun.src
    for node in fun.nodes:
        if node.kind != "if" or len(node.children) != 2:
            continue
        yes, no = node.children
        a, b = node.parts[0]
        predicate = src.raw(a, b)
        yield op("invert", predicate[:50],
                 replacement(src, node.a, node.b,
                             f"if (!({predicate})) {{ {src.raw(no.a, no.b)} }} "
                             f"else {{ {src.raw(yes.a, yes.b)} }}"))
        if yes.kind != "{" or no.kind != "{" or not yes.children or not no.children:
            continue
        y, z = yes.children[0], no.children[0]
        if y.kind == z.kind == "simple" and src.values[y.a:y.b] == src.values[z.a:z.b]:
            if node.parent and node.parent.kind == "{":
                yield op("share-branch", predicate[:48], statement_before(src, node.a, src.raw(y.a, y.b)),
                         replacement(src, y.a, y.b, ""), replacement(src, z.a, z.b, ""))
        if not node.parent or node.parent.kind != "{":
            continue
        preceding = next((n for n in node.parent.children if n.b == node.a and n.kind == "simple"), None)
        if preceding and src.values[preceding.a + 1] == "=":
            value = src.raw(preceding.a, preceding.b)
            yield op("duplicate-branch", value[:42], replacement(src, preceding.a, preceding.b, ""),
                     statement_before(src, y.a, value), statement_before(src, z.a, value))


def layout(fun):
    src = fun.src
    v = src.values
    for node in fun.nodes:
        if node.kind == "simple":
            top = list(src.next_top(node.a, node.b - 1))
            equal = [i for i in top if v[i] == "="]
            if len(equal) == 2 and not any(v[i] in (",", "?") for i in top):
                first, second = equal
                left = src.raw(node.a, first)
                middle = src.raw(first + 1, second)
                result = src.raw(second + 1, node.b - 1)
                indent = src.indent(node.a)
                for x, y in ((left, middle), (middle, left)):
                    text = f"{x} = {result};{src.nl}{indent}{y} = {result};"
                    if node.parent and node.parent.kind != "{":
                        text = ("{" + src.nl + indent + text + src.nl +
                                src.indent(node.parent.a) + "}")
                    yield op("split-chain", left[:44], replacement(src, node.a, node.b, text))
            if len(equal) == 1 and any(v[i] == "?" for i in top):
                question = next(i for i in top if v[i] == "?")
                colon = next((i for i in top if i > question and v[i] == ":"), None)
                if colon and equal[0] < question:
                    lhs = src.raw(node.a, equal[0])
                    test = src.raw(equal[0] + 1, question)
                    left = src.raw(question + 1, colon)
                    right = src.raw(colon + 1, node.b - 1)
                    yield op("init-branch", lhs[:48], replacement(
                        src, node.a, node.b, f"if ({test}) {lhs} = {left}; else {lhs} = {right};"))
        if node.kind != "switch" or node.children[0].kind != "{":
            continue
        sequence = node.children[0].children
        labels = [i for i, n in enumerate(sequence) if n.kind == "label"]
        if len(labels) < 2:
            continue
        ends = labels[1:] + [len(sequence)]
        groups = []
        for a, b in zip(labels, ends):
            first, last = sequence[a], sequence[b - 1]
            tail = last
            while tail.kind in ("label", "{") and tail.children:
                tail = tail.children[-1]
            groups.append((first.a, last.b, tail.kind in ("break", "return", "goto")))
        for i, (a, b, complete) in enumerate(groups):
            if not complete or i and not groups[i - 1][2]:
                continue
            for j, (c, d, terminal) in enumerate(groups):
                if i == j or not terminal or (j and not groups[j - 1][2]):
                    continue
                put = c if j < i else d
                text = src.raw(a, b)
                position = src.tokens[put - 1].end
                insert = (statement_before(src, put, text) if j < i else
                          (position, position, src.nl + src.indent(c) + text))
                yield op("switch-arms", f"{src.raw(a, min(a + 5, b))} to arm {j}",
                         replacement(src, a, b, ""), insert)


def unguarded(fun):
    # Include existing checked loop spellings and declaration reorderings.
    from transforms import declaration_edits, loop_edits
    loc = simple_locals(fun)
    yield from identity(fun, loc)
    yield from materialize(fun, loc)
    yield from staging(fun, loc)
    yield from branches(fun)
    yield from layout(fun)
    yield from declaration_edits(fun)
    yield from loop_edits(fun)
