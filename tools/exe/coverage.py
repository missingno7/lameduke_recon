"""Original obj1 coverage. Count executed entry PCs, rather than inferring paths from samples."""
from bisect import bisect_right
from collections import defaultdict
import json
import numpy as np
from capstone import Cs, CS_ARCH_X86, CS_MODE_32, CS_GRP_JUMP, CS_GRP_CALL, CS_GRP_RET
from capstone.x86 import X86_OP_IMM
from guest import W, R, dump_json
from common import oracle_le
from blockdiff import Analyzer


TRACKED = set("AL_SetVoiceTimbre cheatkeys checkhitswitch checksectors displayhighscores displayrooms displayweapon dobonus execute getpacket grouvline lotsofglass main moveactors moveeffectors moveexplosions movestandables neton operateactivators operatefta operatesectors parse prelevel processinput raytrace scansector sendpacket spawn spawn_pistol_tracer strget sync update_menu_cursor waitforeverybody wallfront".split())

def catalog():
    from verifier_inputs import prepare
    prepare()
    le=oracle_le()
    code=le.obj(1).data
    import funcmap
    _, funcs, _, _, tables=funcmap.analyse()
    model={"functions":funcs, "jump_table_entries":tables}
    placements=json.loads((W/"run/placements.json").read_text())
    jt=set(model["jump_table_entries"])
    initial={p["oracle"] for p in placements}|{f["start"] for f in model["functions"]}
    initial.update(f.target_off for f in le.fixups if f.target_obj==1)
    todo=list(initial); leaders=set(initial); instructions=set()
    md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=True
    while todo:
        pc=todo.pop()
        while 0<=pc<len(code) and pc not in instructions and pc not in jt:
            ins=next(md.disasm(code[pc:pc+15],pc,1),None)
            if not ins: break
            instructions.add(pc); following=pc+ins.size
            if ins.group(CS_GRP_CALL) or ins.group(CS_GRP_JUMP):
                if ins.operands[0].type==X86_OP_IMM:
                    target=ins.operands[0].imm
                    leaders.add(target); todo.append(target)
                if ins.group(CS_GRP_JUMP):
                    if ins.mnemonic in ("jmp","ljmp"): break
                    leaders.add(following)
            if ins.group(CS_GRP_RET) or ins.mnemonic.startswith("iret") or ins.mnemonic=="hlt": break
            pc=following
    md=None
    blocks={"whole":sorted(leaders & instructions)}
    units=json.loads((R/"config/units.json").read_text())["units"]
    az=Analyzer()
    for unit in units:
        names={p["name"] for p in placements if p["unit"]==unit and p["name"] in TRACKED}
        if not names: continue
        from pathlib import Path
        obj=("mdata" if unit=="multi_data" else Path(units[unit]["source"]).stem.lower())+".obj"
        for p in az.object_pairs(W/"run/d/obj"/obj,only=names):
            blocks[p.name]=[p.addr+start for start,_ in p.orig.blocks]
    dump_json(W/"block-catalog.json",blocks)
    return blocks


def summarize():
    path=W/"block-catalog.json"
    names=catalog()
    table={}
    import sys
    from pathlib import Path
    roots=[Path(v).resolve() for v in sys.argv[1:]] or [W/"replay",W/"record",W/"network"]
    runs=sorted({f for root in roots for f in root.rglob("executed.bin")})
    for path in runs:
        if not (path.parent/"inputs.json").exists(): continue
        meta=json.loads((path.parent/"inputs.json").read_text())
        if meta["side"]!="original": continue
        from layout import sha,ASSETS
        if meta.get("scratch_game_sha256_before_and_after",{}).get("D3D.EXE")!=sha(ASSETS/"D3D.EXE"):raise ValueError(path)
        executed=np.fromfile(path,"u1")
        if len(executed)!=oracle_le().obj(1).vsize or not executed.any() or int(executed.max())>1:
            print("Excluded incomplete execution bitmap:",path)
            continue
        table[str(path.parent)]=executed
    if not table: raise ValueError("no covered runs")
    masks=np.bitwise_or.reduce(list(table.values()))
    result={}
    for name,leaders in names.items():
        offsets=np.array(leaders,dtype=int)
        result[name]=dict(hit=int(masks[offsets].sum()),total=len(leaders),missing=offsets[masks[offsets]==0].tolist(),
                          tests={t:int(m[offsets].sum()) for t,m in table.items() if m[offsets].any()})
    dump_json(W/"coverage.json",result)
    print(len(table),"paths",result["whole"]["hit"],"/",result["whole"]["total"])


if __name__=="__main__":
    summarize()
