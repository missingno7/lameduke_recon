"""Recompile the observation translation unit of the installed/pinned DOSBox-X v3.

The existing MSVC response logs describe its host build. Redirect every output,
including compiler and linker intermediates, into this worker's directory.
"""
from pathlib import Path
import os
import re
import subprocess
import sys
from layout import W, PACKAGE, TOOLS_DIR, OBSERVER_HASH, sha, dump_json


def main(profile="network"):
    src = TOOLS_DIR/"dosbox-x-2026.08.31-simant-acceptance-observation-src"
    assert sha(src/"bin/x64/Release SDL2/dosbox-x.exe")==OBSERVER_HASH
    dual=True
    work = W/"observer"
    work.mkdir(parents=True,exist_ok=True)
    tlog = src/"obj/dosbox-x/x64/Release SDL2/dosbox-x.tlog"
    cc = (tlog/"CL.command.1.tlog").read_text("utf-16").splitlines()
    import json
    for path, expected in json.loads((PACKAGE/"observer-pins.json").read_text()).items():
        if sha(Path(path))!=expected:raise ValueError(f"observer build input changed: {path}")
    parts={name:PACKAGE/(name+".inc") for name in ("observer","entries","network","clock","stack","audit_entries","steer")}
    if profile=="replay":parts["clock"]=PACKAGE/"profiles/clock-replay.inc"
    names=["dosbox","core_normal","pic"]
    units=[src/"src/dosbox.cpp",src/"src/cpu/core_normal.cpp",src/"src/hardware/pic.cpp"]
    for name,unit in zip(names,units):
        command=cc[cc.index("^"+str(unit).upper())+1]
        command=re.sub(r'/Fo".*?"', "/Fo"+name+".obj",command)
        command=re.sub(r'/Fd".*?"', "/Fdcompiler.pdb",command)
        command=command[:command.rfind(" ")]+f' /I"{unit.parent}" {name}.cpp'
        (work/(name+".rsp")).write_text(command)
        body=unit.read_text()
        if name=="dosbox":
            marker="void DOSBOX_AcceptanceOnInstruction(void) {"
            additions="\n".join(p.read_text() for p in parts.values())
            head="#include <map>\n#include <tuple>\n"
            body=head+body.replace(marker,additions+"""
bool exeval_yield=false;
static ReplayClock *paced=nullptr;
static NetWatch *network=nullptr;
static Course *course=nullptr;
"""+marker+"""
    if(!exeval){exeval=new Exeval();network=new NetWatch();paced=new ReplayClock();app_stack=new StackWatch();audit_entries=new AuditEntries();course=new Course();}
    exeval_yield=false;
    if(SegValue(cs)==0x150){
        exeval_yield=paced->event(reg_eip);
        if(paced->arrivals==2 && paced->out){
            course->finish();audit_entries->finish();network->finish();paced->finish();app_stack->finish();entry_frames.finish();exeval->finish();
            AcceptanceCloseWatches();AcceptanceCloseLog();DOSBOX_AcceptanceExit();return;
        }
        if(!exeval_yield){
            exeval->observe(reg_eip); entry_frames.sample(reg_eip);
            course->observe(reg_eip);audit_entries->observe(reg_eip);network->observe(reg_eip);app_stack->instruction(reg_eip);
        }
    } else if(app_stack)app_stack->ip=0;
""")
            body=body.replace("DOSBOX_AcceptanceExecArmed = still_armed;", "DOSBOX_AcceptanceExecArmed = still_armed || (exeval && exeval->output);")
            body=body.replace("case ACCEPT_EXIT:", "case ACCEPT_EXIT:\n if(course)course->finish();if(audit_entries)audit_entries->finish();if(network)network->finish();if(paced)paced->finish();if(app_stack)app_stack->finish();entry_frames.finish();if(exeval)exeval->finish();")
        elif name=="pic":
            body=body.replace("void PIC_ActivateIRQ(Bitu irq) {","extern bool exeval_clock_owned,exeval_clock_grant;\nvoid PIC_ActivateIRQ(Bitu irq) {\n if(!irq && exeval_clock_owned && !exeval_clock_grant)return;")
            body=body.replace("void PIC_DeActivateIRQ(Bitu irq) {","void PIC_DeActivateIRQ(Bitu irq) {\n if(!irq && exeval_clock_owned && !exeval_clock_grant)return;")
        else:
            pos=body.index("static INLINE uint8_t AcceptanceReadb")
            body=body[:pos]+"extern bool exeval_yield;\nextern void exeval_memory(unsigned,unsigned,char,uint64_t);\n"+body[pos:]
            body=body.replace("if (DOSBOX_AcceptanceCpuInstructionActive)\n\t\tDOSBOX_AcceptanceRecordMemory", "exeval_memoryPLACEHOLDER")
            body=re.sub(r'exeval_memoryPLACEHOLDER(\([^;]+\));',r'exeval_memory\1;\n\tif (DOSBOX_AcceptanceCpuInstructionActive) DOSBOX_AcceptanceRecordMemory\1;',body)
            body=body.replace("DOSBOX_AcceptanceOnInstruction();","{ DOSBOX_AcceptanceOnInstruction(); if(exeval_yield){CPU_Cycles=0;return CBRET_NONE;} }")
        (work/(name+".cpp")).write_text(body)
    records = (tlog/"link.command.1.tlog").read_text("utf-16").splitlines()
    start = next(i for i,v in enumerate(records) if v.startswith("^"+str(src).upper()+"\\"))
    ld = "\n".join(records[start+1:])
    assert not any(s.startswith("^") for s in ld.splitlines())
    for flag, dest in [("OUT","observe.exe"),("PDB","observe.pdb"),("IMPLIB","observe.lib"),
                       ("LTCGOUT","observe.iobj")]:
        ld = re.sub('/'+flag+':"[^"]+"', '/'+flag+':'+dest, ld)
    ld = re.sub(r'"[^"\n]+\\DOSBOX\.OBJ"', 'dosbox.obj', ld)
    for name in names[1:]:
        ld=re.sub(r'"[^"\n]+\\'+name.upper()+r'\.OBJ"',name+'.obj',ld)
    ld = ld.replace('/NATVIS:STRING.NATVIS', '').replace('/LTCG:incremental','/LTCG').replace('/DEBUG:FULL','/DEBUG:NONE')
    (work/"link.rsp").write_text(ld)
    env = dict(os.environ,TMP=str(work),TEMP=str(work),VSCMD_SKIP_SENDTELEMETRY="1")
    vc = Path("C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Auxiliary/Build/vcvars64.bat")
    (work/"make.cmd").write_text(f'@echo off\ncall "{vc}"\ncl @dosbox.rsp || exit /b 1\ncl @core_normal.rsp || exit /b 1\ncl @pic.rsp || exit /b 1\nlink @link.rsp\n')
    with (work/"build.log").open("w") as log:
        subprocess.run(["cmd", "/d", "/c", str(work/"make.cmd")], cwd=work, env=env, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    dump_json(work/"identity.json",dict(exe=sha(work/"observe.exe"),observer_cpp=sha(work/"dosbox.cpp"),
        source_sha=sha(src/"src/dosbox.cpp"), base=OBSERVER_HASH, addition=sha(PACKAGE/"observer.inc"),
        cc=sha(work/"dosbox.rsp"), link=sha(work/"link.rsp"),profile=profile,extensions={k+".inc":sha(p) for k,p in parts.items()},pins=sha(PACKAGE/"observer-pins.json")))


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile",choices=("replay","network"),default="network")
    main(p.parse_args().profile)
