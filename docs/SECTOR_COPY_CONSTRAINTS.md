# Multi-context constraints

All addresses below are object 1 offsets. `PROVEN` describes an emitted operation
or successor, not an inferred C spelling. `IMPLIED` is a compatible source
explanation; `UNDETERMINED` means the inverse is not established.

The complete case-to-instance map is [baseline-REGIONS.md](baseline-REGIONS.md).
Cases 10–14 and 24 select the default. Cases 16/17 and 18/19 have reciprocal
failure edges, so their reachable regions overlap. The case exports retain that
overlap rather than inventing disjoint source boundaries.

## Alignment and independent anchors

| Context | Public label | Operator table | Table interpretation |
| --- | --- | --- | --- |
| standalone | 159e0 | 1598c | 21 entries, cases 9–29 |
| activator | 18210 | 181bc | 21 entries, cases 9–29 |
| debug | 19720 | 196cc | after 15 caller entries; 21 operator entries |
| near | 1c5e0 | 1c4d8 | first 21 entries |
| underfoot | 1c5e0 | 1c52c | second 21 entries |

The relocated table targets, subtract-9/range-20 dispatch and bound sector/wall/
animation references establish these correspondences. The candidate perturbation
graph in reach is corroboration, not the oracle source map. Standalone additionally
inlines setanimation, getanimationgoal, checkcursectnums and activatewarpelevators;
the four outer inline copies call those helpers. A missing call instruction in the
standalone body is therefore not a missing source operation.

[cross-copy.json](cross-copy.json) contains 130 case-bounded oracle-to-oracle
block comparisons, with a separate flag for shapes unique on both sides.
For example, case 25 has 14 paired standalone/activator blocks, 12 unique;
case 9 has 24 activator/debug pairs, 15 unique. Duplicate shapes are not treated
as unique source anchors. [baseline-regions.json](baseline-regions.json) includes
case-bounded candidate pairings, instructions, call sites, widths and stack uses.

## Region catalogue

| Region | PROVEN constraints in the oracle copies | Candidate/source assessment |
| --- | --- | --- |
| dispatch / 26 | Signed word sector selector, high-bit clear, cases 9–29; successful no-animation path writes low tag 22, recursively operates, then 9, operates, then 26. | Candidate has these operations in every copy. Different byte-register packing is not evidence for a different C tag type. |
| 9: centroid | Word wallptr/wallnum acquired unsigned; signed low-word scan cursor is widened for indexing; X/Y sums and signed divisions are dword operations, X division precedes Y. | Widths and computation agree. Register/home constraints below do not. A dword cursor store followed by a word read does not establish a long C cursor. |
| 9: door selection | Two dword array slots initialized to -1; first qualifying wall goes to slot 0, later qualifying walls to slot 1; low-word conversion at predecessor calculation. | Same operations. `door[2]` and short predecessor are compatible; stack slot widths alone do not uniquely determine declarations. |
| 9: door loop | Dword iterator, two iterations, signed midpoint shifts, X branch before Y, three animations then sound per selected axis. | Same branch/effect structure. Loop carrier and center choices are context-specific; closing-Y spill differs in activator. |
| 15 | Signed effector/list comparisons; jump/crouch tests in order; floor versus sprite Z chooses the no-player direction. | Same operations; helpers expand only standalone. Different registers across copies do not contradict a shared declaration. |
| 16/17 | Two neighbor searches; signed word result tested against -1; failure toggles low lotag bit and retries opposite direction; success animates floor and sounds 0. | All five current lift-tail counts agree. Pre-fix activator violates the single-tail constraint. |
| 18/19 | Reciprocal search/failure edges; both floor and ceiling animations; down arm's first speed is 256, up arm uses sector extra. | Value/width constraints agree. Scalar/address scheduling and home assignments still differ. Do not "correct" the asymmetric speeds. |
| 29 | High-bit-dependent neighbor query, matching effector hitag walk, signed speed/negation into yvel, hittype writes, tag toggle, ceiling animation then sound. | Candidate has these operations. Scalar register lifetime differs. |
| 20 | High-bit branch scans lotag-9 effectors or queries neighbor; missing effector uses floor; high-bit toggle precedes animation/sound. | Computation agrees. Memory XOR versus load/XOR/store is context-dependent and does not imply volatile source. |
| 21 | Compares animategoal indexed by **sn**, writes it indexed by returned **a**; signed word animation result; inactive branch toggles high bit and conditionally sounds after animation. | Original indexing bug is preserved. Near active path has one physical goal store; candidate has two. Other copies have two active stores. Address materialisation patterns below differ. |
| 21: final active read | Reload after publishing goal is emitted in activator and debug, absent standalone and both checksectors copies. | Current `daz = animategoal[a]` is compatible with all five. Deleting the read changes other emitted code even where the final reload was absent; see erasure control. |
| 22 | Dword midpoint computed once for the two plane paths; two signed animation lookups; distinct active-goal and inactive-animation branches; ceiling success toggles high bit. | Computation agrees. Returned-index/address materialisation differs in several copies. No common source pointer is uniquely established. |
| 23 | Representative search, own-sector toggle and hittype update, sound before second group walk; second walk excludes representative. | Same effects/order. Identity of j versus a separate representative remains undetermined. |
| 25 | First effector head is sign-extended to a dword walk; second head is a word cursor; hitag comparisons and group updates follow. | This type/use distinction appears across copies and agrees with current daz/second source. Which original wide local was reused remains undetermined. |
| 27 | Low-byte lotag 20 test, matching sector, high-bit toggle, state selected from new high bit, sound then exit. | Same operations. Conditional expression versus equivalent if/else is not uniquely recoverable. |
| 28 | Signed sector-list walk for stat 3 / masked tag 21, save hitag, then signed status-list walk with matching tag and inactive state. | Same effects. Candidate scalar/register ownership differs. |

## Register, home and lifetime intersection

Centroid accumulator locations before division, directly traced through bound
wall X/Y loads. A stack entry identifies the persistent sum home, not ECX's
transient reload inside the loop.

| Copy | Oracle X / Y | Candidate X / Y | Dword door iterator, oracle / candidate |
| --- | --- | --- | --- |
| standalone | ECX / EBX | ECX / EBX | EBP / EBP |
| activator | EBP / ESP+3c | EBP / ESP+40 | ESI / ESI |
| debug | EBP / ESP+10 | EBP / ESP+40 | ESI / ESI |
| near | EBP / ESP+6c | ESP+78 / EBP | ESP+94 / ESP+6c |
| underfoot | ESP+74 / EBP | EBP / ESP+74 | ESP+64 / ESP+70 |

These five observations must all hold in an exact reconstruction. They are
**different required outputs of one common source**, not five incompatible C
declaration orders. Reversing the shared X/Y initializer order fixes near and
underfoot while breaking the other three register observations.

Selected semantic stack homes provide independent **allocation-order** observations:

| Copy | Oracle first / last / spilled center | Candidate first / last / spilled center |
| --- | --- | --- |
| standalone | +14c / +11c / none | +150 / +140 / none |
| activator | +38 / +34 / Y+3c | +3c / +38 / Y+40 |
| debug | +40 / +3c / Y+10 | +1c / +38 / Y+40 |
| near | +90 / +84 / Y+6c | +7c / +5c / X+78 |
| underfoot | +8c / +88 / X+74 | +7c / +5c / Y+74 |

Door array slots are +0/+4 throughout. All coordinates are fixed ESP after the
prologue, before argument pushes. Oracle value attribution uses the wallptr,
wallnum and axis definitions, not candidate local names. Evidence:
[slot-observations.json](slot-observations.json), per-case disassemblies and
[candidate-homes.json](candidate-homes.json). Four fresh compiler traces agree
with stock NT code/publics/fixups; their original full JSON is retained.

The identical helper declarations give different observed first/last orders
even within the candidate. An unstable width/flag sort, additional aliases,
late temporaries and interval reuse intervene. Therefore an inequality such as
`first's home < last's home` is **not** a proven source-declaration inequality.
The current source meets none of the five exact first/last pairs; no unique
declaration permutation follows from that observation.

## Informative one-copy constraints and current violations

1. **Activator closing-Y midpoint, PROVEN.** At 1:1879c the previous-wall Y is
   loaded; at 1:187a2 it is stored to ESP+40, the other Y is loaded, the saved
   ordinate is reloaded, added and copied before the signed shift. Candidate
   folds the second ordinate into ADD. This is the activator case-9 region's
   only instruction-shape edit. It requires that emitted spill, **not** an
   explicit new C local. The same expression has no such spill in debug.
2. **Case-21 goal index, PROVEN.** Activator neighbor arm materialises a*4 in EBX
   at +d08 before the store at +d15; candidate +d00 folds edx*4 into the store.
   Debug's else arm materialises at +169d before store +16a4; candidate folds
   eax*4 at +16a9. Near uses one common store at +1088; candidate has +107c and
   +1093. Underfoot's neighbor arm materialises EBX but candidate folds it;
   its other arm differs in the opposite direction. A universal "always name
   the scaled index" rule contradicts the observed mix.
3. **Case-22 addresses, PROVEN.** For example standalone original active stores
   use `[animategoal+ebx]` at +21db and +23a6, versus candidate scaled-index
   stores +222e and +2407. Debug/near/underfoot provide different pairs of
   folded/materialised addresses. [baseline-constraints.json](baseline-constraints.json)
   lists every case-21/22 goal store with its defining instructions.
4. **Caller-only switch input, PROVEN.** At 1:1ef38 the oracle widens neartagwall
   directly. Candidate loads AX and separately sign-extends it. The remainder
   of the inline helper has the same instruction shapes. The final caller
   `target = neartagwall; checkhitswitch(target);` is the source site to inspect;
   changing the already STRICT helper is not required by this discrepancy.

The midpoint and active-plane source choices have already been investigated
in hy-secpre n36/n45/n46/n52/n66; direct-final-wall is already in s4 and n38.
Those searches are not rerun. This catalogue supplies joint output constraints
for future evidence, not a new claim that an exhausted spelling is a solution.

The erasure experiment [dead-read-erasure.json](dead-read-erasure.json) removed
only case 21's final active-goal read. NT exploration changed standalone extent
10388→10440, activator 4992→4988, debug 7604→7580 and checksectors 11448→11384.
Thus absence of a final read in standalone does not imply that its C assignment
was absent or that removing it is compiler-neutral. This rejected control has
no DOS or reconstruction verdict.
