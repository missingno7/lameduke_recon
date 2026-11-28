"""Case-directory-only benchmark adapter. Freeze the executable inputs before test."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import json
import os
from pathlib import Path

import core
from core import Unit, digest, load_json, dump_json, WORK, ROOT, match
from automatic import Aimed, AimedWalk
from scale2 import RUN, Budget, Comparison, Pool, Prepare, Store
from fastblocks2 import tokenize
import compat2
import nt_stage3


def manifest():
    local = Path(__file__).resolve().parent
    names = ("benchmark", "automatic", "aimed", "ops2", "core", "search", "scale2", "fastblocks2",
             "compat2", "mutate", "nt_stage3")
    files = [local/(name+".py") for name in names]
    files += sorted((ROOT/"tools/permute").glob("*.py"))
    files += [ROOT/"tools"/(name+".py") for name in ("common","wcc","doshost","omf","match","blockdiff","le")]
    return {"files": {str(i)+"/"+f.name:digest(f.read_bytes()) for i,f in enumerate(files)},
            "seed":4611,"tiers":[48,500],"strategy":"pareto","source_prefix":192}


def run_case(inputs):
    folder, out, slots, token = inputs
    core.tokenize = tokenize
    compat2.install()
    nt_stage3.install()
    m = load_json(folder/"meta.json")
    names = tuple(match.demangle(n) for n in m["targets"])
    u = Unit(folder/"start.c", m["install"],tuple(m["flags"]),
             (folder,*(folder/p for p in m["include_dirs"])),names,m["filename"])
    out.mkdir(exist_ok=True,parents=True)
    oracle = (folder/"target.obj").read_bytes()
    if digest(oracle) != m["target_sha256"]:
        raise ValueError("wrong benchmark target")
    scope = digest(repr((token,digest(oracle),digest(u.source.read_bytes()),u.flags,
                         [(f.name,digest(f.read_bytes())) for f in u.headers()])).encode())
    prior = out/"input.json"
    if prior.exists() and load_json(prior)["scope"] != scope:
        raise ValueError("incompatible cached run")
    dump_json(prior,dict(scope=scope,case=folder.name,code=token))
    done = out/"summary.json"
    if done.exists():
        return load_json(done)
    budget = Budget(out/"account.json", 100)
    with Pool(slots) as pool:
        comp = Comparison(oracle,names)
        prep = Prepare(u,names,m.get("editable_functions",names),oracle,pool,budget,True)
        prep.ops = Aimed(u)
        store = Store(out/"objects.sqlite",scope)
        try:
            walk = AimedWalk(prep,comp,store,"pareto","bytes",4611,out/"trajectory",budget,pool)
            for n in (48,500):
                if walk.distinct<n and not walk.solved and not walk.ended:
                    walk.go(n)
            report = dict(id=folder.name, solved=walk.solved,distinct=walk.distinct,attempts=walk.attempts,
                          physical=budget.spent["physical"],cpu=budget.spent["nt_cpu"],ended=walk.ended)
            dump_json(done,report)
            return report
        finally:
            store.db.close()
            Aimed.variations.cache_clear()
            AimedWalk.groups.cache_clear()
            from scale2 import Walk
            Walk.groups.cache_clear()


def isolated(task):
    folder, out, slots, token = task
    cmd = [sys.executable, "-B", __file__, "--worker", str(folder), str(out), str(slots), token]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    return proc.stdout.strip()


def main():
    if sys.argv[1:2] == ["--worker"]:
        folder, out, slots, token = sys.argv[2:]
        print(run_case((Path(folder), Path(out), int(slots), token)))
        return
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cases",type=Path)
    cli.add_argument("split",choices=["dev","freeze","test"])
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--ids",nargs="+")
    cli.add_argument("--processes",type=int,default=4)
    cli.add_argument("--slots",type=int,default=2)
    a=cli.parse_args()
    if not 1 <= a.processes*a.slots <= 16:
        cli.error("use 1 to 16 NT slots")
    a.out.mkdir(parents=True,exist_ok=True)
    RUN.mkdir(exist_ok=True)
    code=manifest()
    token=digest(json.dumps(code,sort_keys=True).encode())
    freeze=a.out/"FROZEN.json"
    if a.split=="freeze":
        if freeze.exists() and load_json(freeze)!={"hash":token,**code}:
            cli.error("freeze already exists with different code")
        dump_json(freeze,{"hash":token,**code})
        print(token)
        return
    if a.split=="test" and (not freeze.exists() or load_json(freeze)["hash"]!=token or a.ids):
        cli.error("test requires the unchanged frozen configuration and complete split")
    tasks=[]
    for f in sorted(a.cases.glob("*/meta.json")):
        m=load_json(f)
        if m["split"]==a.split and "negative" not in m["classes"] and (not a.ids or f.parent.name in a.ids):
            tasks.append((f.parent,a.out/a.split/f.parent.name,a.slots,token))
    with ThreadPoolExecutor(a.processes) as pool:
        from concurrent.futures import as_completed
        jobs={pool.submit(isolated,t):t[0].name for t in tasks}
        for fut in as_completed(jobs):
            try:
                print(fut.result(),flush=True)
            except Exception as exc:
                print("ERROR",jobs[fut],repr(exc),flush=True)
                raise


if __name__=="__main__":
    main()

