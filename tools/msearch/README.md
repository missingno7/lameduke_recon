# msearch permuter proposal

Place this directory at `tools/msearch/` in the LameDuke checkout. Run Python 3.11 or newer with the project's Capstone and pycparser installed. Keep `tools/permute/` alongside it because msearch imports its C parser, object model and guarded edits. The public commands are `run.py` for executable matching and `benchmark.py` for source/object fixtures.

```powershell
$env:PERMUTE_WORK = (Resolve-Path build/workers/permfix).Path
python -B tools/msearch/run.py build/workers/permfix/examples/net.json --source build/workers/permfix/history/net/start.c --out build/workers/permfix/try-net
python -B tools/msearch/run.py build/workers/permfix/live_specs/getpacket.json --mode auto --ledger build/workers/ledger/LEDGER.json --out build/workers/permfix/try-getpacket --attempts 48 --jobs 4
```

Without `PERMUTE_WORK`, scratch goes under `build/permute/msearch/`. Give concurrent invocations the same scratch root to share the DOS lock. Give each invocation its own output directory. Each NT thread has private compiler staging and TMP. The pinned project compiler wrapper supplies the toolchain and flags. An alternate source keeps the registered unit's original filename, compiler options and include directories. Use the case adapter when headers differ. It uses the fixture's own include tree.

### What changed

- `aimed.py` adds integer sentinel spellings and a coordinated narrow-counter/wide-storage loop edit. Both recognize source structure and work without a target name. `automatic.py` adds a deterministic first-neighbour pass to msearch's Pareto search for fixture campaigns.
- `run.py` accepts either a reasoning agent's scoped hypothesis or automatic body edits. The live automatic policy measures singles, prioritizes worksheet actions that still exist on the input, includes immediate callees under inline compilation and combines representatives of their measured effects. Default acceptance preserves every baseline DOS STRICT public. Using the current canonical source also protects every registry STRICT public in that unit.
- `spaces.py` and `scoped.py` implement the finite hypothesis lattice. Small products enumerate every compatible combination up to the attempt cap. Larger products expand nondominated parents and sample additional coordinates with a fixed seed.
- `core.py`, `mutate.py`, `ops2.py`, `scale2.py`, `search.py`, `live2.py`, `fastblocks2.py`, `nt_stage3.py` and `compat2.py` come from the existing msearch worker. The package locates the repository independently of its install depth and accepts a private scratch root. Research-only entry points and sibling-worker lookups were removed from the copied modules. The benchmark DOS check also compares symbolic references and recognized direct branch destinations.

### Reading a run

`result.json` gives the baseline, protected public names, number of physical variant compiles, elapsed time, per-choice evidence and each DOS verdict. `events.jsonl` preserves the source hash, factor coordinates or operator, and diagnostic scores for each attempt. The live cache stores source-to-grade records scoped to input and tool fingerprints. Same-scope reruns can reuse measurements. DOS verdicts are rebuilt. The fixture campaign uses msearch's two-level source/object SQLite store and checkpointed Pareto walk.

A `dos-N/` directory contains the complete C unit, its object, the minimal diff and stock verifier output. Run `python -B tools/match.py --obj PATH/x.obj` to reproduce the printed decisions. Review semantics and provenance before adopting a partially matched candidate. The automatic inherited catalogue includes experimental lifetime and expression forms. A target can gain blocks despite a different data flow or a neighbour losing blocks. Source suggestions in this proposal carry no symbol overlays.

The loop matcher recognizes the spelling of an uppercase bound. Establish a positive trip count that fits the signed-short projections, check use of the counters outside the selected loops, and check observable lvalue reads when assessing a NEAR suggestion. The search records the source alternatives even for hypotheses which fail those semantic checks.

An exact target hash can belong to different whole units. In the historical font replay two source proposals emitted the same nonsharedkeys bytes and symbolic fixups. One lost playback. The second preserved it. The live runner therefore keys cached grades by source and lets both representatives reach DOS confirmation until one satisfies protection.

### Benchmark

```powershell
python -B tools/msearch/benchmark.py build/workers/bench/cases dev --out build/workers/permfix/bench-new --processes 4 --slots 2
python -B tools/msearch/benchmark.py build/workers/bench/cases freeze --out build/workers/permfix/bench-new
python -B tools/msearch/benchmark.py build/workers/bench/cases test --out build/workers/permfix/bench-new --processes 4 --slots 2
```

Both tiers belong to one trajectory. A fixture stops on a full-unit DOS exact result or exhaustion of retained parents. `source_prefix` is the number of first-neighbour proposals, and each tier charges distinct target extents. A prospective install must generate its own freeze before its test run. The historical run's freeze, data and case-level outcomes are under the worker's `benchmark/` directory.

