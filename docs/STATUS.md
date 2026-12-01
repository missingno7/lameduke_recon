# Status

Updated 2026-11-26 (generated from build/verify.json by the integrator). Denominator fixed: obj1 = 443,461 bytes.
Run `python tools/gate.py` then `python tools/status.py` for live numbers.

| Unit | Functions | STRICT | STRICT bytes |
|---|---:|---:|---:|
| a_asm | 20 | 20 | 3,520 |
| engine | 103 | 103 | 80,995 |
| ass_adlibfx | 13 | 13 | 1,557 |
| ass_al_midi | 26 | 26 | 5,066 |
| ass_awe32 | 13 | 13 | 2,263 |
| ass_blastold | 51 | 51 | 7,029 |
| ass_dma | 7 | 7 | 931 |
| ass_dpmi | 7 | 7 | 410 |
| ass_fx_man | 15 | 15 | 3,043 |
| ass_gus | 4 | 4 | 509 |
| ass_gusmidi | 14 | 14 | 1,670 |
| ass_guswave | 18 | 18 | 2,466 |
| ass_irq | 5 | 5 | 956 |
| ass_ll_man | 5 | 5 | 185 |
| ass_midi | 26 | 26 | 4,392 |
| ass_mpu401 | 15 | 15 | 605 |
| ass_multivoc | 36 | 36 | 8,154 |
| ass_music | 22 | 22 | 1,873 |
| ass_pas16 | 42 | 42 | 6,182 |
| ass_pcfx | 14 | 14 | 1,395 |
| ass_pitch | 5 | 5 | 461 |
| ass_sndsrc | 17 | 17 | 1,866 |
| ass_task_man | 18 | 18 | 2,193 |
| ass_user | 2 | 2 | 188 |
| game_sounds | 13 | 13 | 1,931 |
| game_gamedef | 14 | 12 | 8,360 |
| multi | 25 | 25 | 8,619 |
| game_menues | 11 | 11 | 9,530 |
| game_sector | 18 | 14 | 7,342 |
| game_player | 8 | 5 | 3,724 |
| game_game | 49 | 38 | 25,036 |
| game_premap | 12 | 10 | 5,413 |
| game_actors | 18 | 15 | 6,712 |

Totals: 641 STRICT / 666 functions, 214,576 bytes; LameDuke 266 STRICT (161,182 bytes); Apogee Sound System 375 (53,394 bytes); CODE_BYTES_MATCH 0; verified data 10,630 bytes, verified _BSS layout 1,816,012 bytes.

Identified, not reconstructed: Watcom 9.5 runtime (docs/RUNTIME_CENSUS.md), Creative AWE32 and Gravis GF1 vendor objects (docs/AUDIOLIB.md).

## Code map (obj1)
| Range | Contents | Source |
|---|---|---|
| 00000-00010 | cstart BEGTEXT | library |
| 00010-0f160 | GAME (profile game_oe) | src/game/game.c |
| 0f160-14fad | PREMAP (name hypothesis; profile game_oe) | src/game/premap.c |
| 14fb0-1f280 | SECTOR | src/game/sector.c |
| 1f280-25160 | PLAYER | src/game/player.c |
| 25160-2ba30 | ACTORS | src/game/actors.c |
| 2ba30-2c1c0 | SOUNDS | src/game/sounds.c |
| 2c1c0-2e700 | MENUES | src/game/menues.c |
| 2e700-33e5c | GAMEDEF | src/game/gamedef.c |
| 33e5c-47abf | ENGINE (Build) | src/engine/ENGINE.C |
| 47abf-49c84 | MULTI (Ken) | src/multi/multi.c (one translation unit; rmbuffer is Ken's original byte array) |
| 49c84-55b30 | Creative AWE32 + Gravis GF1 vendor objects | identity only |
| 55b30-62d8d | Apogee Sound System (22 C modules) | src/audiolib/ |
| 62d8d-6b685 | Watcom 9.5 runtime | library |
| 6b685-6c445 | A.ASM | src/engine/A.ASM |

Every compiled C/asm object of the program now has candidate source; remaining work is NEAR->STRICT, data layout and the natural link.
