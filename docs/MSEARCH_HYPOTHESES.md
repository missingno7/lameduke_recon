# Hypothesis spaces

A JSON document describes one historical translation unit. Functions may interact through normal inline compilation, shared tails or placement. Use `--source` to supply a complete pre-fix unit. The runner always compiles the whole unit for live executable experiments.

| Field | Meaning |
| --- | --- |
| `unit` | Registered translation unit in `config/units.json`. |
| `targets` | All named targets must satisfy the requested DOS result. They can differ from the functions edited by the sites. |
| `protect` | Additional publics that must verify STRICT. The runner also preserves the fresh DOS baseline and, on the current registered source, all registered STRICT publics. |
| `sites` | Ordered independent factors. Every factor includes choice zero, the original source. |
| `exhaustive_limit` | Products through this size enumerate in factor order. Default 4,096. Larger spaces use the Pareto walk. Either mode respects `--attempts`. |
| `minimum_blocks`, `max_extent` | Optional per-target positive-control goal for a historical NEAR improvement. With a block goal, each target must meet the block floor and its stated size cap. The default cap is the starting size. Without a block goal every target must verify STRICT. |
| `assumptions` | The input witness and the hypothesis. Record a dated donor or trace where available. |

A site has a unique `id`, an owning `function`, and one of these forms.

- `choices` is a list of named alternatives. Each has a `label` and an `edits` list of `{"old": "...", "new": "..."}` changes. All changes of one option apply together. Each anchor is literal C text inside the specified function. Use zero-based `occurrence` for a repeated string. Ambiguous or absent anchors fail at setup. JSON newlines match LF or CRLF. Overlapping sites are skipped. Compiler rejections appear in the event journal.
- `operator: "literal"` takes an integer `anchor`. The variants exercise suffixes, signed and unsigned casts, hexadecimal representation and, for minus one, the unsigned complement. This is a compiler-steering hypothesis.
- `operator: "order"` takes a comma-space `anchor` and matching `names`. It permutes those 1–7 declarators. Large declaration sets are better represented by a few trace-derived layouts in `choices`.
- `operator: "counter-and-uses"` uses the same family as automatic search. It tests ownership, storage, subscript/latch projections and control form together over short counters in a small family of array-clearing loops.
- `operator: "loop-grid"` independently enumerates counter assignments, `types`, subscript casts, test casts and `forms`. `loops` gives zero-based indices among the recognized positive-bound, zero-initialized array-clear loops in this function. `casts` is a list drawn from `["", "short", "int", "long"]`. Empty means native expression. Arrays and bounds in uppercase are syntactic candidates. Confirm their values and loop-entry semantics when reviewing a source gain.
- `operator: "materialize"` names a repeated `expression`. Supply a unique `before` statement anchor, a list of `reads` with an `anchor` containing the expression, and `locals`. A local with only `name` reuses an existing variable. A fresh one also takes `type` and `declare_before`. The complete use set is explicit so a reasoning agent can test one identity across several statements. The caller is responsible for placing the definition after the required inputs and before the consumers.
- Other operator names select the existing msearch edit family, e.g. `inline`, `stage`, `merge`, `reuse` or `move-declaration`. An optional `anchor` filters by an affected source span and `detail` filters the operator description. A simple inline/keep pair can therefore be combined with declaration-order or call-site staging axes.

An instance for local identity at the projection index follows.

```json
{
  "id": "common column",
  "function": "rotatesprite",
  "operator": "materialize",
  "expression": "x-windowx1",
  "before": "y1 = startumost",
  "reads": [
    {"anchor": "startumost[x-windowx1]"},
    {"anchor": "startdmost[x-windowx1]"}
  ],
  "locals": [
    {"name": "column", "type": "long", "declare_before": "long xsiz, ysiz;"}
  ]
}
```

### The five measured spaces

| Space | Prior knowledge supplied by the reasoning agent | Cartesian size including the start |
| --- | --- | ---: |
| [MENUES](../tools/msearch/examples/menu.json) | The helper trade and two inline contexts. Inspect the glyph advance, word order, byte formal and cursor-bound read in `probe`. The two named helper words have two positions, the other three axes have three levels each. | 54 |
| [Masked wall](../tools/msearch/examples/wall.json) | The dead-`bot` control points to the second reciprocal. The April endpoint/copy and both dated comparison orders are available before matching. Five endpoint spellings times two comparisons. | 10 |
| [Screen sentinel](../tools/msearch/examples/fonts.json) | The shared-renderer trade shows that typing an all-ones comparison changes the font homes. The target has one such local comparison. | 10 |
| [Sprite projection](../tools/msearch/examples/rotate.json) | This uses the earlier six-byte `rot-focused/best0` layout and projection choices. It starts compilation at the actual parent. It conditions on the prior allocator work. Four layouts, three dimension choices, a two-way column, displacement and address choice, and three origin/product spellings. Several combinations intentionally test new uses without a supplying declaration and fail to compile. | 288 |
| [Network initialization](../tools/msearch/examples/net.json) | Three positive-bound clear loops, the donor's long counters and the signed low-word index/latch witness. Eight counter assignments times three coordinated form/cast patterns, plus the start. | 25 |

These inputs were written retrospectively. They measure the cost of exploring the stated hypothesis once somebody has localized it. The test on the frozen positive cases and the automatic historical run measure different questions. The larger five-axis neton ablation records the independent effects of width, ownership, control, subscript and latch in `evidence/net/scores.json`.

Use `--complete` to continue after the first protected solve. `alternatives` gives each level's sample count and best group score. It also counts comparisons with choice zero at identical settings of every other site, reporting improvements, ties and regressions. For the April wall endpoints, the two paired observations improve once and regress once, depending on the height comparison. The standalone best score pools those different contexts.

The complete-mode table covers all sampled, compilable NT alternatives. DOS verification continues until the first protected solve, or checks the best shortlisted near candidates when the target remains unresolved. A tied NT score alone provides no additional DOS certificate. Each confirmed source has its own `dos-N/match.txt`.

## Coupled source decisions

Every site includes the original spelling as coordinate zero. All indices in a space refer to its exact input source. A protected success always goes through the registered whole-unit DOS verifier.

| Operator | Evidence to supply | Source quality |
| --- | --- | --- |
| `role-bindings` | Identify a value which crosses several C expressions. Provide named lists of candidate spellings under `parameters`, and anchored `regions` with an `old` and a replacement `template`. A `$name` in a template refers to one binding throughout the alternative. Optional `distinct` contains groups of roles that must differ. A region can specify `occurrence`. | Ordinary local naming can be NATURAL. Artificial short or byte aliases and assignments inside products are COMPILER_STEERED. An invented volatile access or byte-addressed structure walk is SYNTHETIC. |
| `value-schedule` | Provide one statement span in `anchor`, ordered `definitions` and final statement `sinks`. Each definition has a `name`, a pure `expression` (optional alternative `forms`) or a binary `op`, `left` and `right`. An entry in `owners` is an existing scalar name or JSON null for a single-use inline expression. Use `$name` for a defined value. Optional `swap` acts on commutative binary operators. Optional `modes` chooses `store` or `compound`. Optional `before` and `after` enclose the span, for example to declare new local owners. | Naming a genuine intermediate and using it once is ordinarily NATURAL. Recycling narrow and wide identities solely to steer allocation is COMPILER_STEERED. |
| `order-slots` | Supply an `anchor` covering complete uninitialized declarations and select `names` in their desired slot order. Other declarators retain their positions. The generator carries the entire type, pointer or array declarator with its identifier. Supply `orders` to test individual permutations. Without that list it permutes up to seven selected slots. | Consistent declaration order is NATURAL. A trace-only permutation selected to steer a tie is COMPILER_STEERED unless independently attested. |
| `tie-order` | Supply a declaration `anchor` and a `witness` object or JSON path relative to the space. The witness contains the SHA-256 of the full original translation unit under `source_sha256`, the `function` and a list of `ties`. Each tie supplies two `names`, `kind` equal to `equal home priority` or `equal register savings`, and nonempty `mismatch_pcs`. Record the native IDs, priorities and slots or paired savings when available. Each entry proposes a single swap. | Trace-driven order is COMPILER_STEERED. The named evidence comes from the worker. The runner checks the input hash, anchors and certificate shape. |
| `extent-pairs` | Experimental block-goal diagnostic. Supply measured single edits on this exact source as described below. Optional `limit` defaults to 24. | Inherits the component edits' quality. A predicted extent has no bearing on semantic equivalence. Report each component's provenance. |

The arithmetic scheduler checks role dependencies in definition order, forbids multiple consumers of an inline definition, and rejects a recycled owner if a later role read needs the previous value. Commutation and compound assignment require the arithmetic conversions and overflow behavior of the chosen C types to agree. The author must account for volatile accesses, aliasing, intervening changes to raw inputs and evaluation order. Use explicit `choices` for a side effect or a control-flow rewrite that needs an individual review. For the slot operator, select an unambiguous span of simple scalar, pointer or fixed-array declarations. Initializers, function pointers, attributes and expressions in array bounds are outside this grammar. Comments between declarations are preserved.

For example the receive-side [getpacket hypothesis](../tools/msearch/examples/getpacket.json) compares the low wire field and the length field. The `wire` role can live in `bits` or inline, `held` can preserve its byte projection, and the final local field can overwrite `bits` once the wire value has been captured. The upper comparison remains a separate site. The [wallfront hypothesis](../tools/msearch/examples/wallfront.json) couples the two direction definitions to their later consumers while varying four tied declaration slots independently.

An extent-pair witness has `target`, `source_sha256`, `base_extent`, `target_extent` and an `observations` array. Every observation contains a `label`, edit-owning `function`, measured target `extent`, matched `blocks`, differing `bytes`, nonempty residual block `footprint` and `edits`. Each edit supplies half-open Latin-1 absolute offsets `span: [begin,end]`, its exact `old` source and its `new` spelling. Keep line endings identical to the source used for measurement. Both signs must occur and the summed shifts must predict the target size. Compatible observations are ranked by their observed block and byte scores. The measured joint build establishes their actual size. For a block goal that depends on recovering a specific size, add a top-level `exact_extent` map from target name to byte count. A shorter candidate then fails this goal even when it gains a block. The ordinary `max_extent` field accepts smaller extents. An owner may be an inlined helper of the target. Use a separate site for each target witness.

### Replaying the overnight controls

Direct-parent spaces for [wallfront](../tools/msearch/examples/wallfront.json), [raytrace](../tools/msearch/examples/raytrace.json) and [getpacket](../tools/msearch/examples/getpacket.json) run on `99e5435^`. The measured [mixed array/scalar example](../tools/msearch/examples/grouvline-order.json) uses the archived grouvline 2,169-byte diagnostic input described in the worker report.

The [scansector](../tools/msearch/examples/scansector), [sendpacket](../tools/msearch/examples/sendpacket), [raytrace named pair](../tools/msearch/examples/raytrace-tie) and [checkhitswitch](../tools/msearch/examples/checkhitswitch) directories contain the pre-solve basis, terminal space and file hashes. The basis represents an intermediate which the reasoning worker had already compiled. Start from the parent of `99e5435` for ENGINE/MULTI, or the parent of `40e2b13` for SECTOR. Preserve the bytes of the Git blob on Windows. PowerShell's text redirection can transcode it. To inspect or reproduce a staged source, render the listed nonzero basis coordinates into an empty output directory. Run the terminal space on the resulting full C file. The published terminal spaces explicitly protect the original parent's verified functions.

```powershell
python -B tools/msearch/run.py tools/msearch/examples/scansector/basis.json --source parent/ENGINE.C --out stage --render 1
python -B tools/msearch/run.py tools/msearch/examples/scansector/space.json --source stage/ENGINE.C --out results --jobs 4
```

Scans, sender and the raytrace tie use basis coordinate `1`. The sector witness has two changed owners and uses `1,1`. Rendering performs no compile. To measure the first stage too, run its basis using `--complete` in a separate directory.

The [measured MAIN pair example](../tools/msearch/examples/main-extent/space.json) includes all 52 eligible archived observations and requires a DOS extent of 7,472 bytes. It runs on the GAME source identified by the SHA-256 in the adjacent witness file. A target row can gain blocks while positional byte differences increase. Both values are recorded in the result.
