# LameDuke whole-program behaviour

**The rebuilt executable runs and accepts input. Whole-program equivalence remains unproven.** Both programs start all 29 shipped version-5 maps, reject the two version-4 boards, and produce a reproducible difference in laser-dot coordinates on a shipped demo. Six configurations of two networked peers completed login. None advanced a multiplayer simulation step. The results below are whole-executable observations, separate from the project's STRICT verifier and the [function-level audit](../semaudit/AUDIT.md).

The current build and original jointly executed 29,981 valid recorded inputs across 48 unique recordings (8 shipped and 40 newly made in the original). At every common return, the normalized player records, sectors, script, ENGINE RNG, random stash and simulation clock agreed. Nine other state groups had differences. Of the sprite bytes that became or remained unequal **and changed during a call**, all 2,419 belonged to the position or size of tile 214, the laser sight. The original executed 8,958 of 20,004 modeled block entries (44.78%). [Final independent checks](delivery-check.json) · [Simultaneous observations](current/dual-diff) · [Sprite-byte accounting](current/dual-sprite-phases.json)

## Reproduce the build

From the repository root, with the registered historical installations in place, run:

```powershell
python -B build/workers/exeval/build_exe.py --current
```

The worker wrapper builds every registered source translation unit through the pinned compiler or assembler and links them with Watcom 9.5 WLINK. The 36 source-built objects, 49 stock vendor members and 141 stock runtime members appear individually in the manifest. Vendor and runtime members are the project's documented library inputs. The ordinary link must finish with zero unresolved symbols. The wrapper independently verifies each reconstructed object and derives all 666 placements from the WLINK map. The assembler, compilers, link directive, historical libraries, project sources, headers, flags and every individual linker input have SHA-256 receipts. [Build wrapper](build_exe.py) · [Baseline manifest](run/inputs.json) · [WLINK log](run/strict.log) · [Baseline image comparison](run/comparison.json) · [Baseline placements](run/placements.json)

To play the current build interactively with the tested AdLib setup, run the command below. The window accepts normal game input and saves to a persistent private DOS overlay. Omitting the audio option selects the muted replay setup. Existing save files are retained in that launcher overlay. [Launcher](play_interactive.py) · [Launcher smoke and two native screenshots](current/playable/smoke-game/check.json)

```powershell
python -B build/workers/exeval/play_interactive.py --map L1 --adlib
```

The reference is the 685,121-byte `assets/D3D.EXE`, SHA-256 `698979d97f0f2a16ffdea20ff0059fe49ef9720a7c8933a61601356ca0462701`. The first build used revision `91d52ae46d6f8792b522951b9ae6b76778074cc6`; its 685,121-byte EXE has SHA-256 `db397d7755459c293a1db3d55b821aa534dd05c2597eba57752bd594abfa138b`. The MZ header and stub match exactly. The first file difference is at offset 10,452. LE object 1 grows from 443,461 to 443,653 bytes. Object 2 shrinks from 1,874,384 to 1,874,336 bytes. Of 44,097 file-backed data bytes, 43,961 agree at the same offsets. Of 666 mapped function starts, 27 stay at their original address. The displacement spans −232 to +348 bytes. Object verification gives 619 STRICT, 14 CODE_BYTES_MATCH and 33 NEAR_MATCH. The request's 34 tracked functions include `neton`, which is already STRICT in this snapshot. [Executable](run/d/game.exe) · [WLINK map](run/d/game.map)

The later canonical image has SHA-256 `8623e139137a1a5db2b6537db406be5d1066b2bb72b0174c508f6b2d497f086d`. Relative to the first build, only GAME.OBJ changed among the 226 link inputs. All 666 placements and function verification statuses stayed the same. All 3,106 changed object-1 bytes lie in `dobonus`, including code shifted within that function. The initialized object-2 bytes are identical between the builds. [Current executable](current/run/d/game.exe) · [Linked-image differences](current/image-change.json)

## What a compared step measures

The emulator mounts private, hashed copies of the original game data read-only, then mounts a separate DOS write overlay for each session. Source, original executable and original maps are never instrumented. Ordinary play uses the pinned observation DOSBox-X with normal CPU core and fixed 30,000 cycles. The principal fixture disables music and sound effects in its private SETUP.DAT. Separate runs exercise AdLib and Sound Blaster setup. Guest settings, arguments, input actions, executed emulator hash and output file hashes are recorded per run. [Guest runner](guest.py) · [Sample input receipt](paired/2/original/inputs.json)

The extended DOSBox-X logs executed instruction addresses in selector 0150 and losslessly stores the entire second LE object after each call from the attract loop to `domovethings`. This includes initialized data, static BSS and stack. Replaying at the entry to the same call provides a second checkpoint. The harness independently resolves the call in each executable, uses ESI as the zero-based input index, and verifies all five input streams against the recording. This handles zero-duration inputs. Six complete data-object dumps from stock v3 independently matched the decoded baseline snapshots, three from each executable. Two original/original controls repeated all 213 steps of demo 2 and the first 385 of demo 6 with zero raw differences across the named extents. [Observer source](observer.inc) · [Observer pins](observer/identity.json) · [Original control](control/original/check.json) · [Rebuilt control](control/rebuilt/check.json) · [Repeat controls](repeat-diff)

The semantic comparison covers 92 named extents totalling 708,352 bytes. These include all 17 player records, 4,096 sprites and their lists, 1,024 sectors, 8,192 walls, 4,096 five-word actor records, script and animation storage, inputs, ENGINE RNG, game random stash, Watcom libc RNG, simulation clock, wall clock and renderer clock. Raw bytes remain in the step archives. Song, script and animation pointers are compared using their corresponding bound storage; mixed script/actor words also use a range check. Differing addresses in raw data remain visible independently of this normalization. Heap allocations outside object 2, video/audio device state, unnamed object-2 storage and every possible pointer interpretation have no full semantic comparison. [Field definitions and comparator](compare_state.py) · [Step archives](paired) · [Per-step differences](diff)

The final observer writes both an entry and a return delta chain from the same invocation of the current game or the reference. Original and rebuilt test sessions use one-character role names and equal-length mount paths. An independent pinned-v3 run reproduced all twelve full-object checks (three inputs × two checkpoints × two programs) at the same valid cursor. [Current observer receipt](observer-dual/identity.json) · [Original stock checks](current/ctrl/2/o/check.json) · [Rebuilt stock checks](current/ctrl/2/r/check.json) · [Dual capture driver](dual.py)

The playback loop decrements the on-disk count and checks its bound outside the inner clock catch-up loop. Some sessions stop before the final on-disk record; the two programs occasionally consume different counts. Every compared step below uses a valid recorded input in both programs. Neither padding nor extrapolated state is counted. Evidence includes the actual step counts and second-slot probes when reached. [Loop source](../../../src/game/game.c) · [Earlier loop and tail investigation](../linkrun/FOLLOWUP_REPORT.md)

## Maps, live controls and network

The independent duplicate build produced the same 226 linker-input hashes and the same complete executable SHA-256. The current GAME object preserved 38/49 STRICT functions (25,036 bytes); PLAYER preserved 5/8 (3,724 bytes). All unit statuses match the first build. [Duplicate build receipt](rebuild/check.json) · [GAME verifier](current/game-match.txt) · [PLAYER verifier](current/player-match.txt)

All 31 supplied map files were tried in each executable. On each of the 29 successes the actual `loadboard` filename, starting coordinates from the file, player MODE_GAME, menu entry, and native screenshots were checked. WAR1 and WAR2 needed separate byte-identical copies under L1.MAP in guest overlays because the loader constructs episode-level names. Both executables print “Board not found.” for L9 and M8. Their headers say version 4; the loader accepts version 5. These two maps have no playable run or native recording on the reference. Each playable map has a recording made in the unmodified original. [Map fixtures and screenshots](maps) · [L6 held-quit recording](hold/original/L6/overlay) · [Input script](play.py) · [Original map census](map-features.json)

The nine extra routes used geometry from the shipped boards. On N4, use at 7.70 and 8.56 emulated seconds called both the channel-1 activator and master-switch routines. Subsequent firing called `checkhitswitch` with wall 144, the selected landmark. Several routes called warp-elevator, radius-damage or squish-check routines. A call to the squish predicate alone proves neither a kill nor a particular enemy death. Original player-state witnesses independently show all five selectable weapons and the remote detonator in kickback, water-sector tags 1 and 2, camera ownership, 2D/3D mode, and a nonzero squash tally in demos 0 and 7. The per-test feature file records the first cursor for each witnessed value. [Route recordings and hook dumps](routes) · [Observed features](observed-features.json)

| Current rebuild in L1 | Current rebuild's pause menu in L7 |
|---|---|
| ![L1 first-person view](current/maps/rebuilt/L1/capt0000.png) | ![L7 pause menu](current/maps/rebuilt/L7/capt0002.png) |

Of 82 corresponding native F12 capture ordinals from the original and current map-smoke runs, 58 were pixel-identical. The captures follow scheduled keypresses, so the other 24 may depict different render instants. Their sizes and pixel counts remain in the visual inventory. [Screenshot comparisons](screens.json)

In the non-debug L1 fixture, both programs entered the bonus screen, opened a menu, saved in slot 4, moved and restored the saved position, accepted and edited text, and displayed the high-score screen. The private USERDEFS overlay clears the shipped debug flag for this fixture. On unmodified L7 both games earned 2,000 points. After debug mode was toggled off, the player qualified at rank four. The name editor retained the previous chat text “hi”, accepted “joe”, and saved “hijoe” in the table. Both hit the standalone `strget` entry. These tests use real keyboard input because the DMO format omits local UI actions and playback clears the view-size input bits. [Save/load and menu samples](features/menus) · [High-score samples and persisted files](features/scores) · [Live save and input script](features.py)

Both games initialized AdLib, called `AL_NoteOn` and `AL_SetVoiceTimbre`, and reached gameplay in the alternative audio fixture. With the Sound Blaster setup at 6,000 cycles both ended setup with “Sound Blaster card not ready.” These are execution and initialization checks; audio output has no sample-by-sample comparison. [Audio settings and probes](audio_test.py) · [AdLib evidence](features/sound-3-30000) · [Sound Blaster evidence](features/sound-1-6000)

Serial null-modem and IPX each ran original/original, rebuilt/rebuilt and original/rebuilt. All twelve peers in the pinned-stock runs reported two players with complementary indices, hit send/receive and startup synchronization, and advanced their hardware-derived clock. Three independent samples per peer showed lockclock zero. An instrumented repeat hit the multiplayer mode test and skip branch on every peer. The path past the gate remained unexecuted. The loaded game has MODE_GAME alone, while the multiplayer dispatch in `main` additionally tests MODE_MENU; the ordinary in-game Escape handler is itself reached through simulated shared input. The standalone `sync` entry has no identified direct caller. These fixtures validate login and selected packet paths. They yield zero lockstep states and no result for multiplayer synchrony. [Network harness](network.py) · [Peer measurements](net) · [Branch probes](netcov)

## Reproduced divergences

At the render immediately before the bad ray, stock instruction-entry dumps established the call chain `main → displayrooms → drawmasks → drawsprite`. At entry to `displayrooms` the stacks differ by the 48-byte data-object displacement. Its original prologue reserves 20 bytes and the rebuild reserves 24. At entry to both child functions the displacement has grown to 52 bytes. Their own frame allocations match. The four extra bytes explain **which old values** land in the tracer outputs; separate code displacement explains the changed numeric return address. Earlier renderer reconstruction trials document the spilled inline sprite-loop cursor and the STRICT costs of proposed rewrites. No trial in those reports restores both the frame and the linked return address while keeping all existing matches. [Original frames](frames/original/frames.json) · [Rebuilt frames](frames/rebuilt/frames.json) · [Renderer allocation trials](../u-game/REPORT.md)

* **Laser sight.** Start the original and rebuilt with shipped MYDEMO_2 in slot 1. At cursor 63 the seven inputs to the inlined pistol tracer's ray are identical. Both calls return `hitsect = -1` and leave X/Y/Z unwritten. The subsequent EGS call receives `(-1,21,2245344,1178)` in the original and `(-1,170,-38,2246619)` in the baseline rebuild. The affected sprite is tile 214. The three prior original values came from a `drawsprite` register save, a return address within `drawsprite`, and `MVLINEASM1`. The rebuilt slots contain a different register save, the first register save and the relocated return address. Game code then adjusts and consumes the values at the EGS statement in `spawn_pistol_tracer`, inlined in `processinput`. This observable simulation divergence depends on the previous rendering stack. A no-hit guard or zero initialization would change the verified reference behavior. Recovering the upstream frame depths **and** linked return address is necessary for this reproducer. No source fix preserving the original residue has been demonstrated. [Ray and EGS arguments](tracer/proof.json) · [Original last stores](writers/original/origin.json) · [Rebuilt last stores](writers/rebuilt/origin.json) · [Source](../../../src/game/player.c)
* **Wall, camera and library RNG state.** On the original-generated L1 recording at cursor 82 the two programs left the preceding step with the same libc RNG. Between that return and the next simulation entry, the original ran two animation passes and the rebuild one. Watchpoints identify `animatewalls` writing the wall tile and animation accumulator, `animatecamsprite` writing actor state, and the libc generator advancing between steps. The RNG held constant across the simulation call itself in both programs. [Original writes](first-writes/L1/original/writers.json) · [Rebuilt writes](first-writes/L1/rebuilt/writers.json)
* **Sprite palette and HUD pulse.** At demo 1 cursor 397 the original wrote sprite palette byte 5 between steps from `scansector` and `drawmasks`; the rebuild made no such write within that interval. At demo 0 cursor 1274 the original called the HUD pulse update in `cameratext` once between steps and the rebuild twice. These are real state differences in rendering that survive the subsequent simulation return. [Palette watches](first-writes/1) · [HUD watches](first-writes/0)
* **Clocks and remaining differences.** The periodic timer advances while guest instructions execute. Different execution costs can change the render/step schedule at fixed emulated CPU speed. That explains the individually watched cases. The category of a byte and the phase where it changed cannot establish the instruction responsible for every later occurrence. Unattributed occurrences remain open. Moving pointers and differing rendering clocks remain visible in the raw records. No original nondeterminism was seen in the two controlled repeats. [Delta records](diff) · [Phase classification](phase)
* **Bonus-score source fix.** The independent function audit isolated the stack word used when no secret percentage had been assigned. Its full GAME unit and one-line type change restored all 26 counterexamples in 768 paired function replays and preserved existing strict matches. The registered source was updated during this investigation. Normal shipped single-player sector exits are tagged −1; prelevel also counts these as secrets under its low-15-bit mask. Every shipped v5 map with an exit has a positive initialized secret count. This limits that function-level counterexample's ordinary fresh-board reachability. Save data, script changes and other entry paths require separate reasoning. [Source candidate](../semaudit/candidates/dobonus/game.c) · [Minimal diff](../semaudit/candidates/dobonus/game.diff) · [DOS verifier](../semaudit/candidates/dobonus/verify.json) · [Shipped map evidence](shipped-paths.json)

One attribution control found that the length of a DOS MOUNT command can change guest timing. On three baseline L1 runs with the same image and recording, adding four syntactically redundant directory components to both mount paths moved the entry timestamp from 566.982567 to 566.990200 ms. At cursor 178 the guest clock differed by one tick. The two unchanged controls had identical named bytes on all 230 steps. Separate entry-only and return-only runs are therefore exploratory phase evidence. The current dual observer records both ends of the very same call in one execution and uses equal-length mount paths for the two images. [Path control](path-control) · [Control comparison](path-control/b.json) · [Simultaneous capture code](entries.inc)

The exploratory classification flagged five draw-clock bytes on demos 0 and 6. Independent simultaneous stock-v3 watchpoints saw no in-step writes at those cursors. On demo 5 cursor 1439, stock watches did establish a genuine in-step libc RNG update. All four original calls and all three rebuilt calls returned to `animatewalls`. A render routine can execute from inside a simulation call. Final phase counts use the simultaneous observer. [Outlier watchpoints](outliers) · [Sprite field decoder](sprite_phase.py)

## Coverage limits

The original execution bitmap records individual instruction starts, including startup, rendering and menu activity until the scheduled stop. Some sessions can enter the next attract slot after finishing the recording, so a session-level hit cannot always be assigned to the named map. The whole-program denominator uses recursive descent from known publics, probable function starts and LE code references. Function denominators use the project's blockdiff oracle extents; they may include alignment or table-adjacent bytes. These denominators answer different questions. Full coverage of a modeled function under these fixtures would still leave other inputs and values untested. [Block catalog](block-catalog.json) · [Every test and hit count](coverage.json) · [Every unobserved address and known incoming edges](unobserved.jsonl.gz)

The standalone bodies of `spawn_pistol_tracer`, `sync` and `lotsofglass` have no recovered direct-transfer or LE code-pointer references. Inline tracer logic demonstrably executes. Arbitrary computed transfers cannot be excluded by the static search. The only recovered call to `grouvline` is guarded by floorstat bit 1 (mask 2); none of the 29 playable map files sets it on any floor. Normal map loads and tested views therefore supply no slope fixture. For the remaining uncovered blocks the ledger distinguishes unobserved successor edges, blocks without an observed predecessor and extent leaders outside the recursive model. Feature-specific causes have been recorded only where evidence supports them. [Reference search](xrefs.json) · [Map flags](shipped-paths.json) · [Complementary function audit](../semaudit/AUDIT.md)

There is no exhaustive enemy-by-kind death and squish matrix. A camera view, weapon animation, warp-elevator call or master-switch invocation does not establish every outcome of that feature. Crane transport, slime attachment and the complete mirror/camera interaction matrix require further witnesses. Malformed scripts, device failures, absent direct callers and multiplayer simulation are also outside a positive equivalence claim.

The N2 route reached the crane's own sector for 13 steps and passed within 117 Build units, but the player was never carried. The O1 route remained at least 2,977 units from its intended mirror. The L2 route remained at least 26,755 units from its slime target. In contrast, the N5 recording spent all 191 compared steps in the targeted underwater sector. [Measured approaches by map and input cursor](route-witnesses.json)

The companion function audit also establishes a branch-local exclusion in `grouvline`. The signed positive-distance check on ESI at +0xab precedes the negative-distance targets at +0x333 and +0x3de without an intervening write to ESI. Those edges remain infeasible even when a caller supplies a slope. [Independent reachability argument](../semaudit/REPORT.md)

The original runtime CON compiler retained its label names and codes in the loaded image. Reading those labels from calibrated RAM and matching the fifth actor-state word of live sprite slots identifies the actual action selected for each sprite. Observed death actions include FEM_DEAD, TDYING_FRAMES/TDEAD, CAPT_DYING_FRAMES and JFDYING/JFLAYDEAD. BLOODFRAMES, EXPLOSION_FRAMES and RADIUS_FRAMES also occurred. The original MANDROID script has an empty body. DRONE1 removes itself in its death branch, so its hit action alone cannot certify that branch. The per-test file includes cursor, exact slot, status, action pointer and sprite extra for each first witness. [Actor witnesses](actor-states.json) · [Decoder](actor_states.py)

In the live item fixture on both programs, the first F4 changed holoduke from −1 to 0 and the second created sprite 158. The screen-size control changed the border from −4 to 4; Tab switched the view to 2D and then back to 3D. Each of the five inventory items has a positive original player-state witness across the recordings. [Live item samples](features/items) · [Recorded player fields](observed-features.json)

## Reproduction and complete results

[Commands and run order](REPRODUCE.md) · [Worker summary](REPORT.md) · [Experiment ledger](LEDGER.md)

<!-- measured -->
## Executable and comparison inventory

The later build at `d89d1deab7b9ea8e8f1aa00de42d4982cdab268d` has SHA-256 **`8623e139137a1a5db2b6537db406be5d1066b2bb72b0174c508f6b2d497f086d`**, 685,121 bytes, 0 undefined symbols and 666 mapped functions. The linker and per-function placement receipts are available for this exact binary. [Executable](current/run/d/game.exe) · [Manifest](current/run/inputs.json) · [Image comparison](current/run/comparison.json) · [Placements](current/run/placements.json)

The updated binary reran all 48 recordings against the original. In 0/48 recordings its complete post-step data-object stream was byte-identical to the earlier rebuild, including stack bytes. Its session-wide executed-PC bitmap matched the earlier rebuild in 48/48. Map startup, menu/high-score, item, audio and RR/mixed network runs have fresh receipts. [Raw stream comparisons](current/transfer.json) · [Current per-input comparisons](current/diff) · [Current map screenshots](current/maps/rebuilt) · [Current network runs](current/net)

Comparing the two rebuilt binaries directly on the 92 named extents, 32/48 recordings agreed at every common post-step after pointer normalization. The entry timestamp already differs before the game executes its first instruction in several cases. The measured mount-path control demonstrates one source of timing sensitivity. [Comparisons between rebuilt images](current/comparing-builds) · [Clock control](path-control/times.json)

| Fixture | Recordings | On disk | Both executed (baseline) | Both executed (later build) | Both executed (simultaneous entry/return) |
|---|---:|---:|---:|---:|---:|
| Shipped | 8 | 18,694 | 18,690 | 18,690 | 18,690 |
| Map recording | 29 | 7,311 | 7,284 | 7,284 | 7,284 |
| Landmark route | 9 | 3,659 | 3,652 | 3,652 | 3,652 |
| Additional live recording | 2 | 357 | 355 | 355 | 355 |
| All | 48 | 30,021 | 29,981 | 29,981 | 29,981 |

Every row below identifies a DMO file by the SHA-256 in its linked receipt. The two step counts are original/rebuilt. Field names are residual normalized differences. The current receipts independently record the same information for the later binary.

| Recording | Board and purpose | Original/baseline steps | On disk | Original/current, simultaneous | Differing fields on baseline |
|---|---|---:|---:|---:|---|
| [0](diff/0.json) | L1, shipped attract recording | 2064/2064 | 2064 | [2064/2064](current/dual-diff/0.json) | animwall, hittype, hudpulse, libc_rand_state, sprite, totalclock, totalclocklock, wall |
| [1](diff/1.json) | L6, shipped attract recording | 2959/2959 | 2959 | [2959/2959](current/dual-diff/1.json) | hittype, libc_rand_state, sprite, spritepal, totalclock, totalclocklock |
| [2](diff/2.json) | O4, shipped attract recording | 213/213 | 213 | [213/213](current/dual-diff/2.json) | sprite, totalclock, totalclocklock |
| [3](diff/3.json) | O1, shipped attract recording | 773/773 | 774 | [773/773](current/dual-diff/3.json) | totalclock, totalclocklock |
| [4](diff/4.json) | L6, shipped attract recording | 2217/2218 | 2218 | [2217/2218](current/dual-diff/4.json) | hittype, libc_rand_state, sprite, spritepal, totalclock, totalclocklock |
| [5](diff/5.json) | L5, shipped attract recording | 1648/1648 | 1649 | [1648/1648](current/dual-diff/5.json) | hittype, libc_rand_state, sprite, totalclock, totalclocklock, wall |
| [6](diff/6.json) | M7, shipped attract recording | 5267/5267 | 5267 | [5267/5267](current/dual-diff/6.json) | animwall, libc_rand_state, sprite, spritepal, totalclock, totalclocklock, wall |
| [7](diff/7.json) | L2, shipped attract recording | 3549/3549 | 3550 | [3549/3549](current/dual-diff/7.json) | hittype, libc_rand_state, sprite, totalclock, totalclocklock, wall |
| [L1.items](diff/L1.items.json) | L1, use all five inventory slots and change the view | 141/141 | 142 | [141/141](current/dual-diff/L1.items.json) | totalclock, totalclocklock |
| [L1](diff/L1.json) | L1, recorded map start, movement and controls | 230/230 | 231 | [230/230](current/dual-diff/L1.json) | animwall, hittype, libc_rand_state, totalclock, totalclocklock, wall |
| [L1.route](diff/L1.route.json) | L1, approach camera monitor | 440/440 | 441 | [440/440](current/dual-diff/L1.route.json) | animwall, hittype, libc_rand_state, totalclock, totalclocklock, wall |
| [L2](diff/L2.json) | L2, recorded map start, movement and controls | 211/211 | 212 | [211/211](current/dual-diff/L2.json) | libc_rand_state, totalclock, totalclocklock, wall |
| [L2.route](diff/L2.route.json) | L2, approach slime | 395/395 | 395 | [395/395](current/dual-diff/L2.route.json) | libc_rand_state, sprite, totalclock, totalclocklock, wall |
| [L3](diff/L3.json) | L3, recorded map start, movement and controls | 178/178 | 179 | [178/178](current/dual-diff/L3.json) | totalclock, totalclocklock |
| [L3.route](diff/L3.route.json) | L3, approach troop | 532/532 | 533 | [532/532](current/dual-diff/L3.route.json) | totalclock, totalclocklock |
| [L4](diff/L4.json) | L4, recorded map start, movement and controls | 196/196 | 197 | [196/196](current/dual-diff/L4.json) | totalclock, totalclocklock |
| [L5](diff/L5.json) | L5, recorded map start, movement and controls | 152/152 | 153 | [152/152](current/dual-diff/L5.json) | sprite, totalclock |
| [L6](diff/L6.json) | L6, short movement and quit | 34/34 | 35 | [34/34](current/dual-diff/L6.json) | None |
| [L7](diff/L7.json) | L7, recorded map start, movement and controls | 203/203 | 204 | [203/203](current/dual-diff/L7.json) | totalclock, totalclocklock |
| [L7.score](diff/L7.score.json) | L7, earn 2,000 points and enter rank four in live play | 214/214 | 215 | [214/214](current/dual-diff/L7.score.json) | totalclock, totalclocklock |
| [L8](diff/L8.json) | L8, recorded map start, movement and controls | 299/299 | 300 | [299/299](current/dual-diff/L8.json) | totalclock |
| [M1](diff/M1.json) | M1, recorded map start, movement and controls | 158/158 | 159 | [158/158](current/dual-diff/M1.json) | totalclock |
| [M2](diff/M2.json) | M2, recorded map start, movement and controls | 286/286 | 287 | [286/286](current/dual-diff/M2.json) | sprite, totalclock |
| [M3](diff/M3.json) | M3, recorded map start, movement and controls | 266/266 | 267 | [266/266](current/dual-diff/M3.json) | sprite, totalclock, totalclocklock |
| [M4](diff/M4.json) | M4, recorded map start, movement and controls | 204/204 | 205 | [204/204](current/dual-diff/M4.json) | totalclock |
| [M5](diff/M5.json) | M5, recorded map start, movement and controls | 235/235 | 236 | [235/235](current/dual-diff/M5.json) | totalclock, totalclocklock |
| [M6](diff/M6.json) | M6, recorded map start, movement and controls | 245/245 | 246 | [245/245](current/dual-diff/M6.json) | totalclock, totalclocklock, wall |
| [M6.route](diff/M6.route.json) | M6, approach master switch | 306/306 | 307 | [306/306](current/dual-diff/M6.route.json) | hittype, sprite, totalclock, totalclocklock, wall |
| [M7](diff/M7.json) | M7, recorded map start, movement and controls | 195/195 | 196 | [195/195](current/dual-diff/M7.json) | totalclock, totalclocklock |
| [N1](diff/N1.json) | N1, recorded map start, movement and controls | 285/285 | 286 | [285/285](current/dual-diff/N1.json) | sprite, totalclock |
| [N1.route](diff/N1.route.json) | N1, approach forcefield | 597/597 | 598 | [597/597](current/dual-diff/N1.route.json) | animwall, libc_rand_state, sprite, totalclock, totalclocklock, wall |
| [N2](diff/N2.json) | N2, recorded map start, movement and controls | 216/216 | 217 | [216/216](current/dual-diff/N2.json) | totalclock, totalclocklock |
| [N2.route](diff/N2.route.json) | N2, approach crane | 221/221 | 222 | [221/221](current/dual-diff/N2.route.json) | sprite, totalclock, totalclocklock |
| [N3](diff/N3.json) | N3, recorded map start, movement and controls | 202/202 | 203 | [202/202](current/dual-diff/N3.json) | sprite, totalclock, totalclocklock |
| [N4](diff/N4.json) | N4, recorded map start, movement and controls | 285/285 | 286 | [285/285](current/dual-diff/N4.json) | totalclock, totalclocklock |
| [N4.route](diff/N4.route.json) | N4, approach switch | 520/520 | 520 | [520/520](current/dual-diff/N4.route.json) | hittype, sprite, totalclock, totalclocklock |
| [N5](diff/N5.json) | N5, recorded map start, movement and controls | 221/221 | 222 | [221/221](current/dual-diff/N5.json) | sprite, totalclock |
| [N5.route](diff/N5.route.json) | N5, approach underwater | 191/191 | 192 | [191/191](current/dual-diff/N5.route.json) | animwall, libc_rand_state, spritepal, totalclock, totalclocklock, wall |
| [N6](diff/N6.json) | N6, recorded map start, movement and controls | 389/389 | 389 | [389/389](current/dual-diff/N6.json) | None |
| [N7](diff/N7.json) | N7, recorded map start, movement and controls | 235/235 | 236 | [235/235](current/dual-diff/N7.json) | totalclock |
| [N8](diff/N8.json) | N8, recorded map start, movement and controls | 421/421 | 422 | [421/421](current/dual-diff/N8.json) | totalclock |
| [O1](diff/O1.json) | O1, recorded map start, movement and controls | 210/210 | 211 | [210/210](current/dual-diff/O1.json) | totalclock, totalclocklock |
| [O1.route](diff/O1.route.json) | O1, approach mirror | 450/450 | 451 | [450/450](current/dual-diff/O1.route.json) | sprite, totalclock, totalclocklock |
| [O2](diff/O2.json) | O2, recorded map start, movement and controls | 357/357 | 358 | [357/357](current/dual-diff/O2.json) | totalclock, totalclocklock |
| [O3](diff/O3.json) | O3, recorded map start, movement and controls | 425/425 | 426 | [425/425](current/dual-diff/O3.json) | totalclock |
| [O4](diff/O4.json) | O4, recorded map start, movement and controls | 368/368 | 368 | [368/368](current/dual-diff/O4.json) | None |
| [WAR1](diff/WAR1.json) | WAR1 via L1 alias, recorded map start, movement and controls | 206/206 | 207 | [206/206](current/dual-diff/WAR1.json) | totalclock, totalclocklock |
| [WAR2](diff/WAR2.json) | WAR2 via L1 alias, recorded map start, movement and controls | 372/372 | 373 | [372/372](current/dual-diff/WAR2.json) | totalclock |

### Original player-state witnesses

| Witness | Observations | Tests with a positive witness |
|---|---|---|
| camera_owner | True | 0 |
| holoduke | True | L1.items |
| inventory_bar | True | L1.items, L1, L2, L3, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, WAR1, WAR2 |
| jetpack | True | 1, 4, L1.items, L1, L1.route, L2, L2.route, L3, L3.route, L5, L8, M1, M2, M3, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, WAR1, WAR2 |
| kickback_with_weapon | 1140, 1230, 191, 389, 563, 721 | 0, 1, 2, 3, 4, 5, 6, 7, L1.items, L1, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 |
| pause | True | N5 |
| scuba | True | L1.items, L1, L1.route, L2, L2.route, L3, L3.route, L4, L5, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N6, N7, N8, O1, O1.route, O2, O3, WAR1, WAR2 |
| shield | True | L1.items, L1, L2, L3, L4, L5, L7, L7.score, L8, M2, M3, M4, M5, M6, N1, N2, N3, N4, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 |
| squash | True | 0, 7 |
| steroids | True | L1.items, L1, L2, L3, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O3, O4, WAR1, WAR2 |
| view | 2, 3 | 0, 1, 2, 3, 4, 5, 6, 7, L1.items, L1, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 |
| water_lotag | 1, 2 | 1, 4, 6, M7, N5, N5.route |
| weapon | 1140, 1230, 191, 389, 563, 721 | 0, 1, 2, 3, 4, 5, 6, 7, L1.items, L1, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 |

### Original basic-block coverage

Original instructions at the public entry establish that a routine ran at least once in a session. They include startup and rendering. A positive entry hit cannot by itself prove a particular world-state change; inlined copies can run without reaching the public. [All feature entry hits by session](feature-entries.json)

| Feature routine | Original sessions reaching its standalone entry |
|---|---:|
| operateactivators | 101 |
| operatemasterswitches | 101 |
| operateforcefields | 2 |
| operatesectors | 114 |
| activatewarpelevators | 15 |
| checkhitswitch | 132 |
| checksectors | 137 |
| render_mirror | 0 |
| render_camera_tile | 2 |
| render_sprite_camera | 0 |
| cameratext | 2 |
| draw_water_distortion | 1 |
| hitradius | 43 |
| spawn_gib | 0 |
| spawn_blood | 0 |
| guts | 8 |
| ifsquished | 130 |
| moveexplosions | 137 |
| draw_pause_sign | 1 |
| cheatkeys | 137 |
| nonsharedkeys | 143 |
| saveplayer | 1 |
| loadplayer | 1 |
| dobonus | 1 |
| displayhighscores | 2 |
| strget | 1 |

**8,958/20,004 modeled block entries (44.78%)** were seen across 144 valid original-session bitmaps. This leaves 11,046 modeled whole-program entries unobserved. P denotes paired playback, L original live map smoke, R original landmark route, F original UI/audio fixtures and N an original network peer. Counts below are unions rather than sums. The exact screen, peer or replay identity for every hit is listed under the table. [Machine-readable coverage and missing addresses](coverage.json)

| Public function | Seen/total | Sessions reaching it | Result or coverage limit |
|---|---:|---:|---|
| scansector | 36/36 | 143 | All modeled entries seen. One inter-step palette write directly traced here on demo 1, cursor 397. |
| wallfront | 20/20 | 143 | Every modeled entry was seen. Other values, sequences and outputs remain possible. |
| grouvline | 0/89 | 0 | No shipped v5 board sets the required floor slope bit. |
| raytrace | 24/24 | 137 | Every modeled entry was seen. Other values, sequences and outputs remain possible. |
| AL_SetVoiceTimbre | 36/51 | 1 | AdLib note-on reached the routine. Remaining timbre/voice combinations are open. |
| parse | 172/267 | 137 | Shipped CON files exercise the parser. Alternative commands and error branches remain open. |
| execute | 119/301 | 137 | Script execution was observed; untested opcode, actor and predicate combinations remain. |
| neton | 10/13 | 3 | Both supported transports logged in. Other setup/error paths remain open; object status is STRICT. |
| sendpacket | 38/53 | 6 | Startup packet transfer observed. Active gameplay and transport-error paths remain open. |
| getpacket | 42/81 | 6 | Startup receives observed. Active gameplay and protocol/error cases remain open. |
| operatesectors | 204/475 | 114 | Debug doors and real switches were exercised. No exhaustive tagged-sector matrix. |
| operateactivators | 26/192 | 101 | N4 channel 1 was activated. Remaining sector/tag/state combinations are open. |
| cheatkeys | 215/330 | 137 | Map, inventory, weapon and debug inputs exercised. Complete branch attribution remains open. |
| checkhitswitch | 31/106 | 132 | N4 wall 144 was probed. Some switch textures, channels and resulting states remain open. |
| checksectors | 123/456 | 137 | Use and map specials reached. All interaction targets, distances and states are unproven. |
| spawn_pistol_tracer | 0/6 | 0 | No recovered reference to this address. The inlined no-hit case diverges in processinput. |
| displayweapon | 95/117 | 137 | All five weapon tiles and remote detonator had nonzero kickback. Frame combinations remain open. |
| processinput | 309/435 | 137 | The inlined laser-dot spawn differs on demo 2 cursor 63. See the stack write proof. |
| waitforeverybody | 28/97 | 143 | Two players reached the barrier; later in-game synchronization is untested. |
| sync | 0/128 | 0 | No recovered reference to this address. The live multiplayer game stopped before the inline dispatch. |
| operatefta | 3/29 | 96 | Quote display is gated by view/player state; missing branches have no complete trigger mapping. |
| strget | 26/66 | 1 | L7 qualifying score directly reached the name editor. Chat alone used an inline expansion. |
| displayrooms | 104/170 | 96 | Its 24-byte frame diverges from the original's 20 and displaces the traced renderer residue on demo 2. |
| main | 172/315 | 144 | Contains playback and the multiplayer mode gate. Handshake completed; live multiplayer ticks stayed zero. |
| dobonus | 26/161 | 1 | Entry screen exercised; semaudit's zero-secret counterexample and correction have separate scope. |
| update_menu_cursor | 16/22 | 40 | Keyboard menus exercised. Mouse and slider input combinations have incomplete coverage. |
| displayhighscores | 41/51 | 2 | Ordinary display and qualifying rank-four name entry exercised. Other table states remain. |
| lotsofglass | 0/10 | 0 | No recovered reference to the standalone address. |
| moveeffectors | 398/509 | 137 | Door and elevator machinery reached. Full combinations of effectors and phases remain open. |
| spawn | 48/284 | 134 | Shipped map populations and weapons create sprites. Complete tile/owner/skill combinations remain open. |
| prelevel | 315/386 | 143 | 29 shipped v5 boards loaded. Other sprite/sector tags and error paths need individual evidence. |
| moveactors | 306/537 | 137 | The tests lack a species-by-species actor movement and death matrix. |
| moveexplosions | 164/172 | 137 | Radius damage and weapon effects were observed. Unobserved state transitions remain open. |
| movestandables | 124/159 | 137 | Standables ran. The route targeting a crane did not establish player transport. |

### Tests reaching each tracked public

D denotes original sessions from the simultaneous-checkpoint comparison using equal-length mount paths.

* **scansector** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **wallfront** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **grouvline** — No original session reached the standalone public.

* **raytrace** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **AL_SetVoiceTimbre** — **F** sound-3-30000

* **parse** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **execute** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **neton** — **N** ipx/oo/client, ipx/oo/server, ipx/or/server

* **sendpacket** — **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server

* **getpacket** — **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server

* **operatesectors** — **D** 0, 2, 3, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** scores · **L** L3, L4, L6, L7, M1, M2, M3, M5, M7, N5, N6, N7, O1, O2, O3, O4, WAR1 · **P** 0, 2, 3, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, N2, N4, O1

* **operateactivators** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **L** N4, N7, O2, O4 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** N4

* **cheatkeys** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **checkhitswitch** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **checksectors** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **spawn_pistol_tracer** — No original session reached the standalone public.

* **displayweapon** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **processinput** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **waitforeverybody** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **sync** — No original session reached the standalone public.

* **operatefta** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2

* **strget** — **F** scores

* **displayrooms** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2

* **main** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-1-6000, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **dobonus** — **F** menus

* **update_menu_cursor** — **F** menus, scores · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **displayhighscores** — **F** menus, scores

* **lotsofglass** — No original session reached the standalone public.

* **moveeffectors** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **spawn** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **prelevel** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **N** ipx/oo/client, ipx/oo/server, ipx/or/server, serial/oo/client, serial/oo/server, serial/or/server · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **moveactors** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **moveexplosions** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

* **movestandables** — **D** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **F** menus, scores, sound-3-30000 · **L** L1, L2, L3, L4, L5, L6, L7, L8, M1, M2, M3, M4, M5, M6, M7, N1, N2, N3, N4, N5, N6, N7, N8, O1, O2, O3, O4, WAR1, WAR2 · **P** 0, 1, 2, 3, 4, 5, 6, 7, L1, L1.items, L1.route, L2, L2.route, L3, L3.route, L4, L5, L6, L7, L7.score, L8, M1, M2, M3, M4, M5, M6, M6.route, M7, N1, N1.route, N2, N2.route, N3, N4, N4.route, N5, N5.route, N6, N7, N8, O1, O1.route, O2, O3, O4, WAR1, WAR2 · **R** L1, L2, L3, M6, N1, N2, N4, N5, O1

### When differences appeared

48 recordings have input-validated entry and return checkpoints from the same guest execution on each side, using the later canonical build. The table counts unequal byte occurrences, so persistent bytes appear on more than one step. “Created” means the two values agreed at the beginning of the interval. “Changed” means at least one of a previously unequal pair changed. “Carried” means the same unequal pair survived from the preceding return through entry and return. The run-length records preserve the class of each differing byte. [Phase decoder](phase.py) · [Machine-readable phase records](current/dual-phase)

| Extent | Carried | Initial | Between created | Between changed | In-step created | In-step changed |
|---|---:|---:|---:|---:|---:|---:|
| animwall | 482 | 0 | 846 | 260 | 0 | 0 |
| hittype | 1,809 | 0 | 951 | 640 | 0 | 0 |
| hudpulse | 1,548 | 0 | 8 | 5 | 0 | 0 |
| libc_rand_state | 5,090 | 0 | 2,931 | 6,620 | 0 | 4 |
| sprite | 9,666 | 0 | 778 | 169 | 1,104 | 1,315 |
| spritepal | 995 | 0 | 501 | 15 | 0 | 0 |
| totalclock | 84 | 0 | 65 | 473 | 1,899 | 7,355 |
| totalclocklock | 2,583 | 0 | 1,360 | 6,247 | 0 | 0 |
| wall | 36,595 | 0 | 28,925 | 57,830 | 0 | 0 |

The following sprite fields account for every unequal sprite byte created or changed during the simulation calls, tabulated by the two post-step tile numbers. Coordinates and repeat values are byte occurrences. [Per-test slot and field evidence](current/dual-sprite-phases.json)

| Original tile | Rebuilt tile | Slot status | Field | Byte occurrences |
|---:|---:|---|---|---:|
| 214 | 214 | listed | x | 394 |
| 214 | 214 | listed | xrepeat | 19 |
| 214 | 214 | listed | y | 957 |
| 214 | 214 | listed | yrepeat | 19 |
| 214 | 214 | listed | z | 1,030 |
