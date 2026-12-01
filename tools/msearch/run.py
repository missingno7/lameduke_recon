"""Run a hypothesis space or automatic proposals against the LameDuke executable."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import difflib
from itertools import islice
import json
import os
from math import prod
from pathlib import Path
from random import Random
import sqlite3
from time import perf_counter

from core import WORK,ROOT,Unit,match,omf,dos_compile,digest,dump_json,load_json,named_extents,extent_hash
from scale2 import Pool, serial_dos, merge_lines
from live2 import LiveMetric
from ops2 import Splice
from aimed import Aimed
from search import dominates
from spaces import Space, read_space, editable_names
import blockdiff as bd
import compat2
import nt_stage3


def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"))


def projection(data,metric):
    rows=metric.grade(data)
    if not rows:
        raise ValueError("missing scored public")
    mod,=omf.parse_object(data)
    offsets={match.demangle(n):(si,ofs) for n,si,ofs,_ in mod.publics}
    # Search diagnostic only. DOS answers every exact or collateral question.
    search_oid=extent_hash(named_extents(data,metric.names,False))
    for r in rows:
        r["extent_hash"]=search_oid
        n=r["name"]
        p=metric.target[n]
        si,ofs=offsets[n]
        # Re-evaluate candidate table ownership, especially the first switch.
        pubs=sorted((at,name) for name,s,at,_ in mod.publics if s==si)
        idx=next(i for i,(at,name) in enumerate(pubs) if match.demangle(name)==n)
        before=match.jump_table_tail(mod,si,mod.segments[si],pubs,idx-1) if idx else None
        start=before[0] if before else ofs
        raw=mod.segments[si].data[start:start+r["extent"]]
        sites=metric.az.img.sites_in(1,p.addr,p.addr+p.orig_size)
        ignore={i for s in sites for i in range(s-p.addr,s-p.addr+4)}
        ignore.update(i for fix in mod.fixups if fix.seg==si and start<=fix.off<start+r["extent"]
                      for i in range(fix.off-start,fix.off-start+fix.size()))
        r["positional"]=abs(r["extent"]-p.orig_size)+sum(
            x!=y for i,(x,y) in enumerate(zip(raw,metric.oracle_code[n])) if i not in ignore)
    return rows


def vector(rows):
    return tuple(v for r in rows for v in [*r["region_blocks"],int(r["extent_equal"]),int(r["frame_equal"]),
                                            r["reg_bytes"],-r["positional"]])


def order(rows):
    return (sum(r["extent_equal"] for r in rows),sum(len(r["matched"]) for r in rows),
            -sum(r["positional"] for r in rows),sum(r["reg_bytes"] for r in rows))


def confirmed(unit,text,path,az,names):
    with serial_dos():
        data,seconds,log=dos_compile(unit,text,path)
    if data is None:
        raise RuntimeError(log)
    mod,=omf.parse_object(data)
    results=match.verify_object(az.img,mod)
    with (path/"match.txt").open("w",encoding="utf8") as f:
        match.report(results,stream=f)
    scores={}
    for p in az.object_pairs(path/"x.obj",set(names)):
        r=next(r for r in results if r["function"]==p.name)
        scores[p.name]=dict(status=r["status"],bytes=r["byte_diffs"],extent=r["size"],
                           first=r.get("first_diff"),blocks=sum(x is not None for x in bd.pair_blocks(p.orig,p.cand)),
                           total=sum(bool(k) for k in p.orig.keys),fixups=len(r["problems"])+len(r["unverified"]))
    return dict(seconds=seconds,scores=scores,strict=sorted(r["function"] for r in results if r["status"]=="STRICT"))


def allowed_extent(spec, name, extent, base):
    if name in spec.get("exact_extent", {}):
        return extent == spec["exact_extent"][name]
    return extent <= spec.get("max_extent", {}).get(name, base["scores"][name]["extent"])


def passes(spec, row, base):
    if spec.get("minimum_blocks"):
        return all(row["scores"][n]["blocks"]>=k and allowed_extent(spec,n,row["scores"][n]["extent"],base)
                   for n,k in spec["minimum_blocks"].items())
    return all(row["scores"][n]["status"]=="STRICT" for n in spec["targets"])


def execute(spec,source,out,mode,slots,budget,complete=False,ledger=None):
    began=perf_counter()
    out.mkdir(parents=True,exist_ok=True)
    unit=Unit.live(spec["unit"])
    raw=(source or unit.source).read_bytes().decode("latin1")
    names=spec["targets"]
    if not names or len(names)!=len(set(names)):
        raise ValueError("targets must contain distinct public names")
    if spec.get("minimum_blocks") and set(spec["minimum_blocks"])!=set(names):
        raise ValueError("minimum_blocks must set a goal for every target")
    if set(spec.get("max_extent",{}))-set(names):
        raise ValueError("max_extent must name a target")
    for n,size in spec.get("exact_extent",{}).items():
        if n not in spec.get("minimum_blocks",{}) or type(size) is not int or size <= 0 or size > spec.get("max_extent",{}).get(n,size):
            raise ValueError("exact_extent requires a compatible size and a block goal for this target")
    canonical=source is None or raw==unit.source.read_bytes().decode("latin1")
    editable=list(names) if mode=="auto" else editable_names(spec)
    hints=[]
    if mode=="auto":
        # Languages/identifiers are re-parsed on the provided source. Old offsets are never applied.
        metadata=Splice(raw,names)
        available=set(__import__("core").definitions(raw)[1])
        if ledger:
            info=ledger["units"].get(spec["unit"],{}).get("functions",{})
            for n in names:
                for a in (info.get(n,{}).get("worksheet") or {}).get("actions",[]):
                    edit=a["edit"]
                    owner=edit["owner"]
                    if owner in available:
                        hints.append((owner,edit["class"],edit["detail"]))
                        if owner not in editable:
                            editable.append(owner)
        if any(f.startswith("-oe") for f in unit.flags):
            # Include evidenced callees when an inline expansion can be responsible.
            from ops2 import values
            for body in metadata.initial:
                words=values(body)
                calls=sorted({n for n,t in zip(words,words[1:]) if t=="(" and n in available})
                editable.extend(n for n in calls if n not in editable)
    # Keep original filename and header search order. Source context drives operator parsing.
    snap=out/"input";snap.mkdir(exist_ok=True)
    src=snap/unit.source.name;src.write_bytes(raw.encode("latin1"))
    unit=replace(unit,source=src)
    splice=Splice(raw,editable)
    if splice.missing:
        raise ValueError(f"unparsed functions {splice.missing}")
    ops=Aimed(unit)
    space=Space(spec,splice,ops) if mode=="hybrid" else None
    az=bd.Analyzer()
    base=confirmed(unit,raw,out/"base",az,names)
    protect=set(base["strict"])|set(spec.get("protect",[]))
    if canonical:
        protect.update(n for n,r in __import__("core").UNITS[spec["unit"]]["functions"].items() if r["status"]=="STRICT")
    # Cache grades only. Every selected source is independently rebuilt and verified on DOS.
    fingerprint=digest(packed([spec,mode,unit.flags,unit.install,digest(raw.encode("latin1")),
                          [(f.name,digest(f.read_bytes())) for f in unit.headers()],
                          {k:os.environ.get(k) for k in ("LAMEDUKE_WCGMEMORY","LAMEDUKE_DOS_MEMSIZE")},
                          [(f.name,digest(f.read_bytes())) for f in sorted(Path(__file__).parent.glob("*.py"))],
                          [(str(f.relative_to(ROOT)),digest(f.read_bytes())) for f in
                           [ROOT/"assets/D3D.EXE",ROOT/"config/symbols.json",ROOT/"config/units.json",
                            ROOT/"tools/match.py",ROOT/"tools/blockdiff.py",ROOT/"tools/wcc.py",
                            ROOT/"config/toolchain.json",ROOT/"tools/le.py",ROOT/"tools/omf.py",
                            ROOT/"tools/doshost.py",*(q for q in (ROOT/"build/oracles/d3d/libsyms.json",
                            ROOT/"build/map/funcmap.json") if q.exists())]]]).encode())
    db=sqlite3.connect(out/"cache.sqlite")
    db.execute("CREATE TABLE IF NOT EXISTS source(scope, hash, grade, PRIMARY KEY(scope,hash)) WITHOUT ROWID")
    rng=Random(4611)
    events=[];front=[]; counts=Counter(); unique=set(); objects=set(); finalists=[]; proofs=[]; tested=set()
    nt_start=perf_counter()
    try:
        with Pool(slots) as pool:
            data,_,_,log=pool.compile(unit,raw)
            if not data:
                raise ValueError(log)
            metric=LiveMetric(az,names,data,out)
            initial=projection(data,metric)
            for site in spec.get("sites",[]):
                if mode == "hybrid" and site.get("operator") == "extent-pairs":
                    witness=site["witness"]
                    row=next((r for r in initial if r["name"] == witness["target"]),None)
                    if row is None or (row["extent"], row["extent_expected"]) != (witness["base_extent"],witness["target_extent"]):
                        raise ValueError("measured extents disagree with the current baseline or oracle")
            if mode=="auto":
                # The fixture analogue already carries aligned frame and fixup observations.
                for pair in az.object_pairs(out/"base"/"x.obj",set(names),all_funcs=True):
                    score=base["scores"][pair.name]
                    if score["bytes"] and score["fixups"]==0 and pair.cand_size==pair.orig_size and score["blocks"]==score["total"]:
                        aligned=bd.pair_blocks(pair.orig,pair.cand)
                        row=next(r for r in initial if r["name"]==pair.name)
                        row.update(mapping=bd.renaming(pair.orig,pair.cand,aligned),fixes=0,
                                   frame_diff=abs(bd.frame(pair.orig)["size"]-bd.frame(pair.cand)["size"]))
                def auto():
                    singles=ops.lanes(splice,initial,hints)
                    prefix=min(96,max(8,budget//2))
                    earlier=[]
                    for i,e in islice(singles,prefix):
                        fr=list(splice.initial);fr[i]=e.apply(fr[i])
                        earlier.append((i,e,fr[i]))
                        yield [splice.names[i],e.kind,e.detail],splice.expand(fr)
                    # Measure single-site influence first. Combine regional winners,
                    # including a neutral helper representative. Rank by emitted consequences.
                    bykey={tuple(v["key"]):v for v in events if "grade" in v}
                    ranked=[]
                    for i,e,body in earlier:
                        v=bykey.get((splice.names[i],e.kind,e.detail))
                        if v:
                            ranked.append((v,i,e,body))
                    ranked.sort(key=lambda q:order(q[0]["grade"]),reverse=True)
                    chosen=[];signatures=set()
                    for v,i,e,body in ranked:
                        mark=(i,e.kind,vector(v["grade"]))
                        if mark in signatures: continue
                        signatures.add(mark);chosen.append((i,e,body))
                        if len(chosen)>=8: break
                    for idx,(i,e,body) in enumerate(chosen):
                        for j,h,other in chosen[idx+1:]:
                            fr=list(splice.initial);fr[i]=body
                            if i==j:
                                merged=merge_lines(splice.initial[i],body,other)
                                if merged is None: continue
                                fr[i]=merged
                            else:
                                fr[j]=other
                            yield ["pair",splice.names[i],e.detail,splice.names[j],h.detail],splice.expand(fr)
                    for i,e in singles:
                        fr=list(splice.initial);fr[i]=e.apply(fr[i])
                        yield [splice.names[i],e.kind,e.detail],splice.expand(fr)
                generated=auto()
            elif space.size<=int(spec.get("exhaustive_limit",4096)):
                generated=((pt,space.render(pt)) for pt in space.all() if pt!=space.base)
            else:
                def walk():
                    seen={space.base}
                    parents=[space.base]
                    while len(seen)<space.size:
                        for pt in parents:
                            for other in space.neighbours(pt):
                                if other not in seen:
                                    seen.add(other)
                                    yield other,space.render(other)
                        parents=[x for _,x in front]
                        # Cover disconnected plateaus as well as retained neighbours.
                        point=tuple(rng.randrange(len(l)) for l in space.levels)
                        if point not in seen:
                            seen.add(point)
                            yield point,space.render(point)
                        parents.append(point)
                generated=walk()
            done=False
            while len(events)<budget and not done:
                batch=[]
                batch_limit=min(slots,budget-len(events))
                while len(batch)<batch_limit:
                    try:
                        key,text=next(generated)
                    except StopIteration:
                        break
                    if text is None:
                        counts["overlap"]+=1
                        continue
                    h=digest(text.encode("latin1"))
                    if h in tested:
                        counts["source_repeat"]+=1
                        continue
                    tested.add(h)
                    old=db.execute("SELECT grade FROM source WHERE scope=? AND hash=?",(fingerprint,h)).fetchone()
                    batch.append((key,text,h,json.loads(old[0]) if old else None))
                if not batch:
                    break
                jobs=[(unit,text) for _,text,_,old in batch if old is None]
                compile_start=perf_counter()
                builds=iter(list(pool.map(jobs)))
                counts["compile_wall_seconds"]+=perf_counter()-compile_start
                counts["physical"]+=len(jobs)
                for key,text,h,old in batch:
                    if old is None:
                        obj,_,cpu,log=next(builds);counts["nt_cpu"]+=cpu
                        rows=projection(obj,metric) if obj else []
                        if obj:
                            db.execute("INSERT OR REPLACE INTO source VALUES (?,?,?)",(fingerprint,h,packed(rows)))
                    else:
                        counts["cache_hits"]+=1;rows=old
                    ev=dict(attempt=len(events)+1,key=key,source=h)
                    events.append(ev)
                    if not rows:
                        ev["error"]=log[-300:];continue
                    ev["grade"]=rows
                    v=vector(rows);unique.add(v);objects.add(rows[0]["extent_hash"])
                    if space and not any(dominates(w,v) or w==v for w,_ in front):
                        front=[item for item in front if not dominates(v,item[0])]
                        front.append((v,key))
                    better=order(rows)>order(initial)
                    exact=all(r["positional"]==0 and r["extent_equal"] for r in rows)
                    threshold=spec.get("minimum_blocks")
                    hit=exact or (threshold and all(allowed_extent(spec,r["name"],r["extent"],base) and len(r["matched"])>=threshold.get(r["name"],0)
                                                    for r in rows))
                    if better and not any(score==order(rows) for score,_,_ in finalists):
                        finalists=sorted([*finalists,(order(rows),ev["attempt"],text)],reverse=True)[:2]
                    if hit and (not proofs or not any(p["success"] for p in proofs)):
                        path=out/f"dos-{ev['attempt']}"
                        verdict=confirmed(unit,text,path,az,names)
                        lost=sorted(protect-set(verdict["strict"]))
                        proofs.append(dict(attempt=ev["attempt"],distinct=len(objects),physical=counts["physical"],elapsed=perf_counter()-began,
                                           success=not lost and passes(spec,verdict,base),lost=lost,**verdict))
                        if proofs[-1]["success"] and not complete:
                            done=True
                db.commit()
            if not any(p["success"] for p in proofs):
                for _,num,text in finalists:
                    if any(p["attempt"]==num for p in proofs):
                        continue
                    verdict=confirmed(unit,text,out/f"dos-{num}",az,names)
                    lost=sorted(protect-set(verdict["strict"]))
                    proofs.append(dict(attempt=num,success=not lost and passes(spec,verdict,base),lost=lost,**verdict))
    finally:
        db.close()
        Aimed.variations.cache_clear()
    for p in proofs:
        folder=out/f"dos-{p['attempt']}"
        candidate=(folder/unit.source.name).read_bytes().decode("latin1")
        diff=difflib.unified_diff(raw.splitlines(True),candidate.splitlines(True),fromfile="start.c",tofile="candidate.c")
        (folder/"candidate.diff").write_bytes("".join(diff).encode("latin1"))
        if not p["success"] and not os.environ.get("MSEARCH_KEEP"):
            for f in folder.iterdir():
                if f.is_file() and f.name!="candidate.diff":f.unlink()
    with (out/"events.jsonl").open("w",encoding="utf8") as f:
        for ev in events:
            f.write(packed(ev)+"\n")
    options=[]
    if space:
        for i,levels in enumerate(space.levels):
            for j,(label,_) in enumerate(levels):
                sample=[e for e in events if "grade" in e and e["key"][i]==j]
                if j==0:sample=[{"grade":initial},*sample]
                levels_by_key={tuple(e["key"]):e["grade"] for e in events if "grade" in e}
                levels_by_key[space.base]=initial
                deltas=[]
                if j:
                    for point,grade in levels_by_key.items():
                        if point[i]!=j:continue
                        parent=levels_by_key.get(point[:i]+(0,)+point[i+1:])
                        if parent is not None:
                            deltas.append(tuple(v-b for v,b in zip(order(grade),order(parent))))
                options.append(dict(site=space.ids[i],choice=label,sampled=len(sample),
                                    best=max((order(e["grade"]) for e in sample),default=None),
                                    paired_to_start=len(deltas),improved=sum(d>(0,0,0,0) for d in deltas),
                                    equal=sum(d==(0,0,0,0) for d in deltas),
                                    worsened=sum(d<(0,0,0,0) for d in deltas)))
    result=dict(mode=mode,targets=names,editable=editable,space=space.size if space else None,
                alternatives=options,attempts=len(events),distinct_target_objects=len(objects),distinct_score_vectors=len(unique),counts=counts,
                elapsed=perf_counter()-began,search_and_dos_seconds=perf_counter()-nt_start,baseline=base,
                initial=initial,proofs=proofs,protected=sorted(protect),cache_namespace=fingerprint)
    dump_json(out/"result.json",result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("space",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--mode",choices=["auto","hybrid"],default="hybrid")
    p.add_argument("--ledger",type=Path)
    p.add_argument("--jobs",type=int,choices=range(1,17),default=4)
    p.add_argument("--attempts",type=int,default=500)
    p.add_argument("--complete",action="store_true")
    p.add_argument("--render", metavar="I,J,...", help="write one source coordinate under --out for a later stage")
    a=p.parse_args()
    spec=read_space(a.space)
    if a.render is not None:
        if a.mode != "hybrid":
            p.error("--render requires a hypothesis space")
        unit=Unit.live(spec["unit"])
        source=a.source or unit.source
        splice=Splice(source.read_bytes().decode("latin1"),editable_names(spec))
        if splice.missing:
            p.error(f"unparsed functions {splice.missing}")
        space=Space(spec,splice,Aimed(replace(unit,source=source)))
        text=space.render(tuple(int(k) for k in a.render.split(",")))
        if text is None:
            p.error("coordinates select overlapping source edits")
        a.out.mkdir(parents=True,exist_ok=True)
        dest=a.out/unit.source.name
        with dest.open("xb") as stream:
            stream.write(text.encode("latin1"))
        print(dest)
        return
    nt_stage3.install();compat2.install()
    r=execute(spec,a.source,a.out,a.mode,a.jobs,a.attempts,a.complete,
              load_json(a.ledger) if a.ledger else None)
    print(r["attempts"],[(p["attempt"],p["success"],p["lost"]) for p in r["proofs"]])


if __name__=="__main__":
    main()

