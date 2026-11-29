"""Associate snapshots with the master input packet supporting each live step."""
import argparse,json,gzip
from collections import Counter
from pathlib import Path
from network_compare import packets,compare
from layout import dump_json
def master_role(pair):
    choices=[role for role in ("s","c") if packets(pair/role,"send","02")]
    if len(choices)!=1:raise ValueError(f"could not identify the native master in {pair}: {choices}")
    return choices[0]
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("transport",type=Path);a=ap.parse_args()
    root=a.transport;result={}
    for pair in ("rr","or"):
        for role in ("s","c"):
            left_master=master_role(root/"oo");right_master=master_role(root/pair)
            other_role=role if left_master==right_master else ("s" if role=="c" else "c")
            ref=root/"oo"/role;other=root/pair/other_role
            p1=packets(root/"oo"/left_master,"send","02");p2=packets(root/pair/right_master,"send","02")
            count=0
            for x,y in zip(p1,p2):
                if x!=y:break
                count+=1
            out=root/pair/("across-"+role+".json")
            r=compare(ref,other,out)
            result[pair+"-"+role]=dict(logical_role="master" if role==left_master else "slave",reference_role=role,comparison_role=other_role,prefix_identical_master_packets=count,compared_ordinals=r["shared"],
                     same_clock=r["same_clock"],lengths=[len(p1),len(p2)],first_distinct_packets=[p[count] if len(p)>count else None for p in (p1,p2)])
            prefix=min(r["shared"],count);differences=Counter()
            with gzip.open(out.with_suffix(".jsonl.gz"),"rt") as samples:
                for ordinal,line in enumerate(samples):
                    if ordinal>=prefix:break
                    differences.update(json.loads(line)[2].keys())
            result[pair+"-"+role]["fields_differing_in_exact_prefix"]=dict(differences)
    dump_json(root/"across.json",result)
if __name__=="__main__":main()
