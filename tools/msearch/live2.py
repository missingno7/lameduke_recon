from collections import defaultdict
import struct
from core import match, omf, digest, load_json, WORK
import blockdiff as bd
from fastblocks2 import tokenize
def homes(body):
    return sorted({value for row in body.exact for instruction in row for value in bd.SLOT.findall(instruction)})


class LiveMetric:
    """Fast search proxy, with stock blockdiff and match for every DOS finalist."""
    def __init__(self, analyzer, names, base, directory):
        self.az,self.names=analyzer,set(names)
        path=directory/"baseline-nt.obj"
        path.write_bytes(base)
        self.target={p.name:p for p in analyzer.object_pairs(path,self.names)}
        if self.target.keys()!=self.names:
            raise ValueError(f"missing oracle targets {self.names-self.target.keys()}")
        module,=omf.parse_object(base)
        reports=[]
        match.verify_object(analyzer.img,module,seg_report=reports)
        self.bases={}
        self.refs=analyzer.refs
        for row in reports:
            if row.get("oracle"):
                obj,lo=row["oracle"].split(":")
                self.bases[row["segment"]]=(int(obj),int(lo,16))
        self.symbols={}
        self.frame={n:(bd.frame(p.orig),homes(p.orig)) for n,p in self.target.items()}
        self.reserves={}
        self.oracle_code={n:analyzer.img.obj[1][p.addr:p.addr+p.orig_size] for n,p in self.target.items()}

    def sym(self,name):
        if name not in self.symbols:
            address,_=self.az.binds.lookup(name)
            self.symbols[name]=address
        return self.symbols[name]

    def grade(self,data):
        module,=omf.parse_object(data)
        byseg=defaultdict(list)
        rels=defaultdict(list)
        for symbol,si,at,_ in module.publics:
            byseg[si].append((at,symbol))
        for f in module.fixups:
            rels[f.seg].append(f)
        ans=[]
        for si,pubs in byseg.items():
            segment=module.segments[si]
            if segment is None or segment.cls.upper()!="CODE":
                continue
            pubs.sort()
            for index,(entry,sym) in enumerate(pubs):
                n=match.demangle(sym)
                if n not in self.names:
                    continue
                oracle=self.target[n]
                prev=match.jump_table_tail(module,si,segment,pubs,index-1) if index else None
                own=match.jump_table_tail(module,si,segment,pubs,index)
                start=prev[0] if prev else entry
                end=own[0] if own else pubs[index+1][0] if index+1<len(pubs) else segment.size
                code=bytes(segment.data[start:end])
                # Relative table targets use the candidate's own function start.
                # Inter-function targets are placed from the independently bound entry.
                bound=self.sym(sym)
                base=(bound[1] if bound else oracle.addr)-entry
                tokens={}
                for f in rels[si]:
                    if not start<=f.off<end:
                        continue
                    off=f.off-start
                    tm,td=f.target[0]&3,f.target[1]
                    field=struct.unpack_from("<i",segment.data,f.off)[0] if f.size()==4 else 0
                    add=field+f.disp
                    if tm==2:
                        nm=module.externs[td]
                        ref=self.sym(nm)
                        if ref:
                            tokens[off]=self.refs.token(ref[0],ref[1]+(0 if f.self_rel else add))
                        else:
                            tokens[off]=("C:" if f.self_rel else "D:")+match.demangle(nm)
                    elif tm==0 and td==si:
                        tokens[off]=("L",add-start) if start<=add<end else self.refs.token(1,base+add)
                    elif tm==0:
                        target=module.segments[td]
                        address=self.bases.get(target.name)
                        if target.cls.upper()=="BSS" or target.cls.upper()=="CODE":
                            tokens[off]=(self.refs.token(address[0],address[1]+add)
                                         if address else f"D:{target.name}+{add:#x}")
                        elif 0<=add<len(target.data):
                            content=bytes(target.data[add:add+48])
                            absolute=(address[0],address[1]+add) if address else None
                            tokens[off]=(self.refs.token(*absolute) if absolute in self.refs.names else bd.render(content))
                        else:
                            tokens[off]="?"
                    else:
                        tokens[off]="?"
                def branch(to,call):
                    if not call and 0<=to<len(code):
                        return None
                    return self.refs.token(1,base+start+to)
                raw=len(code)
                wanted=oracle.orig_size
                comparison_code=code if raw==wanted else bd.trim_zero_tail(code)
                ins,leaders=tokenize(comparison_code,tokens,branch)
                cand=bd.Body(ins,leaders)
                pairs=bd.pair_blocks(oracle.orig,cand)
                found=[j for j,k in enumerate(pairs) if k is not None]
                exact=[j for j in found if oracle.orig.exact[j]==cand.exact[pairs[j]]]
                expected=self.oracle_code[n]
                frame,slots=bd.frame(cand),homes(cand)
                regions=[0]*min(20,max(1,len(pairs)//2))
                for j in found:
                    regions[j*len(regions)//len(pairs)]+=1
                ans.append(dict(name=n,status="diagnostic",extent=raw,extent_expected=wanted,extent_equal=raw==wanted,
                                diff=sum(x!=y for x,y in zip(expected,code))+abs(len(expected)-raw),
                                frame=frame,homes=slots,frame_equal=(frame,slots)==self.frame[n] and
                                frame["size"]==self.reserves.get(n,frame["size"]),
                                register_signature=digest(repr([cand.exact[pairs[j]] for j in found]).encode()),
                                region_blocks=regions,matched=found,blocks=sum(bool(k) for k in oracle.orig.keys),
                                reg_bytes=sum(oracle.orig.sizes[j] for j in exact)))
        return sorted(ans,key=lambda r:r["name"]) if len(ans)==len(self.names) else None


