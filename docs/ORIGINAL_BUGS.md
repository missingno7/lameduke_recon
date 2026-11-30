# Original bugs and layout-dependent behaviour of LameDuke (preserve; do not fix)

The original program has undefined C whose result depends on the stack frame, the register contents or the order of
globals in the data object. A matching reconstruction must reproduce these, not repair them: no added
initialisation, guard or clamp. This list combines our behavioural audit (docs/BEHAVIOUR.md, docs/BEHAVIOUR_OPEN.md,
docs/BEHAVIOUR_EXE.md) with the review by the native port LameDuke32 (2026-11-29/30, its
docs/lameduke/RECON_FEEDBACK.md, UNDEFINED_BEHAVIOR.md and STACK_COMPAT.md; that project never writes here).
"Fixed by" says what in the reconstruction pins the behaviour.

## Reads of stack words that were never written (frame-dependent)

| Where | What happens | Fixed by | State here |
|---|---|---|---|
| dobonus (`pct`) | On a level with no secret rooms the percentage is read unset and can change the score | the stack word `pct` occupies | Reproduced: `short pct` (regression: 321 audit cases) |
| processinput, crane path | `on_crane >= 0` jumps past `xvect = yvect = 0`; clipmove gets a stale stack word as X and the incoming ECX as Y | xvect's stack home; the caller's ECX | Reproduced on all captured states (10,572 / 10,572, incl. the N2 crane recordings). An exact-size variant that moved the home was reverted (bcdd211) |
| shoot inlined in processinput, pistol ray that hits nothing | hitscan leaves hitwall and the hit coordinates unwritten; `sprite[EGS(...)].yvel = hitwall` and the laser-sight position use stale words (original hitwall at entry-ESP-72; e.g. 128 = the `walldist` argument pushed by moveexplosions' movesprite call on L3 cursor 71) | processinput's frame layout and the frames and return addresses of earlier calls | NOT reproduced: our hitwall home is entry-ESP-128. Needs the byte match of processinput; four reproducers in build/workers/exeval/f2/repros |
| spawn_pistol_tracer / shoot with `cursectnum == -1` | hitscan returns without assigning any output; hitsect is a stale word (a script pointer pushed by deletespritesect in the L2 witness), EGS then writes outside the sector lists | same as above | Same class; not reproducible without identical frames |

## Out-of-bounds accesses that depend on the order of globals

The original data object places these arrays back to back; `tools/exe/check_layout.py` verifies that the rebuilt
executable keeps every gap (it does: all four equal, the block as a whole is displaced by 40 bytes).

| Access | Aliases | Gap that fixes it |
|---|---|---|
| `sector[-1]` (getzrange, getcliplines and others after an invalid-sector ray) | last sprite record plus one byte | sector - sprite = 4096 x 38 |
| `sprite[-1].ang` (`ifp pfacingframes` with `ud.camerasprite == -1`) | `extra[4094].tag[0]` | sprite - extra = 4096 x 10 |
| `wall[-1]` (sliding door, sector lotag 9, when a door index stays -1; animateptr then moves it) | tail of sector 1023 | wall - sector = 1024 x 37 |
| `headspritesect[-1]` (sprite insertion/deletion with sector -1) | selector word of the saved keyboard vector `oldkeyhandler` | headspritesect - oldkeyhandler = 6 |

## Other original defects (all inside functions that are byte-identical)

| Where | Defect | Evidence |
|---|---|---|
| shoot -> checkhitceiling | PLAYER declares the function `long`, SECTOR defines it `char`; the caller tests all of EAX, and the callee's false return (`xor al,al`) leaves the upper bytes of `sect*37` - a false result is treated as true and setsprite is skipped (changes demo 6 from step 4,703) | `test eax,eax` after the call in STRICT shoot; STRICT checkhitceiling; src/game/player.h vs sector.h keep the two declarations on purpose |
| moveexplosions, arm/head piece | `(short)t[0] << 64`: the original instruction is `shl ecx,0x40`, which the 386 masks to a shift by 0 | oracle bytes `c1 e1 40`; kept in src/game/actors.c with a comment (the function is NEAR, the instruction matches) |
| moveweapons | `short distance` passed as `long *` to findplayer, which stores four bytes | STRICT moveweapons / findplayer; Watcom reserves four bytes for the short |
| draw_water_distortion | the source pixel is loaded before the run length is tested; a marker run longer than 63 keeps decrementing the pointer by 320 and can read before the frame buffer | STRICT draw_water_distortion (188 B) |
| parsecommand, `include` | `textptr = bootleg_cache_alloc(j); textptr[j] = 0;` - the terminator is written one byte past the allocation (and before the null test), so a nested include can overwrite its parent's terminator | STRICT parsecommand (5,476 B) and STRICT bootleg_cache_alloc (112 B): the original allocates exactly `j` bytes. The duplicate-definition warning seen by the port on a nested include was not replayed in DOS |

## What this means for the reconstruction

- Byte-identical functions reproduce their defects by construction. For the unmatched ones the defects above are
  hard regression checks: replay the captured original entry states (build/workers/audit-check-all/run_audit.py
  native) before integrating any change to an audited function.
- The frame-dependent cases are the only known behavioural differences between the rebuilt and the original
  executable; they end only with the byte match of processinput (and of the frames above it on the stack).
- Whole-program equality is therefore claimed only up to these documented stale-stack reads.
