"""Join two real DOSBox-X guests and log native sends and live simulation returns."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse,json,time
from guest import execute,prepare_run
from layout import W,ASSETS
from probes import config
from replay_compare import fair

def completed_steps(side,cfg,sym):
    # Locate every compiled copy of the tail of domovethings, including inlined
    # slave receive dispatch. Require movefx followed by a bound synctics store.
    import struct
    from guest import image
    from le import LE
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    from capstone.x86 import X86_OP_MEM
    le=LE(image(side));code=le.obj(1).data
    refs={f.obj_off for f in le.fixups if f.obj==1 and f.target_obj==2 and f.target_off==sym["synctics"]-cfg[3]}
    md=Cs(CS_ARCH_X86,CS_MODE_32);md.detail=True;ends=[]
    for i in range(len(code)-5):
        if code[i]!=232 or cfg[0]+i+5+struct.unpack_from("<i",code,i+1)[0]!=sym["movefx"]:continue
        for ins in md.disasm(code[i+5:i+35],i+5):
            if ins.mnemonic=="mov" and ins.operands[0].type==X86_OP_MEM and any(ins.address<=r<ins.address+ins.size for r in refs):
                ends.append(cfg[0]+ins.address+ins.size);break
        else:raise ValueError("unbound simulation tail")
    if len(ends)!=5:raise ValueError(ends)
    return ends

def run(pair,transport,port,name,recording,ms,cold=False,controlled=False):
    loc=W/"network"/name/transport/pair
    sides={"oo":("original","original"),"rr":("rebuilt","rebuilt"),"or":("original","rebuilt")}[pair]
    for side in sorted(set(sides)):
        if not (W/"cal"/side/"runtime.json").exists():prepare_run(side)
        fair(side)
    def peer(j):
        side=sides[j];cfg=config(side,0,"coverage")
        sym=json.loads((W/"cal"/side/"runtime.json").read_text())
        trial=loc/("s" if j==0 else "c");trial.mkdir(parents=True)
        values=[sym["displayrooms"],sym["ps"]+138,sym["myconnectindex"],sym["recstat"],sym["domovethings"],
                sym["sendpacket"],sym["lockclock"],sym["numplayers"],cfg[3],cfg[4],sym["menus"],sym["getpacket"],*completed_steps(side,cfg,sym)]
        (trial/"network.cfg").write_text(" ".join(f"{v:x}" for v in values))
        if controlled:
            vals=[sym[n] for n in ("displayrooms","ps","myconnectindex","recstat")]
            vals[1]+=138
            vals.extend([0,sym["getinput"],0,sym["totalclock"],sym["lockclock"],sym["timerhandler"]])
            (trial/"network-clock.cfg").write_text(" ".join(f"{v:x}" for v in vals))
        events=[f"0 on_exec 150:{cfg[2]:x} 1 dump {cfg[0]:x} 10 {trial/'start'}"]
        for n in ("opendemoread","enterlevel","loadboard","waitforeverybody","menus"):
            events.append(f"0 on_exec 150:{sym[n]:x} 5 dump {sym['ps']:x} 160 {trial/n}")
        events+=(["1750 keydown w","5050 keyup w","5900 keydown space","6200 keyup space"] if cold else ["6000 keydown w","6250 keyup w","8000 keydown space","8300 keyup space"])
        events+=[
                 "12200 keydown up","12600 keyup up","13300 keydown lctrl","13500 keyup lctrl"]
        for t in range(4000,ms,2000):
            for n,length in (("ps",352),("myconnectindex",2),("recstat",4),("lockclock",4),("numplayers",2),("totalclock",4)):
                events.append(f"{t} dump {sym[n]:x} {length:x} {trial/f'{n}-{t}.bin'}")
        if transport=="serial":extra=f"[serial]\nserial1=nullmodem port:{port} "+("" if j==0 else "server:127.0.0.1");startup="";network=1
        else:extra="[ipx]\nipx=true";startup="ipxnet "+(f"startserver {port}" if j==0 else f"connect 127.0.0.1 {port}")+" > ipx.log";network=5
        execute(trial,side,"/d",events,ms,{"MYDEMO_1.DMO":recording} if recording else {},obs=cfg,base_override=W/"fair"/side[0],extra=extra,startup=startup,network=network,slots_reserved=True)
    from slots import slot
    with slot(2), ThreadPoolExecutor(2) as pool:
        a=pool.submit(peer,0);time.sleep(.75);b=pool.submit(peer,1);a.result();b.result()
    for role in ("s","c"):
        path=loc/role
        print(role,(path/"packets.tsv").read_text().splitlines()[-1])
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pair",choices=("oo","rr","or"));p.add_argument("--transport",choices=("serial","ipx"),default="serial")
    p.add_argument("--port",type=int,default=38967);p.add_argument("--name",default="warp");p.add_argument("--demo",type=Path);p.add_argument("--ms",type=int,default=16100)
    p.add_argument("--cold",action="store_true",help="hold W before the first attract simulation step")
    p.add_argument("--controlled",action="store_true",help="pace the native master timer at getinput entry")
    a=p.parse_args();run(a.pair,a.transport,a.port,a.name,a.demo,a.ms,a.cold,a.controlled)
