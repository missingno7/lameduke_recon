# Whole-executable behavioural validation

## Follow-up on d57b9aa

Two fresh links of the current source produced `215c3bed1d2cccc6ea89f78dac9ad2bb8754be6b5aefb9e851f40e9d7e5ab590`. The accepted game suite contributed 48/48 controlled replays with 29,975 paired simulation returns. Across all 84 native recordings, 46,299 returns passed the input-cursor and render-schedule checks. The original executed 9,271/20,004 catalogued block leaders (46.35%). These results certify the recorded trajectories within the fields compared. They leave reachable branches, several enemy deaths and player-controlled network movement open.

## Build and reproduction

Install the worker's tools_proposed contents in tools/exe. From the repository root, run `python -B tools/exe/build_exe.py` and `python -B tools/exe/build_observer.py`. The release proposal includes the complete launcher, native recorder, state comparator, network observer and coverage catalog. [Commands and pinned dependencies](tools_proposed/README.md)

The first measured link used source revision 40e2b13. The independent package build recorded d57b9aae71678ba6c37fa9a2b4c4cbc6da7205aa. The original is `698979d97f0f2a16ffdea20ff0059fe49ef9720a7c8933a61601356ca0462701`. Both images occupy 685,121 bytes. The first file difference is at offset 0x28d4. Object 1 grows by 192 bytes and object 2 shrinks by 48. Of 666 publics, 27 occupy their original address. The verifier reports 620 STRICT, 14 CODE_BYTES_MATCH and 32 NEAR across 36 complete source-built units. WLINK reported zero unresolved symbols. The older 34-function coverage list is retained for comparison, including newly STRICT checkhitswitch. [Verified objects](package-check/run/verified-objects.json) · [Inputs](package-check/run/inputs.json) · [Placements](f2/run/placements.json) · [LE comparison](f2/run/comparison.json)

The original and candidate base mounts are read-only. Guest writes go to separate overlays. The shipped set contains 29 playable version-5 boards and two files with unsupported board versions, L9 and M8. All 29 boards are represented in the accepted DMO suite. Screenshots, menu transitions and the earlier full live board sweep are recorded in the [earlier certificate](follow1/pass1-BEHAVIOUR_EXE.md). The new interactive N2 launcher also passed its audio-enabled smoke test. [Launch evidence](f2/playable/smoke-game/check.json)

## Step comparison and differences

The original timer ISR runs under the emulator PIC. During attract playback the host releases timer IRQs at the end of a rendered frame until the simulation is due. Both captures must produce the same sequence of frame, cursor, totalclock, lockclock and IRQ counters. Native playback ordinarily consumes N−1 stored inputs before selecting another demo. The comparator rejects truncated captures, verifies each effective input and compares 92 named ranges at the same simulation return. Full object-2 deltas remain available for independent decoding. Typed script, animation and music pointers use corresponding runtime bindings. Stack and arbitrary memory words retain their raw values. [Per-recording results](f2/suite-results.md) · [Entity and key witnesses](f2/per-case-state.json)

Changed sprite slot counts by tile and original/rebuilt status are 1210/1210 status 1024/1024 (5 slot-steps), 1210/1210 status 4/4 (1 slot-steps), 214/214 status 0/0 (869 slot-steps), 214/214 status 1024/1024 (3,374 slot-steps), 214/214 status 5/5 (1,822 slot-steps). The gun's missed pistol ray leaves output coordinates and sometimes the sector unwritten in processinput. The LASERSITE call reads them before spawning tile 214. A retained free sprite can carry the difference into later cursors. On shipped demo 2 the first controlled difference is cursor 59. L3 adds a distinct active-projectile difference. At cursor 71 sprite 175 is OTHERSHOTSPARK (tile 1210). The inlined pistol path at player.c:190 assigns an unwritten hitwall to its yvel. The original reads 128 at LE stack top minus 236 and the rebuild reads zero at top minus 292. It differs on the active step and five subsequent free-slot steps. The first raw sprite offset and values for each recording are in its comparison.json. [L3 shortened input](f2/repros/certL3-DRONE1-2.json) Five L4 comparisons initially translated an animation pointer twice across an array boundary. The corrected decoder classifies its immutable source value once. Earlier reports and unchanged captures are archived in f2/prior-decoder and f2/replay. The additional non-sprite groups are confined to certflight-O1, certL2-slime-gate, certnavL2.

On O1 at cursor 460 the player in both games moves from sector 166 to −1. Laser sight sprite 266 receives sectors −6996 and −7016. The unchecked index in ENGINE.C insertspritesect and deletespritesect writes different locations in the inactive wall tail. In the rebuilt trace obj1 offsets 40c9f and 40da3 write and clear the observed wall field 185 times each. At cursor 475 EGS writes hittype[-1][4] four bytes below hittype into the last unused player record. At 477 its sprite[-1].x store aliases the end of extra. The same EGS stores execute in both images at 1:02f6c and 1:02f53. The actor value is 26e25c/26e248, the same script-relative pointer. The latter store produces 39d824/39d7fc, the same sprite-relative value. O1 has 1,532 active walls and zero extras. All bytes remain in the differential. [Watchpoints and runtime values](f2/writers/certflight-O1/annotated.json)

The L2 navigation recording repeats the list-write mechanism at cursor 391. Tile 214 sprite 264 is in sector −7540/−7560. The writes land in different unused wall records. Both builds put the player outside the board and 2,083 walls are active. These paths demonstrate layout-dependent storage corruption in the original and rebuilt programs. A source-level guard would change the oracle's behaviour. The alternate L2 slime recording first reaches the same two bad sector numbers at cursor 163. Prefix-only reproducers preserve every first differing cursor in all three cases. Their minimal length is with respect to tail removal and the native N−1 playback condition. [L2 watchpoints](f2/writers/certnavL2/annotated.json) · [Prefix inputs and receipts](f2/repros)

## Native multiplayer

With SETUP.DAT option[4]=1, the guests establish null-modem serial. Value 5 selects two-player IPX. connecthead identifies the master. In the original main loop a multiplayer game advances when both MODE_GAME and MODE_MENU are set. Ordinary warp and New Game enter mode 4. Boot /d into attract, hold W before its first simulation step and confirm the debug warp. Press Escape at the first displayrooms with mode 4 and recstat 2 and release it at menus. The guest enters mode 5, returns to main and calls sync. Capturing the post-synctics store in all five compiled copies of the simulation tail includes the slave's inlined receive path. [Harness](tools_proposed/network_test.py) · [Packet streams and peer comparisons](f2/network-results.md)

Native packets and the two active player positions advance against the authoritative master input. Each of the six cold sessions preserves its master bytes at the receiver and agrees on lockclock, player XYZ, sectors and ENGINE RNG. Full peer states differ even in original/original. The differing groups include player-local mode/music, cosmetics, role/index, clocks, menu, libc RNG, and some sprite and actor bytes. Cold startup avoids the residual jetpack inventory from a late debug warp. Main's multiplayer condition sets up a second constraint. getinput clears velocities, angular input and buttons while MODE_MENU is set. Master changes carry only the tic count, slave type 3 is 0300 even when Up and Ctrl are held. This establishes real transport and simulation with stationary players. [Cold comparisons](f2/multiplayer-result.json) · [Input histories for semaudit](entries/native-packets.json)

With matching authoritative input, positions, active simulation state and ENGINE RNG agree across corresponding roles within the reported field results. Independent original/original repeats also showed variation in libc RNG, local clock, HUD, menu and keyboard groups. Timing on the slave and the emulated transport remains free-running. The IPX rebuilt/rebuilt run elected the DOSBox-X client as master, so the role comparisons follow the actual type-2 sender. The additional paced-master runs deliver IRQ0 before native master getinput until its clock is 64 at the first update, then six tics ahead per update. The game constructs the packets itself. Equal authoritative packet prefixes support the across-build comparisons. Per ordinal results after a change of master input are recorded separately. [Serial](f2/network/paced/serial/across.json) · [IPX](f2/network/paced/ipx/across.json) ? [Original/original repeat control](f2/network/original-controls.json)

## Targeted recording evidence

N2 course.tsv identifies crane sprite 15 with owner −2 and the player's on_crane field. The pair of coordinates changes during ownership. The O1 flight reached render_mirror five times. The alternate L2 route reached live GREENSLIME sprite 219. It occupied the player attachment field on 347 recorded updates. [N2 course](f2/record/course-N2/course.tsv) · [O1 recording](f2/record/flight-O1) · [Every sector tag, effector and checked switch](f2/features.md) / [Underlying map witnesses](f2/map-witnesses.json)

The combat join uses the original projectile-damage instruction, its victim, damage, a transition from nonnegative to negative HP, and an owner chain reaching the player. A counted death also requires a changed named death action on that sprite within three steps. A radius tile alone identifies a blast and leaves its weapon of origin open. Directed key scripts and proximity alone carry no kill credit. Confirmed actor and damage-tile pairs are CAPTAIN/389 (1), FEMANOID/46 (7), FEMANOID/389 (7), FEMANOID/563 (3), FEMANOID/1210 (3), JELLYFISH/46 (2), JELLYFISH/389 (2), TROOP1/46 (12), TROOP1/389 (15), TROOP1/1210 (4). The complete enemy × weapon × crush matrix remains open. [Damage and CON actions](f2/combat-witnesses.json) · [Squish branch witnesses](f2/squish)

The live interface probes record 3D screen_size −4/0, 2D zoom 346/621/768, pause zoom and the typed string hi. Ten Alt+function combinations were injected in chat. A macro expansion was not observed. Screen-size bits are masked in native demo playback. Check the live key traces for these paths. The per-case state file records the change of each witnessed cheat key and the bomb throw, remote disarm, hidden blast and subsequent weapon transition. [Live original and rebuilt witnesses](f2/interface) · [Replay state witnesses](f2/per-case-state.json)

## Entry snapshots and stack reads

The audit corpus retains 107,941 entries across 182 original sessions. Each record includes materialized flags, GPRs, segment registers, six MiB of delta-coded RAM with the video/ROM aperture omitted, the full LE data object and stack. Each independent main snapshot agrees with the entry recorder. Statistics separate total hits from retained samples. The paced observer supplies the input cursor and simulation phase. Historical lockclock-to-cursor mappings can be ambiguous. Three live recording streams ended on complete record boundaries before the native counter footer. Those three report lower bounds from the maximum retained ordinal. The cap samples frequent sites and cannot establish capture of every path. [Format and harness handoff](entries/README.md) · [Index manifest](entries/manifest.json)

| Requested public | Retained original entries |
|---|---|
| moveactors | 10572 |
| movestandables | 10572 |
| main | 182 |
| processinput | 10572 |
| checksectors | 10572 |
| moveeffectors | 10572 |
| execute | 17812 |
| operatesectors | 848 |
| spawn | 7568 |
| parse | 17824 |
| cheatkeys | 10621 |
| prelevel | 226 |
| grouvline | 0 |

The normal-core integer observer flagged 46 original operand signatures at 38 distinct PCs. It tracks bytes on the 4 KiB flat LE stack across allocation, calls, returns and pointer-alias stores. Each signature retains its first loaded value per run. The results identify upper-word reads used only through 16-bit operands, DOS-filled file buffers, argv input, the missed-ray loads and unresolved consumers. The comparison pairs the first uniquely identifiable case and cursor. The hook does not cover every x87/implicit memory operation, DOS service, private stack or transitive use. Exhaustive uninitialized-use detection remains open. [Every flagged original site and same-word counts](f2/stack-results.md) · [Values, consumer and peer addresses](f2/stack-sites.json)

## Coverage in the original

| Tracked public | Observed / total blocks | Original runs reaching it | Most-covered run | Whole-program attribution or limit |
|---|---|---|---|---|
| scansector | 36/36 | 300 | current/dual/0/o | No isolated difference on observed paths. |
| wallfront | 20/20 | 300 | current/dual/5/o | No isolated difference on observed paths. |
| grouvline | 0/89 | 0 | none | No shipped-map entry. |
| raytrace | 24/24 | 294 | current/dual/0/o | No isolated difference on observed paths. |
| AL_SetVoiceTimbre | 36/51 | 1 | features/sound-3-30000/original | No isolated difference on observed paths. |
| parse | 172/267 | 294 | current/dual/6/o | No isolated difference on observed paths. |
| execute | 119/301 | 294 | current/dual/6/o | No isolated difference on observed paths. |
| neton | 10/13 | 13 | f2/network/cold/ipx/oo/c | No isolated difference on observed paths. |
| sendpacket | 39/53 | 33 | f2/network/cold/ipx/oo/c | Native sends verified on both transports. |
| getpacket | 48/81 | 33 | f2/network/cold/serial/oo/s | Native receives verified on both transports. |
| operatesectors | 226/475 | 193 | current/dual/L3.route/o | No isolated difference on observed paths. |
| operateactivators | 26/192 | 125 | current/dual/7/o | No isolated difference on observed paths. |
| cheatkeys | 238/331 | 294 | current/dual/L1.items/o | No isolated difference on observed paths. |
| checkhitswitch | 31/109 | 243 | current/dual/N4.route/o | No isolated difference on observed paths. |
| checksectors | 129/456 | 294 | current/dual/6/o | No isolated difference on observed paths. |
| spawn_pistol_tracer | 0/6 | 0 | none | No original entry observed. |
| displayweapon | 98/117 | 294 | current/dual/N1.route/o | No isolated difference on observed paths. |
| processinput | 312/435 | 294 | current/dual/1/o | Unwritten pistol hit results reach LASERSITE and sector list storage. Crane clipmove also reads stack residue. |
| waitforeverybody | 28/97 | 300 | f2/network/cold/ipx/oo/s | No isolated difference on observed paths. |
| sync | 0/128 | 0 | none | Native type 2/3 traffic advances steps with zero player input. |
| operatefta | 3/29 | 209 | current/dual/0/o | No isolated difference on observed paths. |
| strget | 26/66 | 1 | features/scores/original | No isolated difference on observed paths. |
| displayrooms | 104/170 | 210 | current/dual/3/o | Earlier frame-depth trace identified the renderer as a contributor to stale words. |
| main | 230/315 | 301 | features/scores/original | Native multiplayer requires GAME and MENU together. |
| dobonus | 26/161 | 1 | features/menus/original | No isolated difference on observed paths. |
| update_menu_cursor | 16/22 | 79 | f2/interface/o | No isolated difference on observed paths. |
| displayhighscores | 41/51 | 2 | features/menus/original | No isolated difference on observed paths. |
| lotsofglass | 0/10 | 0 | none | No original entry observed. |
| moveeffectors | 416/509 | 294 | current/dual/0/o | No isolated difference on observed paths. |
| spawn | 48/284 | 255 | current/dual/6/o | No isolated difference on observed paths. |
| prelevel | 315/386 | 300 | current/dual/L1/o | No isolated difference on observed paths. |
| moveactors | 334/537 | 294 | f2/record/L2-slime-gate | No isolated difference on observed paths. |
| moveexplosions | 164/172 | 294 | current/dual/6/o | No isolated difference on observed paths. |
| movestandables | 134/159 | 294 | current/dual/N2.route/o | No isolated difference on observed paths. |

Successful controlled DMO and completed peer sessions alone reached 7,879 of the 20,004 leaders. The broader numerator also includes native recording and feature-specific live input. [Restricted coverage](f2/coverage-controlled-and-network.json)

The executable bitmap measures visits to statically recovered leaders. Coverage includes native starts, interactive keys, multiplayer and both replay series. The recording and transport receipts distinguish them. Error/abandoned branches without a demonstrated reachability argument stay open. grouvline needs floorstat bit 2 in drawalls. None of the 29 v5 maps initializes it and the identified in-game floorstat flag updates only OR bit 64. The claim is scoped to shipped-map play. Each missing PC carries observed predecessor evidence and an explicit reason or open status. [All tests by function and missing PCs](f2/coverage.json) · [Per-block evidence](f2/unobserved.jsonl.gz)

## Provenance

The accepted earlier certificate remains available with its dated executable hashes and host-timed results. During package testing a generated library-symbol cache was transiently regenerated. Its 157-entry original was restored byte-for-byte and the installed proposal now derives bindings under the selected work directory. [Earlier certificate](follow1/pass1-BEHAVIOUR_EXE.md) · [Worker ledger](LEDGER.md)
