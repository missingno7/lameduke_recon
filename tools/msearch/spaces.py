"""Declarative, source-relative hypothesis lattice for msearch."""
from itertools import permutations, product
from math import prod
import re
import json
from hashlib import sha256
from pathlib import Path

from aimed import literal_forms
from mutate import op
from ops2 import Splice
from spelling import GENERATORS, order_slots
import measured_pairs


def read_space(path):
    path=Path(path)
    spec=json.loads(path.read_bytes())
    for site in spec.get("sites",[]):
        if isinstance(site.get("witness"),str):
            site["witness"]=json.loads((path.parent/site["witness"]).read_bytes())
    return spec


def editable_names(spec):
    names = list(spec["targets"])
    for site in spec["sites"]:
        names.append(site["function"])
        if site.get("operator") == "extent-pairs":
            names.extend(row["function"] for row in site["witness"]["observations"])
    return list(dict.fromkeys(names))

FORBIDDEN = re.compile(r"\b(?:asm|_asm|__asm|_emit|__emit|__asm__)\b|^\s*#", re.M|re.I)


def locate(body, text, occurrence=None):
    if not text:
        raise ValueError("an anchor must be nonempty")
    # Preserve raw source line endings outside replacements.
    pattern = r"\r?\n".join(map(re.escape,text.replace("\r\n","\n").split("\n")))
    hits = list(re.finditer(pattern, body))
    if occurrence is None and len(hits) != 1:
        raise ValueError(f"expected one occurrence of {text[:80]!r}, found {len(hits)}")
    index = occurrence or 0
    if not 0 <= index < len(hits):
        raise ValueError(f"missing occurrence {index} of {text!r}")
    return hits[index].span()


def literal_edit(body, delta):
    old,new = delta["old"],delta["new"]
    if FORBIDDEN.search(old) or FORBIDDEN.search(new):
        raise ValueError("a source spelling must be ordinary C")
    a,b = locate(body,old,delta.get("occurrence"))
    new = new.replace("\r\n","\n")
    if "\r\n" in body:
        new = new.replace("\n","\r\n")
    return a,b,new


class Space:
    def __init__(self, spec, splice, ops):
        self.splice=splice
        self.ids=[]
        self.levels=[]
        for site in spec.get("sites", []):
            key,fn=site["id"],site["function"]
            if key in self.ids:
                raise ValueError(f"duplicate site {key}")
            self.ids.append(key)
            i=splice.names.index(fn)
            body=splice.initial[i]
            options=[("start",())]
            if "choices" in site:
                for c in site["choices"]:
                    options.append((c["label"],tuple((i,*literal_edit(body,p)) for p in c["edits"])))
            elif site["operator"]=="extent-pairs":
                options.extend(measured_pairs.options(site,splice,FORBIDDEN))
            elif site["operator"] in GENERATORS or site["operator"]=="tie-order":
                if site["operator"]=="tie-order":
                    witness=site["witness"]
                    if witness.get("function")!=fn or witness.get("source_sha256")!=sha256(splice.raw.encode("latin1")).hexdigest():
                        raise ValueError("tie witness belongs to another function or translation unit")
                    def tied():
                        for tie in witness["ties"]:
                            if tie.get("kind") not in ("equal home priority","equal register savings") or not tie.get("mismatch_pcs"):
                                raise ValueError("tie needs equal-priority evidence and a mismatched instruction")
                            if len(tie["names"]) != 2 or len(set(tie["names"])) != 2:
                                raise ValueError("tie witness must name two distinct locals")
                            if "savings" in tie and (len(tie["savings"]) != 2 or tie["savings"][0] != tie["savings"][1]):
                                raise ValueError("tie witness gives unequal savings")
                            yield from order_slots({**site,"names":tie["names"],"orders":[tie["names"][::-1]]})
                    generated=tied()
                else:
                    generated=GENERATORS[site["operator"]](site)
                seen=set()
                for label,deltas in generated:
                    edits=tuple((i,*literal_edit(body,p)) for p in deltas if p["old"]!=p["new"])
                    if edits and edits not in seen:
                        options.append((label,edits))
                        seen.add(edits)
            elif site["operator"] in ("literal","order"):
                old=site["anchor"]
                if site["operator"]=="literal":
                    forms=literal_forms(old)
                else:
                    names=site["names"]
                    if len(names)>7 or old != ", ".join(names) or len(set(names)) != len(names):
                        raise ValueError("order needs 1 to 7 distinct names in a comma-space anchor")
                    forms=(", ".join(perm) for perm in permutations(names))
                for form in forms:
                    if form!=old:
                        options.append((form,((i,*literal_edit(body,{**site,"old":old,"new":form})),)))
            elif site["operator"] in ("loop-grid","materialize"):
                from scoped import loop_grid, materialize
                edits=(loop_grid(ops,fn,body,site) if site["operator"]=="loop-grid" else materialize(body,site,locate))
                for e in edits:
                    if any(FORBIDDEN.search(t) or FORBIDDEN.search(body[a:b]) for a,b,t in e.changes):
                        raise ValueError("protected material in coordinated edit")
                    options.append((e.detail,tuple((i,*change) for change in e.changes)))
            else:
                kinds={site["operator"]}
                edits=(ops.extra(fn,body) if kinds <= {"counter-and-uses","sentinel-type"}
                       else ops.variations(fn,body))
                window=locate(body,site["anchor"],site.get("occurrence")) if "anchor" in site else None
                for e in edits:
                    if e.kind not in kinds or ("detail" in site and site["detail"] not in e.detail):
                        continue
                    if window and not any(a<window[1] and b>=window[0] for a,b,_ in e.changes):
                        continue
                    if e.kind=="drop-redundant-parens" or any(FORBIDDEN.search(body[a:b]) or FORBIDDEN.search(t)
                                                               for a,b,t in e.changes):
                        continue
                    options.append((e.detail,tuple((i,*change) for change in e.changes)))
            if len(options)==1:
                raise ValueError(f"no alternatives at {key}")
            self.levels.append(options)
        self.size=prod(map(len,self.levels))
        self.base=(0,)*len(self.ids)

    def all(self):
        return product(*(range(len(lev)) for lev in self.levels))

    def neighbours(self, point):
        for i,lev in enumerate(self.levels):
            for j in range(len(lev)):
                if j != point[i]:
                    yield point[:i]+(j,)+point[i+1:]

    def render(self, point):
        if len(point) != len(self.levels) or any(type(k) is not int or not 0 <= k < len(level)
                                                 for k, level in zip(point, self.levels)):
            raise ValueError("expected one valid zero-based coordinate at each site")
        changes=[[] for _ in self.splice.names]
        for lev,k in zip(self.levels,point):
            for i,a,b,s in lev[k][1]:
                changes[i].append((a,b,s))
        fragments=[]
        for body,edits in zip(self.splice.initial,changes):
            ordered=sorted(edits)
            if any(b>c or a==c for (a,b,_),(c,_,_) in zip(ordered,ordered[1:])):
                return None
            fragments.append(op("space","spelling",*edits).apply(body))
        return self.splice.expand(fragments)

