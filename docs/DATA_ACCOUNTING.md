# Databind accounting — 2026-11-29

All ranges are half-open and all offsets hexadecimal. Read-only baseline: the 36 registered units in `config/units.json`, the current 625 STRICT / 14 CODE_BYTES_MATCH / 27 NEAR_MATCH functions, and pinned D3D SHA-256 `698979d97f0f2a16ffdea20ff0059fe49ef9720a7c8933a61601356ca0462701`. Canonical files were not changed. Raw results and input hashes: [audit.json](audit.json); nine serial fresh DOS rebuilds: [fresh.json](fresh.json). These reproduce every function status/extent/unverified reference in those units.

## Findings

- **PROVEN:** all 14 functions (3,084 B) have exactly 86 unresolved absolute references; all are class **(a)**, to the nine own `CONST` pools below. None is a class (b) real object-content difference, (c) unbound public, (d) ambiguous placement, or (e) unresolved extent/fixup-kind issue. All other references already verify.
- **PROVEN:** all 82 referenced string objects, including their terminating NULs, are byte-exact (2,128 B). Their joint source-object layout fixes one unique pool base without using any incoming code fixup. The 70 differing CONST bytes are all inter-object alignment padding. This is object-byte/address evidence, **not** a current `VERIFIED` segment or a STRICT promotion.
- **PROVEN:** six other reconstructed `_DATA` contributions differ in just ten bytes, also all inter-object padding; no initialized scalar/array/struct member differs in these contributions. Their sizes and object boundaries were measured using the pinned DOS compiler (see below).
- **PROVEN:** `verified_data=10,630` counts reconstructed registered source contributions, not all identified library data or linker fill. Physical obj2 is 44,097 B (`0xac41`), not the rounded logical-page extent 45,056 B (`0xb000`). The complete partition below reconciles both denominators.

## 1. The fourteen functions

Each entry `+site → +target @ obj:address` is an absolute off32 fixup field relative to the **verified function extent** and the target offset relative to that unit’s `CONST`. All below are class (a). The stock reason, for every entry, is `contents not verified`: the current rule compares the complete segment including its unrelated padding.

| Unit / function | Oracle / bytes | Unverified references |
|---|---|---|
| `ass_adlibfx` / `ADLIBFX_ErrorString` | `1:62778` / 84 | `+2a → CONST+0 @ 2:1e58`<br>`+31 → CONST+10 @ 2:1e68`<br>`+38 → CONST+38 @ 2:1e90`<br>`+3f → CONST+60 @ 2:1eb8`<br>`+46 → CONST+78 @ 2:1ed0` |
| `ass_blastold` / `BLASTER_ErrorString` | `1:5f050` / 212 | `+6a → CONST+0 @ 2:1b7c`<br>`+70 → CONST+14 @ 2:1b90`<br>`+76 → CONST+3c @ 2:1bb8`<br>`+7c → CONST+7c @ 2:1bf8`<br>`+82 → CONST+c0 @ 2:1c3c`<br>`+88 → CONST+104 @ 2:1c80`<br>`+8e → CONST+150 @ 2:1ccc`<br>`+94 → CONST+174 @ 2:1cf0`<br>`+9a → CONST+1a8 @ 2:1d24`<br>`+a0 → CONST+1c8 @ 2:1d44`<br>`+a6 → CONST+1dc @ 2:1d58`<br>`+ac → CONST+1f8 @ 2:1d74`<br>`+bc → CONST+21c @ 2:1d98`<br>`+c2 → CONST+250 @ 2:1dcc`<br>`+c8 → CONST+268 @ 2:1de4`<br>`+ce → CONST+290 @ 2:1e0c` |
| `ass_blastold` / `BLASTER_GetEnv` | `1:60014` / 444 | `+3c → CONST+2b4 @ 2:1e30`<br>`+117 → CONST+2c0 @ 2:1e3c`<br>`+123 → CONST+2c0 @ 2:1e3c`<br>`+12e → CONST+2c0 @ 2:1e3c`<br>`+13a → CONST+2c0 @ 2:1e3c`<br>`+149 → CONST+2bc @ 2:1e38` |
| `ass_fx_man` / `FX_ErrorString` | `1:5ddf0` / 228 | `+2f → CONST+0 @ 2:1ab0`<br>`+ae → CONST+8 @ 2:1ab8`<br>`+c7 → CONST+24 @ 2:1ad4`<br>`+d0 → CONST+38 @ 2:1ae8`<br>`+d9 → CONST+50 @ 2:1b00` |
| `ass_gusmidi` / `GUS_ErrorString` | `1:5d51c` / 100 | `+26 → CONST+0 @ 2:1984`<br>`+2c → CONST+18 @ 2:199c`<br>`+32 → CONST+34 @ 2:19b8`<br>`+42 → CONST+64 @ 2:19e8`<br>`+48 → CONST+88 @ 2:1a0c`<br>`+4e → CONST+b0 @ 2:1a34`<br>`+5e → CONST+d0 @ 2:1a54` |
| `ass_gusmidi` / `GUS_GetPatchMap` | `1:5d580` / 508 | `+4a → CONST+f0 @ 2:1a74`<br>`+94 → CONST+fc @ 2:1a80`<br>`+dc → CONST+fc @ 2:1a80`<br>`+128 → CONST+104 @ 2:1a88`<br>`+194 → CONST+108 @ 2:1a8c`<br>`+1d6 → CONST+10c @ 2:1a90` |
| `ass_gusmidi` / `GUSMIDI_LoadPatch` | `1:5d800` / 464 | `+a1 → CONST+124 @ 2:1aa8` |
| `ass_guswave` / `GUSWAVE_ErrorString` | `1:5cbe0` / 116 | `+46 → CONST+0 @ 2:18c0`<br>`+56 → CONST+c @ 2:18cc`<br>`+5c → CONST+24 @ 2:18e4`<br>`+62 → CONST+4c @ 2:190c`<br>`+68 → CONST+80 @ 2:1940`<br>`+6e → CONST+a8 @ 2:1968` |
| `ass_music` / `MUSIC_ErrorString` | `1:58bc8` / 176 | `+2e → CONST+0 @ 2:16f0`<br>`+5a → CONST+c @ 2:16fc`<br>`+60 → CONST+1c @ 2:170c`<br>`+66 → CONST+2c @ 2:171c`<br>`+8b → CONST+3c @ 2:172c`<br>`+91 → CONST+54 @ 2:1744`<br>`+97 → CONST+70 @ 2:1760`<br>`+9d → CONST+80 @ 2:1770`<br>`+a3 → CONST+9c @ 2:178c`<br>`+a9 → CONST+b4 @ 2:17a4` |
| `ass_pas16` / `PAS_ErrorString` | `1:573c0` / 156 | `+56 → CONST+0 @ 2:15b4`<br>`+5c → CONST+18 @ 2:15cc`<br>`+6c → CONST+30 @ 2:15e4`<br>`+72 → CONST+50 @ 2:1604`<br>`+78 → CONST+78 @ 2:162c`<br>`+7e → CONST+9c @ 2:1650`<br>`+84 → CONST+b0 @ 2:1664`<br>`+8a → CONST+d4 @ 2:1688`<br>`+90 → CONST+ec @ 2:16a0`<br>`+96 → CONST+114 @ 2:16c8` |
| `ass_pcfx` / `PCFX_ErrorString` | `1:56dd8` / 84 | `+2a → CONST+0 @ 2:152c`<br>`+31 → CONST+c @ 2:1538`<br>`+38 → CONST+30 @ 2:155c`<br>`+3f → CONST+58 @ 2:1584`<br>`+46 → CONST+6c @ 2:1598` |
| `ass_sndsrc` / `SS_ErrorString` | `1:564a4` / 80 | `+26 → CONST+0 @ 2:1480`<br>`+2d → CONST+14 @ 2:1494`<br>`+34 → CONST+34 @ 2:14b4`<br>`+3b → CONST+48 @ 2:14c8`<br>`+42 → CONST+60 @ 2:14e0` |
| `ass_sndsrc` / `SS_DetectSoundSource` | `1:567c0` / 212 | `+8 → CONST+84 @ 2:1504`<br>`+25 → CONST+88 @ 2:1508`<br>`+45 → CONST+8c @ 2:150c` |
| `ass_sndsrc` / `SS_Init` | `1:56894` / 220 | `+4a → CONST+90 @ 2:1510` |

## 2. Pool differences and complete padding inventory

The first table lists **every differing padding byte**, as `+offset candidate→original`. The second lists every padding byte (including equal ones and linker-zero holes) as `+offset=original`; `h` marks an uncovered OMF hole that WLINK zero-fills. Absolute byte address is the pool base plus offset. No padding is inside any string extent in section 3.

| Unit | Oracle pool range / bytes | All differing padding bytes |
|---|---|---|
| `ass_adlibfx` | `2:01e58–01eed` / 149 | `+d 28→20` `+e 20→65` `+f 69→61` `+36 6b→4f` `+37 28→53` `+5d 29→20` `+5e 3b→20` `+5f 0d→20` `+77 69→2c` |
| `ass_blastold` | `2:01b7c–01e3f` / 707 | `+12 65→20` `+13 66→20` `+3a 65→20` `+3b 66→20` `+7b 20→0a` |
| `ass_fx_man` | `2:01ab0–01b17` / 103 | `+7 00→dc` `+21 00→09` `+23 00→fc` `+36 00→72` `+37 00→72` `+4e 00→20` `+4f 00→63` |
| `ass_gusmidi` | `2:01984–01aad` / 297 | `+15 00→09` `+17 00→fc` `+33 00→28` `+63 00→28` `+87 00→c0` |
| `ass_guswave` | `2:018c0–01984` / 196 | `+23 00→31` `+49 00→43` `+4a 00→52` `+4b 00→55` `+a5 00→26` `+a6 00→73` `+a7 00→5f` |
| `ass_music` | `2:016f0–017be` / 206 | `+a 65→00` `+b 76→80` `+19 20→09` `+1a 20→00` `+1b 20→dc` `+2b 20→61` `+39 29→72` `+3b 30→69` `+52 4c→76` `+53 4c→65` `+6d 6e→2e` `+6e 6f→00` `+6f 64→6c` `+7f 20→6c` `+9a 63→52` `+9b 68→00` |
| `ass_pas16` | `2:015b4–016ee` / 314 | `+16 20→56` `+17 2f→44` `+4f 72→69` `+75 20→73` `+77 20→43` `+9b 52→65` |
| `ass_pcfx` | `2:0152c–015b2` / 134 | `+a 4d→65` `+b 49→61` `+2f 6f→65` `+55 61→22` `+56 62→2c` `+57 6c→20` |
| `ass_sndsrc` | `2:01480–01514` / 148 | `+11 63→20` `+12 6b→65` `+13 4d→64` `+33 2a→53` `+46 44→76` `+47 50→20` `+5e 0a→20` `+81 29→20` `+82 2c→20` |

| Unit | Every padding observation (original value) |
|---|---|
| `ass_adlibfx` | `+d=20` `+e=65` `+f=61` `+36=4f` `+37=53` `+5d=20` `+5e=20` `+5f=20` `+77=2c` |
| `ass_blastold` | `+12=20` `+13=20` `+3a=20` `+3b=20` `+7b=0a` `+bd=75` `+be=6e` `+bf=64` `+103=64` `+14e=6e` `+14f=74` `+171=64` `+172=4d` `+173=69` `+1a7=65` `+1c6=61` `+1c7=73` `+1da=6e` `+1db=6e` `+1f7=61` `+219=00h` `+21a=00h` `+21b=00h` `+267=72` `+28f=6c` `+2b2=65` `+2b3=74` `+2bf=74` |
| `ass_fx_man` | `+7=dc` `+21=09` `+22=00` `+23=fc` `+36=72` `+37=72` `+4e=20` `+4f=63` |
| `ass_gusmidi` | `+15=09` `+16=00` `+17=fc` `+32=00` `+33=28` `+62=00` `+63=28` `+86=00` `+87=c0` `+af=00h` `+ce=20` `+cf=6d` `+ef=65` `+f9=36` `+fa=34` `+fb=30` `+103=72` `+106=69` `+107=6e` `+10b=73` |
| `ass_guswave` | `+23=31` `+49=43` `+4a=52` `+4b=55` `+a5=26` `+a6=73` `+a7=5f` |
| `ass_music` | `+a=00` `+b=80` `+19=09` `+1a=00` `+1b=dc` `+2b=61` `+39=72` `+3a=20` `+3b=69` `+52=76` `+53=65` `+6d=2e` `+6e=00` `+6f=6c` `+7f=6c` `+9a=52` `+9b=00` `+b1=00h` `+b2=00h` `+b3=00h` |
| `ass_pas16` | `+16=56` `+17=44` `+4f=69` `+75=73` `+76=20` `+77=43` `+9b=65` `+ae=00h` `+af=00h` `+d2=53` `+d3=20` `+e9=72` `+ea=6f` `+eb=20` `+111=20` `+112=41` `+113=75` |
| `ass_pcfx` | `+a=65` `+b=61` `+2f=65` `+55=22` `+56=2c` `+57=20` |
| `ass_sndsrc` | `+11=20` `+12=65` `+13=64` `+33=53` `+46=76` `+47=20` `+5e=20` `+5f=20` `+81=20` `+82=20` `+83=20` |

Totals: 2,254 B in nine pools = 2,128 B in 82 strings + 126 B padding (117 emitted bytes and nine holes). All 70 mismatches lie in emitted padding. DMA is the positive control: its four strings, pool base `2:01b18`, all three padding bytes and complete 100-byte pool are already VERIFIED.

## 3. Referenced objects, addresses and independent evidence

The object extent comes from the **full decoded C string token plus its implicit NUL**, cross-checked with compiler fixup starts and the next literal/alignment boundary. `object_evidence.py` requires a full C/header token match for every extent; it does not merely stop comparison at the first oracle NUL. The source tokens here have no embedded NUL or adjacent-token ambiguity. The object’s full bytes are searched in physical obj2. Intersecting `occurrence - compiled object offset` across all objects of a pool gives exactly one base in every case. No code address, LE incoming reference, padding byte, or proposed binding enters this placement search. It agrees with every stock-verifier relocation-implied base.

Seventy-two of the 82 strings are individually unique; ten have repeated exact occurrences (for example generic error messages). Repeated strings are placed by the independently unique **joint pool layout**, never by choosing the first hit. The 86 code references then independently agree with those bases + object offsets. Contents and address are therefore established at object granularity, while the surrounding segment is still MISMATCH. This is stronger than relying solely on another reference from the same function.

| Unit / CONST offset | Complete string range / B | Source token (implicit NUL included in extent) | Token evidence | Exact occurrences in obj2 |
|---|---|---|---|---|
| `ass_adlibfx` / `+0` | `2:01e58–01e65` / 13 | `"Adlib FX ok."` | `src\audiolib\adlibfx.c:96` | 1 |
| `ass_adlibfx` / `+10` | `2:01e68–01e8e` / 38 | `"No free voices available to Adlib FX."` | `src\audiolib\adlibfx.c:100` | 1 |
| `ass_adlibfx` / `+38` | `2:01e90–01eb5` / 37 | `"No voice with matching handle found."` | `src\audiolib\adlibfx.c:104` | 4 |
| `ass_adlibfx` / `+60` | `2:01eb8–01ecf` / 23 | `"DPMI Error in AdlibFX."` | `src\audiolib\adlibfx.c:108` | 1 |
| `ass_adlibfx` / `+78` | `2:01ed0–01eed` / 29 | `"Unknown Adlib FX error code."` | `src\audiolib\adlibfx.c:112` | 1 |
| `ass_blastold` / `+0` | `2:01b7c–01b8e` / 18 | `"Sound Blaster ok."` | `src\audiolib\blastold.c:175` | 1 |
| `ass_blastold` / `+14` | `2:01b90–01bb6` / 38 | `"BLASTER environment variable not set."` | `src\audiolib\blastold.c:179` | 1 |
| `ass_blastold` / `+3c` | `2:01bb8–01bf7` / 63 | `"Missing Sound Blaster address in BLASTER environment variable."` | `src\audiolib\blastold.c:183` | 1 |
| `ass_blastold` / `+7c` | `2:01bf8–01c39` / 65 | `"Missing Sound Blaster interrupt in BLASTER environment variable."` | `src\audiolib\blastold.c:187` | 1 |
| `ass_blastold` / `+c0` | `2:01c3c–01c7f` / 67 | `"Missing Sound Blaster DMA channel in BLASTER environment variable."` | `src\audiolib\blastold.c:191` | 1 |
| `ass_blastold` / `+104` | `2:01c80–01cca` / 74 | `"Missing Sound Blaster 16-bit DMA channel in BLASTER environment variable."` | `src\audiolib\blastold.c:195` | 1 |
| `ass_blastold` / `+150` | `2:01ccc–01ced` / 33 | `"Sound Blaster card type not set."` | `src\audiolib\blastold.c:199` | 1 |
| `ass_blastold` / `+174` | `2:01cf0–01d23` / 51 | `"Invalid parameter in BLASTER environment variable."` | `src\audiolib\blastold.c:203` | 1 |
| `ass_blastold` / `+1a8` | `2:01d24–01d42` / 30 | `"Sound Blaster card not ready."` | `src\audiolib\blastold.c:207` | 1 |
| `ass_blastold` / `+1c8` | `2:01d44–01d56` / 18 | `"No sound playing."` | `src\audiolib\blastold.c:211` | 3 |
| `ass_blastold` / `+1dc` | `2:01d58–01d73` / 27 | `"Invalid Sound Blaster Irq."` | `src\audiolib\blastold.c:215` | 1 |
| `ass_blastold` / `+1f8` | `2:01d74–01d95` / 33 | `"Unable to set Sound Blaster Irq."` | `src\audiolib\blastold.c:219` | 1 |
| `ass_blastold` / `+21c` | `2:01d98–01dcc` / 52 | `"Mixer not available on selected Sound Blaster card."` | `src\audiolib\blastold.c:227` | 1 |
| `ass_blastold` / `+250` | `2:01dcc–01de3` / 23 | `"DPMI Error in Blaster."` | `src\audiolib\blastold.c:231` | 1 |
| `ass_blastold` / `+268` | `2:01de4–01e0b` / 39 | `"Out of conventional memory in Blaster."` | `src\audiolib\blastold.c:235` | 1 |
| `ass_blastold` / `+290` | `2:01e0c–01e2e` / 34 | `"Unknown Sound Blaster error code."` | `src\audiolib\blastold.c:239` | 1 |
| `ass_blastold` / `+2b4` | `2:01e30–01e38` / 8 | `"BLASTER"` | `src\audiolib\blastold.c:1757` | 1 |
| `ass_blastold` / `+2bc` | `2:01e38–01e3b` / 3 | `"%x"` | `src\audiolib\blastold.c:1784` | 11 |
| `ass_blastold` / `+2c0` | `2:01e3c–01e3f` / 3 | `"%d"` | `src\audiolib\blastold.c:1787` | 3 |
| `ass_fx_man` / `+0` | `2:01ab0–01ab7` / 7 | `"Fx ok."` | `src\audiolib\fx_man.c:96` | 1 |
| `ass_fx_man` / `+8` | `2:01ab8–01ad1` / 25 | `"Invalid Sound Fx device."` | `src\audiolib\fx_man.c:136` | 1 |
| `ass_fx_man` / `+24` | `2:01ad4–01ae6` / 18 | `"Invalid VOC file."` | `src\audiolib\fx_man.c:144` | 1 |
| `ass_fx_man` / `+38` | `2:01ae8–01afe` / 22 | `"DPMI Error in FX_MAN."` | `src\audiolib\fx_man.c:148` | 1 |
| `ass_fx_man` / `+50` | `2:01b00–01b17` / 23 | `"Unknown Fx error code."` | `src\audiolib\fx_man.c:152` | 1 |
| `ass_gusmidi` / `+0` | `2:01984–01999` / 21 | `"Ultrasound music ok."` | `src\audiolib\gusmidi.c:124` | 1 |
| `ass_gusmidi` / `+18` | `2:0199c–019b6` / 26 | `"Out of memory in GusMidi."` | `src\audiolib\gusmidi.c:128` | 1 |
| `ass_gusmidi` / `+34` | `2:019b8–019e6` / 46 | `"Out of conventional (640K) memory in GusMidi."` | `src\audiolib\gusmidi.c:132` | 1 |
| `ass_gusmidi` / `+64` | `2:019e8–01a0a` / 34 | `"Ultrasound IRQ must be 7 or less."` | `src\audiolib\gusmidi.c:140` | 1 |
| `ass_gusmidi` / `+88` | `2:01a0c–01a33` / 39 | `"ULTRADIR environment variable not set."` | `src\audiolib\gusmidi.c:144` | 1 |
| `ass_gusmidi` / `+b0` | `2:01a34–01a52` / 30 | `"Can't find ULTRASND.INI file."` | `src\audiolib\gusmidi.c:151` | 1 |
| `ass_gusmidi` / `+d0` | `2:01a54–01a73` / 31 | `"Unknown Ultrasound error code."` | `src\audiolib\gusmidi.c:162` | 1 |
| `ass_gusmidi` / `+f0` | `2:01a74–01a7d` / 9 | `"ULTRADIR"` | `src\audiolib\gusmidi.c:198` | 1 |
| `ass_gusmidi` / `+fc` | `2:01a80–01a87` / 7 | `"\\midi\\"` | `src\audiolib\gusmidi.c:206` | 1 |
| `ass_gusmidi` / `+104` | `2:01a88–01a8a` / 2 | `"r"` | `src\audiolib\gusmidi.c:212` | 45 |
| `ass_gusmidi` / `+108` | `2:01a8c–01a8f` / 3 | `"%d"` | `src\audiolib\gusmidi.c:231` | 3 |
| `ass_gusmidi` / `+10c` | `2:01a90–01aa8` / 24 | `"%d, %d, %d, %d, %d, %s\n"` | `src\audiolib\gusmidi.c:236` | 1 |
| `ass_gusmidi` / `+124` | `2:01aa8–01aad` / 5 | `".pat"` | `src\audiolib\gusmidi.c:322` | 1 |
| `ass_guswave` / `+0` | `2:018c0–018cc` / 12 | `"GUSWAVE ok."` | `src\audiolib\guswave.c:121` | 1 |
| `ass_guswave` / `+c` | `2:018cc–018e3` / 23 | `"GUSWAVE not installed."` | `src\audiolib\guswave.c:129` | 1 |
| `ass_guswave` / `+24` | `2:018e4–01909` / 37 | `"No free voices available to GUSWAVE."` | `src\audiolib\guswave.c:133` | 1 |
| `ass_guswave` / `+4c` | `2:0190c–01940` / 52 | `"Not enough Ultrasound memory available for GUSWAVE."` | `src\audiolib\guswave.c:137` | 1 |
| `ass_guswave` / `+80` | `2:01940–01965` / 37 | `"No voice with matching handle found."` | `src\audiolib\guswave.c:141` | 4 |
| `ass_guswave` / `+a8` | `2:01968–01984` / 28 | `"Unknown GUSWAVE error code."` | `src\audiolib\guswave.c:145` | 1 |
| `ass_music` / `+0` | `2:016f0–016fa` / 10 | `"Music ok."` | `src\audiolib\music.c:102` | 1 |
| `ass_music` / `+c` | `2:016fc–01709` / 13 | `"Adlib error."` | `src\audiolib\music.c:118` | 1 |
| `ass_music` / `+1c` | `2:0170c–0171b` / 15 | `"MPU-401 error."` | `src\audiolib\music.c:124` | 1 |
| `ass_music` / `+2c` | `2:0171c–01729` / 13 | `"AWE32 error."` | `src\audiolib\music.c:129` | 1 |
| `ass_music` / `+3c` | `2:0172c–01742` / 22 | `"Invalid Music device."` | `src\audiolib\music.c:144` | 1 |
| `ass_music` / `+54` | `2:01744–0175d` / 25 | `"Error playing MIDI file."` | `src\audiolib\music.c:148` | 1 |
| `ass_music` / `+70` | `2:01760–0176f` / 15 | `"TaskMan error."` | `src\audiolib\music.c:152` | 1 |
| `ass_music` / `+80` | `2:01770–0178a` / 26 | `"Could not detect FM chip."` | `src\audiolib\music.c:156` | 1 |
| `ass_music` / `+9c` | `2:0178c–017a1` / 21 | `"DPMI Error in MUSIC."` | `src\audiolib\music.c:160` | 1 |
| `ass_music` / `+b4` | `2:017a4–017be` / 26 | `"Unknown Music error code."` | `src\audiolib\music.c:164` | 1 |
| `ass_pas16` / `+0` | `2:015b4–015ca` / 22 | `"Pro AudioSpectrum ok."` | `src\audiolib\pas16.c:155` | 1 |
| `ass_pas16` / `+18` | `2:015cc–015e4` / 24 | `"MVSOUND.SYS not loaded."` | `src\audiolib\pas16.c:159` | 1 |
| `ass_pas16` / `+30` | `2:015e4–01603` / 31 | `"Invalid Pro AudioSpectrum Irq."` | `src\audiolib\pas16.c:167` | 1 |
| `ass_pas16` / `+50` | `2:01604–01629` / 37 | `"Unable to set Pro AudioSpectrum Irq."` | `src\audiolib\pas16.c:171` | 1 |
| `ass_pas16` / `+78` | `2:0162c–0164f` / 35 | `"Unsupported Pro AudioSpectrum Irq."` | `src\audiolib\pas16.c:175` | 1 |
| `ass_pas16` / `+9c` | `2:01650–01662` / 18 | `"No sound playing."` | `src\audiolib\pas16.c:179` | 3 |
| `ass_pas16` / `+b0` | `2:01664–01686` / 34 | `"Could not find Pro AudioSpectrum."` | `src\audiolib\pas16.c:183` | 1 |
| `ass_pas16` / `+d4` | `2:01688–0169d` / 21 | `"DPMI Error in PAS16."` | `src\audiolib\pas16.c:187` | 1 |
| `ass_pas16` / `+ec` | `2:016a0–016c5` / 37 | `"Out of conventional memory in PAS16."` | `src\audiolib\pas16.c:191` | 1 |
| `ass_pas16` / `+114` | `2:016c8–016ee` / 38 | `"Unknown Pro AudioSpectrum error code."` | `src\audiolib\pas16.c:195` | 1 |
| `ass_pcfx` / `+0` | `2:0152c–01536` / 10 | `"PC FX ok."` | `src\audiolib\pcfx.c:94` | 1 |
| `ass_pcfx` / `+c` | `2:01538–0155b` / 35 | `"No free voices available to PC FX."` | `src\audiolib\pcfx.c:98` | 1 |
| `ass_pcfx` / `+30` | `2:0155c–01581` / 37 | `"No voice with matching handle found."` | `src\audiolib\pcfx.c:102` | 4 |
| `ass_pcfx` / `+58` | `2:01584–01598` / 20 | `"DPMI Error in PCFX."` | `src\audiolib\pcfx.c:106` | 1 |
| `ass_pcfx` / `+6c` | `2:01598–015b2` / 26 | `"Unknown PC FX error code."` | `src\audiolib\pcfx.c:110` | 1 |
| `ass_sndsrc` / `+0` | `2:01480–01491` / 17 | `"Sound Source ok."` | `src\audiolib\sndsrc.c:102` | 1 |
| `ass_sndsrc` / `+14` | `2:01494–014b3` / 31 | `"Could not detect Sound Source."` | `src\audiolib\sndsrc.c:106` | 1 |
| `ass_sndsrc` / `+34` | `2:014b4–014c6` / 18 | `"No sound playing."` | `src\audiolib\sndsrc.c:110` | 3 |
| `ass_sndsrc` / `+48` | `2:014c8–014de` / 22 | `"DPMI Error in SndSrc."` | `src\audiolib\sndsrc.c:114` | 1 |
| `ass_sndsrc` / `+60` | `2:014e0–01501` / 33 | `"Unknown Sound Source error code."` | `src\audiolib\sndsrc.c:118` | 1 |
| `ass_sndsrc` / `+84` | `2:01504–01508` / 4 | `"ss1"` | `src\audiolib\sndsrc.h:44` | 1 |
| `ass_sndsrc` / `+88` | `2:01508–0150c` / 4 | `"ss2"` | `src\audiolib\sndsrc.h:45` | 1 |
| `ass_sndsrc` / `+8c` | `2:0150c–01510` / 4 | `"ss3"` | `src\audiolib\sndsrc.h:46` | 1 |
| `ass_sndsrc` / `+90` | `2:01510–01514` / 4 | `"sst"` | `src\audiolib\sndsrc.h:47` | 1 |

The stock rule is in `tools/match.py:462–466, 614–628, 636–641`: an anonymous initialized-segment target needs all `seg.size` bytes equal (with the covered/linker-zero rule); establishing its base alone is insufficient. `segment_report` additionally checks every initializer relocation site and resolved target. The literal-only pools have no outgoing relocations. Named registry/public targets use a separate address-binding path; the function verifier does **not** prove every named global’s initializer just because code is STRICT. This explains why padding-only `_DATA` mismatches below coexist with STRICT users.

BSS is different: `bss_layout` uses all independently bound publics, consistent placement, bounds, no covered initializers/nonzero oracle bytes/fixups, and no disallowed foreign names. The user-authorized 5b4a099 rule then accepts only in-range, correctly typed absolute references at exactly matching oracle targets. Its nine `BssReferenceControls` were reviewed. A literal-object extension needs an equally explicit bounded rule; see [RULE_PROPOSAL.md](RULE_PROPOSAL.md). **No verifier/test change was made.**

## 4. What determines the padding, and what the newer material adds

`docs/CONST_RESIDUE.md` concerns Watcom **9.5** game pools and is already resolved (zero initial seeds plus previous packet writes). It is not a solution for Watcom **10.0** ASS. The 10.0 solver (`build/workers/residue/NOTES.md`, `model.json`, `verification.json`) explains 38 emitted pad observations by earlier CONST packets; all 38 agree. The other 79 emitted observations sample the initial reused packet buffer; nine additional holes are linker zeros. These are 126 observations total, not 126 missing source bytes.

The measured source-read-buffer model samples lane zero at `4096*chunk + 2153 - round_up_4(full DOS source filename length)`, then adds the lane. It predicted seven held-out offsets. It is conditional on which retired source-read allocation supplied the CONST buffer, not a universal rule that every padding byte must be a header character.

| Pool | Historical best differing bytes | Lost input / remaining constraint |
|---|---|---|
| ADLIBFX | 7 | Historical DPMI.H raw text/layout and include order; target matches published-text offset 2836, current measured early-path source-read offset 2121. |
| BLASTOLD | 4 | Historical _BLASTER.H/source-read buffer text, include sequence and allocation provenance; spaces/LF are not enough to identify a unique source slice. |
| FX_MAN | 2 | Predecessor BLASTOLD supplies four text bytes; two leading lanes still require original guest allocation state (target dc/fc). |
| GUSMIDI | 3 | Prior GUS compile supplies fixed lanes; remaining target 28/28/c0 depends on unrecorded guest allocation/build history. |
| GUSWAVE | 7 | Original retired allocation/input bytes for target 31/43/52/55/26/73/5f are unidentified; no audited contiguous source/prior-pool hit. |
| MUSIC | 2 | 1.04 include order + BLASTOLD predecessor reproduces text; leading target 80/dc needs missing original allocation history. |
| PAS16 | 6 | Historical _PAS16.H raw layout/buffer selection; target fits published raw 6212, nearest measured source offset 6213; four-byte path steps do not bridge it. |
| PCFX | 5 | Historical DPMI.H raw text/layout and initial-buffer allocation; target fit raw 2840. |
| SNDSRC | 9 | Same missing historical DPMI.H/input state as PCFX, sampled at different lanes (raw 2840). |

Those are the prior **best configurations per pool**, totaling 45 differences from a 70-byte baseline; they are not one newly discovered all-pool build. Current registered fresh DOS baseline remains 70. Path, header-order/swap, WMAKE, full/reverse order, all 88 predecessor pairs and 42 three-unit sequences were already tried. No new compile-order/path sweep was repeated here.

**PROVEN binary observations, STRONG library-build inference:** Wacky Wheels 1.1 (1994-10-17) contains PCFX and SNDSRC byte-for-byte including residue; SW 1995-01-15 contains those plus ADLIBFX, totaling 431 B and 26 padding observations. Unique placements, full-block hashes and file pins are in `build/workers/constres/comparisons.json`. Independent links carrying identical nontrivial residue strongly support reuse of precompiled library members; they do not identify the archive hash or prove the same provenance for all six other pools. None of the nine complete pools appears in either audited ROTT 1.0/1.03 executable. SW’s debug paths confirm `C:\PRG\AUDIO\source` but record neither the compiler run order nor raw header contents.

The later published DPMI.H fits are 24 bytes earlier for the 1.04/later library members (2812/2816 rather than 2836/2840). At the confirmed early source path the source-read model is 715 bytes below the published-header fit. Removing the later 751-byte GPL preamble alone leaves 36 bytes unexplained. These sparse observations constrain the lost file but do not reconstruct it.

**NEGATIVE recheck of currently held inputs:** [historical_inputs.json](historical_inputs.json) hashes the canonical header plus all five external Apogee DPMI.H copies (Duke, audiolib reconstructions, Raptor, ROTT and SW). All six are byte-identical: `9432edefbd66b2efd6308f84844e5451713ca5db8418d6a1321f55beb60bb5b7`. The newly considered Raptor copy had already been checked by constres. The held December ROTT binary is a contemporary executable, not an authenticated raw December DPMI.H. The released ROTT source header is the same later published text. Thus none supplies a new missing header revision. The prior seven-library/492-distinct-source-file audit already included the Apogee production/debug releases and the November-1995 SW library. No held evidence newly explains a remaining byte.

There is **no single proven lost input** that accounts for all nine pools. For the DPMI-text cases the missing input is the raw historical header (comments, newlines and preceding text included), used with the original include/read sequence. For the nontext leading lanes and GUSWAVE the missing input is the original retired allocation/guest memory state, dependent on earlier compiler invocations and source reads. Having only the header may not reproduce those. Source-controlled explicit padding copied from the target, dummy strings, synthetic header text and binary substitution would not honestly close this debt.

## 5. Reconstructed initialized _DATA mismatches

Every bound public in each contribution agrees on one base; no placement conflict or unresolved initializer fixup exists. `sizes.py` appended only diagnostic sizeof initializers to complete worker copies, compiled serially with the same pinned DOS Watcom 10.0 unit flags. It measured the boundaries below; these measurement sources are **not integration candidates**.

| Unit / full unverified contribution | Object-boundary evidence | Only padding gap | All differing bytes candidate→original |
|---|---|---|---|
| `ass_al_midi` / `2:096a4–09d54` (1712 B) | offsetSlot: +48, sizeof=18; NotePitch: +5c | +5a–5c (2 B) | `2:096fe 72→20` |
| `ass_awe32` / `2:09d54–09e80` (300 B) | spSound: +0, sizeof=42; lBankSizes: +2c | +2a–2c (2 B) | `2:09d7e 3b→0d` `2:09d7f 0d→0a` |
| `ass_blastold` / `2:0964c–096a4` (88 B) | BLASTER_StackSelector: +50, sizeof=2; BLASTER_ErrorCode: +54 | +52–54 (2 B) | `2:0969e 69→23` `2:0969f 6e→64` |
| `ass_irq` / `2:09574–095b4` (64 B) | rmregs: +0, sizeof=52; IRQ_Callback: +36, sizeof=6 | +34–36 (2 B) | `2:095a8 72→69` `2:095a9 0d→76` |
| `ass_pas16` / `2:09470–094a8` (56 B) | PAS_StackSelector: +30, sizeof=2; PAS_ErrorCode: +34 | +32–34 (2 B) | `2:094a2 73→2a` `2:094a3 69→2f` |
| `ass_task_man` / `2:09418–09426` (14 B) | StackSelector: +0, sizeof=2; TaskServiceRate: +4 | +2–4 (2 B) | `2:0941b 64→61` |

The six contributions total 2,234 B: 2,222 B of actual objects and twelve gap bytes (two gap bytes already agree). All ten mismatches are emitted source/compiler residue, not a bad initializer, wrong type/member, unresolved binding or displacement. `spSound` is exactly 42 B because CTAWEAPI.H packs SOUND_PACKET at one byte; `rmregs` is 52 B, while the far IRQ_Callback starts at +54. Without these size measurements one could incorrectly label the gaps struct contents. No binding changes those bytes. No authenticated new source/input arrangement was found to reproduce them, so all six remain MISMATCH.

## 6. Complete initialized obj2 accounting

The partition below omits only the 10,630 already-VERIFIED source bytes from its detailed table. It includes every other physical obj2 byte exactly once. Library identity is tracked separately: historical objects are evidence, never substitutions for reconstructed source. The selected library members and pinned hashes are in [libraries.json](libraries.json). Checks of nonfixup bytes, absolute-site sets and targets are diagnostic identity checks; they are not source reconstruction or a verifier status promotion. Runtime member coordinates also agree with `build/workers/runtime/NOTES.md`; Creative/GF1 coordinates agree with the canonical bindings and byte/site-matched callers.

| Disposition | Physical bytes | Reason absent from verified_data |
|---|---|---|
| Reconstructed source, VERIFIED | 10,630 | Already counted; union equals the reported total (no overlaps). |
| Reconstructed source, MISMATCH | 4,488 | Nine CONST (2,254 B) + six _DATA (2,234 B); only 80 emitted pad bytes differ, but complete contributions remain unverified. |
| Identified library contributions | 28,883 | Stock vendor/runtime members are not registered reconstructed source; includes registration tables, and the iob binding obligation below. Full virtual contribution total is 28,884 B; one final YI byte is loader zero, not physically stored. |
| Zero inter-contribution alignment | 78 | Outside compiler contributions; no registered source segment owns these linker-fill bytes. |
| Unassigned zero regions | 18 | Twelve bytes after embed + six after gf1sem; exact ownership not independently fixed. |
| TOTAL physically stored obj2 | 44,097 | 0x00000–0x0ac41. |
| Additional rounded-page span | 959 | 0xac41–0xb000 is implicit loader zero; not more initialized source data. |
| TOTAL logical-page span | 45,056 | Image.init_len[2] / eleven 4-KiB logical pages. |

| Unverified physical range | B | Owner / segment | Precise reason / evidence |
|---|---|---|---|
| `2:00000–00004` | 4 | `DOS/CLIB3R.LIB:cstart` _NULL | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:01182–01184` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:011cf–011d0` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01246–01248` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01248–01462` | 538 | `AUDIO:gf1error` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:01462–01464` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01464–01474` | 16 | `AUDIO:gf1patch` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:01474–0147d` | 9 | `AUDIO:gf1utils` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0147d–01480` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01480–01514` | 148 | `ass_sndsrc` CONST | Class (a), 9 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:0152c–015b2` | 134 | `ass_pcfx` CONST | Class (a), 6 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:015b2–015b4` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:015b4–016ee` | 314 | `ass_pas16` CONST | Class (a), 6 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:016ee–016f0` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:016f0–017be` | 206 | `ass_music` CONST | Class (a), 16 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:017be–017c0` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:018b2–018b4` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:018bd–018c0` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:018c0–01984` | 196 | `ass_guswave` CONST | Class (a), 7 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:01984–01aad` | 297 | `ass_gusmidi` CONST | Class (a), 5 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:01aad–01ab0` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01ab0–01b17` | 103 | `ass_fx_man` CONST | Class (a), 7 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:01b17–01b18` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01b7c–01e3f` | 707 | `ass_blastold` CONST | Class (a), 5 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:01e3f–01e40` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01e55–01e58` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01e58–01eed` | 149 | `ass_adlibfx` CONST | Class (a), 9 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:01eed–01ef0` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:01ef0–0202d` | 317 | `DOS/CLIB3R.LIB:strerror` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0202d–02030` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:02030–0209c` | 108 | `MATH387R.LIB:math2err` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0209c–020c0` | 36 | `DOS/CLIB3R.LIB:noefgfmt` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:020c0–020d0` | 16 | `DOS/CLIB3R.LIB:hook387` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:020d0–0215a` | 138 | `MATH387R.LIB:_matherr` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0215a–0215c` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0215c–02164` | 8 | `MATH387R.LIB:nan_inf` CONST | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02164–02265` | 257 | `DOS/CLIB3R.LIB:istable` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02265–02268` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:02268–02270` | 8 | `DOS/CLIB3R.LIB:scnf` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02270–02278` | 8 | `DOS/CLIB3R.LIB:hugeval` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02278–02294` | 28 | `MATH387R.LIB:_matherr` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02294–022b4` | 32 | `MATH387R.LIB:scale` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:022b4–02304` | 80 | `MATH387R.LIB:fpow10` CONST2 | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:02ced–02cf0` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:02e7c–03484` | 1544 | `AUDIO:nrpnvar` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:03484–036c8` | 580 | `AUDIO:nrpn` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:036c8–038d0` | 520 | `AUDIO:sbkload` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:038d0–03ad8` | 520 | `AUDIO:hardware` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:03ad8–04434` | 2396 | `AUDIO:midivar` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:04434–049c4` | 1424 | `AUDIO:midieng` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:049c4–08de8` | 17444 | `AUDIO:embed` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:08de8–08df4` | 12 | `WLINK / unresolved contribution`  | OPEN: twelve zero bytes between known embed end and os start; no independent public/fixup defines an object here. |
| `2:08df4–08e86` | 146 | `AUDIO:os` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:08e86–08e88` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:08e88–08ed4` | 76 | `AUDIO:gf1sound` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:08ed4–08f54` | 128 | `AUDIO:voltab` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:08f54–09114` | 448 | `AUDIO:gf1midi` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09114–09314` | 512 | `AUDIO:gf1scale` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09314–09345` | 49 | `AUDIO:gf1note` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09345–09348` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:09348–0936e` | 38 | `AUDIO:divisor` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0936e–09370` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:09370–09374` | 4 | `AUDIO:gf1dma` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09374–09378` | 4 | `AUDIO:gf1voice` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09378–0937c` | 4 | `AUDIO:gf1utils` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0937c–093a2` | 38 | `AUDIO:globals` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093a2–093a4` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093a4–093d4` | 48 | `AUDIO:gf1isr` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093d4–093e8` | 20 | `AUDIO:gf1init` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093e8–093ec` | 4 | `AUDIO:gf1wisr` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093ec–093ed` | 1 | `AUDIO:wdigital` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093ed–093ee` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093ee–093ef` | 1 | `AUDIO:wtimer` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093ef–093f0` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093f0–093f1` | 1 | `AUDIO:gf1wsnd` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093f1–093f2` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093f2–093f3` | 1 | `AUDIO:gf1wuart` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093f3–093f4` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093f4–093f5` | 1 | `AUDIO:gf1wnote` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093f5–093f6` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093f6–093f7` | 1 | `AUDIO:gf1wdma` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093f7–093f8` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093f8–093f9` | 1 | `AUDIO:gf1wvoic` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093f9–093fa` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093fa–093fb` | 1 | `AUDIO:gf1wmem` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:093fb–093fc` | 1 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:093fc–09412` | 22 | `AUDIO:gf1sem` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:09412–09418` | 6 | `WLINK / unresolved contribution`  | OPEN: six zeros. STRONG layout possibility: 2 B alignment + unreferenced 4-B gf1init2 _DATA; not a proven object placement. |
| `2:09418–09426` | 14 | `ass_task_man` _DATA | Class (a), 1 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:09426–09428` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:09470–094a8` | 56 | `ass_pas16` _DATA | Class (a), 2 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:09574–095b4` | 64 | `ass_irq` _DATA | Class (a), 2 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:0964c–096a4` | 88 | `ass_blastold` _DATA | Class (a), 2 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:096a4–09d54` | 1712 | `ass_al_midi` _DATA | Class (a), 1 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:09d54–09e80` | 300 | `ass_awe32` _DATA | Class (a), 2 differing padding bytes; all object contents exact; whole-segment rule. |
| `2:0a6fa–0a6fc` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0a71c–0a724` | 8 | `DOS/CLIB3R.LIB:cstart` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a724–0a730` | 12 | `DOS/CLIB3R.LIB:exit` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a730–0a738` | 8 | `DOS/CLIB3R.LIB:argcargv` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a738–0a73c` | 4 | `DOS/CLIB3R.LIB:rand` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a73c–0a76c` | 48 | `DOS/CLIB3R.LIB:nmalloc` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a76c–0a76e` | 2 | `DOS/CLIB3R.LIB:_8087` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a76e–0a770` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0a770–0a7b4` | 68 | `DOS/CLIB3R.LIB:strerror` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a7b4–0a7c8` | 20 | `DOS/CLIB3R.LIB:stk` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a7c8–0a808` | 64 | `DOS/CLIB3R.LIB:crwdata` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0a808–0aa19` | 529 | `DOS/CLIB3R.LIB:iob` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Stock data report has unbound ___OpenStreams at +20d; overlay candidate closes it (529 B). |
| `2:0aa19–0aa1c` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0aa1c–0aa30` | 20 | `DOS/CLIB3R.LIB:dosret` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aa30–0aa34` | 4 | `DOS/CLIB3R.LIB:umaskval` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aa34–0aa8c` | 88 | `DOS/CLIB3R.LIB:iomode` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aa8c–0aa94` | 8 | `DOS/CLIB3R.LIB:environ` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aa94–0aadd` | 73 | `MATH387R.LIB:dosinite` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aadd–0aae0` | 3 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0aae0–0aae4` | 4 | `DOS/CLIB3R.LIB:amblksiz` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0aae4–0ab40` | 92 | `MATH387R.LIB:math2err` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0ab40–0ab48` | 8 | `DOS/CLIB3R.LIB:noefgfmt` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0ab48–0ab4a` | 2 | `DOS/CLIB3R.LIB:8087cw` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0ab4a–0ab4c` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0ab4c–0ab4e` | 2 | `DOS/CLIB3R.LIB:hook387` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0ab4e–0ab50` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0ab50–0abca` | 122 | `DOS/EMU387.LIB:emu387` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0abca–0abcc` | 2 | `WLINK / unresolved contribution`  | Zero alignment between known contribution extents; not a source segment. |
| `2:0abcc–0abd4` | 8 | `DOS/CLIB3R.LIB:save8087` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Two private CODE-pointer targets use the independently identified 1:6a8da one-byte member; no code public for the helper to bind. |
| `2:0abd4–0abd8` | 4 | `MATH387R.LIB:_matherr` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0abd8–0abdc` | 4 | `MATH387R.LIB:ftos` _DATA | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. |
| `2:0abdc–0abe2` | 6 | `AUDIO:wdigital` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0abe2–0abe8` | 6 | `AUDIO:wtimer` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0abe8–0abee` | 6 | `AUDIO:gf1wsnd` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0abee–0abf4` | 6 | `AUDIO:gf1wuart` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0abf4–0abfa` | 6 | `AUDIO:gf1wnote` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0abfa–0ac00` | 6 | `AUDIO:gf1wdma` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac00–0ac06` | 6 | `AUDIO:gf1wvoic` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac06–0ac0c` | 6 | `AUDIO:gf1wmem` _GF1INIT | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac0c–0ac12` | 6 | `DOS/CLIB3R.LIB:argcargv` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac12–0ac18` | 6 | `DOS/CLIB3R.LIB:fltused` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac18–0ac1e` | 6 | `DOS/EMU387.LIB:386inite` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac1e–0ac24` | 6 | `DOS/CLIB3R.LIB:_8087` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac24–0ac2a` | 6 | `DOS/CLIB3R.LIB:stk` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac2a–0ac30` | 6 | `DOS/CLIB3R.LIB:stinit` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac30–0ac36` | 6 | `DOS/CLIB3R.LIB:environ` XI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac36–0ac3c` | 6 | `DOS/EMU387.LIB:386inite` YI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. |
| `2:0ac3c–0ac41` | 5 | `DOS/CLIB3R.LIB:stinit` YI | LIBRARY_MEMBER; initialized contribution identified, no registered reconstructed source object. Linker-collected registration entry; priority bytes and independently bound target fixup checked. Final zero byte lies at 2:ac41 and is not physically stored. |

Every zero alignment interval above was checked for zero bytes; contribution fixup sets were checked separately. The two OPEN zero regions must not be silently called source padding. In particular a four-byte all-zero contribution with no public/reference cannot be uniquely located merely by searching zeros. Its possible gf1init2 ownership is an inference from size/order, not an established binding.

The logical-only tail is `2:ac41–ac42` (one zero byte completing the last stinit YI pointer), `2:ac42–ac50` (14 B alignment before _BSS), and `2:ac50–b000` (944 B at the beginning of BSS). `cstart` independently names _edata at `2:ac50`. The older LINK_REPORT’s 44,097-byte physical denominator is correct; statements describing all `0xb000` bytes as physically file-backed are shorthand for rounded logical page coverage. [ranges.json](ranges.json) contains the machine-checkable full partition including all already-verified source ranges. Data embedded in obj1’s function extents/prefixes is governed by the separate code-prefix/jump-table rules and is not part of this obj2/verified_data denominator.

## 7. What can honestly be closed

**One independently supported binding candidate:** `___OpenStreams` (registry spelling `__OpenStreams`) = `2:1c8930`, Watcom 9.5 `DOS/CLIB3R.LIB:stinit` _BSS +0. Eleven absolute references in six whole-code byte/site-matched members agree: fopen, fclose, allocfp, initfile, ioexit, flushall. The address was established from these callers plus the historical public definition, without fitting iob contents. [binding_candidate.json](binding_candidate.json) records every callsite. The stock `segment_report` with [overlay.json](overlay.json) changes iob _DATA at `2:a808` from `MISMATCH (+20d target ___OpenStreams unbound)` to `VERIFIED, 529 B, 1 relocation`; stinit’s 4-B BSS also verifies. No registry edit was made. This is library identity/target closure, **zero reconstruction credit**, and it affects none of the fourteen functions.

**No source candidate is justified:** the remaining reconstructed data differences are emitted padding residue, and no authenticated source input found here reproduces it. Existing bindings cannot repair it. All fourteen stay CODE_BYTES_MATCH; all 625 STRICT functions remain recoverable unchanged.

Reproduction: `python -B build/workers/databind/audit.py`; add `--fresh` for the nine affected DOS builds; `object_evidence.py`; `sizes.py` for six DOS size observations; `libraries.py`; `binding_candidate.py`; `historical_inputs.py`; then `render_accounting.py`. All outputs stay under this worker directory. The direct stock command `python -B tools/match.py --obj build/workers/databind/fresh/ass_sndsrc.obj --json build/workers/databind/ss_stock.json` reports 14/17 STRICT, 1,354 B; the same three unresolved functions. The unmodified verifier test suite ran 25 tests successfully (`test_match.log`; pre-existing unclosed-file ResourceWarning only).
