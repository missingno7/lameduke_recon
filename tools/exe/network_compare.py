"""Compare native peer snapshots and preserve per-step differences by field and byte."""
import argparse,gzip,json,struct,itertools
from collections import Counter
from pathlib import Path
import numpy as np
from layout import dump_json
from compare_state import symbols,WIDTHS,translate
def frames(p):
    side=json.loads((p/"inputs.json").read_text())["side"]
    with (p/"network.bin").open("rb") as f:
        if f.read(8)!=b"EXNET001":raise ValueError(p)
        size,=struct.unpack("<I",f.read(4))
        state=bytearray(size);n=0
        while header:=f.read(16):
            i,ip,me,clock=struct.unpack("<4I",header)
            if i!=n:raise ValueError(p)
            n+=1;last=-1
            while True:
                offset,=struct.unpack("<I",f.read(4))
                if offset==0xffffffff:break
                if offset<=last or offset%256 or offset>=size:raise ValueError(p)
                last=offset;width=min(256,size-offset);data=f.read(width)
                if len(data)!=width:raise ValueError(p)
                state[offset:offset+width]=data
            yield (i,me,clock),state
def packets(p,which,kind):
    rows=[r.split("\t") for r in (p/"packets.tsv").read_text().splitlines()[1:]]
    return [r[5] for r in rows if r[0]==which and r[5].startswith(kind)]
def compare(left,right,out):
    sides=[json.loads((p/"inputs.json").read_text())["side"] for p in (left,right)]
    (a,ab),(b,bb)=map(symbols,sides)
    result=dict(paths=list(map(str,(left,right))),sides=sides,counts=[0,0],shared=0,
                first={},different_steps=Counter(),same_clock=0,common_packet_prefix=0)
    sent=packets(left,"send","02")
    received=packets(right,"recv","02")
    if not sent and packets(right,"send","02") and packets(left,"recv","02"):
        sent=packets(right,"send","02");received=packets(left,"recv","02")
        result["authority_path"]=str(right)
    elif sent:result["authority_path"]=str(left)
    for v,w in zip(sent,received):
        if v!=w:break
        result["common_packet_prefix"]+=1
    result["master_stream_lengths"]=[len(sent),len(received)]
    with gzip.open(out.with_suffix(".jsonl.gz"),"wt") as f:
        for pair in itertools.zip_longest(frames(left),frames(right)):
            for j,z in enumerate(pair):result["counts"][j]+=int(z is not None)
            if None in pair:continue
            (ia,x),(ib,y)=pair
            if ia[0]!=ib[0]:raise ValueError("unaligned ordinals")
            sameclock=ia[2]==ib[2]
            result["same_clock"]+=sameclock
            result["shared"]+=1
            changes={}
            for name,width in WIDTHS.items():
                va=x[a[name]-ab:a[name]-ab+width];vb=y[b[name]-bb:b[name]-bb+width]
                if len(va)!=width or len(vb)!=width:raise ValueError(name)
                if va==vb:continue
                if sides[0]!=sides[1]:vb=translate(name,vb,b,a)
                if va==vb:continue
                ids=np.flatnonzero(np.frombuffer(va,"u1")!=np.frombuffer(vb,"u1"))
                changes[name]=[int(ids[0]),int(len(ids)),va[ids[0]],vb[ids[0]]]
                result["different_steps"][name]+=1
                result["first"].setdefault(name,[ia[0],*changes[name]])
            f.write(json.dumps([ia,ib,changes],separators=(",",":"))+"\n")
    dump_json(out,result)
    if result["shared"]==0:raise ValueError("no shared live steps")
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("server",type=Path);p.add_argument("client",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();print(compare(a.server,a.client,a.out))
