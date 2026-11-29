"""Decode lossless data snapshots and compare simulation fields at matched demo cursors."""
import argparse
from collections import Counter
import gzip
import itertools
import json
import struct
import numpy as np
from guest import W, R, dump_json, sha
from recording import demo_info
from fields import FIELDS

# Widths are from GLOBAL.C, records.h, Build's build.h, and GAME/PREMAP.
WIDTHS={
    "ps":176*17,"sprite":38*4096,"sector":37*1024,"wall":35*8192,"hittype":20*4096,
    "actorscrptr":4*4096,"script":4*6144,"scriptptr":4,"insptr":4,"parsing_actor":4,"killit_flag":1,
    "animwall":6*256,"numanimwalls":2,"animatesect":2*512,"animateptr":4*512,"animategoal":4*512,
    "animatevel":4*512,"animatecnt":4,"msx":4096,"msy":4096,"tempwallptr":4,"level_tick_state":1,
    "randomseed":4,"libc_rand_state":4,"randomstash":2,"lockclock":4,"totalclock":4,"totalclocklock":4,
    "ud":21,"neartagsprite":2,"neartagsector":2,"neartagwall":2,"neartaghitdist":4,
    "camsprite":2,"numwalls":2,"numsectors":2,"spritepal":4096,"show2dwall":1024,"show2dsprite":512,
    "headspritesect":2050,"headspritestat":2050,"prevspritesect":8192,"prevspritestat":8192,
    "nextspritesect":8192,"nextspritestat":8192,"user_quote":4,"user_quote_time":2,"hudpulse":2,
    "syncbits":68,"syncvel":17,"syncsvel":17,"syncangvel":17,"synctics":1,"screenpeek":2,
    "numplayers":2,"connecthead":2,"myconnectindex":2,"reccnt":4,"recstat":4,
    "music_fn":520,"env_music_fn":130,"typemessage":80,"typemessageleng":1,"current_menu":4,
    "extra":40960,"numextras":2,"vel":4,"svel":4,"angvel":4,"connectpoint2":32,
    "osyncbits":68,"osyncvel":17,"osyncsvel":17,"osyncangvel":17,"playerreadyflag":16,
    "keystatus":256,"labelcnt":4,"warning":1,"error":1,"menu_x":2,"menu_y":2,"menu_zoom":2,
    "menu_drag":2,"menu_mouse":2,"menu_previous_buttons":2,"score_names":396,"high_scores":48,
    "parsing_state":1,"brace_depth":1,"checking_ifelse":1,"cached_cansee":2,"hit_sprite":2}


def config(path):
    return [int(n,16) for n in (path/"observer.cfg").read_text().split()]


def steps(path, demo, entry=False):
    cfg=config(path)
    data=demo.read_bytes(); n=demo_info(demo)["count"]
    with (path/("entries.bin" if entry else "steps.bin")).open("rb") as f:
        if f.read(8)!=b"EXEV0001": raise ValueError("incorrect snapshot format")
        size,=struct.unpack("<I",f.read(4))
        if size!=cfg[4]: raise ValueError("invalid data extent")
        state=bytearray(size)
        i=0
        while header:=f.read(24):
            index,esi,esp,ip=struct.unpack_from("<4I",header)
            if index!=i or esi!=i or i>=n or ip!=cfg[5 if entry else 6]: raise ValueError(f"cursor mismatch {path} {i}")
            expected=bytes(data[7+s*n+i] for s in range(4))+struct.pack("<I",
                    struct.unpack_from("<I",data,7+4*n+4*i)[0]&~0x180000)
            if header[16:]!=expected: raise ValueError(f"{path} step {i}: demo input mismatch")
            last=-1
            while True:
                offset,=struct.unpack("<I",f.read(4))
                if offset==0xffffffff: break
                if offset<=last or offset%256 or offset>=size: raise ValueError("invalid delta page")
                last=offset
                width=min(256,size-offset)
                buf=f.read(width)
                if len(buf)!=width: raise ValueError("truncated snapshot")
                state[offset:offset+width]=buf
            yield i,state
            i+=1


def symbols(side):
    sym=json.loads((W/"cal"/side/"runtime.json").read_text())
    base=json.loads((W/"cal"/side/"layout.json").read_text())["bases"]["2"]
    # Both rand_ entries call the six-byte accessor immediately before rand_.
    # It returns the address of the single dword updated by the LCG.
    from le import LE
    from guest import image
    le=LE(image(side))
    addr=(0x63721  # CLIB3R rand_ binding in the hash-pinned original
          if side=="original" else sym["rand"]-json.loads((W/"cal"/side/"layout.json").read_text())["bases"]["1"])
    body=le.obj(1).data
    assert body[addr:addr+2]==b"\x52\xe8" and addr+6+struct.unpack_from("<i",body,addr+2)[0]==addr-6
    assert body[addr-6]==0xb8 and body[addr-1]==0xc3
    fix={f.target_off for f in le.fixups if f.obj==1 and f.obj_off==addr-5 and f.target_obj==2}
    off,=fix
    sym["rand"]=addr+json.loads((W/"cal"/side/"layout.json").read_text())["bases"]["1"]
    sym["libc_rand_state"]=base+off
    return sym,base


def translate(name, buf, source, dest):
    # Only independently corresponding target arrays and typed pointer slots.
    out=bytearray(buf)
    if name=="ps": words=np.ndarray((17,),"<u4",out,offset=134,strides=(176,)); targets=["music_fn","env_music_fn"]
    elif name=="hittype":
        a=np.frombuffer(out,"<u4").reshape(-1,5)
        for col in (1,4): translate_words(a[:,col],source,dest,["script"])
        return out
    elif name=="animateptr": words=np.frombuffer(out,"<u4"); targets=["sector","wall","sprite"]
    elif name=="user_quote": words=np.frombuffer(out,"<u4"); targets=["typemessage","fta_quotes"]
    elif name in ("scriptptr","insptr","script","actorscrptr","parsing_actor"):
        words=np.frombuffer(out,"<u4"); targets=["script"]
    else: return buf
    translate_words(words,source,dest,targets)
    return out


def translate_words(words,source,dest,targets):
    original=words.copy()
    for t in targets:
        lo=source[t]; length=416 if t=="fta_quotes" else WIDTHS[t]
        inside=(original>=lo)&(original<lo+length)
        words[inside]=(original[inside]-lo)+dest[t]


def compare(demo,left,right,out):
    test=demo.name
    out.parent.mkdir(parents=True,exist_ok=True)
    a,ab=symbols(json.loads((left/"inputs.json").read_text())["side"])
    b,bb=symbols(json.loads((right/"inputs.json").read_text())["side"])
    result=dict(test=test,recording=demo_info(demo),left=str(left),right=str(right),steps=[0,0],
                common=0,raw_differences={},semantic_differences={},field_steps={},widths=WIDTHS)
    for path in (left,right):
        check=json.loads((path/"inputs.json").read_text())
        assert check["aliases"]["MYDEMO_1.DMO"]==sha(demo)
        assert (path/"start.1.json").exists() and (path/"slot.1.json").exists()
    with gzip.open(out.with_suffix(".jsonl.gz"),"wt",encoding="utf-8") as log:
        for ls,rs in itertools.zip_longest(steps(left,demo),steps(right,demo)):
            result["steps"][0]+=ls is not None; result["steps"][1]+=rs is not None
            if ls is None or rs is None: continue
            i,x=ls; j,y=rs
            assert i==j
            result["common"]+=1
            changes={}
            for key,width in WIDTHS.items():
                lo=a[key]-ab; ro=b[key]-bb
                v=x[lo:lo+width]; w=y[ro:ro+width]
                assert len(v)==len(w)==width
                if v==w: continue
                result["raw_differences"][key]=result["raw_differences"].get(key,0)+1
                w=translate(key,w,b,a)
                if v==w: continue
                idx=np.flatnonzero(np.frombuffer(v,"u1")!=np.frombuffer(w,"u1"))
                k=int(idx[0])
                item=result["semantic_differences"].setdefault(key,
                    dict(first_cursor=i,first_byte=k,original=v[k],other=w[k],steps=0,byte_differences=0))
                item["steps"]+=1; item["byte_differences"]+=len(idx)
                # Each occurrence can be decoded in full from the archived steps.bin files.
                touched=set()
                if key in FIELDS:
                    stride={"ps":176,"sprite":38,"sector":37,"wall":35}[key]
                    for position in np.unique(idx%stride):
                        field=next((name for start,name,fmt in FIELDS[key] if start<=position<start+struct.calcsize("<"+fmt)),f"byte{position}")
                        touched.add(key+"."+field)
                else: touched.add(key)
                for field in touched: result["field_steps"][field]=result["field_steps"].get(field,0)+1
                changes[key]=[len(idx),k,v[k],w[k]]
            if changes: log.write(json.dumps([i,changes],separators=(",",":"))+"\n")
    if not result["common"]: raise ValueError(f"{test}: zero valid common steps")
    dump_json(out,result)
    print(test,result["steps"],sorted(result["semantic_differences"]),flush=True)


