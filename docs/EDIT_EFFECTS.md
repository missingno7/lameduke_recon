# Watcom 9.5 GA source edit effects

On 106,382 successful isolated edits, 27.6% left all public projections unchanged, 4.7% changed one owner block with no detected foreign code change, 53.1% changed several owner blocks with no detected foreign code change, and 14.5% changed a foreign public’s block projection. Foreign layout effects occur in 44.0% and can accompany any owner change. The median is eight changed owner blocks per edit. These are frequencies under the catalogue and sampled units. One block is a footprint size. It can be distant from the edit.

Evidence covers the pinned Watcom 9.5 GA and the registered 32-bit ENGINE, GAME and MULTI profiles plus historical benchmark profiles. NT builds supply the measurements. DOS builds with the stock verifier supply any reconstruction verdict. Each operator can emit multiple alternatives, and saturated functions supply many more alternatives than small functions. The tables estimate the effect of drawing a source alternative from these populations.

## Effect profile

| Operator | n | Errors | Quiet | One | Multiple | Foreign body | Foreign layout | Median owner blocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 106382 | 1580 | 27.6% | 4.7% | 53.1% | 14.5% | 44.0% | 8.0 |
| `address` | 2396 | 0 | 99.1% | 0.0% | 0.8% | 0.1% | 0.3% | 0.0 |
| `branch` | 1912 | 0 | 99.5% | 0.0% | 0.3% | 0.2% | 0.1% | 0.0 |
| `chain` | 1 | 0 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |
| `commute` | 1350 | 0 | 73.6% | 17.7% | 5.6% | 3.1% | 8.2% | 0.0 |
| `decl` | 13874 | 0 | 34.9% | 2.5% | 55.9% | 6.8% | 25.7% | 5.0 |
| `drop-redundant-parens` | 673 | 158 | 68.4% | 5.9% | 16.5% | 9.2% | 22.3% | 0 |
| `duplicate-branch` | 48 | 1 | 0.0% | 0.0% | 64.6% | 35.4% | 62.5% | 53.0 |
| `for-empty-to-while` | 11 | 0 | 18.2% | 0.0% | 63.6% | 18.2% | 36.4% | 4 |
| `group-declarations` | 5 | 0 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |
| `header-formal-spelling` | 186 | 32 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0 |
| `header-formal-width` | 8 | 5 | 62.5% | 0.0% | 0.0% | 37.5% | 37.5% | 0.0 |
| `header-old-style` | 187 | 1 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |
| `header-return-spelling` | 53 | 7 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |
| `header-type-spelling` | 347 | 6 | 99.7% | 0.0% | 0.0% | 0.3% | 0.0% | 0 |
| `hoist-init` | 111 | 9 | 32.4% | 8.1% | 37.8% | 21.6% | 17.1% | 2 |
| `if-chain-to-switch` | 9 | 0 | 0.0% | 0.0% | 66.7% | 33.3% | 22.2% | 15 |
| `index-to-pointer` | 969 | 2 | 0.5% | 0.7% | 69.8% | 29.0% | 59.3% | 104 |
| `init-branch` | 3 | 0 | 0.0% | 0.0% | 66.7% | 33.3% | 33.3% | 65 |
| `inline` | 718 | 26 | 3.8% | 3.3% | 66.6% | 26.3% | 65.7% | 26.0 |
| `invert` | 626 | 0 | 5.4% | 0.0% | 72.5% | 22.0% | 11.0% | 4.0 |
| `loop-header-to-guard` | 203 | 6 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |
| `loops` | 504 | 0 | 29.8% | 0.0% | 57.5% | 12.7% | 25.4% | 4.0 |
| `macro-parentheses` | 2 | 2 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0 |
| `merge` | 10595 | 3 | 1.6% | 0.6% | 82.0% | 15.8% | 88.9% | 81 |
| `move-declaration` | 5031 | 0 | 24.2% | 3.4% | 64.9% | 7.5% | 19.8% | 5 |
| `move-init` | 70 | 20 | 4.3% | 11.4% | 51.4% | 32.9% | 22.9% | 5.5 |
| `narrow` | 11769 | 0 | 16.2% | 4.5% | 54.3% | 25.1% | 60.7% | 17 |
| `operand` | 1793 | 1 | 84.6% | 6.7% | 5.5% | 3.2% | 5.7% | 0 |
| `operand-repeated-sites` | 934 | 3 | 75.1% | 2.0% | 16.8% | 6.1% | 9.3% | 0.0 |
| `operand-subexpression` | 4660 | 10 | 79.7% | 8.9% | 6.8% | 4.7% | 6.7% | 0.0 |
| `ranges` | 33 | 0 | 15.2% | 6.1% | 45.5% | 33.3% | 66.7% | 11 |
| `reuse` | 18822 | 600 | 5.4% | 5.4% | 76.3% | 12.9% | 73.8% | 20.0 |
| `save` | 416 | 0 | 34.6% | 3.6% | 43.0% | 18.8% | 46.9% | 4.5 |
| `scope` | 495 | 0 | 27.7% | 1.8% | 47.9% | 22.6% | 41.0% | 5 |
| `sentinel-branch` | 3 | 0 | 0.0% | 0.0% | 0.0% | 100.0% | 66.7% | 4 |
| `share-branch` | 8 | 0 | 0.0% | 0.0% | 75.0% | 25.0% | 75.0% | 138.0 |
| `sink-init` | 40 | 1 | 87.5% | 10.0% | 2.5% | 0.0% | 2.5% | 0.0 |
| `split` | 54 | 0 | 9.3% | 3.7% | 59.3% | 27.8% | 59.3% | 20.5 |
| `split-chain` | 123 | 0 | 8.9% | 6.5% | 34.1% | 50.4% | 5.7% | 45 |
| `split-comma` | 83 | 0 | 98.8% | 0.0% | 1.2% | 0.0% | 1.2% | 0 |
| `stage` | 11810 | 388 | 28.5% | 4.2% | 49.3% | 18.0% | 37.7% | 8.0 |
| `stage-argument` | 1551 | 299 | 43.1% | 7.8% | 34.1% | 15.0% | 18.9% | 1 |
| `statements` | 2279 | 0 | 12.3% | 48.4% | 9.5% | 29.7% | 16.7% | 1 |
| `switch-arms` | 2944 | 0 | 2.0% | 0.0% | 67.5% | 30.5% | 16.3% | 52.0 |
| `switch-to-if-chain` | 48 | 0 | 0.0% | 0.0% | 60.4% | 39.6% | 60.4% | 82.5 |
| `temp` | 7456 | 0 | 20.9% | 3.6% | 54.0% | 21.6% | 46.6% | 13.0 |
| `types` | 245 | 0 | 33.5% | 1.6% | 55.1% | 9.8% | 40.8% | 6 |
| `updates` | 924 | 0 | 96.8% | 0.0% | 1.1% | 2.2% | 1.3% | 0.0 |

The weighted object and site replay estimates, emission labels and context cross-sections are in `build/workers/profile/MEASUREMENTS.md`. The cross-sections cover loop nesting, extent, short or char use, formal use, address-taking syntax, lexical spans across calls, spans across compound scopes, lexical helper callers under `-oe`, and measured first-batch saturation. A lexical span is an approximation for optimized liveness. Several operands share one source span and some inlined instructions lack a unique source line. Exact locality depends on the optimized code and the adequacy of each function’s line map.

Saturation identifies larger observed shakeups for several classes. Declaration reorders change a median of 43 blocks at demand >128, versus 3 at demand ≤128. Stage changes 103 versus 12, merge changes 165 versus 56, and narrow changes 143 versus 33. A direct operand commutation has a median of zero in both cells. This comparison is observational. The saturated functions also tend to have larger extents. A specific controlled example of distant propagation is the `drawsprite` witness below.

Across lexical `-oe` helpers, staging changes another public in 51.3% of 2,810 successful proposals. The corresponding count is 7.6% among 9,000 changes outside that class. Staging a value with uses surrounding a lexical call changes a median of 16 owner blocks across 6,795 proposals, versus 4 across 5,015 without this feature. A syntactically address-taken value being edited also gives medians 16 versus 8. Neither source feature proves optimizer-level liveness. Loop depth behaves differently by operator. For staging the medians at depth 0, 1 and 2+ are 5, 13 and 8. These are conditional evidence for locating probes, with no monotonic law across operators or functions.

Controlled context pairs use the GAME settings once with and once without `-oe=3000`. Tests intentionally vary a fact and keep surrounding text small. The observed fractions apply to the named probes.

| Context change | Native pairs | Material OMF equal | Observed difference |
| --- | ---: | ---: | --- |
| Rename an automatic or a formal | 6 | 6 | Includes an automatic short passed by address. Both automatic-rename DOS controls emit identical complete OMF. |
| Same-type declaration or typedef spelling | 6 | 6 | `signed short`/short, int/long in the tested simple arithmetic, and short via a typedef. |
| Local width or sign | 4 | 0 | Owner instruction and storage differences. |
| Formal or return type | 4 | 2 | Formal pair has equivalent conversion and emitted code. Return pair changes the callee with an unchanged caller in this fixture. |
| Prototype removal and K&R definition | 10 | 10 | Fixtures include a passed short and explicit long/int. Their actual argument and result lowering agrees. |
| Source definition order | 2 | 0 | Public order and relative control fields. DOS object record differences occur in LEDATA and PUBDEF. |
| Independent file-scope declaration order | 4 | 4 | Extern pair and tentative pair in both profiles. |
| Reorder local short declarations | 2 | 0 | Two home offsets, size held. |
| Redundant macro parentheses | 2 | 2 | Identical complete DOS OMF in the checked pair. |
| Macro versus a static function | 4 | 0 | Caller instruction changes with and without `-oe` for these fixtures. |
| Header inclusion order | 4 | 2 | Independent header pair preserves material OMF, DOS dependency order moves. Competing macro defaults change the return constant. |
| Whitespace and comments | 4 | 4 | Both canonical DOS controls have exact complete OMF, including the fixture with a string. |

The two NT variants ordinarily carry different scratch paths in metadata. The replay material hash excludes THEADR and COMENT records. Complete-object claims use fixed-location DOS pairs with both hashes recorded. Use the full object and exact bytes for claims about dependency order, reference metadata or CONST residue.

## Input rules and boundaries

| Operator families | Earliest source facts that can matter | Follow-on effects |
| --- | --- | --- |
| `decl`, `move-declaration`, `scope`, `group-declarations` | The front end may change named creation order, declaration traversal, lifetime/symbol binding and inline copies. Grouping a declaration can preserve the same effective creation order. | Rough-sort tie order, colour conflict priority, eligible homes; edited declarations may have no machine line anchor. |
| `merge`, `split`, `reuse`, `temp`, `inline`, `save`, `stage`, `stage-argument` | Identity, conversion, surviving live ranges and first operation order can change. Pure single-use copies can disappear. A cross-call use is meaningful only if the optimizer keeps the value over the call. | New/split/removed candidates, different weighted reads and writes, address/cache state, spills, slot sharing, register and frame changes. |
| `hoist-init`, `sink-init`, `move-init`, `init-branch`, `sentinel-branch` | Definition position, dominance, initial value and lowering into a shared or separate successor change. A dead or foldable definition can disappear. | Optimized loop depth, dataflow, candidate membership, control order and frame. |
| `types`, `narrow`, `index-to-pointer`, `address`, `ranges` | Type class, signedness, narrowing, addressability or the identity of a scaled base/index. A load conversion can disappear if its consumer already narrows. | Opcode or operand width; weighted reference count; global bit eligibility; register masks and score; home width/aliasing. |
| `commute`, `operand`, `operand-subexpression`, `operand-repeated-sites`, `drop-redundant-parens` | Parsed tree and operand roles. A spelling that preserves the preprocessed tree and lowering preserves both inputs. A catalogue label can include a changed parse or macro expansion. | Local selection and scheduling first; evaluation order can create a different anonymous sequence or register demand and reach beyond the expression. |
| `statements`, `updates`, `chain`, `split-chain`, `split-comma` | Evaluation and store order. A changed statement root can produce a different temporary even when the mathematical result agrees. | Local scheduling; changed CSE, aliasing, optimizable copies, or late scratch position. |
| `branch`, `invert`, `duplicate-branch`, `share-branch`, `loops`, `for-empty-to-while`, `loop-guard-to-header`, `loop-header-to-guard` | CFG shape, fallthrough, optimized depth, latch placement, dominance and duplicated uses. Some loop spellings normalize to one CFG. | Branch sense/order and size; selector/test lowering; changed conflict sets and weights. The guard-to-header direction had no measured receipt in the sampled catalogue. |
| `switch-arms`, `if-chain-to-switch`, `switch-to-if-chain` | Switch density, width, labels, explicit breaks and lowered body order. | Dispatcher, table extent and targets, block order, branch encodings, shared suffix reachability. |
| Prototype, signature, extern declaration, typedef, macro and include edits | Parse, preprocessing, promotion, exact type and caller register/stack interface; same-width types may differ in language rank. Declaration changes can also change global ownership and layout. | Callee, caller and inline expansions; meaningful width/ABI changes can reach other publics without any function-body edit. Exact type spelling or equivalent promotion is a useful negative control. |

**PROVEN, source symbols and creation.** Temp masters receive IDs at `47cc1–47ccd`. Class-2 nodes are prepended at `4814a–48152` and aliases can share master IDs. In the controlled declaration run `alpha, beta, gamma`, observed identities are alpha t6, beta t5, gamma t4. Changing declaration order assigns different IDs. Changing the order of first assignments keeps those named IDs and removes one anonymous survivor. Reordering the declarations of `big` and `small` exchanges their IDs in an inline expansion. This establishes reverse declaration traversal on the tested declaration groups and dependence on evaluation order for generated values. Full function-wide anonymous birth order also depends on optimization and backend expansion. A recorded ID without stage provenance is insufficient to infer the original lexical position. Evidence is in `build/workers/varstruct/REPORT2.md` and `REPORT3.md`.

**PROVEN, normalizing optimizer stages.** The 9.5 reducing pass at `3b6e2` changes surviving optimized operations in DOS-correlated controls. Loop-invariant and induction stages are observed at `42746` and `427bd`. Repeated expressions, narrowing and branch syntax can affect subsequent optimization. Exact alias kills, constant hash rules and profitability thresholds remain hypotheses when inferred from the descendant source alone. `docs/CG_SOURCE.md` gives the observations and the boundaries of those inferences.

**PROVEN, rough sort and bit allocation.** Rough sort at `3cef6` receives the current linked list. Comparator `3ce14` distinguishes ordinary and constant-cache entries, then conflict presence, then unsigned weighted savings for two conflicts. The no-conflict order compares signed IDs. A tied conflict comparator does not itself compare IDs. Surviving operands/results and optimized loop depth determine reference weighting. GAME’s observed weights start 1, 20, 400, 8,000. The class-2 list runs before class 1, with one four-word bit set shared by both. A cross-block candidate needs a surviving eligible master and conflict, with the relevant exclusions checked at `3cf06–3d072`. Aliases resolve to the master. Only an edit that changes identity/survival, cross-block use/definition, preforced/use-address status or applicable type/use constraints can change eligibility at this boundary. A weight, order or competing-record change can change which eligible candidates get the initial bits while preserving the eligible set. Deferred temps can receive bits in later batches. Source references by themselves establish neither optimized weight nor first-batch assignment. Evidence is in `build/workers/bits/REPORT.md` and `docs/CG_SOURCE.md`.

**PROVEN, colouring ties.** At `538a8` the compiler computes a new conflict cost from the expanded operation mix. The constant adjustment at `538c5` can raise ordinary positive savings. The unsigned conflict comparator at `53951` preserves ties for the gap sorter to resolve from the full input sequence. Even a third record can shift two comparator-equal rows. Leaf selection at `53061–5308c` keeps the earlier eligible register at equal score unless only the challenger is already used. `530da` applies cost. A source edit can change the conflict’s visit position, register eligibility/interference, leaf score, previous-use state or final cost. These are separate kinds of tie. A changed local identifier spelling does not supply a comparator or register-leaf input in the traced path. The replay reproduced 1,785 pre-cost winners and all outcomes when the 22 observed vetoes were supplied. No inverse from desired register to original source is established.

**PROVEN, stack homes.** The pre-home input includes eligible and ineligible rows. `4d5bc` orders flag 0200h first, then ascending raw width, then the alias offset for the same ID. The gap sorter can reorder ties. At `4d595`, aliases, previously assigned masters, and masters without usage bit 80h are skipped for reservation. `4dcc2` chooses reusable slots by capacity and nonoverlapping intervals, while new reservations round to four bytes. Existing parameter and pushed homes and final prologue bias also matter. To change the outcome, change an input list member/order, a comparator or eligibility bit, a lifetime/sharing constraint, a seed home or frame coordinate. Merely swapping two declarations will reach only the subset of pre-home state changed by that source edit. The observed sort reproduced 200/200 rough sorts and every old suffix, while register allocation prepended 3,238 later rows and changed flags and aliases. Whole home input from rough sort alone was correct in 7/113 functions. With actual pre-home state, home replay matched 113/113. See `build/workers/varstruct/REPORT2.md` and `REPORT3.md`.

**PROVEN, late allocation, scheduling and emission.** Scratch registers can be selected after global colouring. Watcom advances a per-width cyclic position on eligible operations. An earlier extra multiply moves the scratch result of a later floor load in `moveexplosions` with the same immediate inputs and exclusions at the latter site. Conversely in `drawmaskwall` the ESI exclusion is already present when the later scheduler reverses the quotient copy and column load. Branch widths react to intervening sizes, tables carry label fixups, and shared tails can be referenced from neighbouring publics. Compiler facts about CFG/enregister/scheduling and exact normalized OMF block counts are diagnostics. Original fixup targets and complete extents require `match.py`.

## Traced before/after discriminators

| Horizon | Edit and outcome | Earliest observed state difference or bound |
| --- | --- | --- |
| Local expression | `ifhitbyweapon` equality operand order, standalone unchanged; five caller blocks differ in `moveactors` | Operand roles in ten caller IR temp-reference lists differ. All 379 first-pass weights/assignments, 251 deferrals, 1,589 logged choices and the 72-byte frame agree. Some recorded choice masks or conflict flags differ. Transmitted by actual inline copies. |
| Same function, saturated | Swap `fz` and `lz` declarations in `processinput` | Crossed source identities and homes at −260 and −272. Initial demand 180, 128 assignments, 52 deferrals and reservation 272 agree. The earliest observed source change is declaration order. Equal aggregate first-pass counts do not establish identical upstream rows. |
| Same function, unsaturated | Stage the CLUB Y argument in `displayweapon` | Earliest captured temp rows and first-batch membership change at the same count of 49. One frame master is added while the 96-byte reservation holds. Homes of `gs`, `snum`, `looking_arc` and `pistol_x` move. The precise optimizer insertion point is unresolved. |
| Same function, saturated, long range | Cache three `tilesizx[tilenum]` reads in `drawsprite` | Raising 175 to 176 eligible values changes bit 127 from xs to y2. Two distant equal-savings colour orders reverse. Some tied values retain their initial bits. The experiment shows linked input and selection effects without identifying the cutoff as the sole cause of the distant reversals. |
| Same function, late | Stage one expression in `moveexplosions` | An earlier eligible multiply moves the scratch-list position. The later floor access has the same operand and exclusion mask but gets a different register. |
| Other public, mechanical | Stage the `waloff` read in ENGINE `copytilepiece` | DOS independently confirms all 45 changed branch operands across 32 other publics reference the same targets at the same target-local offsets. Their displacement alone moves. |

These witnesses cover useful mechanisms and horizons. They were selected to distinguish mechanisms and do not estimate their population shares. Earlier observed change means the first available checkpoint with a relevant difference. It can follow an unobserved front-end or optimization change.

## Reliable skips and empirical exceptions

- **PROVEN for allocation inputs on the observed path.** A capture-free alpha rename keeps the same binding and lifetime, and names do not enter the rough, conflict or home comparisons. Internal symbols can still appear in debug output. The SECTOR full-unit rename preserved all 18 function extents; four additional rename pairs and two formal-rename pairs preserved material OMF in the context fixtures. Macro capture, changed labels/public symbols and token concatenation are distinct edits.
- **PROVEN condition, empirical controls.** Inputs with identical preprocessed semantic tokens, symbol resolution, compiler flags and backend state have the same code-generation inputs. This condition has limits involving `__LINE__`, file-sensitive macros, dependency order, literal-pool residue and debug records. Two whitespace/comment interventions and a macro-parenthesis fixture preserve material OMF in both tested profiles. All 18 replayed, material-changing `drop-redundant-parens` examples change the expression's precedence or join a token. For example `(x2-x1)*(-y1)` becomes `x2-x1*(-y1)`, and `return(deletespritesect(spritenum))` becomes a call to `returndeletespritesect`. Those provide no evidence of a backend sensitivity to genuinely redundant parentheses. Verify the preprocessed token boundaries and tree before applying this class. Full examples are in `build/workers/profile/parentheses-audit.json`.
- **EMPIRICAL.** The reach header screen has 187 successful old-style prototype edits with unchanged public projections and one compile rejection. Six fixture pairs with unchanged effective argument lowering also keep code unchanged. A formal or return-width change, different default promotions, ABI qualifiers, and a visible prototype changing call argument order remain real levers. Existing ACTORS typed-prototype controls affect specific callers. Material object effects can exist even when all public projections stay fixed.
- **EMPIRICAL.** Independent extern and tentative declaration order preserved material objects in four fixture pairs. Definition-order changes moved whole-object/public placement in both fixture profiles. The authenticated lab observed no unrelated function-body dependence after accounting for shared tails, tables, literals and inlining. Include order can be inert with independent headers and changes code when the first header chooses the controlling macro or packing state. Both outcomes occur in the fixture. Function-to-macro substitution changed emitted caller code in all four fixture pairs. Do not count mere helper declaration or include movement as an allocator effect until its expanded inputs differ.
- **EMPIRICAL context recovery.** The sibling context study restored 10/12 DOS controls planted by one compiling declaration change. All 12 selected plants changed a global type. It also found 24 DOS candidates whose target matched while a protected public regressed. Those selected controls establish that shared type context can be both reparable and hazardous. They do not supply an unconditional global-type edit effect rate. See `build/workers/msearch/REPORT3.md`.
- **HYPOTHESIS bounded by data.** A plateau of one-block operand edits or even a class with a 99% quiet rate establishes poor expected return on blind trials. It cannot exclude a site that changes one decisive instruction. Conversely a high-impact class offers reach and may overwhelm matching blocks; its return on a small residue depends on a direct compiler witness.

The largest remaining uncertainty is inversion. Identical code can arise from different C identities, lifetimes and optimizer candidates. A register tie or stack permutation specifies an emitted consequence, while several upstream paths can produce it. This profile supports ruling out invisible changes and ranking interventions. It does not recover the hidden original candidate set, shared inline spelling or allocation state from the machine code.
