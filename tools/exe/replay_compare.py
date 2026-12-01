"""Run an original recording on both linked images at matched input cursors."""
import argparse, json, re, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
from capstone.x86 import X86_OP_IMM
from guest import image,execute,prepare,prepare_run
from layout import W,ASSETS,sha,dump_json
from recording import selection,demo_info
from probes import config
from compare_state import compare
from le import LE

def fair(side):
    dest=W/"fair"/side[0]
    dest.mkdir(parents=True,exist_ok=True)
    for src in prepare(side).iterdir():
        out=dest/src.name
        if not out.exists():shutil.copyfile(src,out);out.chmod(0o444)
        if sha(out)!=sha(src):raise ValueError(out)
    return dest

def clock_sites(side, cfg, sym):
    base=cfg[0];main=sym["main"];le=LE(image(side))
    code=le.obj(1).data[main-base:main-base+0x600]
    md=Cs(CS_ARCH_X86,CS_MODE_32);md.detail=True
    calls=[(i.address,i.operands[0].imm) for i in md.disasm(code,main) if i.mnemonic=="call" and i.operands[0].type==X86_OP_IMM]
    opening,=[a for a,b in calls if b==sym["opendemoread"]]
    entry,=[a for a,b in calls if a>opening and b==sym["enterlevel"]]
    move,=[a for a,b in calls if a>entry and b==sym["domovethings"]]
    edge,=[a for a,b in calls if a>move and b==sym["nextpage"]]
    return [entry+5,edge+5,sym["opendemoread"],sym["totalclock"],sym["lockclock"],sym["timerhandler"]]

def audit_setup(loc,cfg,sym,audit):
    names="moveactors movestandables main processinput checksectors moveeffectors execute operatesectors spawn parse cheatkeys prelevel grouvline".split()
    from damage import sites as damage_sites
    damage=damage_sites(cfg[0],cfg[3],sym["sprite"]);extra=list(sorted(damage))
    pcs=[sym[k] for k in names]+extra
    dump_json(loc/"damage-sites.json",damage)
    (loc/"audit.cfg").write_text(f"{cfg[0]:x} {cfg[1]:x} {cfg[2]:x} {audit:x}\n"+"".join(f"{pc:x} {i:x}\n" for i,pc in enumerate(pcs)))
    return (f"0 on_exec 150:{sym['main']:x} 1 dump {cfg[3]:x} {cfg[4]:x} {loc/'main-check'}")

def capture(side,demo,loc,aliases,controlled,stack,audit=0):
    f=demo.read_bytes();n=demo_info(demo)["count"];cfg=config(side,n)
    loc.mkdir(parents=True)
    sym=json.loads((W/"cal"/side/"runtime.json").read_text())
    if controlled:(loc/"clock.cfg").write_text(" ".join(f"{i:x}" for i in clock_sites(side,cfg,sym)))
    if stack:
        le=LE(image(side));top=cfg[3]+le.hdr["esp"]
        (loc/"stack.cfg").write_text(" ".join(f"{v:x}" for v in (top-4096,top,cfg[0],cfg[1])))
    duration=6500+sum(f[7+3*n:7+4*n])*1000//120
    if controlled:duration=max(duration,6000+n*110)
    actions=[f"0 on_exec 150:{cfg[2]:x} 1 dump {cfg[0]:x} 10 {loc/'start'}",
             f"0 on_exec 150:{cfg[7]:x} 2 dump {cfg[3]:x} 1 {loc/'slot'}"]
    if side=="original":
        from effects import actions as effect_actions
        actions.extend(effect_actions(loc,cfg,sym))
    if audit and side=="original":
        actions.append(audit_setup(loc,cfg,sym,audit))
    execute(loc,side,"/d",actions,duration,{**aliases,"MYDEMO_1.DMO":demo},obs=cfg,dual=True,base_override=W/"fair"/side[0])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("demo",type=Path)
    p.add_argument("--map",choices=sorted(f.stem for f in ASSETS.glob("*.MAP")))
    p.add_argument("--name",help="new trial directory label")
    p.add_argument("--controlled",action="store_true",help="deliver virtual timer IRQs after each attract frame")
    p.add_argument("--stack",action="store_true",help="log stack reads and undefined byte lanes")
    p.add_argument("--audit",type=int,default=0,help="sample up to N entries per original public")
    p.add_argument("--keep-raw",action="store_true",help="keep steps.bin of both sides when no semantic difference was found")
    a=p.parse_args();d=a.demo.resolve();label=a.name or d.stem
    if not re.fullmatch(r"[\w.-]+",label) or label in (".",".."):p.error("invalid trial name")
    info=demo_info(d);aliases={}
    if a.map:
        v,l,aliases=selection(a.map)
        if (v,l)!=(info["volume"],info["level"]):p.error("map does not match the recording header")
    loc=W/"replay"/label
    if loc.exists():p.error(f"trial already exists {loc}")
    sides=("original","rebuilt")
    for side in sides:
        if not (W/"cal"/side/"runtime.json").exists():prepare_run(side)
        fair(side)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,s,d,loc/s[0],aliases,a.controlled,a.stack,a.audit) for s in sides]
        for job in jobs:job.result()
    compare_capture(d,loc,a.controlled)
    # steps.bin is needed only to decode a difference. entries.bin (captured entry states) and executed.bin stay.
    if not a.keep_raw and not json.loads((loc/"comparison.json").read_text())["semantic_differences"]:
        for s in sides:(loc/s[0]/"steps.bin").unlink(missing_ok=True)

def compare_capture(d,loc,controlled):
    sides=("original","rebuilt")
    compare(d,loc/"o",loc/"r",loc/"comparison.json")
    result=json.loads((loc/"comparison.json").read_text())
    count=demo_info(d)["count"]
    for s in sides:
        if not count-1<=result["steps"][sides.index(s)]<=count:raise ValueError(f"incomplete replay {result['steps']} for {count}")
    if controlled:
        files=[loc/s[0]/"schedule.tsv" for s in sides]
        rows=[[r for r in f.read_text().splitlines() if not r.startswith("#")] for f in files]
        result["schedule_equal"]=rows[0]==rows[1] and len(rows[0])>1
        result["frames"]=[len(r)-1 for r in rows]
        dump_json(loc/"comparison.json",result)
        if not result["schedule_equal"]:raise ValueError("render and interrupt schedules differ")
if __name__=="__main__":main()
