"""Select opposite, observed extent shifts on the same input and public."""
from collections import defaultdict
from hashlib import sha256
from heapq import nsmallest


def compatible(changes):
    ranges=sorted((owner,a,b) for owner,a,b,_ in changes)
    return all(owner!=other or (b<=c and a!=c)
               for (owner,a,b),(other,c,_) in zip(ranges,ranges[1:]))


def select(base_size, expected, observations, limit):
    if type(limit) is not int or limit < 1:
        raise ValueError("pair limit must be a positive integer")
    by_shift=defaultdict(list)
    for index,row in enumerate(observations):
        shift=row["extent"]-base_size
        if shift and row["footprint"]:
            by_shift[shift].append((index,row))
    def ranked():
        for shift, left in by_shift.items():
            other = expected - base_size - shift
            if shift >= 0 or other <= 0:
                continue
            for i, a in left:
                for j, b in by_shift.get(other, []):
                    if compatible(a["changes"] + b["changes"]):
                        yield (-a["blocks"] - b["blocks"], a["bytes"] + b["bytes"],
                               abs(shift) + other, i, j)
    return [(i, j) for *_, i, j in nsmallest(limit, ranked())]


def options(site,splice,forbidden):
    w=site["witness"]
    if w["source_sha256"]!=sha256(splice.raw.encode("latin1")).hexdigest() or w["target"]!=site["function"]:
        raise ValueError("extent witness belongs to another source or target")
    rows=[]
    for item in w["observations"]:
        owner=item["function"]
        if owner not in splice.ranges:raise ValueError("absent measured owner "+owner)
        start,end=splice.ranges[owner]
        changes=[]
        for edit in item["edits"]:
            a,b=edit["span"]
            if not start<=a<=b<=end or splice.raw[a:b]!=edit["old"]:
                raise ValueError("measured edit has lost its original source span")
            if forbidden.search(edit["old"]) or forbidden.search(edit["new"]):
                raise ValueError("protected material in measured edit")
            changes.append((splice.names.index(owner),a-start,b-start,edit["new"]))
        if not changes or not compatible(changes):raise ValueError("invalid measured edit group")
        rows.append({**item,"changes":changes})
    for i,j in select(w["base_extent"],w["target_extent"],rows,site.get("limit",24)):
        a,b=rows[i],rows[j]
        yield a["label"]+" + "+b["label"],tuple(a["changes"]+b["changes"])
