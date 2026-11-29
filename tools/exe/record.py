"""Record native gameplay input, with a fresh private overlay, in the original."""
import argparse, json, re, shutil
from pathlib import Path
from guest import execute,prepare,prepare_run
from layout import ASSETS,W,dump_json
from recording import selection,demo_info
from probes import config

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--map",required=True,choices=[q.stem for q in ASSETS.glob("*.MAP")])
    p.add_argument("--keys",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--skill",type=int,choices=range(1,5),default=2)
    p.add_argument("--normal",action="store_true",help="use the normal user settings and bonus screen")
    p.add_argument("--course",type=Path,help="JSON route of [x,y,sector] waypoints")
    p.add_argument("--audit",type=int,default=96,choices=range(0,513),metavar="N",help="retained original entry samples per site")
    a=p.parse_args()
    if a.out.exists():p.error("recording output already exists")
    if int.from_bytes((ASSETS/(a.map+".MAP")).read_bytes()[:4],"little")!=5:p.error("board version is unsupported")
    if not re.fullmatch(r"[\w.-]+",a.out.stem):p.error("invalid recording label")
    lines=[line.strip() for line in a.keys.read_text().splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if not lines or not re.fullmatch(r"\d+ exit",lines[-1]):p.error("finish the key script with milliseconds and exit")
    for line in lines[:-1]:
        if not re.fullmatch(r"\d+ key(?:down|up)? [\w]+",line):p.error(f"invalid key event {line}")
    times=[int(i.split()[0]) for i in lines]
    if times!=sorted(times):p.error("times must be nondecreasing")
    if not (W/"cal/original/runtime.json").exists():prepare_run("original")
    prepare("original")
    v,l,aliases=selection(a.map)
    loc=W/"record"/a.out.stem
    loc.mkdir(parents=True,exist_ok=True)
    if a.normal:
        raw=bytearray((ASSETS/"USERDEFS.TMP").read_bytes());raw[5:7]=bytes(2)
        settings=loc/"normal-settings.bin";settings.write_bytes(raw);aliases["USERDEFS.TMP"]=settings
    cfg=config("original",0,"coverage")
    if a.course:
        points=json.loads(a.course.read_text())["route"]
        sym=json.loads((W/"cal/original/runtime.json").read_text())
        header=" ".join(f"{sym[n]:x}" for n in ("moveactors","ps","recstat","sprite"))
        (loc/"course.cfg").write_text(header+"\n"+"".join(f"{x:d} {y:d} {sector:d}\n" for x,y,sector in points))
    events=[f"0 on_exec 150:{cfg[2]:x} 1 dump {cfg[0]:x} 10 {loc/'start'}",*lines[:-1]]
    for name in ("render_mirror","render_sprite_camera","operatemasterswitches","operateforcefields","activatewarpelevators","checkhitswitch"):
        sym=json.loads((W/"cal/original/runtime.json").read_text())
        events.append(f"0 on_exec 150:{sym[name]:x} 5 dump {sym['ps']:x} b0 {loc/name}")
    if a.audit:
        from replay_compare import audit_setup
        events.append(audit_setup(loc,cfg,sym,a.audit))
    execute(loc,"original",f"/v{v} /l{l} /s{a.skill} /r"+("" if a.normal else " /d"),events,times[-1],aliases,obs=cfg)
    files=list((loc/"overlay").glob("*.DMO"))
    if len(files)!=1:raise ValueError(f"expected a single flushed native recording, found {files}")
    info=demo_info(files[0])
    if (info["volume"],info["level"],info["skill"])!=(v,l,a.skill):raise ValueError(info)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(files[0],a.out);dump_json(loc/"record.json",dict(map=a.map,recording=info))
    print(a.out,info)
if __name__=="__main__":main()
