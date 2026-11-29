"""Finite C spelling families evaluated inside an msearch hypothesis space."""
from collections import Counter
from itertools import permutations, product
import re

NAME = re.compile(r"[A-Za-z_]\w*")
ROLE = re.compile(r"\$([A-Za-z_]\w*)")


def require_name(name):
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError(f"invalid C identifier {name!r}")
    return name


def variants(values):
    if not isinstance(values, list) or not values:
        raise ValueError("a finite alternative list must be nonempty")
    return values


def role_bindings(site):
    """One simultaneous binding across all the caller-selected occurrences."""
    parameters = site["parameters"]
    names = [require_name(name) for name in parameters]
    if not names or any(not all(isinstance(v, str) for v in variants(parameters[n])) for n in names):
        raise ValueError("roles require named lists of C spellings")
    if any(not set(group) <= set(names) for group in site.get("distinct", [])):
        raise ValueError("distinct constraint names an unknown role")
    regions = variants(site["regions"])
    used = {name for region in regions for name in ROLE.findall(region["template"])}
    if used != set(names):
        raise ValueError(f"template and parameter roles differ: {used ^ set(names)}")
    for values in product(*(variants(parameters[n]) for n in names)):
        binding = dict(zip(names, values))
        if any(len({binding[n] for n in group}) != len(group) for group in site.get("distinct", [])):
            continue
        edits = []
        for region in regions:
            new = ROLE.sub(lambda m: binding[m[1]], region["template"])
            if new != region["old"]:
                edits.append({**region, "new": new})
        if edits:
            yield ", ".join(f"{n}={v}" for n,v in binding.items()), edits


DECL_TYPE = r"(?:(?:const|volatile|unsigned|signed)\s+)*(?:(?:struct|union)\s+[A-Za-z_]\w*|char|short(?:\s+int)?|long(?:\s+int)?|int)"
DECLARATOR = re.compile(r"\s*(\*\s*(?:(?:const|volatile)\s+)*)*([A-Za-z_]\w*)(?:\s*\[\s*(?:\w+)\s*\])*\s*")
TRIVIA = re.compile(r"(?:\s+|/\*.*?\*/|//[^\n]*(?:\n|$))*", re.S)


def declarators(anchor):
    """Conservatively parse complete simple declarations, preserving array/pointer text."""
    records = []
    comments = {}
    start = 0
    while start < len(anchor):
        trivia = TRIVIA.match(anchor, start)
        pos = trivia.end()
        if pos == len(anchor):
            if trivia[0].strip():
                raise ValueError("anchor must end at the last declaration")
            break
        if trivia[0].strip():
            comments[len(records)] = trivia[0]
        end = anchor.find(";", pos)
        if end < 0:
            raise ValueError("incomplete declaration")
        line = anchor[pos:end]
        head=re.match(r"("+DECL_TYPE+r")\s+",line)
        if not head:
            raise ValueError("expected uninitialized simple C declarations")
        cursor=head.end()
        for raw in line[cursor:].split(","):
            token=DECLARATOR.fullmatch(raw)
            if not token:
                raise ValueError("unsupported declarator, initializer or comment")
            lo=pos+cursor+len(raw)-len(raw.lstrip())
            hi=pos+cursor+len(raw.rstrip())
            records.append((token[2],head[1],raw.strip(),lo,hi))
            cursor+=len(raw)+1
        start=end+1
    if not records or len({r[0] for r in records})!=len(records):
        raise ValueError("expected uniquely named complete declarations")
    return records, comments


def order_slots(site):
    old=site["anchor"]
    items,comments=declarators(old)
    index={name:i for i,(name,*_) in enumerate(items)}
    names=[require_name(n) for n in site["names"]]
    if len(names)<2 or len(set(names))!=len(names) or not set(names)<=index.keys():
        raise ValueError("select at least two distinct declarators in the span")
    if "orders" not in site and len(names)>7:
        raise ValueError("supply witness orders when selecting more than seven slots")
    orders=site["orders"] if "orders" in site else permutations(names)
    for order in orders:
        if sorted(order)!=sorted(names):raise ValueError("invalid slot permutation")
        if list(order)==names:continue
        levels=items.copy()
        for left,right in zip(names,order):
            levels[index[left]]=items[index[right]]
        if all(a[1]==b[1] for a,b in zip(items,levels)):
            new=old
            for a,b in reversed(list(zip(items,levels))):
                new=new[:a[3]]+b[2]+new[a[4]:]
        else:
            indent=re.search(r"\n([^\S\n]*)\S",old)
            sep="\n"+(indent[1] if indent else "")
            parts=[]
            for i,(_,typ,decl,*_) in enumerate(levels):
                if i==0 or typ!=levels[i-1][1] or i in comments:
                    if i:parts.append(";")
                    parts.append(comments.get(i, sep if i else old[:len(old)-len(old.lstrip())]))
                    parts.append(typ+" ")
                else:parts.append(", ")
                parts.append(decl)
            new="".join(parts)+";"+old[len(old.rstrip()):]
        yield ", ".join(order),[dict(old=old,new=new,occurrence=site.get("occurrence"))]


def check_expression(text):
    if not isinstance(text, str) or not text.strip() or re.search(r"\+\+|--|<<=|>>=|(?<![=!<>])=(?!=)|[,;{}]", text):
        raise ValueError("a definition must be a side-effect-free C expression")
    if re.search(r"\b(?!sizeof\b)[A-Za-z_]\w*\s*\(", text):
        raise ValueError("value schedules accept data expressions without function calls")


def choices_for(node):
    owners=variants(node.get("owners",[None]))
    for owner in owners:
        if owner is not None:require_name(owner)
    if "expression" in node:
        forms = variants(node.get("forms",[node["expression"]]))
        for value in forms:
            check_expression(value)
        return [(owner,"inline" if owner is None else "store",value,None,None,None)
                for owner,value in product(owners,forms)]
    op=node["op"]
    if op not in ("+","-","*","/","%","&","|","^","<<",">>"):
        raise ValueError("unsupported binary operator")
    if node.get("swap") and op not in ("+","*","&","|","^"):
        raise ValueError("operand exchange requires a commutative operator")
    check_expression(node["left"])
    check_expression(node["right"])
    pairs=[(node["left"],node["right"])]
    if node.get("swap"):pairs+= [(node["right"],node["left"])]
    modes=variants(node.get("modes",["store"]))
    if set(modes)-{"store","compound"}:raise ValueError("unknown definition mode")
    return [(owner,mode,None,op,a,b) for owner in owners for a,b in pairs
            for mode in (["inline"] if owner is None else modes)]


class Overlap(Exception):
    """A particular assignment of scalar owners interferes with a remaining read."""


def scheduled_text(names, selected, consumers):
    definitions = {}
    held = {}
    lines = []
    inputs = list(consumers)
    for _, _, expression, _, left, right in selected:
        inputs.extend([left, right] if expression is None else [expression])
    refs = Counter(name for text in inputs for name in ROLE.findall(text))

    def render(text):
        dependencies = {}

        def value(match):
            name = match[1]
            if name not in definitions:
                raise ValueError("unknown or forward role " + name)
            spelling, owners = definitions[name]
            if any(held.get(slot) != expected for slot, expected in owners.items()):
                raise Overlap
            dependencies.update(owners)
            return spelling

        return ROLE.sub(value, text), dependencies

    for name, (owner, mode, expression, operator, left, right) in zip(names, selected):
        if expression is None:
            lhs, left_slots = render(left)
            rhs, right_slots = render(right)
            val = f"({lhs}) {operator} ({rhs})"
            dependencies = left_slots | right_slots
        else:
            val, dependencies = render(expression)
        if mode == "inline":
            if refs[name] != 1:
                raise Overlap
            definitions[name] = ("(" + val + ")", dependencies)
        else:
            if mode == "compound":
                if owner in right_slots or owner in NAME.findall(rhs):
                    raise Overlap
                lines.extend([f"{owner} = {lhs};", f"{owner} {operator}= {rhs};"])
            else:
                lines.append(f"{owner} = {val};")
            held[owner] = name
            definitions[name] = (owner, {owner: name})
    lines.extend(render(text)[0] for text in consumers)
    return " ".join(lines)


def value_schedule(site):
    nodes=variants(site["definitions"])
    names=[require_name(n["name"]) for n in nodes]
    if len(set(names))!=len(names):raise ValueError("duplicate value definition")
    consumers=variants(site["sinks"])
    for selected in product(*(choices_for(n) for n in nodes)):
        try:text=scheduled_text(names,selected,consumers)
        except Overlap:continue
        new=site.get("before","")+text+site.get("after","")
        label=", ".join(f"{n}={owner or 'inline'}:{mode} {expr or (a+op+b)}"
                        for n,(owner,mode,expr,op,a,b) in zip(names,selected))
        yield label,[dict(old=site["anchor"],new=new,occurrence=site.get("occurrence"))]


GENERATORS={"role-bindings":role_bindings,"order-slots":order_slots,"value-schedule":value_schedule}
