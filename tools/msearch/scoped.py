"""Coordinated spellings at explicitly selected use sites (hybrid mode)."""
from itertools import product
import re

from aimed import clear_loops
from body_parser import Source
from mutate import op
from transforms import replacement


def loop_grid(ops, function, body, site):
    macros, objects, members, expansion, typedefs=ops.context
    fun=Source(body,macros,objects,members,expansion,typedefs=typedefs).function(function)
    available=list(clear_loops(fun))
    indices=site["loops"]
    if len(set(indices))!=len(indices) or any(i<0 or i>=len(available) for i in indices):
        raise ValueError("loop-grid references an absent or repeated clear loop")
    selected=[available[i] for i in indices]
    decls={fun.locals[n][0].stmt.a for _,n,_,_ in selected}
    if len(decls)!=1:
        raise ValueError("loop-grid requires one source declaration for its counters")
    decl=fun.locals[selected[0][1]][0]
    counters=[fun.src.values[i] for i in decl.names]
    types=site.get("types",["short","long"])
    forms=site.get("forms",["for","do"])
    casts=site.get("casts",["","short"])
    if set(types)-{"short","int","long"} or set(forms)-{"for","do"} or set(casts)-{"","short","int","long"}:
        raise ValueError("unsupported loop counter, cast or control form")
    for typ,form,sub,test in product(types,forms,casts,casts):
        for assign in product(counters,repeat=len(selected)):
            changes=[replacement(fun.src,decl.stmt.a,decl.names[0],typ+" ")]
            for (node,old,bound,stmt),n in zip(selected,assign):
                body1=re.sub(rf"\[\s*{old}\s*\]",f"[{'('+sub+')' if sub else ''}{n}]",stmt)
                cast="("+test+")" if test else ""
                loop=(f"for ({n} = 0; {cast}{n} < {bound}; {n}++) {body1}" if form=="for" else
                      f"{n} = 0;\n    do {body1} while ({cast}++{n} < {bound});")
                changes.append(replacement(fun.src,node.a,node.b,loop))
            yield op("loop-grid",f"{typ} {form} index={sub or 'native'} test={test or 'native'} counters={','.join(assign)}",*changes)


def materialize(body, site, locate):
    value=site["expression"]
    if re.search(r'\+\+|--|\b(?:asm|volatile|_emit)\b|[#;{}]',value):
        raise ValueError("materialize expects an ordinary scalar expression")
    stores=site["reads"]
    if not stores:
        raise ValueError("materialize needs explicit use anchors")
    uses=[]
    for read in stores:
        a,b=locate(body,read["anchor"],read.get("occurrence"))
        x,y=locate(body[a:b],value,read.get("operand_occurrence"))
        uses.append((a+x,a+y))
    at,_=locate(body,site["before"])
    nl="\r\n" if "\r\n" in body else "\n"
    def indentation(i):
        return re.match(r"[ \t]*",body[body.rfind("\n",0,i)+1:i])[0]
    for option in site["locals"]:
        name=option["name"]
        if not re.fullmatch("[A-Za-z_]\\w*",name):
            raise ValueError("invalid local name")
        changes=[(x,y,name) for x,y in uses]
        init=f"{name} = {value};{nl}{indentation(at)}"
        if "type" in option:
            typ=option["type"]
            if typ not in {"short","unsigned short","long","unsigned long","int","signed char","unsigned char"}:
                raise ValueError("unsupported scalar type")
            if re.search(r"\b"+re.escape(name)+r"\b",body):
                raise ValueError(f"fresh local already appears in the function: {name}")
            decl,_=locate(body,option["declare_before"])
            prefix=f"{typ} {name};{nl}{indentation(decl)}"
            if decl==at:init=prefix+init
            else:changes.append((decl,decl,prefix))
        changes.append((at,at,init))
        # A before anchor and its first read may share the same start.
        # Collapse that insertion and the first replacement to a single interval.
        for x,y in uses:
            if x==at:
                changes.remove((at,at,init));changes.remove((x,y,name));changes.append((x,y,init+name))
        yield op("materialize",name,*changes)

