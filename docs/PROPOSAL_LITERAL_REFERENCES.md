# PROPOSAL ONLY: exact literal objects as reference proofs

No change to `tools/` or `tests/` is included. Implementing this requires the user's authorization. This proposal changes the granularity of a reference proof; it must not turn a mismatching segment into VERIFIED or make padding disappear from executable reconstruction.

## Evidence and expected scope

The nine current Watcom 10.0 ASS CONST contributions are pure literal pools: 82 complete source strings, 2,128 bytes, 126 alignment bytes, no outgoing relocations. Every full string including its terminator equals the oracle. Of the 126 alignment bytes, 70 differ in the registered DOS builds. The fourteen exact-code functions have 86 unresolved references, all to these literal starts. There are no other unresolved obligations in those functions.

The current anonymous-segment rule (`match.py:462–466, 614–628, 636–641`) requires whole-segment byte equality. It cannot consume the object proof already available. By contrast, named public/registry references use their independent address bindings; their initializer contents are reported separately. The proposed path would demand both full literal contents and independently established object addresses.

`object_evidence.py` supplies a concrete, read-only demonstration, not an alternate verifier. It finds the complete source token for each literal and checks the full compiler-emitted object. It then searches the actual physical oracle data without incoming code relocations or padding, intersecting exact object occurrences at their compiled relative offsets. Every pool has one unique base. Seventy-two objects are individually unique and ten are repeated; no first-hit choice is used. All 86 original code relocations agree independently with those bases. The DMA pool is a known VERIFIED positive control. A deliberately wrong literal invalidates the independent placement; a generic error string is correctly recognized as ambiguous by itself.

Under the narrow rule below, these fourteen functions would be **eligible** for promotion after implementation, controls and a fresh gate: +3,084 function bytes (625 → 639 STRICT, 208,211 → 211,295 B). That is a predicted consequence, not a reported status. CONST remains MISMATCH and `verified_data` remains unchanged. This proposal does not solve any of the padding needed for an identical complete executable.

## Narrow acceptance conditions

1. **Authenticated source object extents.** Initially support only ordinary byte-string literal pools for the pinned compiler/profile, with no named initializer arrays, outgoing fixups or unexplained contents. Recover the active decoded literals from the actual preprocessed source/header stream; reconcile them with the actual OMF literal starts and source encounter/coalescing rules. Every object must have its **full compiled length**, including explicit NULs, bytes after an embedded NUL and the implicit terminator. A guessed “up to the next NUL” extent is insufficient. If metadata cannot prove the extent/coalescing, retain the existing whole-segment rule. The current 82 strings have simple full-token witnesses; the accounting's token scanner is not proposed as a general C preprocessor.
2. **Complete pool schema.** Account for every byte as one complete known literal or a compiler-attested inter-object alignment gap (0–3 bytes under this -ot profile, including the known packet-hole convention). Check the complete source/object size and final object end. Reject overlaps, invented suffix sharing, extra or missing literal starts, padding mislabeled over object bytes, hidden tables or unknown data. Do not infer a padding whitelist merely from which bytes fail comparison. The schema is compiler/source evidence, independent of oracle differences.
3. **Independent, unambiguous placement.** Place the pool through consistent pre-existing independent public/object bindings if such bindings exist. Otherwise require exactly one base from the conjunction of the **complete, exact objects at their compiled offsets** in the oracle's allowed physical data span. This search must not use the incoming fixup being certified, any code relocation from a NEAR function, padding values or an oracle-derived candidate rewrite. A repeated individual string alone is not an address proof. Do not mint a registry symbol from the site under test. Check all other independent anchors for agreement; conflicting anchors invalidate the proof. No inference chain from a pool placed only by its incoming references qualifies as independence here.
4. **Bytes and sites.** All bytes of all known objects must be equal at that single base, including full terminators. Require the literal pool to carry no candidate outgoing fixups and no oracle relocation sites in its entire extent (including gaps). This initial proposal intentionally excludes pointer arrays and self-referential initialized data; those need a separate design with independently verified targets and cycle handling. No masking of object bytes is permitted.
5. **Each incoming reference.** Initially accept only a reference to an attested **object start**, which covers all 86 current cases. Require an absolute OMF off32/off32l of width four, an oracle LE offset32 relocation at precisely that site, no overflow/wrap in base+addend, and exact agreement with the independently proven object address. Negative offsets, middle-of-object/suffix addresses, one-past references and padding addresses get no new proof. Leave existing named-symbol semantics unchanged.
6. **Keep proof scopes separate.** Store successful object proofs per current module/object hash and oracle identity, never by segment ordinal/name alone. Annotate references with a literal-object proof and evidence coordinates. Do not rewrite `segment_report`, add a segment padding mask, mark the full segment VERIFIED, increase verified_data by that segment's size, or alter function extents, bytes, code fixup sets, public bindings or boundary rules. All existing function checks remain necessary.

This keeps the standard “independent target address plus every byte of the referenced object.” It is narrower than arbitrarily accepting equal subranges. The source object boundary is essential: without it an incorrect longer object could masquerade as a correct prefix.

## Controls in the style of BssReferenceControls

These are required test specifications, not new tests in this worker's output. Assert both function/reference results and unchanged segment/data totals.

| Control | Required outcome |
|---|---|
| Full known-answer DMA pool | Existing STRICT and VERIFIED results unchanged; object proof agrees with established `2:01b18`. |
| Fresh PCFX_ErrorString | Five exact objects and references accepted; current 84-byte extent exact; pool still MISMATCH (six padding differences). |
| Fresh SS_DetectSoundSource and SS_Init | Three macro-defined `ss1`/`ss2`/`ss3` objects and `sst` object accepted using complete header tokens; no body edits. |
| All fourteen current cases | Every one of 86 eligible references verified, no other status changed; nine CONST pools still MISMATCH, verified_data still 10,630. |
| Change only an independently identified gap byte outside every object | Literal proofs unaffected; whole segment still MISMATCH. This is deliberate separation of proof scope, never whole-segment credit. |
| Change one referenced literal byte, its NUL, or its final character | No literal proof; exact code alone cannot become STRICT. |
| Change an unreferenced literal used as a placement anchor | Reject the pool proof; do not salvage a base from fewer objects after observing the mismatch. |
| Extend an object through additional explicit NULs/data, with a matching prefix | Verify the whole source object or reject; first-NUL truncation must not pass. |
| Embedded-NUL string with wrong bytes after the NUL | Reject; visible C-string prefix equality is insufficient. |
| Move an object start, hide bytes as padding, shorten pool/end or truncate final object | Reject schema/extent before address inference; cannot absorb padding or select a prefix. |
| Duplicate all pool objects at a second valid base in the oracle fixture | Ambiguous placement, no new proof. |
| Repeated generic literal without the independent joint layout | No new address proof; never select first hit. |
| Remove an independent binding where the binding is the sole anchor | No new proof; a reference must not certify its own address. |
| Conflicting independent publics/object anchors | Reject even if one alternative matches an incoming reference. |
| Consistently shift the supposed base while leaving incoming oracle targets fixed | Reject or report reference mismatch; agreeing-but-wrong anchors do not make code STRICT. |
| Target gap byte, interior suffix or one past object with an equal oracle target | No object proof, even when the numeric address is inside the segment. |
| Wrong OMF kind of width four (ptr16:16), self-relative form, wrong LE kind, missing/extra incoming site | Rejected by existing code proof plus the explicit off32 checks; no accidental BSS-like width-only acceptance. |
| Add a pool fixup, oracle fixup in object/gap, pointer initializer or unexplained nonliteral bytes | Narrow rule ineligible; use existing segment proof. |
| Outside physical data span, negative addend or wraparound | Reject; zero-filled virtual BSS is not a string-placement search domain. |
| Reuse another module's proof with the same SEGDEF ordinal/name | Reject; proof must be local to the current object bytes/source and oracle. |
| A class (b) genuine object-content difference | Never classified as padding or made STRICT by this rule. |
| Unbound function or unresolved terminal extent | Existing UNPLACED/CODE_BYTES_MATCH rule remains; data proof does not fix a function boundary. |

After controls: run the unchanged gate with fresh DOS builds, preserve every existing STRICT result, compare the complete before/after function/reference/segment reports, and explicitly report any unexpected promotion. The fourteen expected changes would be an authorized reference-proof extension, not new matching C and not reproduction of the 1994 padding.

## Alternatives and limits

A stricter policy could require a pre-existing public binding for each literal object. None of these anonymous CONST pools has such a public, so that policy would leave all fourteen blocked despite the independently unique content/layout evidence. The proposed unique-full-object conjunction mirrors the independent content-placement evidence already demanded for own data segments, at true source-object granularity. The user should decide that proof-boundary question explicitly.

Do not solve this by renaming strings into extern globals to use the named-symbol path: that changes source/data ownership to bypass the unresolved anonymous-segment proof. Do not substitute the byte-identical WW/SW library data for compiled source. The remaining full-segment/compiler-residue problem stays recorded separately.
