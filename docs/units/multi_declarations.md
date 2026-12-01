# Declaration-position ledger

PROVEN for the candidate: all 55 named BSS objects, all six initialized
objects and the 50-byte RMI occupy their independent bound addresses. No
overlay is used. See [layout.json](../../build/workers/netsrc/layout.json), [layout.log](../../build/workers/netsrc/layout.log),
and the DOS [verifier receipt](../../build/workers/netsrc/match.log).

INFERRED for source history: the complete first-declaration order below is
one solution allowed by the independent address layout rule. It is not a
recovered December source listing. No BSS declaration's overall file position
is claimed to have been copied from surviving MULTI.C. The text column gives
only surviving declaration/name/group support; page placement is inferred in
every row. This distinguishes copied local group order from recovered file order.

The surviving text is
`external/x/advsys-kenbuild2000/_nested/SRC.ZIP/MULTI.C` (archive file date
2000-06-14; copyright 1993-1997), identical to the two held Duke checkout
copies. Its headers are stdio/stdlib/string/dos/i86 (lines 5-9); our existing
dos/i86/stdio/stdlib/string header order is retained and independently measured
to leave phase 10. The five standard-header phase fixture has a unique result
among all 22 possible phases. At integration (2026-12-01) the private header multi.h was folded into multi.c after the storage
declarations: Ken's MULTI.C has no header of its own, and no other unit included ours.

The layout rule in `docs/BSS_LAYOUT.md` predicts storage from size buckets,
reverse pages of 22 first declarations and name hash. This stream uses page
populations 12, 22, 22 and 6; initialized names and the external totalclock
consume slots without BSS. Page cuts are necessary: the four-byte bucket has
three hash descents, the eight-byte bucket cuts between compaddr and outbufindex,
and the short bucket cuts between connecthead and orig_rm_off. Hash collisions
constrain declaration order within a page. Arbitrary permutations within those
constraints are not historical facts. The prior multiown worker derived this
stream from November debug data; it is reused with current matched bodies.

The November KENGAME.EXE (listed 1994-11-09 in the held timestamps.txt)
independently assigns these objects to module 2, multi.c. Our fresh audit
re-decodes that debug table: all 55 BSS offsets, six initialized offsets and
static/public flags agree. BSS addresses differ from December by +0xa6830.
The November contribution is rounded to 3872 bytes; actual named storage plus
RMI is 3870 bytes, as in the candidate. This is a contribution-level placement
proof, not a claim that a full natural link already places every unit correctly.

## Every ordinary identifier in first-declaration order

Page numbers are relative to the measured phase, not original compiler
symbol-handle numbers. DATA ordering is also independently fixed by initialized
symbol addresses. All addresses below are December obj:offset coordinates.

| Identifier | Page | Storage / size | Original address | Position provenance | Surviving text support |
|---|---:|---|---|---|---|
| `syncbuf` | 0 | _BSS / 576 | `2:1bead4` | INFERRED: address/page/hash rule | MULTI.C:29 |
| `syncbufleng` | 0 | _BSS / 4 | `2:1beda4` | INFERRED: address/page/hash rule | MULTI.C:30 |
| `outbufindex` | 0 | _BSS / 256 | `2:1be5d4` | INFERRED: address/page/hash rule | MULTI.C:30 |
| `outcnt` | 0 | _BSS / 4 | `2:1bed94` | INFERRED: address/page/hash rule | MULTI.C:30 |
| `otherconnectnum` | 0 | _BSS / 4 | `2:1beda8` | INFERRED: address/page/hash rule | MULTI.C:31 |
| `damessleng` | 0 | _BSS / 4 | `2:1beda0` | INFERRED: address/page/hash rule | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `crctable` | 0 | _BSS / 1024 | `2:1be6d4` | INFERRED: address/page/hash rule | MULTI.C:32 |
| `inbuf` | 0 | _BSS / 4 | `2:1bed9c` | INFERRED: address/page/hash rule | MULTI.C:39 |
| `outbuf` | 0 | _BSS / 4 | `2:1bed98` | INFERRED: address/page/hash rule | MULTI.C:39 |
| `orig_pm_sel` | 0 | _BSS / 2 | `2:1bedbe` | INFERRED: address/page/hash rule | MULTI.C:37 |
| `orig_rm_seg` | 0 | _BSS / 2 | `2:1bedbc` | INFERRED: address/page/hash rule | MULTI.C:37 |
| `orig_rm_off` | 0 | _BSS / 2 | `2:1bedba` | INFERRED: address/page/hash rule | MULTI.C:37 |
| `numplayers` | 1 | _BSS / 2 | `2:1bedb4` | INFERRED: address/page/hash rule | MULTI.C:27 |
| `connecthead` | 1 | _BSS / 2 | `2:1bedb8` | INFERRED: address/page/hash rule | MULTI.C:28 |
| `comnum` | 1 | _BSS / 4 | `2:1bed8c` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comvect` | 1 | _BSS / 4 | `2:1bed58` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comspeed` | 1 | _BSS / 4 | `2:1bed60` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comtemp` | 1 | _BSS / 4 | `2:1bed80` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comi` | 1 | _BSS / 4 | `2:1bed70` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comescape` | 1 | _BSS / 4 | `2:1bed5c` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `comreset` | 1 | _BSS / 4 | `2:1bed7c` | INFERRED: address/page/hash rule | MULTI.C:35 |
| `orig_pm_off` | 1 | _BSS / 4 | `2:1bed54` | INFERRED: address/page/hash rule | MULTI.C:38 |
| `comerror` | 1 | _BSS / 4 | `2:1bed64` | INFERRED: address/page/hash rule | MULTI.C:39 |
| `incnt` | 1 | _BSS / 4 | `2:1bed6c` | INFERRED: address/page/hash rule | MULTI.C:39 |
| `comtype` | 1 | _BSS / 4 | `2:1bed68` | INFERRED: address/page/hash rule | MULTI.C:39 |
| `inbufplc` | 1 | _BSS / 4 | `2:1bed78` | INFERRED: address/page/hash rule | MULTI.C:41 |
| `inbufend` | 1 | _BSS / 4 | `2:1bed88` | INFERRED: address/page/hash rule | MULTI.C:41 |
| `outbufplc` | 1 | _BSS / 4 | `2:1bed74` | INFERRED: address/page/hash rule | MULTI.C:41 |
| `outbufend` | 1 | _BSS / 4 | `2:1bed84` | INFERRED: address/page/hash rule | MULTI.C:41 |
| `comport` | 1 | _BSS / 4 | `2:1bed90` | INFERRED: address/page/hash rule | MULTI.C:41 |
| `prevpacketlength` | 1 | _BSS / 2 | `2:1bedb6` | INFERRED: address/page/hash rule | November debug: omessleng; descriptive registry alias retained |
| `prevpacketindex` | 1 | _BSS / 2 | `2:1bedb2` | INFERRED: address/page/hash rule | November debug: oconnectindex; descriptive registry alias retained |
| `oldnethandler` | 1 | _BSS / 6 | `2:1bedac` | INFERRED: address/page/hash rule | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `totalclock` | 1 | external / 0 here | `2:1bce28` | INFERRED: external first-declaration slot | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `multioption` | 2 | _DATA / 1 | `2:02cf0` | INFERRED: DATA definition order + BSS slot constraints | MULTI.C:24 |
| `comrateoption` | 2 | _DATA / 1 | `2:02cf1` | INFERRED: DATA definition order + BSS slot constraints | MULTI.C:24 |
| `lastpacket2clock` | 2 | _DATA / 4 | `2:02cf2` | INFERRED: DATA definition order + BSS slot constraints | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `totalclockinreal` | 2 | _DATA / 4 | `2:02cf6` | INFERRED: DATA definition order + BSS slot constraints | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `rmbuffer` | 2 | _DATA / 384 | `2:02cfa` | INFERRED: DATA definition order + BSS slot constraints | MULTI.C:42 (static C-array representation; initializer has changed) |
| `myconnectindex` | 2 | _DATA / 2 | `2:02e7a` | INFERRED: DATA definition order + BSS slot constraints | MULTI.C:27 |
| `connectpoint2` | 2 | _BSS / 32 | `2:1be134` | INFERRED: address/page/hash rule | MULTI.C:28 |
| `compaddr` | 2 | _BSS / 192 | `2:1be514` | INFERRED: address/page/hash rule | MULTI.C:68 |
| `mycompaddr` | 2 | _BSS / 12 | `2:1bed48` | INFERRED: address/page/hash rule | MULTI.C:68 |
| `bridgeaddr` | 2 | _BSS / 96 | `2:1be4b4` | INFERRED: address/page/hash rule | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `netincnt` | 2 | _BSS / 16 | `2:1be124` | INFERRED: address/page/hash rule | MULTI.C:69 |
| `netoutcnt` | 2 | _BSS / 16 | `2:1be114` | INFERRED: address/page/hash rule | MULTI.C:69 |
| `prevpacket` | 2 | _BSS / 576 | `2:1bded4` | INFERRED: address/page/hash rule | November debug: omessout; descriptive registry alias retained |
| `username` | 2 | _BSS / 800 | `2:1be154` | INFERRED: address/page/hash rule | Binary/debug name and existing bound declaration; no group in later MULTI.C |
| `connectnum` | 2 | _BSS / 64 | `2:1be474` | INFERRED: address/page/hash rule | MULTI.C:75 |
| `rmoffset32` | 2 | _BSS / 4 | `2:1bed40` | INFERRED: address/page/hash rule | MULTI.C:75 |
| `rmsegment16` | 2 | _BSS / 4 | `2:1bed3c` | INFERRED: address/page/hash rule | MULTI.C:75 |
| `neti` | 2 | _BSS / 4 | `2:1bed30` | INFERRED: address/page/hash rule | MULTI.C:75 |
| `myconnectnum` | 2 | _BSS / 4 | `2:1bed44` | INFERRED: address/page/hash rule | MULTI.C:31 |
| `ecbget` | 2 | _BSS / 4 | `2:1bed38` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `ecbput` | 2 | _BSS / 4 | `2:1bed34` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `ipxin` | 2 | _BSS / 4 | `2:1bed2c` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `ipxout` | 3 | _BSS / 4 | `2:1bed1c` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `messout` | 3 | _BSS / 4 | `2:1bed18` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `messin` | 3 | _BSS / 4 | `2:1bed14` | INFERRED: address/page/hash rule | MULTI.C:76 |
| `tempinbuf` | 3 | _BSS / 4 | `2:1bed28` | INFERRED: address/page/hash rule | MULTI.C:77 |
| `tempoutbuf` | 3 | _BSS / 4 | `2:1bed24` | INFERRED: address/page/hash rule | MULTI.C:77 |
| `rmnethandler` | 3 | _BSS / 4 | `2:1bed20` | INFERRED: address/page/hash rule | MULTI.C:77 |

## RMI, linkage, and remaining declarations

RMI is a 50-byte `static struct rminfo` inside simulateint at `2:1bedc0`.
Its placement and block scope are INFERRED, supported by the final 50-byte
suffix, absence from November's public table, use solely by simulateint,
and all 12 exact interior LE targets. The later text has a file-scope RMI
(MULTI.C:117-121), so that scope is not copied. The type's member order
matches the historical text and the DOS/4GW call frame. A compiler-generated
private BSS symbol follows the ordinary file-scope buckets. It is not an
automatic stack object and not a fabricated aggregate used to force layout.

The two option bytes and four vector-save fields now have static linkage,
as November's debug static bits and later MULTI.C:24,37-38 attest. rmbuffer
was already static. Remaining objects retain their original public linkage.
No symbol binding changes are required. The three descriptive prevpacket*
names are retained for compatibility; they remain explicitly identified as
aliases for November's omessout, omessleng and oconnectindex. The historical
names are not needed to obtain any byte or address match.

The standard headers, genuine API declarations, struct tag/member declarations,
function prototypes and pragma declarations are otherwise copied from the
canonical candidate. Their position after the storage first-declaration stream
is INFERRED; it does not claim Ken used this API header arrangement. The struct
tag/member names and macro definitions consume no ordinary identifier slots.
No additional unused extern, typedef, padding object or dummy identifier was
introduced to steer the pages. Function definitions remain in canonical order,
with expressions unchanged. The only function-body addition is static RMI.

All 56 BSS definitions from multi_data.c move into multi.c: 55 remain at file
scope and RMI becomes block-scope static. Their oracle addresses do not move.
The six initialized definitions remain in multi.c in the same initialized
emission order. There is no multi_data.c or private implementation include in
the proposed candidate directory.
