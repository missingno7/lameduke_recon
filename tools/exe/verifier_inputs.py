"""Reproduce the historical optional library identity table in the selected work directory."""
import collections,hashlib,json
from pathlib import Path
from layout import W,PACKAGE
from common import dump_json
import libscan,match,wcc
def prepare():
    names=json.loads((PACKAGE/"library-members.json").read_text())
    _,base=wcc.install("wc95b")
    libs=[base/p for p in ("LIB386/DOS/CLIB3R.LIB","LIB386/MATH387R.LIB","LIB386/MATH3R.LIB")]
    rows=libscan.scan([str(p) for p in libs],8,False)
    key=lambda r:(r["lib"],r["module"],r["seg"])
    count=collections.Counter(key(r) for r in rows)
    selected={}
    for row in rows:
        if row["class"]!="exact+sites" or count[key(row)]!=1:continue
        for name,addr in row["publics"].items():
            if name not in names["publics"]:continue
            item=dict(addr=f"1:{addr:05x}",evidence=f"LIBRARY_MEMBER {Path(row['lib']).as_posix()}:{row['module']}")
            if name in selected and selected[name]["addr"]!=item["addr"]:raise ValueError(f"ambiguous library member {name}")
            selected[name]=item
    normalized=json.dumps(selected,sort_keys=True,separators=(",",":")).encode()
    if hashlib.sha256(normalized).hexdigest()!=names["canonical_content_sha256"]:
        raise ValueError("stock library scan did not reproduce the canonical identity table")
    path=W/"oracles/d3d/libsyms.json"
    dump_json(path,selected)
    match.BUILD=W
    return path
