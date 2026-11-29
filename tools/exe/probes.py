"""Execute the same DMO in both programs. Retain lossless post-step data and code coverage."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import struct
from guest import W, PACKAGE, ASSETS, image, execute
from recording import selection, demo_info
from le import LE


def config(side, count, mode="demo"):
    le = LE(image(side))
    sym = json.loads((W/"cal"/side/"runtime.json").read_text())
    code,data = [json.loads((W/"cal"/side/"layout.json").read_text())["bases"][str(k)] for k in (1,2)]
    main = sym["main"]-code
    target = sym["domovethings"]-code
    body = le.obj(1).data
    # Resolve the inlined playback loop by its direct call and subsequent cursor increment.
    calls = [i for i in range(main,main+0x600) if body[i]==0xe8 and
             i+5+struct.unpack_from("<i",body,i+1)[0]==target]
    if len(calls)!=1:
        raise ValueError(f"ambiguous attract-loop call: {calls}")
    pre,post,op = sym["domovethings"],code+calls[0]+5,sym["opendemoread"]
    if mode=="coverage":
        pre=post=op=0
    return [code,le.obj(1).vsize,code+le.hdr["eip"],data,le.obj(2).vsize,pre,post,op,count,
            *(sym[n] for n in ("syncvel","syncsvel","syncangvel","synctics","syncbits"))]


