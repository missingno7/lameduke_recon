"""Natural C mutations in editable functions, with stable full-unit splicing."""
from collections import defaultdict
from functools import lru_cache
import re

from core import definitions, digest
from mutate import Catalogue, expression_spans, op, statement_before
from body_parser import Source, within_body
from c_subset import ASSIGN, PRECEDENCE, Unsupported, lex
from transforms import declaration_insert, declaration_without, replacement
from allocation import fresh

COMMUTE = {"+", "*", "|", "&", "^", "==", "!="}
REVERSE = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
POINTERS = {"wall": "walltype", "sector": "sectortype", "sprite": "spritetype"}


def values(text):
    return tuple(token.value for token in lex(text)[0])


class Splice:
    def __init__(self, raw, names):
        src, defs = definitions(raw)
        self.raw = raw
        self.names = tuple(n for n in names if n in defs)
        self.missing = tuple(n for n in names if n not in defs)
        self.ranges = {n: src.span(defs[n][0], defs[n][2]) for n in self.names}
        self.initial = tuple(raw[a:b] for a, b in self.ranges.values())

    def expand(self, fragments):
        raw = self.raw
        offsets = [(a, b, frag) for (a, b), frag in zip(self.ranges.values(), fragments)]
        for start, end, frag in sorted(offsets, reverse=True):
            raw = raw[:start] + frag + raw[end:]
        return raw

    def read(self, raw):
        src, defs = definitions(raw)
        return tuple(src.raw(defs[n][0], defs[n][2]) if n in defs else None for n in self.names)


class Operators(Catalogue):
    """Stage one uses the original permissive catalogue. Stage two adds natural rewrites."""
    @lru_cache(maxsize=128)
    def variations(self, function, fragment, extend=True):
        macros, objects, members, expansion, typedefs = self.context
        try:
            source = Source(fragment, macros, objects, members, expansion, typedefs=typedefs)
            fun = source.function(function)
        except Unsupported:
            return ()
        guarded, _ = self.neighbours(fragment, [function], "guarded")
        current, _ = self.neighbours(fragment, [function], "unguarded")
        candidates, seen = [], set()
        # Keep useful equivalent C variants from v3 alongside the broader catalogue.
        for stream in (current, guarded if extend else (), ((function, x) for x in extended(fun)) if extend else ()):
            for _, edit in stream:
                if edit.changes not in seen and within_body(fun, edit):
                    seen.add(edit.changes)
                    candidates.append(edit)
        return tuple(candidates)


def expr_roots(fun, node):
    v = fun.src.values
    if node.kind in ("if", "while", "for", "switch", "do", "return"):
        yield from node.parts
    elif node.kind == "simple":
        yield node.a, node.b - 1
    elif node.decl and node.decl.initializer:
        yield node.decl.initializer


def parens(src, a, b, operator):
    v = src.values
    if v[a:a+1] == ["("] and src.pairs[a] == b - 1:
        return src.raw(a, b)
    if any(PRECEDENCE.get(v[i], 99) <= PRECEDENCE.get(operator, 99)
           for i in src.next_top(a+1, b)):
        return "(" + src.raw(a, b) + ")"
    return src.raw(a, b)


def expression_moves(fun):
    src = fun.src
    v = src.values
    groups = defaultdict(list)
    seen = set()
    for node in fun.nodes:
        for a, b in expr_roots(fun, node):
            for x, y, _ in expression_spans(src, a, b):
                if (x, y) in seen:
                    continue
                seen.add((x, y))
                top = [i for i in src.next_top(x, y) if x < i < y-1 and v[i] in PRECEDENCE
                       and v[i-1] not in PRECEDENCE]
                if not top:
                    continue
                split = min(top, key=lambda i: (PRECEDENCE[v[i]], -i))
                symbol = v[split]
                if symbol not in COMMUTE and symbol not in REVERSE:
                    continue
                left, right = v[x:split], v[split+1:y]
                if left == right or set(left + right).intersection(ASSIGN | {"++", "--", "?", ",", ":"}):
                    continue
                if any(v[i] in ("?", ",") for i in src.next_top(x, y)):
                    continue
                switch = f"{parens(src, split+1, y, symbol)} {REVERSE.get(symbol, symbol)} {parens(src, x, split, symbol)}"
                change = replacement(src, x, y, switch)
                key = tuple(left) + (symbol,) + tuple(right)
                groups[key].append(change)
                yield op("operand-subexpression", " ".join(key)[:75], change)
    for key, edits in groups.items():
        if 1 < len(edits) <= 12 and all(a[1] <= b[0] for a, b in zip(sorted(edits), sorted(edits)[1:])):
            yield op("operand-repeated-sites", " ".join(key)[:75], *edits)


def branch_and_loop(fun):
    src = fun.src
    v = src.values
    for node in fun.nodes:
        if node.kind == "simple":
            top = list(src.next_top(node.a, node.b - 1))
            commas = [i for i in top if v[i] == ","]
            if commas and not any(v[i] in ("?", ":") for i in top):
                ends = [node.a-1, *commas, node.b-1]
                indent = src.indent(node.a)
                text = (src.nl + indent).join(src.raw(a+1, b) + ";" for a, b in zip(ends, ends[1:]))
                if node.parent and node.parent.kind != "{":
                    text = "{ " + text + " }"
                yield op("split-comma", src.raw(node.a, node.b)[:60], replacement(src, node.a, node.b, text))
            if v[node.a+1:node.a+2] != ["="]:
                continue
            lhs = v[node.a]
            raw = src.raw(node.a + 2, node.b - 1)
            sentinel = re.fullmatch(r"0x7fffffff[lL]?\s*\+\s*\(([^;]+)\)", raw)
            if sentinel:
                test = sentinel.group(1)
                text = f"if ({test}) {lhs} = 0x80000000; else {lhs} = 0x7fffffff;"
                simple = re.fullmatch(r"(.*)\s*!=\s*(.*)", test)
                if simple:
                    text = f"if ({simple[1].strip()} == {simple[2].strip()}) {lhs} = 0x7fffffff; else {lhs} = 0x80000000;"
                yield op("sentinel-branch", lhs, replacement(src, node.a, node.b, text))
            if node.parent and node.parent.kind == "{":
                following = next((x for x in node.parent.children if x.a == node.b), None)
                if following and following.kind == "simple" and v[following.a:following.b-1].count(lhs) == 1:
                    out = next(i for i in range(following.a, following.b-1) if v[i] == lhs)
                    if following.a < out and v[out+1] not in ASSIGN and any(v[i] == "?" for i in range(node.a, node.b)):
                        yield op("fold-assignment-into-branch-use", lhs, replacement(src, node.a, node.b, ""),
                                 replacement(src, out, out+1, f"({raw})"))
        if node.kind == "while":
            (a, b), = node.parts
            child, = node.children
            body = child.children if child.kind == "{" else []
            if v[a:b] in (["1"], ["true"]) and body and body[0].kind == "if":
                guard = body[0]
                if len(guard.children) == 1 and guard.children[0].kind == "break":
                    c, d = guard.parts[0]
                    yield op("loop-guard-to-header", src.raw(c, d),
                             replacement(src, a, b, f"!({src.raw(c, d)})"), replacement(src, guard.a, guard.b, ""))
            elif child.kind == "{" and a < b:
                yield op("loop-header-to-guard", src.raw(a, b),
                         replacement(src, a, b, "1"),
                         statement_before(src, child.a+1, f"if (!({src.raw(a, b)})) break;"))
        if node.kind == "for" and node.parts[0][0] == node.parts[0][1] and node.parts[2][0] == node.parts[2][1]:
            a, b = node.parts[1]
            if a < b:
                yield op("for-empty-to-while", src.raw(a, b), replacement(src, node.a, node.children[0].a, f"while ({src.raw(a,b)}) "))

    for head in (n for n in fun.nodes if n.kind == "if" and n.parent
                 and (n.parent.kind != "if" or n.parent.children[0] is n)):
        terms, selector = [], None
        branch = head
        while branch.kind == "if":
            a, b = branch.parts[0]
            test = [i for i in src.next_top(a,b) if v[i]=="=="]
            if len(test) != 1:
                break
            i = test[0]
            named, constant = v[a:i], v[i+1:b]
            if len(constant) != 1 or not (src.tokens[i+1].kind=="number" or constant[0] in src.macros):
                break
            if selector is None:
                selector = src.raw(a,i)
            elif values(selector) != tuple(named):
                break
            arm = branch.children[0]
            if any(x in ("break", "continue", "case") for x in v[arm.a:arm.b]):
                break
            terms.append((constant[0], src.raw(arm.a,arm.b)))
            branch = branch.children[1] if len(branch.children)>1 else None
            if branch is None:
                break
        if len(terms) >= 2 and (branch is None or branch.kind != "if"):
            text = [f"switch ({selector}) {{"]
            text += [f"case {c}: {arm} break;" for c, arm in terms]
            if branch:
                text += [f"default: {src.raw(branch.a,branch.b)} break;"]
            text.append("}")
            yield op("if-chain-to-switch", selector, replacement(src, head.a, head.b, src.nl.join(text)))


def pointer_cache(fun):
    src = fun.src
    v = src.values
    for block in (n for n in fun.nodes if n.kind == "{"):
        for node in block.children:
            if node.kind not in ("simple", "if", "return") or node.decl:
                continue
            groups = defaultdict(list)
            for i in range(node.a, node.b - 4):
                if v[i] not in POINTERS or v[i+1] != "[":
                    continue
                end = src.pairs[i+1]
                if end+2 >= node.b or v[end+1] != ".":
                    continue
                key = tuple(v[i:end+1])
                if any(x in ASSIGN | {"++","--","?"} for x in key):
                    continue
                groups[key].append((i,end))
            for key, sites in groups.items():
                typ = POINTERS[key[0]]
                if typ not in src.typedefs:
                    continue
                var = fresh(fun, key[0]+"ptr")
                i, end = sites[0]
                init = f"{var} = &{src.raw(i,end+1)};"
                repl = [replacement(src, a, b+2, var+"->") for a,b in sites]
                yield op("index-to-pointer", src.raw(i,end+1), declaration_insert(src, block, f"{typ} *{var};"),
                         statement_before(src,node.a,init), *repl)


def declarations(fun):
    """Move a local within a leading declaration run, or change its grouping."""
    src=fun.src
    for block in (n for n in fun.nodes if n.kind=="{"):
        run=[]
        for n in block.children:
            if n.decl is None or n.decl.initializer:
                break
            run.append(n)
        if not run:
            continue
        pairs=[(n.decl.spec,src.values[i]) for n in run for i in n.decl.names]
        if len(pairs)<2:
            continue
        indent=src.indent(run[0].a)
        def render(order, merge=True):
            groups=[]
            for typ,name in order:
                if merge and groups and groups[-1][0]==typ:
                    groups[-1][1].append(name)
                else:
                    groups.append((typ,[name]))
            return (src.nl+indent).join(a+" "+", ".join(b)+";" for a,b in groups)
        yield op("group-declarations","split declarations",replacement(src,run[0].a,run[-1].b,render(pairs,False)))
        yield op("group-declarations","join declarations",replacement(src,run[0].a,run[-1].b,render(pairs)))
        for i,elem in enumerate(pairs):
            for j in range(len(pairs)):
                if i==j:
                    continue
                ordered=pairs.copy()
                ordered.pop(i)
                ordered.insert(j,elem)
                yield op("move-declaration",f"{elem[1]} from {i} to {j}",
                         replacement(src,run[0].a,run[-1].b,render(ordered)))


def parentheses(fun):
    src=fun.src
    v=src.values
    for node in fun.nodes:
        for lo,hi in expr_roots(fun,node):
            for a,b,_ in expression_spans(src,lo,hi):
                if a>=b or v[a]!="(" or src.pairs[a]!=b-1:
                    continue
                if b==a+3 and src.tokens[a+1].kind in ("word","number","literal"):
                    yield op("drop-redundant-parens",v[a+1],replacement(src,a,b,v[a+1]))
                elif (a,b)==(lo,hi) or (a>lo and v[a-1] in ("=",",")):
                    if not any(v[i] in (",","?") for i in src.next_top(a+1,b-1)):
                        yield op("drop-redundant-parens",src.raw(a+1,b-1)[:60],
                                 replacement(src,a,b,src.raw(a+1,b-1)))


def switch_groups(fun):
    src=fun.src
    v=src.values
    for n in (x for x in fun.nodes if x.kind=="switch" and x.children[0].kind=="{"):
        body=n.children[0].children
        arms=[i for i,x in enumerate(body) if x.kind=="label"]
        if len(arms)<2 or arms[0]!=0:
            continue
        convert=[]
        usable=True
        for a,b in zip(arms,[*arms[1:],len(body)]):
            sub=body[a]
            labels=[]
            while sub.kind=="label" and v[sub.a] in ("case","default"):
                label=sub.children[0]
                labels.append(src.raw(sub.a+1,label.a-1) if v[sub.a]=="case" else None)
                sub=label
            last=body[b-1] if b>a+1 else sub
            if last.kind not in ("break","return","goto") or not labels:
                usable=False
                break
            lo,hi=sub.a,last.a if last.kind=="break" else last.b
            if lo<=hi and any(t in v[lo:hi] for t in ("break","continue","default","case")):
                usable=False
                break
            convert.append((labels,src.raw(lo,hi) if lo<hi else ""))
        if not usable:
            continue
        a,b=n.parts[0]
        subject=src.raw(a,b)
        if not subject or any(v[i] in ASSIGN|{"++","--","("} for i in src.next_top(a,b)):
            continue
        tests=[(" || ".join(f"{subject} == {c}" for c in labels),code)
               for labels,code in convert if None not in labels]
        default=next((code for labels,code in convert if labels==[None]),None)
        if not tests or sum(None in labels for labels,_ in convert)>int(default is not None):
            continue
        change=" else ".join(f"if ({test}) {{ {text} }}" for test,text in tests)
        if default is not None:
            change+=f" else {{ {default} }}"
        yield op("switch-to-if-chain",subject[:65],replacement(src,n.a,n.b,change))


def extended(fun):
    yield from expression_moves(fun)
    yield from branch_and_loop(fun)
    yield from pointer_cache(fun)
    yield from declarations(fun)
    yield from parentheses(fun)
    yield from switch_groups(fun)
