# Behavioural comparison of processinput and checksectors

**A completed same-entry processinput counterexample is reproduced.** In captured `demo-L8`, entry ordinal 234, byte offset 6,792,276 in `entries/corpus/demo-L8/entries.bin`, direct the existing player into its pistol firing step and let the shared hitscan stand-in miss. Both functions return and make identical calls, but the original stores **128** and the candidate stores **0** in the `yvel` of the sprite returned by EGS. This reproduces the missed-pistol hit-wall mechanism already identified by exeval; it is distinct from the reverted crane regression.

The source statement is [player.c:190](../../../src/game/player.c#L190):

```c
sprite[(short)EGS(sect, sx, sy, sz - 2816, 0, OTHERSHOTSPARK,
    -16, 10, 10, sa, 64, zvel, i, 4)].yvel = hitwall;
```

Use `python -B build/workers/audit-open2/reproduce.py`. [Exact input and two validation outcomes](reproducer.json), [full differing traces](stackprobe.json), [stand-in implementation](stackprobe.py).

The input uses snum 0; health and world geometry remain captured. The patches are: newowner = -1, on_crane = -1, last_weapon = -1, current_weapon = 191, kickback_pic = 1, weapon_pos = 0, knuckle_incs = 0, weapon_clock = 44, syncbits[0] = 0. Both machines start with exactly the same original registers, data and caller stack. The base reproducer makes **no stack patch**. S = entry ESP = 4,315,436 (`0x41d92c`). Its original hit-wall word at S-72 is 128; the candidate word at S-128 is 0. The original read/store instructions are `1:23460` / `1:23467` (+0x2050 / +0x2057); candidate offsets are +0x204b / +0x2052. The first different public event is event 12: a two-byte store at runtime `0x39b66c`, the Y velocity of stand-in sprite 49. The calls, including the EGS arguments and its shared returned sprite, agree. Giving the candidate's S-128 word the original's S-72 value makes the complete traces agree.

This is a function-boundary emulation result with a documented valid miss-output contract. It is not a claim that this altered demo-L8 entry follows the same ray outcome in an unmodified whole-game run. Exeval's L3 recording independently supplies an actual whole-game witness for this source statement.

## Current-build evidence

Tree: `efd1b95674381c176b92f6be24e10c874e252fa3`, 2026-11-29. Both complete translation units were freshly built serially on the pinned DOS Watcom 9.5 host, through the existing wrappers. No source, config, tool or canonical document was changed. [PLAYER build receipt](game_player.json), [SECTOR build receipt](game_sector.json).

The table follows the outcome and block accounting of docs/BEHAVIOUR.md, expanding run outcomes explicitly. The three non-open block categories are disjoint. The without-feasible-path column counts only blocks with neither execution nor static credit; the broader guard annotations overlap those categories.

| Unit and function | Verdict | Runs tried | Equal | Incomplete | Different | Equal blocks | Equal branch edges | Oracle / C bytes | Executed equal | Static only | Without feasible path | Open | Successors | Evidence |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| game_player / processinput | DIFFERENT; conditional agreement below | 16,253 | 16,155 | 69 | 29 | 331/435 | 365/498 | 15,692 / 15,698 | 331 | 65 | 39 | 0 | paired on feasible CFG; rejected edges recorded | fixtures, 10,572 native entries, captured-state mutations, constant-argument proof, stack tests |
| game_sector / checksectors | EQUIVALENT-TESTED within the stated audit contract | 16,064 | 15,856 | 208 | 0 | 258/389 | 271/431 | 11,448 / 11,448 | 258 | 70 | 61 | 0 | paired, with two checked split-return paths | fixtures, 10,572 native entries, captured-state mutations, tag/caller proofs, return-path proof |

[Every one of the 824 oracle blocks](BLOCKS.md), [machine-readable classifications, witnesses, shortest routes and rejected guards](evidence.json), [fresh static results](static.json). Static-only means identical decoded operations **and paired successors**, not a similarity score. All 135 static-only blocks meet that check. Executed credit comes exclusively from completed equal runs; incomplete prefixes and differing runs add no coverage.

The fresh exact verifier classifications remain NEAR_MATCH for both functions. These behavioural verdicts do not change STRICT status or establish whole-game equality.

| Primary run suite | processinput: tried / equal / incomplete / different | checksectors: tried / equal / incomplete / different |
|---|---|---|
| Seeded fixtures | 1,196 / 1,194 / 2 / 0 | 776 / 776 / 0 / 0 |
| All captured entries for this public | 10,572 / 10,572 / 0 / 0 | 10,572 / 10,572 / 0 / 0 |
| Captured-state neighbors, routes, low ceiling / compound mechanisms | 4,202 / 4,202 / 0 / 0 | 4,716 / 4,508 / 208 / 0 |
| Predicate-guided captured-state changes | 20 / 10 / 10 / 0 | 0 / 0 / 0 / 0 |
| Non-APLAYER shooter and constructed two-player tie | 114 / 57 / 57 / 0 | — |
| Exact conditional ray-output contract | 108 / 79 / 0 / 29 | — |
| Explicit native crane and crane/laser input controls | 41 / 41 / 0 / 0 | — |

The 69 incomplete processinput runs comprise two fixture returns qualified by unwritten stack bytes and 67 paired divide-by-zero stops: ten predicate mutations changing the player sprite to a non-APLAYER tile, and 57 one-player shooter trials. The selected player is at zero distance in these states. All 57 corresponding two-player tie trials complete equally. The 208 checksectors stops are budget-limited lift-direction cycles when the stand-in's real-neighbor search finds no floor in either direction; no finite return was obtained or credited. The single exception classes and inputs are in the suite receipts. Diagnostic reruns in reproduce.py and the path checker are not added to the primary totals.

The corpus has 107,941 entries across all requested publics; it contains 10,572 for each of these two functions. All of those entries were decoded and replayed here, with stream SHA checks, index/stack64 checks, and independent first-main data/register calibration. All 21,144 unmodified public-entry replays agree, including the crane recording. That statement uses the original harness's all-outputs-filled hitscan model. It does not erase the conditional-output counterexample.

## Closure of the formerly open blocks

No block remains without an explicit classification. This is an accounting closure, not an unqualified equivalence verdict for processinput.

processinput's reachable residual paths were exercised by changing actual captured weapon state, collision/ceiling state and a non-APLAYER shooter state. The latter uses the established two-player nearest-body tie construction; it is a constructed caller state, not a claim of a native multiplayer firing witness. The five source calls to shoot fix `(weapon, impact)` to `(191,0)`, `(389,0)`, `(1230,0)`, `(1230,0)`, `(563,0)`. The oracle stores those constants at +0x1938, +0x2342, +0x2911, +0x2e58, +0x341c. `weaponproof.analyze` verifies dominating definitions, no intervening overlapping writes, constant zero impact, and the subsequent comparison decisions. Deleting only the proven impossible edges leaves 366 reachable blocks and 69 excluded blocks. Thirty of the excluded blocks also have static proofs; the remaining **39** receive only without-feasible-path credit. Neither arbitrary player fields nor a caller's key bits can change these immediate weapon/impact arguments. The three stock successor-mapping failures (+0x2ca5, +0x2dc7, +0x2dc9) are in the excluded portion.

checksectors admits near tags `{9,15,16,17,18,19,20,21,22,23,25,26,27,29}` and underfoot tags `{15,16,17,18,19,26,27,28}` after masking 0x7fff. The symbolic guard checker proves the excluded switch slots at +0x31b and +0x168d; excluded near tags are `{10,11,12,13,14,24,28}`, excluded underfoot tags `{9,10,11,12,13,14,20,21,22,23,24,25,29}`. The underfoot tag-15 argument is the caller player's own cursectnum. The only recovered caller is STRICT domovethings (`1:08ea0`): it walks connecthead/connectpoint2, calls processinput(i), then checksectors(i). STRICT checkcursectnums enumerates the same connected player list and therefore cannot return a negative short for that player's own sector. The +0x1d43 negative-return edge is infeasible for these callers. These checks exclude 129 blocks; 68 also have execution/static credit, leaving **61** credited solely as without feasible path.

Every solely excluded block has its own first rejected edge, branch predicate and shortest raw CFG route in evidence.json, and its rejected edge appears in BLOCKS.md. These are not coverage-stall guesses. They assume valid array indices, valid connected player lists and the ordinary synchronous call contract. Corrupted lists, arbitrary calls outside the recovered callers or globals aliased into the private frame are outside this verdict.

Current checksectors shares a floor-animation store in the original (+0xf80), while the candidate has two return copies (+0xf49, +0xf88). [tailproof.py](tailproof.py) compares original paths `[+0xf50,+0xf80]` / `[+0xf7d,+0xf80]` with those two candidate paths. Symbolic ordered reads, stores, call arguments, callee nondeterminism, restored registers and stack pointer agree; all paths end at the public RET. [Proof receipts](tailproof.json). The remaining three successor-mapping failures in the ceiling-door tail are in the excluded underfoot tag-20 arm. The old hard-coded warp/ceiling proofs refuse this build (`warp scan allocation`, `owner saved by dispatch`); they receive no static credit here and are not needed for the final partition.

## Values read before local initialization

Scope: function-owned automatic values and compiler padding, including inlined callees. Intentional live inputs (arguments, existing game globals, saved caller registers and the return address) are not mislabeled as uninitialized local variables. Register-held Y movement is included because its C local has no reaching assignment on the crane path.

Let **S** be each image's ESP at processinput entry. Offsets below are relative to its own S; separate whole-program stack histories need not contain the same bytes at those offsets.

| Value | Original read / candidate read (public-relative) | Original / candidate source of value | Path and use | Reaches game state? | Equality condition |
|---|---|---|---|---|---|
| xvect | +0xf59 / +0xf51 (`1:22369` original) | 32 bits at S-152 / S-152 | on_crane >= 0 bypasses `xvect = yvect = 0`; X movement argument to clipmove | Yes, through movement/collision | Same 32-bit reaching word at S-152; on this path it is caller residue. |
| yvect | PUSH ECX at +0xf58 / +0xf50 | incoming ECX in both images | Same crane path; Y movement argument to clipmove. No earlier ECX definition occurs on that path; updatesector preserves this nonargument register. | Yes, through movement/collision | Same incoming ECX (and the callee's agreed preserving contract). This is a register condition, not a stack-word condition. |
| tracer hitz | +0x1321 / +0x12fe (`1:22731`) | 32 bits at S-276 / S-276 | Miss leaves output untouched; add 1024 and bob sine, pass Z to EGS(LASERSITE). | Yes, sprite position and subsequent indexed writes | Same reaching 32-bit Z word; for a first unwritten use, equal caller bytes at S-276. |
| tracer hity | +0x1359 / +0x133f (`1:22769`) | 32 bits at S-272 / S-272 | Miss; add aim sine, pass Y to EGS. | Yes | Same reaching 32-bit Y word at S-272. |
| tracer hitx | +0x1374 / +0x1360 (`1:22784`) | 32 bits at S-268 / S-268 | Miss; add aim sine, pass X to EGS. | Yes | Same reaching 32-bit X word at S-268. |
| tracer hitsect | +0x137f / +0x1371 (`1:2278f`) | signed 16 bits at S-136 / S-136 | Only the input-sector == -1 early return leaves this output untouched. Normal valid-sector misses explicitly set hitsect = -1. Used as EGS sector. | Yes; invalid values can index outside sprite/sector lists | Same reaching low 16 bits at S-136. Wider padding is not consumed here. |
| first inlined pistol shoot's hitwall | +0x2050 / +0x204b (`1:23460`) | low 16 bits at S-72 / S-128 | Both a normal miss and invalid-sector return leave hitwall untouched; assigns returned EGS sprite's yvel at +0x2057 / +0x2052. Other inlined weapon copies cannot reach this SHOTSPARK case. | Yes, an actual sprite field | Equal **reaching low words at different offsets**, S_original-72 and S_candidate-128. On the minimal reproducer neither is written earlier in the function, so equal incoming stacks alone are insufficient. |
| high 16 bits of the wide hitwall load | Same +0x2050 / +0x204b | S-70..S-69 / S-126..S-125 after a defined hit | hitscan writes a short; the generated reload is a dword, immediately consumed only as AX by a word store. EAX is subsequently overwritten before any live use. | No | No equality condition on these high bytes. The low word condition above remains necessary on misses. |

There are **no additional reachable read-before-write locals in checksectors** under the stated caller/list invariants. Its direct locals are assigned before use. Inlined sliding doors initialize both `door[0]` and `door[1]` to -1 before scanning, and read them only for loop indices 0 and 1; an absent leaf is a defined -1 index, not an unwritten stack value. In the oracle, the first copy's stores are +0x491/+0x494 and its counter starts at +0x4eb; the second copy's stores are +0x17ff/+0x1802 and its counter starts at +0x185b. Both copies increment and test against 2; the candidate has the same two initialized elements and bounded counters. The scan's 18 indexed-stack reads on each side are these two arrays. No private pointer escapes a checksectors call.

[stackscan.py](stackscan.py) performs a conservative byte-level definite-write meet over both complete CFGs, tracks stack-pointer depth across callee-pop calls, PUSH/POP, LEA/MOV frame pointers, call output widths, and three ray contracts. [Raw receipts](stackscan.json). All additional mechanically flagged values are catalogued, without suppression, in [STACK_READS.md](STACK_READS.md): unreachable impact-arm XYZ/wall outputs, unreachable mismatched-weapon copies, and the excluded underfoot ceiling goal. The last would require both an excluded tag-20 dispatch and a negative Build-list terminator other than -1 to avoid its fallback definition. These do not add feasible stale locals. The indexed door-array accesses require the bounded-array reasoning above; the scanner reports them as manual obligations rather than silently claiming to handle them.

Conditional-output semantics are independently supported by STRICT hitscan (`1:411c4`, 1,745 bytes): input sectnum -1 returns before touching outputs; otherwise it first writes only hitsect = -1, and writes hitwall/hitsprite/XYZ only on an accepted hit. shoot initializes sx/sy/sz and sect before its ordinary shot, so a missed shot retains initialized coordinates; hitwall alone remains a live unwritten local there. The tracer does not initialize XYZ or hitsect. Its hitwall and hitsprite outputs are never read. getzrange and findplayer initialize the outputs actually consumed by these two publics.

## Explicit stack controls and limitations

The N2 course recording contains 96 captured processinput entries, of which 29 take on_crane >= 0. All 96 agree in the native replay. Each of the 29 crane entries passes **X = 1,695,772, Y = 82** to clipmove on both sides. Six additional tests vary X among 0, 0x3c3c3c3c and 0xa5a5a5a5 and incoming ECX among 0 and 12,345; each complete pair agrees. This confirms both stale inputs and the restored frame home on the current tree. [Crane receipts](crane-laser.json).

Six tracer tests vary untouched original stack words, 0x3c and 0xa5 patterns, with both a valid-sector miss and an outside-board player whose updatesector search returns -1. Every pair completes equally; the EGS coordinates change with the poison and the invalid-sector case also changes the sprite's sector. For the valid miss, native-stack EGS `(sector,X,Y,Z)` is `(-1,304,2244680,1115)`; with 0x3c-filled coordinates it becomes `(-1,1010580586,1010580495,1010581564)`. The corresponding output pointer locations agree in the two functions. This confirms conditional equality, not initialization.

Of 108 exact-ray-contract tests, 54 use hits and all agree. Of the 54 misses, 25 agree and 29 differ: 13 use untouched original caller stacks, 16 deliberately distinguish the two hitwall locations. All 18 controls that set both hitwall low words to 128 agree. The earlier uncredited probe also forced an invalid-sector return despite a valid input sector; that experiment is retained separately as `stackprobe-initial-uncredited.json` and contributes **no** final counts or coverage.

No open block or unclassified local-read candidate remains under these assumptions. What remains unresolved is a source reconstruction that preserves the original pistol hitwall home and the whole-program incoming stack histories for the laser. Neither an initializer nor a hit-miss guard was added: either would change the original. The finite run coverage and local checks do not prove every possible live-in value, malformed world state, external callee behavior or full-game schedule equivalent.
