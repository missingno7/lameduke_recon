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
| [MENUES](examples/menu.json) | The helper trade and two inline contexts. Inspect the glyph advance, word order, byte formal and cursor-bound read in `probe`. Three alternatives on each axis. | 81 |
| [Masked wall](examples/wall.json) | The dead-`bot` control points to the second reciprocal. The April endpoint/copy and both dated comparison orders are available before matching. Five endpoint spellings times two comparisons. | 10 |
| [Screen sentinel](examples/fonts.json) | The shared-renderer trade shows that typing an all-ones comparison changes the font homes. The target has one such local comparison. | 10 |
| [Sprite projection](examples/rotate.json) | This uses the earlier six-byte `rot-focused/best0` layout and projection choices. It starts compilation at the actual parent. It conditions on the prior allocator work. Four layouts, three dimension choices, a two-way column, displacement and address choice, and three origin/product spellings. Several combinations intentionally test new uses without a supplying declaration and fail to compile. | 288 |
| [Network initialization](examples/net.json) | Three positive-bound clear loops, the donor's long counters and the signed low-word index/latch witness. Eight counter assignments times three coordinated form/cast patterns, plus the start. | 25 |

These inputs were written retrospectively. They measure the cost of exploring the stated hypothesis once somebody has localized it. The test on the frozen positive cases and the automatic historical run measure different questions. The larger five-axis neton ablation records the independent effects of width, ownership, control, subscript and latch in `evidence/net/scores.json`.

Use `--complete` to continue after the first protected solve. `alternatives` gives each level's sample count and best group score. It also counts comparisons with choice zero at identical settings of every other site, reporting improvements, ties and regressions. For the April wall endpoints, the two paired observations improve once and regress once, depending on the height comparison. The standalone best score pools those different contexts.

The complete-mode table covers all sampled, compilable NT alternatives. DOS verification continues until the first protected solve, or checks the best shortlisted near candidates when the target remains unresolved. A tied NT score alone provides no additional DOS certificate. Each confirmed source has its own `dos-N/match.txt`.

