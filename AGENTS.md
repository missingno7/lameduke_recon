# LameDuke matching decompilation — working rules (humans, Claude, Codex workers)

Goal: readable C (and assembly only where the original was assembly) that the original historical toolchain
compiles and links back into the exact bytes of `assets/D3D.EXE` — LameDuke, the 1994-12-30 Duke Nukem 3D
prototype (MZ stub + LE, DOS/4GW). Matching decompilation only: no remakes, ports or modernisation until the
original program is reconstructed. Read `docs/STATUS.md` (current numbers and plan), `docs/FINDINGS.md` (evidence,
PROVEN/STRONG/HYPOTHESIS/NEGATIVE) and `docs/TOOLCHAIN.md` before working.

## Hard rules
- `assets/` (original binaries/data) and `external/` (reference clones, downloads, extracted archives) are
  read-only and git-ignored. Never modify them; never commit their contents or anything mechanically derived from
  them (disassembly dumps, extracted objects). Inventory: `config/oracles.json`, `config/references.json`.
- Historical tools live under `C:\tools` and are immutable. Compile only through `tools/wcc.py` / `tools/match.py`
  (hash-checked, isolated environment, TMP under `build/tmp`). Never put them on the global PATH.
- The verifier decides. STRICT = every byte of the function extent equal at its bound address, identical fixup-site
  sets, every relocation target verified through an independently established binding. Masked/approximate equality
  is never STRICT. Never weaken `tools/match.py` to fit a candidate; if a check looks wrong, prove it with
  independent evidence and report it.
- Matching happens only through source processed by the historical toolchain. Never patch objects, executables,
  fixups or layouts; no `_emit`, raw opcode arrays, copied code bytes, `db` blobs of compiled code, INCBIN, or
  comparison masks. Historical .OBJ files are evidence and references; they are never substituted for source.
- Ken's inline assembly and `#pragma aux` bodies may only take forms attested verbatim in an authenticated, dated Ken
  Silverman source file (PRAGMAS.H, or the local pragmas of his ENGINE.C/BUILD.C/GAME.C etc. under external/x), and
  only where evidence from the target binary supports their use. Record the exact source file, date, line and the
  supporting binary evidence (in FINDINGS and a source comment); keep the historically appropriate placement and usage
  where possible. Never invent, modify or combine assembly sequences to obtain a match: that is fabricating code.
  (User decision 2026-11-27, widened from "PRAGMAS.H only": the rule protects against invented assembly, not against
  authentic historical code in another file. First case: grouvline's drawslab LOOP form from Ken's April-1994 ENGINE.C.)
- Reconstructed inline primitives (user decision 2026-12-01; the only exception to the rule above): a historical
  inline-assembly primitive that no surviving source attests may be reconstructed from binaries when ALL of these hold:
  (a) its complete instruction sequence is identical at every site in the target binary and in at least one other
  independently dated historical binary; (b) the calling convention (argument, result and modified registers) follows
  from those sites, not from how well a candidate fits; (c) one declaration is used for every site in the tree; (d) the
  held sources were searched and the negative result is recorded. Document it in FINDINGS and in a source comment at the
  declaration, keeping apart what is RECOVERED (the instruction body, with the sites and binaries) and what is
  INFERRED (the source-level declaration syntax, with the spellings that compile to the same code). This is not
  permission to write assembly to obtain a match: a body seen at one site, differing between sites, assembled from
  parts, or chosen because it fits remains fabricated code. First case: `ksgn` of December 1994 (12 sites in D3D.EXE
  and SW.EXE 1995-01-15; src/engine/PRAGMAS.H).
- Compiler options are per translation unit (one original .c compiled once from a makefile, e.g. MULTI's -5r). Never
  give individual functions different settings (#pragma or otherwise) or split units to fit bytes; a unit-level option
  change must be historically plausible and explain the whole unit.
- Assembly is legitimate only where the original was assembly (Ken's `A.ASM`, runtime members). Unknown bytes in
  assembly-origin source stay explicit, labelled debt.
- Library code (Watcom CLIB/MATH, Apogee Sound System if supplied as a LIB) is identified and tracked separately
  from reconstructed source; it never counts as reconstructed C.
- Workers write only inside `build/workers/<name>/`, propose symbol bindings in an overlay JSON used with
  `match.py --symbols`, make no git commits, start no background processes, and run one compile at a time.
  Only the integrator edits `src/`, `config/symbols.json`, `config/units.json` and `docs/STATUS.md`.
- Disk discipline (user decision 2026-12-01, after `build/` reached 82 GB and 1.4 million files): a worker directory
  stays under 200 MB when the worker returns. Record a trial as one ledger line (edit or diff, object hash, score),
  not as a copy of the translation unit; keep full source only for candidates the report cites. Do not copy `src/`,
  headers, the toolchain, `assets/` or `external/` into a worker directory: read them in place. Put scratch in a
  `tmp/` subdirectory and delete it, with objects, raw dumps and databases, before the final answer. Captures that
  are expensive to regenerate and that later work depends on (original entry states, recordings made in the
  original, downloads) go under `build/evidence/<name>/` with a README naming the command that produced them, or
  in a directory marked with a `.keep` file; nothing else is guaranteed to survive. The integrator runs
  `tools/prune.py` (dry run; `--apply` deletes; `--budget 200` lists offenders) at the end of every round.
- Keep facts, hypotheses and open questions apart (PROVEN / STRONG / HYPOTHESIS / OPEN). Record negative results
  in `docs/FINDINGS.md` (integrator) or your worker report, with the exact toolchain and context.
- Keep paths short when compiling (Watcom tools can crash on long paths); `build/tmp` is fine.

## Progress branches for large functions (user authorization 2026-11-27)
When a function's correct source changes its size before the rest of it is fixed, the size change shifts later
functions: positional byte counts rise and neighbours may drop to CODE_BYTES_MATCH with identical code. Conditions:
- Temporary STRICT regressions are permitted only in isolated experimental branches (a worker's own directory), never
  in src/ or the canonical tree.
- Each regression must be understood, documented in the branch ledger (NOTES.md/LEDGER.md: which neighbours, why -
  e.g. identical code bytes with only displaced targets) and justified by meaningful progress toward matching
  (measured by matched blocks with tools/blockdiff.py, not positional bytes).
- Every existing verified match must remain recoverable (the canonical tree is untouched; the branch records how its
  neighbours return, typically when the target's extent is back to the oracle size).
- Nothing enters the canonical tree unless it passes the existing strict verification and integration requirements
  (tools/gate.py, every STRICT function preserved; trades only under the rules below).
- Historical authenticity, natural C and verification standards are not weakened.
Evidence: SECTOR checksectors 269 -> 311/387 blocks in one progress-branch round vs one block before; ENGINE grouvline's
attested LOOP pragma (+3 blocks while 3 bytes short).

## Trades (user decision 2026-11-27)
A change that makes one function STRICT but costs another function its STRICT status ("trade") is NOT adopted by a
worker. It is reported to the integrator with: both functions and byte counts, the mechanism (shared inlined helper,
jump table placed in a neighbour's extent, shared temporaries, data/CONST layout...) established with evidence
(cg95 traces, reduced translation units), and whether the lost function can plausibly be recovered. The integrator
may accept a trade only when the gain clearly outweighs the loss AND the root cause is understood and recorded in
docs/FINDINGS.md; accepted trades are listed in docs/TRADES.md so the lost function is re-targeted. Never trade to
hide a misunderstanding.

## Coordinates and status vocabulary
- Addresses are `obj:offset` hex: object 1 = code (base 0x10000, 0x6c445 bytes), object 2 = data
  (base 0x80000, 0x1c99d0 bytes, first 0xb000 file-backed, rest BSS + stack).
- Function status (mutually exclusive): `STRICT`, `CODE_BYTES_MATCH` (bytes + sites equal, some target unbound),
  `NEAR_MATCH`, `EQUIVALENT_TESTED` (behavioural only), `IDENTIFIED` (identity known, no matching source),
  `UNMATCHED`, `UNKNOWN`. Provenance (HISTORICAL_SOURCE, LATER_SOURCE_BACKPORTED, BINARY_DERIVED, LIBRARY_MEMBER,
  ORIGINAL_ASM) and source quality (NATURAL / COMPILER_STEERED / SYNTHETIC) are tracked separately.

## Semantic references for game/engine code
- external/lameduke-raynorpat: a behavioural C rebuild of LameDuke (GPLv2/BUILDLIC). Its comments cite IDA linear
  addresses: obj1 offset = address - 0x10000 (e.g. `/* 0x249B0 */` = 1:149b0); IDA globals: obj2 offset = address
  - 0x80000 (`dword_B56D8` = 2:356d8). build/map/raynorpat_functions.json lists obj1 addresses with its function names.
  Use it to understand semantics and choose names; it is not matching evidence and its code is not original source.
- external/duke3d-1.3d/dukenukem3d: Duke3D 1.5 source (1996; much later). Ken's 1994 GAME.C in buildold_12_30_94.

## Tools (python from repo root; stdlib + capstone)
- `tools/le.py [EXE]` — LE container census; accounts for every file byte.
- `tools/funcmap.py` — recursive-descent function-start census of obj1 -> `build/map/funcmap.json`.
- `tools/libscan.py [--split] [--min N] LIB|OBJ...` — relocation-aware search of OMF code (whole segments, or
  per public with `--split`) in obj1. `--symbols LIB...` writes `build/oracles/d3d/libsyms.json`.
- `tools/objcmp.py A.OBJ B.OBJ --funcs` — compare two objects (compiler calibration).
- `tools/wcc.py --profile engine SRC.c -fo=OUT.obj [-i=DIR]` — pinned compile.
- `tools/match.py [--profile P] [--symbols OVERLAY.json] [-i=DIR] SRC.c [FUNC...]` or `--obj OBJ` — strict verifier
  with first-difference diagnostics. Bindings: `config/symbols.json` + overlay + library bindings.
- `tools/omf.py FILE.OBJ` — JSON summary of an OMF object/library.
- `tools/decomp/decomp.py` — Ghidra headless drafts of every function (~45 s) into build/decomp/out/<TU>/, using our
  names, LE relocations and the Watcom register convention. Seeds for reading only, never matching evidence.
- `tools/bssrule.py` — predicts Watcom 9.5b _BSS/_DATA offsets from declaration order and names (docs/BSS_LAYOUT.md).
- `tools/semir.py [--unit UNIT] FUNC` (or `--src CAND.c FUNC`) — earliest semantic difference of a NEAR function:
  SOURCE (fix the C), ALLOCATION-ONLY (same dataflow, register/stack choice), LAYOUT (cross-function displacement),
  UNKNOWN. Run it before editing a NEAR function; docs/NEAR_CENSUS.md lists every NEAR function's class.
- `tools/cg95/cgtrace95.py` + `tools/cg95/explain95.py` — Watcom 9.5b register-allocator trace (NT compiler under a
  debugger; identical code to the DOS host) and explanation of the first diverging allocation decision with likely
  source levers; for ALLOCATION-ONLY functions (docs/CG95.md has commands and validation).
- `tools/link/link.py` — natural-link experiment: builds every unit, links with Watcom 9.5 WLINK (DOSBox-X,
  tools/link/game.lnk), compares with D3D.EXE (build/link/run/comparison.json; docs/LINK_REPORT.md). Exit 0 = resolved
  link, 2 = diagnostic image with undefined symbols. Evidence only.
- `tools/xscan/xscan.py` — cross-source donor scan (Ken's snapshots, Build archives, Duke3D 1.3D/1.5 compiled with
  Watcom 9.5): nearest compiled donor functions per LameDuke function; results docs/DONORS.md, config/donors.json.
- docs/ANCESTRY.md — Ken-Build GAME.C counterparts (names, locals, comments) for game functions.
- `tools/gate.py` — integration gate (tests + fresh rebuild of every unit); run before every commit.
- `tools/blockdiff.py` — diagnostic (never proof): basic-block comparison of non-STRICT functions with the oracle
  (content/loose/fuzzy/skeleton/layout/regs), `UNIT FUNC --worklist` lists missing/extra blocks, frame, references
  and register renaming; `--census` triages every unit; `--selftest` (all STRICT functions score 1.0).
- `tools/binscan/` — binary donor corpus and lineage scanner over every artefact under external/ (`binscan.py`, then
  `report.py` → build/binscan/); `tools/omfdeps.py` dates Watcom objects (COMENT 0xE9). docs/HISTORICAL_DONOR_RESEARCH.md.
- `tools/names/apply_names.py DIR` — idempotently names magic numbers in game sources from tools/names/names.json
  (DEFS.CON originals, Duke 1.5, neutral names with comments); byte-neutral, run by the integrator at milestones.
- `tools/permute/permute.py UNIT FUNC... --out DIR` — automated search over semantics-neutral C rewrites
  (declaration order, temporaries, commutative operands, independent statements, loop forms) with whole-unit STRICT
  regression checks and DOS confirmation; workers set PERMUTE_WORK to their own directory.
- `tools/msearch/run.py SPACE.json [--source UNIT.c] --out DIR` — hypothesis-space search (supersedes permute for new
  work; docs/MSEARCH_HYPOTHESES.md, examples in tools/msearch/examples/): a reasoning worker writes a small JSON space
  (targets, protected publics, per site a list of spellings or an operator with a scope: literal, order,
  counter-and-uses, loop-grid, materialize, ...) and the engine enumerates or searches it on whole units with DOS
  confirmation; `--mode auto` runs aimed automatic proposals. Use it instead of compiling variant grids by hand.
- `tools/exe/` — the complete executable (tools/exe/README.md): `build_exe.py` builds every unit and links it with
  Watcom 9.5 WLINK (must end with 0 undefined symbols), `play.py --map L1` runs it, `record.py` makes a recording in
  the ORIGINAL with scripted input, `replay-compare.py` compares original and rebuilt state step by step,
  `network_test.py`, `coverage.py`. Behavioural evidence only (docs/BEHAVIOUR.md per function, docs/BEHAVIOUR_EXE.md
  whole program); it never changes a STRICT status.
- `tools/sbs.py build/verify/UNIT.obj FUNC [--diff]` - side-by-side listing of a function against the original with
  named fixup targets; `tools/widthscan.py` - operand-width screen of every NEAR function (a value the original
  computes in 32 bits and we narrow is a type fact, e.g. EGS zvel). Diagnostics only. A STRICT helper can be a
  false fit: check its callers and inline copies in the same unit (docs/FINDINGS.md, 2026-11-30).
- `tools/inlinegraph.py [--md docs/INLINE_GRAPH.md]` - which game helper is expanded inline in which caller, with the
  direct-call counts of our objects and of the original; `tools/inlineblame.py [--md docs/INLINE_BLAME.md]` - charges
  every differing instruction of an unmatched function to its own text or to the inlined helper whose call line
  produced it (unit recompiled with -d1). Diagnostics only. Read both before fitting a function that carries copies.
- `tools/donors.py FUNC...` — one-stop donor lookup (source donors compiled with our Watcom 9.5, dated binary donors,
  Ken GAME.C ancestry, Duke 1.5 / extras / raynorpat hits). RULE: run it before writing or rewriting any function;
  start from the closest historical text and record which donor you used.
- `tools/idioms/idioms.py` — source<->code index of every STRICT function (rebuild: `python -B tools/idioms/build_index.py`
  into build/idioms/, not committed): `near UNIT FUNC` (matched C for each unmatched oracle block), `reverse UNIT FUNC [--external[-loose]]` (oracle blocks with
  STRICT twins incl. code we lack, context-effect blocks, differing inline copies), `query --asm`,
  `c --pattern`. docs/WATCOM95_QUIRKS.md + docs/quirks.json: Watcom 9.5 rules with verified examples. Check
  `idioms.py near`/`reverse` and the quirks catalogue when a block resists; it is cheap, but in recent rounds donors
  (incl. dated binary donors) and oracle-guided reasoning produced nearly all gains, so do not let it delay those.
- docs/PARKED.md — functions where several independent methods failed on the same residual. RULE: do not re-attack a
  parked function without new evidence (new donor body, new compiler fact, or a change made anyway that moves it).
- `tools/prune.py [--apply] [--budget MB] [WORKER...]` — retention for build/workers: keeps reports, small text,
  cited paths, `.keep` directories and build/evidence; deletes objects, dumps, databases and variant grids.
  `tools/msearch` keeps full source only for successful DOS confirmations (MSEARCH_KEEP=1 keeps all);
  `tools/exe/replay_compare.py` drops steps.bin when no semantic difference was found (`--keep-raw`).
- `tools/readme.py` — regenerates the README.md progress bars and the docs/STATUS.md unit table from build/verify.json (after `verify.py --update`).
- Watcom 9.5b compiles run on the canonical DOS host (tools/doshost.py: the original DOS compiler under DOSBox-X,
  ~1.7 s per compile) because CONST padding residue depends on the host; LAMEDUKE_HOST=nt gives the same code
  ~40x faster for exploration, but only DOS-host results count. Never bypass tools/wcc.py.
- Do not split a translation unit into private .inc files: the original files' text leaks into CONST padding
  (GAMEDEF proved it); write each original object as one .c file plus genuine headers.

## Worker final answer
First line `STATUS: done | partial | blocked | failed`, then <=15 lines: scope, hypotheses tested, results
(STRICT/CODE_BYTES_MATCH/NEAR counts and bytes, first diffs), candidate paths, overlay bindings, verifier command +
output, new toolchain facts, negative results, blockers, suggested next step.
