"""Long-budget blind search with on-disk checkpoints and a shared object cache."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher, unified_diff
from functools import lru_cache
import gzip
import json
import os
from pathlib import Path
from random import Random
import re
import sqlite3
from subprocess import TimeoutExpired
from time import perf_counter, process_time, sleep
from contextlib import contextmanager


from core import WORK, Pool as StockPool, TimedCompiler, digest, dos_compile, dump_json, extent_hash, load_json, named_extents, reduce, wcc
from ops2 import Operators, Splice
from search import Comparison, cell, dominates, rank, vector
import core
import compat2
from fastblocks2 import tokenize as indexed_tokenize

RUN = WORK / "scale2"
STRATEGIES = ("beam", "pareto", "map")
TIERS = (48, 500, 5000, 50000)
SCORES = {"beam":"bytes", "pareto":"bytes", "map":"structural"}
BATCH = 16
ARCHIVE_LIMIT = 256


class TimedNT(TimedCompiler):
    @staticmethod
    def run(cmd, *, env, capture_output, text, timeout, cwd):
        return TimedCompiler.run(cmd,env=env,capture_output=capture_output,text=text,
                                 timeout=min(timeout,12),cwd=cwd)


class Pool(StockPool):
    def __init__(self,jobs):
        super().__init__(jobs)
        wcc.subprocess=TimedNT

    def compile(self,unit,text,output=None):
        start=perf_counter()
        try:
            return super().compile(unit,text,output)
        except TimeoutExpired:
            elapsed=perf_counter()-start
            # Conservatively count the timed-out process as using a full CPU
            # for its elapsed window. Nonterminating compiles must debit budget.
            return None,elapsed,elapsed,"NT compiler exceeded 12 seconds"


@contextmanager
def serial_dos():
    import msvcrt
    RUN.mkdir(exist_ok=True)
    with (RUN/"dos.lock").open("a+b") as lock:
        lock.seek(0)
        while True:
            try:
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
                break
            except OSError:
                sleep(0.1)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


def zipped(path, value):
    temporary = path.with_suffix(".tmp")
    with gzip.open(temporary,"wt",encoding="utf8",compresslevel=3) as f:
        json.dump(value,f,separators=(",",":"))
    temporary.replace(path)


def unzip(path):
    with gzip.open(path,"rt",encoding="utf8") as f:
        return json.load(f)


def tuples(seq):
    return tuple(tuples(v) if isinstance(v,list) else v for v in seq)


class Budget:
    """Global time account persisted across NT batches and cases."""
    def __init__(self, path, hours):
        self.path=path
        self.spent=load_json(path) if path.is_file() else {"nt_cpu":0,"physical":0,"scoring_cpu":0}
        self.spent.setdefault("proposal_cpu",0)
        self.limit=hours*3600

    def charge(self, count, cpu, scoring_cpu=0):
        self.spent["physical"]+=count
        self.spent["nt_cpu"]+=cpu
        self.spent["scoring_cpu"]+=scoring_cpu

    def save(self):
        dump_json(self.path,self.spent)

    @property
    def full(self):
        return sum(self.spent.get(k,0) for k in ("nt_cpu","scoring_cpu","proposal_cpu","interruption_cpu_bound"))>=self.limit


class Store:
    def __init__(self,path,scope):
        self.db=sqlite3.connect(path)
        self.scope=scope
        self.memory={}
        self.db.executescript("""
            PRAGMA journal_mode=WAL;
            PRAGMA synchronous=NORMAL;
            CREATE TABLE IF NOT EXISTS source(
                scope TEXT, sh TEXT, oid TEXT, PRIMARY KEY(scope,sh)
            ) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS object(
                scope TEXT, oid TEXT, grade TEXT, PRIMARY KEY(scope,oid)
            ) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS visit(
                run TEXT, oid TEXT, attempt INT, distinct_number INT, retained INT, label TEXT,
                PRIMARY KEY(run,oid)
            ) WITHOUT ROWID;
        """)

    def lookup(self,sh):
        item=self.db.execute("SELECT oid FROM source WHERE scope=? AND sh=?",(self.scope,sh)).fetchone()
        return item[0] if item else None

    def grade(self,oid):
        if not oid:
            return None
        if oid in self.memory:
            return self.memory[oid]
        item=self.db.execute("SELECT grade FROM object WHERE scope=? AND oid=?",(self.scope,oid)).fetchone()
        if not item:
            return None
        row=json.loads(item[0])
        self.remember(oid,row)
        return row

    def remember(self,oid,row):
        if len(self.memory)>=4096:
            self.memory.pop(next(iter(self.memory)))
        self.memory[oid]=row

    def add(self,sh,oid,row):
        if oid and row is not None:
            self.db.execute("INSERT OR IGNORE INTO object VALUES (?,?,?)",(self.scope,oid,json.dumps(row,separators=(",",":"))))
            self.remember(oid,row)
        self.db.execute("INSERT OR IGNORE INTO source VALUES (?,?,?)",(self.scope,sh,oid))

    def first(self,run,oid):
        return self.db.execute("SELECT 1 FROM visit WHERE run=? AND oid=?",(run,oid)).fetchone() is None

    def visit(self,run,oid,count,n,retained,label):
        self.db.execute("INSERT OR IGNORE INTO visit VALUES (?,?,?,?,?,?)",
                        (run,oid,count,n,retained,json.dumps(label,separators=(",",":"))))


@dataclass
class State:
    fragments: tuple
    oid: str
    grade: list
    depth: int
    visits: int=0
    lattice: tuple=()

    def export(self):
        return [self.fragments,self.oid,self.grade,self.depth,self.visits,self.lattice]

    @classmethod
    def load(cls,row):
        fragments,oid,grade,depth,visits,lattice=row
        return cls(tuple(fragments),oid,grade,depth,visits,tuples(lattice))


def merge_lines(base, left, right):
    edits={}
    for other in (left,right):
        a,b=base.splitlines(keepends=True),other.splitlines(keepends=True)
        for tag,i,j,x,y in SequenceMatcher(None,a,b,autojunk=True).get_opcodes():
            if tag=="equal":
                continue
            value=b[x:y]
            if (i,j) in edits and edits[i,j]!=value:
                return None
            edits[i,j]=value
    ranges=sorted(edits)
    if any(b>c for (_,b),(c,_) in zip(ranges,ranges[1:])):
        return None
    output=base.splitlines(keepends=True)
    for a,b in reversed(ranges):
        output[a:b]=edits[a,b]
    return "".join(output)


class Prepare:
    def __init__(self,unit,names,editable,target,pool,budget,reducer):
        self.unit,self.names=unit,set(names)
        self.full=Splice(unit.source.read_bytes().decode("latin1"),editable)
        self.current=self.full
        self.reduction="off"
        self.target=target
        if reducer and self.full.names and not self.full.missing:
            try:
                short,kept,total=reduce(unit,self.full.raw,tuple(set(editable)|self.names))
                reduced=Splice(short,editable)
                pair=list(pool.map([(unit,self.full.raw),(unit,short)]))
                budget.charge(2,sum(compiled[2] for compiled in pair))
                a,b=[named_extents(value[0],self.names) for value in pair]
                raw_equal=a.keys()==b.keys()==self.names and all(
                    a[n].identity()==b[n].identity() and a[n].branches==b[n].branches and a[n].refs==b[n].refs
                    and not a[n].issues and not b[n].issues for n in self.names)
                if raw_equal and len(kept)<total:
                    self.current=reduced
                    self.reduction=f"baseline exact {len(kept)}/{total} bodies"
                elif not raw_equal:
                    self.reduction="whole: reduction control differs"
            except ValueError as exc:
                self.reduction=f"whole: {exc}"
        self.ops=Operators(unit)

    def confirm(self, state, folder):
        candidate=self.full.expand(state.fragments)
        with serial_dos():
            obj,seconds,log=dos_compile(self.unit,candidate,folder)
        a=named_extents(obj,self.names,False)
        want=named_extents(self.target,self.names,False)
        exact=a.keys()==want.keys()==self.names and all(a[n].identity()==want[n].identity() for n in self.names)
        if exact:
            a, want = (named_extents(data, self.names) for data in (obj, self.target))
            exact = all(a[n].refs == want[n].refs and a[n].branches == want[n].branches for n in self.names)
        return exact,seconds,log


class Walk:
    def __init__(self,prep,comparison,store,strategy,scorer,seed,path,budget,pool,live=False,lattice=None):
        self.prep,self.comp,self.store=prep,comparison,store
        self.strategy,self.scorer,self.rng=strategy,scorer,Random(seed)
        self.path,self.budget,self.pool=path,budget,pool
        self.path.mkdir(parents=True,exist_ok=True)
        self.run_name=str(path.relative_to(RUN)) if path.is_relative_to(RUN) else str(path)
        self.live,self.lattice=live,lattice
        self.front={}
        self.seen=set()
        self.known=set()
        self.expansion=Counter()
        self.attempts=self.distinct=self.actual=self.cpu=self.errors=self.repeats=self.hits=0
        self.best=self.initial=None
        self.solved=None
        self.ended=None
        self.checkpoints=[]
        self.records=[]
        self.dos=[]
        self.seed_cursor=0
        self.timeouts=0
        self.use_short=prep.current is not prep.full
        self.resume()

    def order(self,row):
        if self.live:
            matches=sum(len(r["matched"]) for r in row)
            extents=sum(r["extent_equal"] for r in row)
            return (all(r.get("status")=="STRICT" for r in row),extents,matches,
                    sum(r["frame_equal"] for r in row),sum(r["reg_bytes"] for r in row),
                    -sum(r["diff"] for r in row))
        return rank(row,self.scorer)

    def objectives(self,row):
        if self.live:
            return tuple(n for r in row for n in [*r["region_blocks"],int(r["extent_equal"]),int(r["frame_equal"])])
        return vector(row)

    def signature(self,row):
        if self.live:
            return digest(repr([(r["matched"],r["frame_equal"],r["homes"],r["extent_equal"],r["extent"])
                                for r in row]).encode())
        return cell(row)

    def state_signature(self,state):
        if not hasattr(state,"sig"):
            state.sig=self.signature(state.grade)
        return state.sig

    def state_vector(self,state):
        if not hasattr(state,"vec"):
            state.vec=self.objectives(state.grade)
        return state.vec

    def resume(self):
        state=self.path/"checkpoint.json.gz"
        if not state.is_file():
            return
        data=unzip(state)
        self.rng.setstate(tuples(data.pop("rng")))
        self.best=State.load(data.pop("best"))
        self.initial=State.load(data.pop("initial"))
        self.front={s.oid:s for s in map(State.load,data.pop("front"))}
        self.seen=set(data.pop("seen"))
        self.known=set(data.pop("known"))
        self.expansion=Counter(data.pop("expansion"))
        for k,v in data.items():
            setattr(self,k,v)

    def save(self):
        if self.initial is None:
            return
        state={k:getattr(self,k) for k in ("attempts","distinct","actual","cpu","errors","repeats","hits","solved",
                                          "ended","checkpoints","records","dos","seed_cursor","use_short","timeouts")}
        state.update(rng=self.rng.getstate(),best=self.best.export(),initial=self.initial.export(),
                     front=[x.export() for x in self.front.values()],seen=sorted(self.seen),
                     known=sorted(self.known),expansion=dict(self.expansion))
        self.store.db.commit()
        zipped(self.path/"checkpoint.json.gz",state)
        self.budget.save()

    def evaluate(self, batch):
        representation=self.prep.current if self.use_short else self.prep.full
        todo=[]
        for i,(vec,_,_,_) in enumerate(batch):
            text=representation.expand(vec)
            h=digest(text.encode("latin1"))
            known=self.store.lookup(h)
            todo.append((i,text,h,known))
        work=[x for x in todo if x[3] is None]
        evaluated=self.pool.map((self.prep.unit,source) for _,source,_,_ in work)
        results={}
        for (i,_,sh,_),(obj,_,cpu,log) in zip(work,evaluated):
            began=process_time()
            extents=named_extents(obj,self.prep.names,False)
            oid=extent_hash(extents) if extents.keys()==self.prep.names else ""
            row=self.store.grade(oid)
            if row is None and oid:
                row=self.comp.grade(obj)
            self.store.add(sh,oid,row)
            self.budget.charge(1,cpu,process_time()-began)
            self.cpu+=cpu
            self.actual+=1
            if not obj and log=="NT compiler exceeded 12 seconds":
                self.timeouts+=1
            results[i]=(oid,row)
        for i,_,_,oid in todo:
            if oid is not None:
                self.hits+=1
                results[i]=(oid,self.store.grade(oid))
        self.store.db.commit()
        return [results[i] for i in range(len(batch))]

    def retain(self,state):
        if self.strategy=="beam":
            added=len(self.front)<4 or self.order(state.grade)>min(self.order(s.grade) for s in self.front.values())
            if added:
                self.front[state.oid]=state
                if len(self.front)>4:
                    self.front.pop(min(self.front,key=lambda oid:self.order(self.front[oid].grade)))
            return added
        if self.strategy=="map":
            s=self.state_signature(state)
            for oid,other in self.front.items():
                if s!=self.state_signature(other):
                    continue
                if self.order(state.grade)<=self.order(other.grade):
                    return False
                self.front.pop(oid)
                break
        else:
            x=self.state_vector(state)
            remove=[]
            for oid,other in self.front.items():
                y=self.state_vector(other)
                if dominates(y,x) or (y==x and self.order(other.grade)>=self.order(state.grade)):
                    return False
                if dominates(x,y) or y==x:
                    remove.append(oid)
            for oid in remove:
                self.front.pop(oid)
        self.front[state.oid]=state
        if len(self.front)>ARCHIVE_LIMIT:
            nonbest=[s for s in self.front.values() if s.oid!=self.best.oid]
            window=self.rng.sample(nonbest,min(12,len(nonbest)))
            self.front.pop(min(window,key=lambda x:(self.order(x.grade),-x.visits)).oid)
        return state.oid in self.front

    @lru_cache(maxsize=256)
    def groups(self,name,text):
        groups=defaultdict(list)
        for e in self.prep.ops.variations(name,text):
            groups[e.kind].append(e)
        return dict(groups)

    def pick_generic(self,parent):
        i=self.rng.randrange(len(parent.fragments))
        name=self.prep.full.names[i]
        groups=self.groups(name,parent.fragments[i])
        if not groups:
            return None
        op=self.rng.choice(tuple(groups))
        edit=self.rng.choice(groups[op])
        fragments=list(parent.fragments)
        fragments[i]=edit.apply(fragments[i])
        return tuple(fragments),[name,op,edit.detail],parent.depth+1,()

    def pick(self):
        choices=list(self.front.values())
        parent=self.initial if not choices or self.rng.random()<0.10 else self.rng.choice(choices)
        parent.visits+=1
        if self.lattice and self.rng.random()<0.72:
            p=self.lattice.propose(parent,choices,self.rng,self.seed_cursor)
            self.seed_cursor+=1
            if p:
                return p
        if len(choices)>=2 and self.rng.random()<0.20:
            other=self.rng.choice(choices)
            items=list(parent.fragments)
            if len(items)>1 and self.rng.random()<0.65:
                i=self.rng.randrange(len(items))
                items[i]=other.fragments[i]
            elif other.oid!=parent.oid:
                i=self.rng.randrange(len(items))
                value=merge_lines(self.initial.fragments[i],items[i],other.fragments[i])
                if value is not None:
                    items[i]=value
            return tuple(items),["crossover",parent.oid[:12],other.oid[:12]],max(parent.depth,other.depth)+1,()
        return self.pick_generic(parent)

    def initialise(self):
        if self.initial:
            return
        fragments=self.prep.full.initial
        oid,row=self.evaluate([(fragments,["baseline"],0,())])[0]
        if row is None:
            raise ValueError("baseline did not produce all scored targets")
        self.initial=self.best=State(fragments,oid,row,0)
        self.front[oid]=self.initial
        self.seen.add(digest(repr(fragments).encode("latin1")))
        self.known.add(oid)
        self.store.visit(self.run_name,oid,0,0,True,["start"])
        if self.order(row)[0] and not self.live:
            self.finish_exact(self.initial)

    def finish_exact(self,state):
        exact,seconds,log=self.prep.confirm(state,self.path/f"dos-{self.distinct}")
        self.dos.append(dict(attempt=self.attempts,distinct=self.distinct,exact=exact,seconds=seconds,
                             diagnostic=log if not exact else ""))
        if exact:
            self.solved={"attempt":self.attempts,"distinct":self.distinct,"depth":state.depth}
            self.best=state
        elif self.use_short:
            self.use_short=False
            self.records.append(["reduction screening switched to whole unit",self.attempts,self.distinct])
            self.front={self.initial.oid:self.initial}
            self.best=self.initial
            self.seen.clear()

    def go(self,cap,attempt_cap=None):
        self.initialise()
        began=perf_counter()
        while self.distinct<cap and not self.solved and not self.ended and not self.budget.full:
            if attempt_cap is not None and self.attempts>=attempt_cap:
                break
            remaining=min(BATCH,cap-self.distinct)
            if attempt_cap is not None:
                remaining=min(remaining,attempt_cap-self.attempts)
            batch=[]
            choice_at=process_time()
            for _ in range(max(200,remaining*30)):
                candidate=self.pick()
                if not candidate:
                    continue
                fragments,label,depth,lattice=candidate
                sh=digest(repr(fragments).encode("latin1"))
                if sh in self.seen:
                    continue
                self.seen.add(sh)
                batch.append(candidate)
                if len(batch)==remaining:
                    break
            self.budget.spent["proposal_cpu"]+=process_time()-choice_at
            if not batch:
                self.ended="no new source from retained parents in bounded retries"
                break
            for (fragments,label,depth,lattice),(oid,row) in zip(batch,self.evaluate(batch)):
                self.attempts+=1
                self.expansion[label[1] if len(label)>1 else label[0]]+=1
                if row is None:
                    self.errors+=1
                    continue
                if oid in self.known:
                    self.repeats+=1
                    continue
                self.distinct+=1
                self.known.add(oid)
                state=State(fragments,oid,row,depth,lattice=lattice)
                new=self.order(row)>self.order(self.best.grade)
                if new:
                    self.best=state
                    self.records.append([self.attempts,self.distinct,label,self.order(row)])
                retained=self.retain(state)
                self.store.visit(self.run_name,oid,self.attempts,self.distinct,retained,label)
                if self.order(row)[0] and not self.live and not self.solved:
                    self.finish_exact(state)
                    if self.solved:
                        break
            if (self.attempts//2000)!=(max(0,self.attempts-len(batch))//2000):
                self.save()
        data=dict(cap=cap,logical_attempts=self.attempts,distinct=self.distinct,physical=self.actual,
                  repeats=self.repeats,errors=self.errors,timeouts=self.timeouts,cache_hits=self.hits,nt_cpu=self.cpu,
                  solved=self.solved,ended=self.ended,archive=len(self.front),elapsed=perf_counter()-began,
                  reduction=self.prep.reduction,baseline=self.order(self.initial.grade),best=self.order(self.best.grade))
        if not self.checkpoints or self.checkpoints[-1]["cap"]!=cap:
            self.checkpoints.append(data)
        else:
            self.checkpoints[-1]=data
        self.save()
        dump_json(self.path/"result.json",dict(checkpoints=self.checkpoints,records=self.records,dos=self.dos,
                                               start=self.initial.grade,selected=self.best.grade,operators=dict(self.expansion)))
        source=self.prep.full.expand(self.best.fragments)
        (self.path/(self.prep.unit.filename or self.prep.unit.source.name)).write_bytes(source.encode("latin1"))
        if source!=self.prep.full.raw:
            diff=unified_diff(self.prep.full.raw.splitlines(True),source.splitlines(True),fromfile="start.c",tofile="candidate.c")
            (self.path/"best.diff").write_bytes("".join(diff).encode("latin1"))
        return data


