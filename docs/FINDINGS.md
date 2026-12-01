# Findings (evidence log)

Levels: PROVEN (independently reproducible check), STRONG, HYPOTHESIS, NEGATIVE (tested and rejected), OPEN.
Each entry names the command or artefact that supports it.

## Oracle and container (2026-11-26)
- PROVEN `assets/D3D.EXE` 685121 bytes, sha256 698979d9…0462701. MZ stub 0x0-0x28b2 (10418-byte image), LE header at
  0x28b8 (dword at MZ+0x3C). `python tools/le.py` accounts for every file byte: header+loader 0x28b8-0x2b95,
  fixup section to 0x2f711, 239 zero bytes, data pages 0x2f800-EOF. No overlay, no debug info, no non-resident names.
- PROVEN two objects: obj1 code base 0x10000 vsize 0x6c445 (109 pages); obj2 data base 0x80000 vsize 0x1c99d0
  (11 pages, 0xb000 file-backed = initialised data; rest BSS; ESP = obj2:0x1c99d0). EIP = obj1:0x62e00 (cstart).
- PROVEN 21046 internal fixups, all source type 0x07 (32-bit offset); none are selector/import fixups.
- PROVEN provenance: archive.org item `lameduke` (lameduke.zip, md5 81a0a391cd064b4279b6f995fada7eda) contains a
  D3D.EXE identical to the oracle, dated 1994-12-30 18:38; SETUP.EXE 1994-12-29 15:01; DOS4GW.EXE 1994-05-31;
  GAME.CON 1994-12-30 19:47 (after the EXE); TILES001.ART 1995-01-01; demos to 1995-01-02.
- PROVEN resident module name `game` (linked output was GAME.EXE).
- PROVEN distributed DOS4GW.EXE = DOS/4GW 1.95 (Nov 23 1993), byte-identical to `C:/tools/watcom-10.0/BIN/dos4gw.exe`.
- OPEN the 10418-byte MZ stub matches no installed WSTUB.EXE (9.5b 10386, 10.0 10610 bytes).
- STRONG Watcom string-literal padding contains stale source-buffer bytes (e.g. "elp" before "Demorec mode on"), as
  documented for Watcom 10.0 `-ot` in other projects: data matching will depend on exact source text.

## Runtime library (2026-11-26)
- PROVEN runtime = Watcom 9.5-family: banner "WATCOM C/C++32 Run-Time system ... 1988-1993" occurs only in 9.5b CLIB
  (10.0/10.0a say 1988-1994, 10.5+ 1988-1995). `libscan.py --compare` 9.5b vs 10.0 CLIB3R: 9.5b has 86 exact+sites
  whole-member hits, 10.0 only trivially small ones. With MATH387R/MATH3R: 104 exact+sites members, 20,790 bytes
  (`build/scan/clib95b.json`). Runtime occupies roughly obj1:0x62d8d-0x6b685, cstart at 0x62e00.
- SUPERSEDED (2026-11-26, see 'Patch level' below: the runtime is 9.5 GA, the install named watcom-9.5b is unpatched) runtime patch level is 9.5b, not 9.5c: the 9.5c (1994-06-30) CLIB3R replacement library (c32_c.zip
  3CRDL.C, an OMF library) has changed versions of scnf, sbrk386, nmalloc, grownear, fputs; none of them occurs in the
  target while their 9.5b versions match exact+sites. (close and fclose are unchanged and match in both.)
- OPEN 3 masked (sites-differ) members: sscanf, initrtns, chk8087; unexplained runtime gaps in 0x62d8d-0x6b685.

## Compiler calibration (2026-11-26)
- PROVEN Watcom 9.5 (`watcom-9.5b` BINNT/WCC386.EXE, banner "Version 9.5") with `-4r` compiles
  `kenbuild-20241213/BUIL0422/ENGINE.C` (+ its BUILD.H, NAMES.H) into an object identical to Ken's original
  `BUIL0422/ENGINE.OBJ`: all segments, 2950/2950 fixups, 88/88 functions (`tools/objcmp.py … --funcs`).
  Ken's makefiles say `wcc386 engine /4r` and `masm a.asm;`.
- PROVEN discriminating probe: the same BUIL0422 source with `-4r` under wc100 / wc100a / wc105 / wc106 reproduces only
  13 / 11 / 13 / 13 of 88 functions. Watcom 9.5 code generation is distinguishable from 10.x, so any byte-exact
  match of 1994 engine code identifies the 9.5 code generator.
- OPEN which flags the Duke game code used.

## Engine (2026-11-26)
- PROVEN target map version 5 (all assets/*.MAP start with 05 00 00 00). Per buil1995/BUILD.TXT: map v5 introduced
  9/16/94 (CONVMAP5), v6 on 1/1/95. So the target's engine is between the Oct-94 BUILD.H
  (build_1994_10_17_partial, map v5) and the 1995-03-28 ENGINE.C (map v6). BUILD.TXT dates every engine change
  between them (gotsector 11/9/94, parallax tiling 11/23/94, floor sprites 11/29/94, MAXWALLS 8192 12/23/94,
  startumost/dmost to short 1/3/95, …).
- NEGATIVE `buildold_12_30_94` is not a Dec-94 engine snapshot: its GAME.C is dated 1994-09-01, BUILD.EXE 1994-08-28,
  only SETUP.DAT is from 12/30/94; no ENGINE.C/OBJ.
- NEGATIVE `SRC_9403/ENGINE.OBJ` (FILESLST date 1995-03-21) is a March-1994 build (44 KB code, includes NAMES.H like
  BUIL0408/0422); 0 function hits.
- PROVEN historical ENGINE.OBJ files give only small exact hits: BUIL0801 9 functions/790 bytes (ksqrt, krand,
  getmousevalues, netoff, comsend, convalloc32, simulateint, getcrc, uninstallbicomhandlers). Engine code lies at
  about obj1:0x34000-0x4a000.
- OPEN BUIL0801/A.OBJ matches at obj1:0x6b931 only masked (sites differ): A.OBJ is placed after the runtime and
  differs from the Aug-94 version.

## Audio library (2026-11-26)
- PROVEN the target links the Apogee Sound System (multivoc, FX_MAN, BLASTER, GUS/GUSWAVE/GUSMIDI, PAS16, AdLib,
  PC speaker, Sound Source, AWE32, MPU-401, task manager, DMA, DPMI, ll_man). ASS 1.04 AUDIO_WF.LIB
  (gamesrc-ver-recreation origlibs) gives 31 whole-module exact+sites hits (22.6 KB) and 343 per-function
  exact+sites hits (48.1 KB); later versions give fewer. Region obj1:0x4dea4-0x62b9c.

## Layout (STRONG, from scans)
- obj1 0x0000-0x0010 cstart BEGTEXT; ~0x10-~0x34000 game code (Duke-specific, no historical source);
  ~0x34000-~0x4a000 Build engine (ENGINE.OBJ); ~0x4a000-0x4dea4 unidentified; 0x4dea4-0x62b9c Apogee Sound System;
  0x62d8d-0x6b685 Watcom 9.5 runtime; ~0x6b685-0x6c445 Ken's A.OBJ (assembly).
- `tools/funcmap.py`: 1284 candidate function starts, 404 KB reached by recursive descent, 1326 jump-table entries,
  39 KB unreached (dead functions or data in code).

## Worker results 2026-11-26 (verified by the integrator)
- PROVEN runtime census (docs/RUNTIME_CENSUS.md): obj1:62d8d-6b685 = 125 Watcom 9.5b CLIB3R/MATH387R/EMU387/MATH3R
  contributions (35,001 bytes) + zero alignment; 46 runtime data contributions in obj2 (2,296 bytes). The three
  "masked" libscan members were a scanner limitation (OMF target method 4 keeps the addend in the field; Easy OMF
  LOC=5 fields are dwords), not version differences. libscan.py classify() still has this limitation (OPEN fix).
- PROVEN obj1:49c84-4e168 = four Creative AWE32 modules (nrpn, sbkload, hardware, midieng) shipped inside ASS 1.04's
  AUDIO_WF.LIB, compiled by MetaWare High C (dosomf v2.05b, hc2.5k -O6 -386). So the engine ends before 1:49c84.
- PROVEN MZ stub = Watcom 9.5b BINB/WSTUB.EXE load image + relocations (D3D[0x40:0x28b2] == WSTUB[0x20:]) with the MZ
  header grown from 64 to 96 bytes (as WLINK writes it). Linker build OPEN.
- PROVEN MASM 5.10 (`masm a.asm;`, under MS-DOS Player) reproduces BUIL0422/A.OBJ byte-for-byte; reconstructed
  Dec-94 A.ASM = 20/20 STRICT, 3,520 bytes (unit a_asm). The target's A.OBJ differs from every surviving A.OBJ
  (Apr/Jun/Jul/Aug-94, Sep-95..Dec-95) as a whole unit.
- STRONG game layout (docs/GAME_MAP.md): game 1:00010-33e5c in seven TUs ~ GAME(+PREMAP) 00010-14fb0, SECTOR
  14fb0-1f280, PLAYER 1f280-25160, ACTORS 25160-2ba30, SOUNDS 2ba30-2c1c0, MENUES 2c1c0-2e700, GAMEDEF 2e700-33e5c;
  engine starts at 1:33e5c (keyhandler IRQ). Map structs (v5): sector 37, wall 35, sprite 38, extra 10 bytes.
- PROVEN game compiler profile reproducing 9 probe functions: wc95b `-4r -s -otexan` (also -otexa / without -s);
  -4r alone, -ot, -ox, -3r/-5r fail; wc100/100a/105/106 fail USRHOOKS_GetMem at +1. Packing 1 byte (-zp1 default).
- FIXED verifier gap found by the game worker: a candidate shorter than the original function could pass as STRICT.
  match.py now requires the extent end to be a confirmed boundary (bound next public, bound symbol, funcmap start
  or object end); negative control tests/test_match.py::test_truncated_candidate.
- ADDED (2026-11-26) module-last extent rule: the last public of a segment may end before a zero-padding gap when
  every gap byte is zero without fixups, the next known boundary is exactly the end rounded up to 2/4/8/16
  (minimal padding) and the candidate's last byte is non-zero (it cannot absorb padding). Controls:
  tests/test_match.py::ObjectEndControls (positive DPMI_UnlockMemory; truncated segment and absorbed-padding
  negatives). Turns the audiolib "terminal extent" CODE_BYTES_MATCH cases STRICT; no verifier check was removed.

## Audio library (audio worker 2026-11-26, integrated; details docs/AUDIOLIB.md)
- PROVEN audio region 1:49c84-62d8d holds 56 code members in link order: Creative PAWE32 (MetaWare High C, 4),
  Gravis GF1_OSF SDK (30, incl. 3 assembly), then Apogee C modules USER, TASK_MAN, SNDSRC, PITCH, PCFX, PAS16, MUSIC,
  MULTIVOC, MPU401, MIDI, LL_MAN, IRQ, GUSWAVE, GUSMIDI, GUS, FX_MAN, DPMI, DMA, BLASTER, AL_MIDI, AWE32, ADLIBFX.
  38 members are whole-code+sites identical to ASS 1.04's members.
- STRONG the Apogee modules were compiled by their author with Watcom 10.0 GA (13 complete target code segments
  reproduce with wc100; wc95b reproduces 0 whole 1.04 segments, wc100a reproduces 1.04 but not the target's USER).
  So library and game used different compilers: the game/runtime are Watcom 9.5b.
- PROVEN the target library predates 1.04: earlier MULTIVOC voice layout, GUSWAVE 84-byte voices (VOC only),
  GUSMIDI reads ULTRASND.INI, 12-card FX enum without SoundScape, no *_VoiceAvailable, PITCH table computed with pow.
- Creative and Gravis members are binary vendor libraries: identity only (config/library_symbols.json).

## Data padding and holes (gamedef worker 2026-11-26, PROVEN)
- Watcom 9.5b CONST padding: within an LEDATA record, alignment gaps keep the bytes at the same positions of the
  reused record buffer (e.g. "cto" from "actor"). Replaying the buffer explains all 123 padding bytes of GAMEDEF's
  CONST pool (66 nonzero) from the ordinary source literals: natural literals reproduce it; no steering needed.
- Alignment at a record transition leaves an OMF hole (no LEDATA); Watcom 9.5 WLINK `system dos4g` writes zeros
  there (natural link check). tools/match.py now models data-segment holes as linker zero fill (DATA_HOLES_ARE_ZERO;
  CODE holes still rejected; control tests/test_match.py::test_data_hole_model). SOUNDS' explicit trailing NULs are
  probably unnecessary under this model (to re-check).
- GAMEDEF private state: last_used_text = 2:b1df0 (STRONG, BSS group-layout controls).

## Compile environment and BSS layout (2026-11-26)
- PROVEN Watcom 9.5b CONST padding residue depends on the compile path: the same GAMEDEF source compiled from a
  22-character-longer directory changes 4 covered padding bytes; from a short directory it is deterministic and
  oracle-identical. tools/wcc.py therefore stages every C compile into one fixed directory (build/cc/s, fixed TMP
  build/cc/t, fixed object name, lock file); override with LAMEDUKE_STAGE. Results are reproducible only for the
  same stage path length; the original path is unknown (OPEN; the residue may constrain it).
- PROVEN (sounds worker, docs/BSS_LAYOUT.md, tools/bssrule.py) Watcom 9.5b orders _BSS by size bucket, newest
  22-slot declaration page first, then ascending 12-bit identifier hash modulo 211; -ot adds type-based alignment
  (6 bytes for far pointers). Predicts all 293 _BSS and 12 _DATA publics of three BUIL0422 objects. Differs from
  the 10.x rule (25-slot pages, % 241).

## CONST residue model (sounds worker 2026-11-26, docs/CONST_RESIDUE.md)
- PROVEN all 226 covered CONST padding bytes of the five integrated 9.5b units are explained: 143 by earlier LEDATA
  writes in the same reused packet buffer, 83 by the initial contents ("seed") of freshly allocated compiler memory.
  The target has 0 in every seed position. The NT-hosted 9.5b compiler leaves heap garbage there, so its output
  depends on the environment (path lengths etc.). Only a path-tuned NT stage reproduces all five pools (not adopted:
  fragile). HYPOTHESIS: the original ran the DOS-hosted compiler (zero fresh memory) -> worker doshost tests BINB
  under DOSBox-X.
- PROVEN residue cannot uniquely identify the December environment (three different environments reproduce every
  pool). Ken's Apr/Aug-94 ENGINE.OBJs record THEADR engine.c, D:\engine.c and c:\watcom\h.
- PROVEN SOUNDS' explicit NUL extensions are still required under every tested environment (removing them changes
  CONST at +27f.. under the reproducing stage): they model real source content of unknown spelling (OPEN).
- Watcom 9.5b BINNT hangs on stage path components of ~69 characters (keep stage paths short).

## DOS-hosted 9.5b compiler under MS-DOS Player (2026-11-26) — NEGATIVE
- Watcom 9.5b's DOS-hosted compiler is C:/tools/watcom-9.5b/BIN/WCC386.EXE, bound to the Phar Lap 386|DOS-Extender
  (strings "Phar Lap Software 1986-92"; BIN/WCC386P.EXE is only a launcher for wcc386.exe; 9.5b has no BINB wcc386).
- Under C:/tools/nmlgcdos/msdos.exe it exits silently with status 1 and no output for every tried option set:
  default, -x (EMS/VCPI/XMS), -d, -x -d, -x -v6.22 (BUIL0422 ENGINE.C, -4r). HX HDPMI32 as a DPMI host under
  MS-DOS Player fails with "HDPMI32: insufficient memory" (-x). Prior evaluation (C:/tools/dos-backends/REPORT.md)
  also found MS-DOS Player has no DPMI host. MS-DOS Player stays the backend for 16-bit real-mode tools (MASM 5.10);
  the extended compiler needs DOSBox-X (worker doshost).

## Canonical DOS host (doshost worker 2026-11-26, adopted)
- PROVEN Watcom 9.5b's DOS compiler (BIN/WCC386.EXE, bound Phar Lap extender; DOS/4GW rejects it) under DOSBox-X
  reproduces Ken's BUIL0422 ENGINE.OBJ completely: code, data, all 2,950 fixups, THEADR engine.c and all 16 dependency
  paths (D:\engine.c, c:\watcom\h...); only the dependency timestamps differ. Its CONST residue is stable under path
  and mtime changes (50 builds). It is the canonical wc95b host (tools/doshost.py via tools/wcc.py; median 1.7 s per
  compile; LAMEDUKE_HOST=nt selects the fast NT compiler for exploration, which gives identical code).
- PROVEN under the DOS host, SOUNDS CONST verifies (12 STRICT) and GAMEDEF's CONST picked up 50 bytes of the
  worker's con_dispatch.inc: inlining both .inc files into gamedef.c restores the verified CONST (9 STRICT). The
  record buffer residue therefore constrains source-file structure: the original GAMEDEF was a single file
  (no such includes). Avoid private .inc splits in reconstructed sources.

## NEAR census (semir worker 2026-11-26)
- tools/semir.py (ported from rayman_recon) classifies all 125 registered NEAR functions: 62 SOURCE, 21
  ALLOCATION-ONLY, 18 LAYOUT, 24 UNKNOWN (docs/NEAR_CENSUS.md). Controls: all 468 STRICT functions report EXACT;
  constant, statement-order and local-width mutations report SOURCE at the right effect.
- A 9.5b allocator tracing probe works on the NT compiler (identical code to DOS); full cgtrace/explain port estimated
  1-2 weeks; targeted hooks 2-4 days (start with wallfront).

## GAME findings (range workers A/B + merge, 2026-11-26)
- STRONG the original GAME source repeats several bodies written out in full rather than compiler-inlined:
  update_timer_input (6 copies in timerhandler), minitext/gametext/numtext/draw_weapon_tile, the view drawing in
  displayrooms, the status-9 walk inside domovethings, the network packet decoder (5 copies). Watcom 9.5b -oe=N does
  not reproduce these (it inlines different callees at every threshold). Modelled as macros (likely the original
  form, cf. Duke 1.5's macro-heavy style).
- PROVEN saveplayer/loadplayer store order (board[5],[6],[7] then game[7]) is the only one of 12 orders that matches.
- Dead code: wait_for_players, playback_demo and spawn_random_effects have no inbound reference in obj1.
- Verifier fix: own data-segment placement could be locked by a reference from a still-NEAR function; match.py now
  presets the unique content-verified base when references imply conflicting bases (all references still checked).

## Allocation ties (gamefix2 round 2, 2026-11-26)
- PROVEN (cg95 traces) the last few bytes of movemusic, getinput, update_air, wakeactors, hitradius are register
  ties among equal-priority temporaries (~45-60 per function) broken by the 9.5b sorter's order over the whole
  function. Local spelling searches (270 and 360 combinations) and all 720 declaration orders (movesector) do not
  move them. Lever to try: replay the sorter (cg95 replay reproduces it) to find how many/which extra equal-priority
  values flip a tie, then look for natural source elsewhere in the function that creates them (the original may
  differ upstream). Large SOURCE-class functions are the better investment meanwhile.

## Patch level: everything is unpatched Watcom 9.5 GA (2026-11-26, integrator) — CORRECTS earlier "9.5b" claims
- PROVEN BPATCH -q (C:/tools/watcom-9.5b/BINB/BPATCH.EXE under MS-DOS Player) reports both C:/tools/watcom-9.5b
  BINNT/WCC386.EXE and BIN/WCC386.EXE (the canonical DOS host) as "has not been patched": the install is 9.5 GA
  despite its directory name. Its CLIB3R lacks the liballoc/heapen modules added by patch a and has the pre-patch
  versions of all 23 members patch a replaced; the target contains those pre-patch versions and none of the a or c
  replacements. So the target's runtime library is 9.5 GA (unpatched), not 9.5b.
- PROVEN the official patch kits (archive.org Watcom_C_9.5 c32_a/b/c; WCC386NT.A/.B/.C applied in order with BPATCH)
  give compilers 9.5a/9.5b/9.5c (derived installs C:/tools/watcom-9.5a-nt, watcom-9.5b-patched-nt, watcom-9.5c-nt;
  toolchain installs wc95a, wc95b_p, wc95c). On Ken's untouched BUIL0422 ENGINE.C -4r they reproduce only 38/38/36 of
  88 functions versus 88/88 for GA: Ken compiled with the unpatched GA compiler in April 1994. On all integrated game
  units the patched compilers also give fewer STRICT functions than GA (e.g. GAME 19 vs 26). NEGATIVE: the patch level
  does not explain the remaining read-modify-write / allocation residue in GAME.
- Consequence: the profile name wc95b means "the 9.5 GA install in C:/tools/watcom-9.5b" (kept for hash pinning).

## Game code-shape rules (gamefix3, 2026-11-26)
- PROVEN (A/B) Watcom 9.5 compares a `short` against an enum constant in 32 bits but against a #define literal in
  16 bits (and byte bit tests); the original uses the 16-bit/byte forms: tile and flag constants were #defines
  (PLAYER, GAMEDEF size fixes). Check every enum compared against short/char in all units.
- STRONG the original's in-function copies (shoot inside processinput, parse inside execute, setanimation inside
  operatesectors) keep their parameters in fresh temporaries (no constant folding): written-out macro/copy bodies
  with argument variables, consistent with the GAME findings.
- STRONG SECTOR's sprite-list loops are top-tested while loops.

## GAME inlining structure (gamefix4, 2026-11-26)
- STRONG the original GAME was built with user-function inlining whose results do not inline again: inittimer,
  uninittimer and FTA are never called in the oracle; record and move_status9 are expanded only in domovethings,
  displayrooms only where drawn from a loop. NEGATIVE: no single global -oe=N reproduces the selection with our
  source (gameexit/write_userdefs become inlinable at 26 before FTA at 32), so written-out copies remain the model.
- PROVEN moveeffectors' compare tree needs the empty labels `case 1: case 7:` (split at 15, oracle body order);
  spawn returns void; sector wallptr/wallnum are signed short in GAME's view.

## First natural link (link worker 2026-11-26, docs/LINK_REPORT.md)
- PROVEN Watcom 9.5 GA WLINK `system dos4g` + OPTION DOSSEG, NODEFAULTLIBS, explicit FILE order and LOADONCALL
  reproduces the full 0x28b8-byte MZ prefix (stub, 96-byte header, relocations), the LE object flags and A.ASM's CODE
  segment landing last in obj1. 152 symbols remain undefined (149 game globals only declared extern, MULTI's two
  real-mode template names, ENGINE printext16_). With UNDEFSOK the image is 637,549 bytes (oracle 685,121); fixed-offset
  agreement obj1 4.77%, obj2 file-backed 18.4%; at function starts STRICT code agrees 85%.
- Ordering facts: GAME starts at 1:00010 as in the oracle; SECTOR is the first shifted unit (net code deficits
  SECTOR 736, GAMEDEF 733, ENGINE 713 bytes). CONST order differs from the first byte (GAME's pool must come first).
  The oracle's stack is larger than the stock 4 KiB (ESP differs by 0x974d0 -> option stack / BSS ownership).

## Data ownership (dataown worker 2026-11-26, docs/OWNERSHIP.md)
- STRONG a code-less object (src/global/global.c; file name HYPOTHESIS, cf. Duke 1.5 GLOBAL.C) defines the shared game
  storage: _DATA 2:023dc-02838 (1,116 B) and _BSS 2:0ac70-a57c3 (633,683 B), one Watcom size-bucket sequence that
  interleaves storage used by every game unit. Both segments VERIFIED. Linked after ACTORS.
- Ownership of all 149 previously undefined game globals assigned with evidence; link undefined symbols 152 -> 58
  (56 GAME string names still provisional externs + 2); 2 if GAME's strings are literals, but then the compiler merges
  duplicate strings the original keeps (CONST fails): OPEN.
- STRONG GAME's code range holds a second object, probably starting at 1:0f160 (own string pool 2:00648-006a8, _BSS
  mspos at 0ac60). OPEN: every _BSS contribution after GAME's starts paragraph-aligned in the oracle (ours: 4).
- Registry: 13 alias bindings dropped (one address = one symbol); SoundToggle/camerasprite kept as field aliases
  inside GLOBAL objects. match.py's BSS layout check now accepts names strictly inside one of the segment's own
  objects (field aliases); names at object starts or outside objects still fail. verify.py now records VERIFIED data
  segments per unit and fails on their regression.

## Inliner facts (gamefix7, 2026-11-26)
- PROVEN timerhandler (2,496 B STRICT) is the compiler's inline expansion of update_timer_input() six times
  (update_timer_input at 1:000d0 is never referenced): with calls and -oe>=150 the code is identical; the inline
  starts a new basic block, which keeps `inc/add [totalclock]` as memory operands (no volatile needed).
  Reproduced in the canonical profile with do{}while(0) blocks (COMPILER_STEERED). OPEN: whether the original GAME
  profile used a large -oe threshold (would make several written-out copies natural).
- STRONG Watcom 9.5 never inlines a function containing a string literal (explains the kept calls to gameexit,
  show_help, read/write_userdefs, loadlookup); functions defined after their caller can still be inlined.
- copybuf pragma is Ken's 1994 form without a modify clause (BUIL0422).

## Link layout rules (link2 worker 2026-11-26, docs/LINK2_REPORT.md)
- PROVEN Watcom 9.5 GA emits a paragraph-aligned _BSS under -ot when the unit defines a double or a far function
  pointer; WLINK honours each contribution's OMF alignment. Which early units had such a definition: OPEN (40 bytes).
- PROVEN FILE order controls same-named segment order (CONST starts with GAME's pool once its literals exist); DOSSEG
  is redundant here; the stack is the stock 0x1000 after paragraph-rounded _end (2:1c89c4 -> ESP 0x1c99d0 exact).
- PROVEN string merging: Watcom 9.5 merges duplicate literals within a unit (reuse_duplicate_strings). With real
  literals and `#pragma off(reuse_duplicate_strings)` scoped at prelevel, undefined symbols 58 -> 2 and file-backed obj2
  agreement 15% -> 99.4%, but GAME loses 10 STRICT (pool differs by 110 bytes). Not adopted. HYPOTHESIS (preferred):
  the duplicates are natural because GAME's range holds two objects (second from ~1:0f160 with its own pool
  2:00648-006a8); literals are merged only within one object.

## GAME is two objects (gamesplit worker 2026-11-26)
- STRONG the GAME range holds two objects: GAME 1:00010-11380 and a second object 1:11380-14fad (xyzmirror ...
  prelevel, enterlevel, check_file_id; Duke 1.5 PREMAP.C order; src/game/premap.c, name HYPOTHESIS). Evidence: disjoint
  CONST pool users (2:00004-00648 vs 2:00648-006a8), mspos _BSS at 2:0ac60, paragraph-aligned object starts. Boundary
  0f160 is equally consistent with the verifier; 11380 chosen (Duke order, jump-table alignment odds).
- PROVEN with the split and plain string literals (no pragma), both CONST pools VERIFIED (GAME's 1,604-byte pool newly
  verified); the natural link has 2 undefined symbols (SoundToggle, camerasprite) and file-backed obj2 agreement
  99.67%, 2:00000-01490 byte-identical. OPEN: why 9.5 keeps two identical banner/unknown_parameter literals apart in one
  unit but merges bonus_percent/bonus_points.

## GAME's inlining is real compiler inlining (oeprobe worker 2026-11-26) — supersedes the macro model
- PROVEN GAME written with ordinary function calls and compiled with Watcom 9.5 GA `-4r -s -otexan -oe=N`, N >= 2500,
  reproduces the oracle's complete intra-object call/inline pattern (0 differences over all caller/callee pairs),
  given (a) the two-object split at 1:0f160 (nothing is inlined across objects; prelevel inlines spawn, so spawn is in
  object 2 — this decides the boundary over 11380) and (b) real string literals. New profile game_oe (-oe=3000) for
  GAME and PREMAP; 30 STRICT (was 29), timerhandler STRICT as six plain calls, displaystatus newly STRICT.
- 9.5 inliner rules (mini tests / A/B): a callee is inlined if its expression-tree node count <= N (plain -oe = 20;
  -oe=N overrides the e in -otexan; no per-caller budget); depth 1 (copies keep inner calls); never inlined: functions
  owning static data (string literals, static locals, initialised local arrays); CORRECTED (oeunits): recursive functions ARE
  inlined one level deep, the copy keeping its self-calls as calls; definition
  order, static, parameter count do not matter; a call stays a call when run-time address arithmetic precedes it in the
  same expression (sprite[i].owner = findlocator(...)).
- Functions with no callers (wait_for_players, playback_demo, strget, network_move_loop, numtext copies,
  spawn_random_effects, reset_player_motion, render_camera_tile copies) are inline sources, not dead code.
- Other units: PLAYER/SOUNDS unaffected by N; MENUES/ACTORS change at N>=100 (untested); GAMEDEF crashes wcc386 at
  N>=1500 (recursive parse); SECTOR not explained by large N (open). wcc386 9.5 can hang: always use timeouts.

## Ken-Build ancestry (kengame worker 2026-11-26, docs/ANCESTRY.md)
- PROVEN Ken's Build demo GAME.C shares code with LameDuke: inittimer, uninittimer, initlava (Jun-95 source, -oe=3000,
  exact) and movelava (Ken's text, 16 drops / base colour 64, STRICT 1,248 B). Original names adopted (initlava,
  movelava, lava* globals); MENUES _BSS still VERIFIED under Ken's names.
- PROVEN movelava matches only with Ken's 1994 copybuf pragma without a modify clause (`parm [esi][edi][ecx]`); Watcom
  itself unrolls Ken's loops (hand-unrolled source was the wrong model).
- STRONG semantic correspondences: update_timer_input = Ken's keytimerstuff, domovethings_multiplayer = getpackets,
  network_move_loop = sync, record/playback/wait_for_players/findplayer/operatesectors case 9 follow Ken's code.
  Naming hazard: our svel/player_svel is Ken's vel/syncvel (forward) and our vel is Ken's svel (strafe).

## All game units are -oe=3000 natural-call sources (oeunits worker 2026-11-26)
- PROVEN MENUES (N>=90), PLAYER (>=485), SECTOR (>=~1520), GAMEDEF (>=~1330), SOUNDS (any) and ACTORS (>=101, one comma
  steer for addweapon) compile with natural calls under -oe=3000 to the same STRICT sets and verified data as their
  macro/alias versions: draw_and_probe, draw_menu_slider, shoot, update_air, spawn_pistol_tracer, operatesectors,
  checkhitswitch, getlabel, keyword, parse/move_actor, ifhitbyweapon, spawn_blood, guts are inline sources. One N fits
  the whole game; operate_helpers.h and the #pragma aux aliases are gone.
- PROVEN recursive functions are inlined one level deep and the copy keeps its self-calls (oracle self-calls:
  operatesectors 2, parse 40, parsecommand 5) — the earlier "recursive callees are not inlined" was wrong.

## Engine compiled without inlining (engfix3 2026-11-26)
- PROVEN the engine profile (-4r -s -or, no -oe) reproduces all 181 intra-engine calls; every tested -oe threshold loses
  STRICT matches (consistent with Ken's makefiles). Engine plateau at 81/103: remaining NEAR are allocation ties
  (scansector 7 B, hline 8 B confirmed by cg95), rotatesprite 35 bytes long (three shared returns), and the VESA buffer
  binding (naming it moves it in BSS). 8 dated snapshots and 30 historical objects compared; no closer December form.

## Allocator lever: use counts (plactfix 2026-11-26)
- PROVEN reducing the number of uses of a variable lowers its allocator "savings", changing the register assignment order
  and flipping ties elsewhere in the function (movemusic STRICT via playmusic(ps[screenpeek].music) instead of a song
  local; moveplayers followed). Prefer use-count changes over expression respellings for allocation ties.
- klabs is declared only by #pragma aux (no prototype), as in Ken's PRAGMAS.H -> oracle's `mov ax; cwde`.

## One set of records (unify worker 2026-11-26)
- The player record, map v5 types and ud/menu/sound records are defined once in src/game/records.h (struct tags and
  macros only, no symbol slots); all game units and GLOBAL include it; objects identical to before (segment bytes,
  fixups, publics, externs). Field renames applied by byte offset (fixes swapped scuba_on/jetpack_on, fta/ftq, opos*).
- OPEN type conflict: sector wallptr/wallnum are unsigned in Ken's BUILD.H and for SECTOR, but GAME's moveeffectors
  needs signed loads (oracle mov+cwde); records.h keeps unsigned and moveeffectors has (short) casts (COMPILER_STEERED).
- OPEN prototypes still differ between units (spritesound, getincangle, getangle, spawn, myos, EGS ...): changing them
  changes code; the original may have had per-unit declarations or a shared header with different types.

## Watcom 10.0 GA _BSS rule differs from 9.5 (audfix worker 2026-11-26)
- PROVEN a calibrated 10.0 GA BSS order rule predicts 163/163 fixture symbols vs 38/163 for the 9.5 rule; with
  declaration reordering all 18 Apogee _BSS layouts verify (build/workers/audfix/calibrate_bss.py; docs/units/audfix.md).
- Audio library 330/375 STRICT; 32 CODE_BYTES_MATCH held by 18 terminal extents (module-last functions whose end is not
  a confirmed boundary) and 14 CONST references; remaining data mismatches are compiler padding.

## SECTOR/GAMEDEF NEAR round 2 (r2secgd, 2026-11-26; worker files build/workers/r2secgd/, integrated)
- STRONG GAMEDEF's `CON_NEXT()` is `break` with `return 0;` after the switch (Duke 1.5 parse style): reproduces the
  oracle's 40 separate parse self-calls in parse and execute (was 21) and the killit prologue; unaligned
  instructions parse 1759 -> 744, execute 1231 -> 788. Positional byte-diff counts rise because later bytes shift.
- HYPOTHESIS (local evidence PROVEN) GAMEDEF saw the 18 game functions it calls without prototypes (old-style
  `extern short EGS();`): the oracle computes every EGS argument in 32 bits without narrowing and loads `*insptr`
  as a long for shoot/spawn/addweapon. Declared only in gamedef.h; other units keep their prototypes (OPEN: what
  the other units saw).
- PROVEN blockers: activatewarpelevators, operateforcefields (exact code), checkhitceiling, transnum and move_actor
  are held only by a neighbour's jump table falling inside their extent (operatesectors, cheatkeys, checksectors,
  parsecommand, parse).
- NEGATIVE ~40 checkhitswitch toggle-loop forms: none folds the `wall` base into each access across the jump table
  (size now exact 1632, 10 instructions differ). parse allocation needs j's savings above x's (x 708, i 512, j 408);
  extra j assignments incl. the Duke IFP `j = 1` chain leave j at 408. checkhitceiling (AH vs BL zero register) and
  checkhitwall (savings tie t83/t249) retraced without a natural fix.

## GAME NEAR round 2 (r2game, 2026-11-26; worker files build/workers/r2game/, integrated)
- PROVEN movetransports STRICT by declaration order alone (`long p, k; short i, j, m, sect; long otherlotag,
  sectlotag;`); only 6 of 72 orders also keep its inlined copy in domovethings. Declaration order flips register
  ties that statement/operand respellings cannot reach (64 operand-order combinations compiled identically).
- PROVEN wait_for_players STRICT via operand order of getpackets' bit tests (tests 1, 2, 4 Ken's
  `(tempbuf[k>>3] & (N<<(k&7))) > 0`, test 3 mask-first). A callee's operand order can change its inline copies
  while its own code stays identical. Cost: waitforeverybody now +16 bytes (diffs 1057 -> 1158), sync 1604 -> 1685.
- closedemowrite STRICT is COMPILER_STEERED (marked in source): the level/volume if/else sits in `do{}while(0)`
  after `reccnt--`; without that block boundary the 9.5 scheduler splits `sub [reccnt],edx` (+16 bytes).
- STRONG playback's remaining difference is a register tie in the battery loop of the inlined displaystatus copy;
  levers found (domovethings `(long)i` temp savings, one conflict record in displaystatus) all live in shared
  callees that are STRICT on their own. gamenumber jumps into gametext's shared return path (STRICT only together).
- NEGATIVE 20 meter-loop spellings, cameratext shade types, next_text_shade forms, 54 gametext variants, EGS
  statement orders/parameter types, newgame, checkcommandline, lotsofglass, declaration-order searches over 13 more
  functions.

## PLAYER/ACTORS/MENUES NEAR round 2 (r2pam, 2026-11-26; worker files build/workers/r2pam/, integrated)
- PROVEN getinput STRICT: menu-path zeroing as three statements `syncvel[snum] = 0; syncsvel[snum] = 0;
  syncangvel[snum] = 0;` (not a chained assignment). Natural source.
- PROVEN initmenus STRICT: only the field order inside each menu block changed (blocks contiguous, same order,
  each starts with x, y); order found by hill-climbing against the oracle's store sequence.
- PROVEN animateknuckles STRICT: displayweapon spelled with `short frame`, `weapon_xoffset = xvel +
  ((6 - weapon_pos) << 4) + 12` and if/else for `cw` puts the knee jump-table case labels at the oracle offsets
  (table relocation targets verified). displayweapon itself stays NEAR (frame in DH, stack homes).
- menutext uses `long s` and a new local order (COMPILER_STEERED, marked in source); menus diffs 3442 -> 2566.
- NEGATIVE draw_and_probe (`unsigned char s` gives exact code, but menus' tables sit in its extent and menutext
  then swaps a stack slot; 1,296 variants), hitradius (>1,000 spellings; tie on the i*38 multiply's savings),
  movefta (~120 combinations), ms (best loop form 131 -> 105 unmatched, not adopted). guts holds moveactors' table
  (targets 15 KB into moveactors): STRICT only together with moveactors.

## Engine round 4 (engfix4, Codex gpt-6.2-sol, 2026-11-26; build/workers/engfix4/NOTES.md, integrated)
- PROVEN calcwalls and hline STRICT by local declaration order alone (stack homes; confirmed with cg95 traces).
- PROVEN rotatesprite's December extent is 1,497 bytes: saving the column origins (startu/startv) and a separate
  short tile height restore it, which makes setverts and setredbluepalette STRICT (their shared-epilogue
  displacements depended on it). rotatesprite itself stays NEAR (1,225 bytes differ); setvesamode is
  CODE_BYTES_MATCH (eight unverified _BSS references). All three edits are marked COMPILER_STEERED in ENGINE.C.
- NEGATIVE scansector: declaration-order and use-count trials leave the 7 register bytes.

## Block-level diagnostic (tools/blockdiff.py, 2026-11-26; ported from jng_recon blockdiff + blupi_recon residues)
- Diagnostic only. Self-test: all 558 STRICT functions score 1.0 on every measure (tests/test_blockdiff.py).
  Porting needed three LameDuke rules: per-function code base for references outside the extent (shared tails,
  a neighbour's jump table), MASM relocated intra-segment jumps, and Watcom filler instructions ending in zero
  bytes (only whole zero instructions before an unconfirmed boundary are linker padding).
- First census (108 non-STRICT functions, 228,420 B): 7.1% code written with only order/registers left, 2.4% only
  register/stack homes, 14.0% nearly written (fuzzy >= 0.95), 76.3% statements missing or wrong. Byte-weighted
  block content 0.53, fuzzy 0.83. Skeletons (calls/globals/constants) are 0.92-1.00 even for the large functions,
  so their statements are mostly present but differ in shape: e.g. checksectors' frame is 0xa8 in the oracle vs
  0x78 ours (missing locals) and it uses sector+0xc/+0x1f where ours uses +0x20/+0x23.
- The extra "loose" measure (register and stack-slot operands unified) moves only 5 KB out of "statements
  missing": Watcom spill choices are not the main residue.

## PLAYER round 3 (r3player, 2026-11-26; build/workers/r3player/NOTES.md, integrated)
- STRONG `EGS` was called without a prototype in the original game units: GAMEDEF (round 2) and PLAYER both need
  `extern short EGS();` (32-bit argument building without narrowing); in PLAYER alone it cut processinput's
  structural residue 5892 -> 2077 B. Declared old-style in gamedef.h and player.h only (OPEN: the other units).
- PROVEN by compare tree and case-body order: processinput's fire switch (`case RPG: kp=1; break; case CLUB: ...
  case HEAVYHBOMB: case HANDREMOTE: kp=1; break;`) and the knee dispatch `switch(frame){case 255: case 3: case 4:}`.
- shoot: `switch(atwith & 0xffff)`, zvel from `sprite[ps[p].i]`, APLAYER branch via `sprite[i].yvel`, SHOTSPARK1
  `sprite[EGS(...)].yvel = hitwall`, address-taken `long j` shared with CLUB; declaration order COMPILER_STEERED
  (hill climb) restores size 1728 and keeps animateknuckles STRICT.
- Progress (tools/blockdiff.py): processinput content 0.395 -> 0.586, fuzzy 0.722 -> 0.894, skeleton 0.997;
  shoot content 0.522 -> 0.846. No STRICT change (4/8). Remaining processinput residue is allocation (frame 0x110
  vs 0x100, tics2 spilled).
- NEGATIVE jetpack `++` forms and ksqrt operand order compile identically; nothing reproduces the oracle's sz store
  hoisted before the CLUB call (8 B, OPEN); spawn_pistol_tracer `long sa` + unsigned char weapon_pos is closer but
  32 B short and costs animateknuckles; displayweapon with `myos()` unprototyped reaches exact size but
  `unsigned char frame` loses animateknuckles' case offsets.

## SECTOR round 3 (r3sector, 2026-11-26; build/workers/r3sector/NOTES.md, integrated)
- STRONG SECTOR saw `nextsectorneighborz` returning long/int (ENGINE.C defines it with no return type): the oracle
  indexes sector[] with the raw return value without sign extension. sector.h now declares it long (OPEN: game.c,
  premap.c, global.c still declare short, untested).
- PROVEN-by-layout source forms in operatesectors: top-tested `while` sprite-list loops (also in the inlined
  activatewarpelevators copies; the standalone function stays STRICT), symmetric lift/elevator labels with case
  16/18 first, case 15 `if (p >= 0)`, Ken's direct `sector[nextsectorneighborz(...)].floorz` in cases 20-22/29,
  case 23 `j = -1 ... break`; operatesectors size now exactly 10288 and its case order matches (cases 17, 19, 23,
  25 byte-exact). Local declaration order `short a; long j, middle, daz; short p, i;` COMPILER_STEERED (marked).
- cheatkeys steroids/shield/holoduke/jetpack/holster as if/else or flag-reuse forms; checksectors use-key as two
  byte tests and the Duke 1.5 CLEARCAMERAS shape (`long i, w`): its 833-byte head has the oracle's size.
- Progress (tools/blockdiff.py content/layout): operatesectors .516 -> .646 / .670 -> .849, operateactivators
  .265 -> .424 / .667 -> .911, cheatkeys .324 -> .668 / .818 -> .970, checksectors .245 -> .305 / .663 -> .952.
  No STRICT change (9/18). Remaining residue is allocation (frames 0x1bc vs 0x1c4, 0x88 vs 0xa8; more spills).
- NEGATIVE `gm |= MODE_MENU` (oracle load/or/store only with `gm = gm | MODE_MENU`, OPEN), removing the extra
  block braces, case 21 animategoal reload forms, case 9 loop-variable splits and 150 local orders, case 15
  `p != -1`/`p < 0`, a `sectortype *sptr` pointer in case 29.

## PREMAP/GAME round 3 (r3premap, 2026-11-27; build/workers/r3premap/NOTES.md, integrated)
- PROVEN resetplayer STRICT (336 B) by swapping the targets of equal-valued stores (driven by match.py off32
  problem lines; instruction-shape metrics hide such target differences).
- STRONG spawn follows the Duke 1.5 text: Duke local names (one `s` for picnum, loop counters and the `&s`
  updatesector hint), parameter `j` reused as a loop variable, Duke-order chained xrepeat/yrepeat, Duke 1.5
  sector-effector code for lotags 13/20/3/4/8/9/11 (lotag 9 `labs`). Frame now 0x18 as in the oracle; byte diffs
  6402 -> 4834; size 8752 vs 8736 (allocation side effects). Declaration order from an exhaustive 720-order search
  (COMPILER_STEERED order, Duke names and types).
- prelevel: wall-loop `switch (wall[i].overpicnum)` (cases 1184, 1185/1186), `case 406:` falling into `case 405:`;
  inlined resetprestat in Duke 1.5 statement order (standalone resetprestat has 0 byte diffs but stays NEAR:
  prelevel's jump table lies in its extent).
- STRONG PREMAP and GAME call `strget` without a prototype (`extern int strget();` in premap.c; the prototype was
  dropped from game.h): getscorename passes plain int arguments. strget is `unsigned char strget(short x, short y,
  unsigned char shade, unsigned char dalen)` without local copies; main's frame now 0x28 as in the oracle.
- PROVEN (cg95 trace) Watcom 9.5 moves an address-taken local to the end of the stack-slot assignment list, so the
  address-taken variable decides the frame layout (spawn: `s` stays at [esp+0x14] in every declaration order).
- NEGATIVE dropping -oa gives spawn the exact size but breaks enterlevel (STRICT): -oa is right for PREMAP;
  strget return respellings; newgame orders; main's early constant load; moveeffectors frame 0x58 vs 0x60 (two
  stack slots missing, cause not found).

## ROTT 1.0 shareware and the Apogee Sound System lineage (assrott, Codex, 2026-11-27; build/workers/assrott/NOTES.md)
- PROVEN ROTT 1.0 shareware (1994-12-21; ROTT1BBS._1-._3 = one PKSFX 2.04g stream, 17 ZIP entries) ROTT.EXE is
  DOS/4GW Professional + LE (module `rott`, 4 objects, entry 1:5bf58); its banner names **Apogee Sound System
  1.01**; runtime STRONG Watcom 10.0a family (10.0a-only members cstrt386, grownear, scnf, timeutil present).
- PROVEN LameDuke and ROTT share the early ASS lineage but not the same build: D3D has no version banner, a
  different PAS message ("No sound playing."), ULTRASND.INI vs GUSMIDI.INI, a different OPL port-delay loop and
  timbre data; ROTT has stack-checked GUSMIDI. Of LameDuke's 27 non-STRICT ASS functions, 6 are byte+target equal
  in ROTT (ADLIBFX/DMA/PCFX/SS_ErrorString, TS_SetTimerToMaxTaskRate, TS_AddTask), 3 equal bodies with different
  referenced content, 18 differ. Equal December bodies prove the remaining differences of those 6 are ours.
- PROVEN TS_AddTask STRICT (156 B): read `ptr->prev` directly (no local copy), as both December binaries do; the
  later 1.04 source uses a circular list. ASS now 349/375.
- PROVEN LameDuke SETUP.EXE shares D3D's DOS/4GW stub and Watcom 9.5 GA runtime fingerprint; SETUP.DAT holds six
  option bytes and 17 scancodes; no ASS code in SETUP.
- NEGATIVE 50 TS_SetTimerToMaxTaskRate variants (best 7 bytes), 33 AL_SetVoiceTimbre forms, released and al_104
  donor rebuilds: no further STRICT gains; ErrorString bodies stay held by whole-CONST verification.

## Duke3D extras/ as a donor corpus (extras worker, 2026-11-27; build/workers/extras/NOTES.md)
- PROVEN 89 of the 110 extras files duplicate Duke 1.5 / the 1.3D tree once line endings and the 3DR banner are
  ignored; none duplicates Ken's archives. GAME/MENUES/SOUNDS/PREMAP/GAMEDEF/GLOBAL/DUKE3D.H are 1996 Duke 1.5
  snapshots (some later than the release: VERSION "1.5", BYTEVERSION 28/117, UK and TEN builds). CAVE.C and GRUNT.C
  predate LameDuke but target a different engine; GAMEN.C/PLAYERN.C are Ken's 1996 patch notes; BB.C, FRAGMENT.C,
  SE40.C, CD.C, TESTDRV.C are 1996-97. Only GAMERBG.H (1995: MAXANIMATES 512, recsync[16384], hittype[1536]) and the
  later RGAME.H sit between LameDuke and 1.3D.
- NEGATIVE no extras implementation is closer than our source or Duke 1.5 for any of the 56 non-STRICT game
  functions (best extras donor 0.517; same-name donors within +-0.008 of Duke 1.5). WATER.C DoWater scores 0.312
  vs draw_water_distortion, whose code is already identical: its last 0x44 bytes are displayrooms' jump tables, so
  it becomes STRICT only together with displayrooms (NEAR_CENSUS "ALLOCATION-ONLY" for it is stale).
- STRONG names from GAMERBG.H (same offsets/types/shapes; applied, byte-neutral): player fields current_weapon,
  ammo_amount, ammo_bat_amount, ammo_h_amount, ammo_r_amount, fire_flag, max_squashable, squashable; the 19-byte
  SOUNDOWNER voice record (i, voice, num) and SAMPLE ptr; data clubframes[6][20], bonus_xy[3][16], diz[500],
  user_quote, user_quote_time (formerly knee_frames, bonus_marks, file_id_record, msgtext, msgtime).
  HYPOTHESIS: temp_data as the pre-struct name of hittype[][5]; MusicPtr, typebuf/typebuflen; player_orig fields.
- PROVEN (asset worker, 2026-11-27) the CON compiler's `sound` lookup scans 38 names and then tests `i == 38`
  (1:2f12e cmp ebx,0x98 / 1:2f136 cmp ecx,0x26): the 39th table entry (rpg.voc) can never be named from CON and
  the "Sound not found" error is reachable. src/game/gamedef.c tested `i == 39` (dead error path); fixed.

## Donor acquisition pass (acquire worker, 2026-11-27; build/workers/acquire/NOTES.md, config/references.json)
- 27 public artefacts acquired (89.6 MB; external/dl/<id>/, external/x/<id>/): 13 of Ken's advsys.net archives
  (BUILD1, builgrid, buildsec, Build Apr-1994, CONVMAPS, GROUDRAW, CAVE, POLYTEX, BUILDC, kenbuild2000, 2DRAW,
  CUBES5, CHESS), jonof.id.au L7P/Witchaven/TekWar demos, Les Bird's Witchaven/TekWar/C8GW sources, NY00123's SW
  source + Build addendum, 3D Realms FTP mirror items (Duke3D 0.99 beta, 1.0 shareware, ROTT 1.3, SW 2005 source,
  misc/lameduke), Wayback copies of the prototype-CON pages.
- STRONG jonof-l7pdemo 75M.EXE / 75T.EXE / 75MAIN.EXE are Build (map v4) binaries dated 1994-09-22 with the same
  Watcom 1988-1993 runtime banner as D3D.EXE; ~6% of D3D.EXE code windows occur verbatim in 75M.EXE (engine and
  runtime regions) vs 1.2% for Ken's Apr-1994 GAME.EXE: the closest-dated engine binary available.
- STRONG Watcom OMF dependency comments (COMENT class 0xE9) store a 32-bit time_t under Watcom 9.5 (checked on our
  own output) but DOS date/time words under 10.0/10.0a (with C:\WATCOM\H headers dated 1994-05-31 / 1994-09-01).
  This dates Ken's switch from 9.5 to 10.0a to 1995-07-10..16 (Witchaven ENGINE.OBJ 1995-07-16), consistent with a
  9.5 engine in LameDuke; Capstone's own objects are 10.0a. Decoder: tools/omfdeps.py.
- Duplicates (by sha256): Build Apr-1994 = kenbuild BUIL0408 (26/31; originals lack the 4-line licence header),
  kenbuild2000 = dukenukem3d SRC/UTIL (41/45), SW addendum = buildsrc-20190520 (108 files) + audiolib originals (7);
  new there: AUDIO_WF.LIB 1995-11-13, USRHOOKS.C 1994-09-04, 1996 BUILD.TXT, 1997 ENGINE.C.
- Leads only (not acquired): SW 1995-01-15/02-10 prototypes (free Steam app 238070, needs a Steam client), L7P full
  builds 1994-09-26/11-01 (not public), decrypted SW betas (circumvention), unreleased Duke builds (Apr/May 1994,
  "LamerDuke", 1995-05-09 beta), Hendricks266's 2017 source finds (topic 7266 #610; unreleased).

## Engine round 5 with the September-1994 binary donors (engfix5, Codex, 2026-11-27; build/workers/engfix5/NOTES.md)
- No STRICT change (85/103 engine). L7P 75M.EXE (1994-09-22, same Watcom 9.5) clarified setview's span and stride
  calculation: 123 -> 9 differing bytes, block content 0.62 -> 0.94 (rest: register choice, load/store order).
  July-1994 BUIL0719 evidence for hitscan's sprite deltas and height: content 0.727 -> 0.765. overwritesprite and
  raytrace fewer differing bytes. Four edits marked COMPILER_STEERED in ENGINE.C.
- NEGATIVE draw2dscreen and rotatesprite donor-guided trials changed extents and regressed STRICT neighbours.
- NEGATIVE setview allocator pass (engfix5 follow-up): cg95 scores the stride temporary 6 for EAX vs 4 for EDX
  (oracle uses EDX); reusing `j` fixes the six stride bytes but adds nine in the span; restoring the viewoffset
  store before the xdimen load adds other encoding differences. 454 full-unit builds over declaration order, use
  counts, statement order and address-taking: no net gain (still 9 bytes). build/workers/engfix5/sv/NOTES.md.

## Jump-table attribution in the verifier (2026-11-27)
- PROVEN Watcom 9.5 (and 10.0 in the ASS units) emits a function's switch tables, followed by alignment padding,
  immediately BEFORE the function's entry label, i.e. inside the previous public's span. 36 such tables exist
  in the candidate objects (`jump_table_tail` census), 9 of them at the end of non-STRICT functions whose own code
  was already exact (draw_water_distortion, operateforcefields, activatewarpelevators, checkhitceiling, transnum,
  draw_and_probe, FX_ErrorString/FX_SetupCard, GUSWAVE_AllocVoice, MUSIC_ErrorString).
- tools/match.py now verifies such a table as part of the function that owns it: a run of >= 2 absolute 4-byte
  fixups into the same segment whose targets all lie in the next public's span, followed only by < 16 bytes
  without fixups. The shortened extent's end is accepted ONLY when the oracle confirms the table (next public
  bound exactly after it; every entry an oracle fixup into the next function's span); the generic boundary
  sources do not apply there, because a funcmap "start" can be the table itself. The table bytes are compared as
  the owner's leading bytes. Controls: tests/test_match.py::JumpTableControls (positive draw_water_distortion;
  negatives: table relocations removed, owner bound elsewhere). No check was removed; extents only move bytes
  to the function the relocations prove they belong to. tools/blockdiff.py follows the same extents.
- Result: +7 STRICT whose code was already exact (draw_water_distortion, operateforcefields, activatewarpelevators,
  transnum, resetprestat, guts, FX_ErrorString); tables of NEAR owners now count against their owners.

## Watcom 10.0 on the DOS host (assdos, Codex, 2026-11-27; build/workers/assdos/NOTES.md)
- PROVEN Watcom 10.0 GA's DOS compiler is the BINB/wcc386.exe LX image run through BIN/w32run.exe (DOS/4GW
  rejects it: DOSCALLS.234); it runs under the pinned DOSBox-X. tools/doshost.py now hosts wc100 too and
  tools/wcc.py uses the DOS host for both wc95b and wc100 by default (LAMEDUKE_HOST=nt for fast exploration).
- PROVEN with the guest paths recorded in Apogee's 1.04 objects (C:\PRG\AUDIO\source, C:\LN\WATCOM), DMA's
  100-byte CONST verifies and DMA_ErrorString becomes STRICT (+88 B; ASS 351/375); no status regressed.
- STRONG the remaining CONST padding in nine ASS pools is earlier include text in Watcom 10.0's reused source-read
  buffer (MUSIC = ll_man.h at offset 2141, ADLIBFX = adlibfx.h, PCFX/SNDSRC = dpmi.h, BLASTER = _blaster.h,
  PAS16 = _pas16.h), plus guest-memory reuse across compiler runs in one session (compile order changes GUSMIDI,
  FX_MAN, GUSWAVE). OPEN: the 1994 header revisions, paths and make order that produced those bytes.
- NEGATIVE memory size, TZ/TMP, header relocation, basenames, -zld, LF line endings, make order and reverse order:
  no further CONST pool verified.

## MULTI is compiled with -5r (r4multi, Codex, 2026-11-27; build/workers/r4multi/NOTES.md)
- PROVEN Ken's MULTI object was built with `-5r -s` (Pentium register calling), not `-4r -s`: the unchanged source
  at -5r reproduces netinitconnection (515 B) with the oracle's signed-short promotion (dword load two bytes
  early + `sar reg,16`, relocation to `_numplayers-2`), which also appears in getpacket, sendpacket and
  processreservedmessage; every -4r STRICT function still passes. -3r/-ot/-os/-or/-oa/-ol/-ox/-od/-oi and packing
  do not produce it; -5r on ENGINE drops to 27/103 (engine stays -4r). Profile `multi` changed to -5r -s.
- processreservedmessage STRICT (649 B) with Ken's later `j = 1; while (j < length)` loop once sendpacket and
  getpacket recover their exact extents (1,054 / 1,424 B). MULTI 18 -> 20/25. sendpacket content .354 -> .943.
  Two steered forms marked (sequence step `+ 254` on a byte; ring mask on the short index).
- Engine: neartag 222 -> 202 and makepalookup 306 -> 194 differing bytes (no STRICT change).

## GAME round 4 (r4game, 2026-11-27; build/workers/r4game/NOTES.md, integrated)
- No STRICT change (31/49); main 3477 -> 1891 and sync 1685 -> 1319 differing bytes (sizes exact); NEAR total
  24,685 -> 22,733. Ordinary C read off the oracle's dataflow (no steering):
  syncbits/osyncbits `unsigned long` in game.c (oracle shifts with shr; the other game units already declare them
  unsigned); sync master sends the four syncbits bytes as four `tempbuf[j++] = (... & 255)` statements (Ken's 1994
  form extended); no `synctics = 0;` after domovethings() (domovethings clears it); main `short i, j, k;`;
  `attract: if (warp_on == 0) playback(); else warp_on = 0;`.
- STRONG GAME calls getscorename without a prototype (`extern int getscorename();`; prototype removed from game.h):
  main tests EAX after the call while getscorename itself returns only `setne al` (same pattern as strget).
- Levers not adopted: gamenumber's swapped left/ac stack slots need one anonymous temp fewer (or one late);
  2 of 16 getpackets bit-test orders make waitforeverybody exact size but break wait_for_players (STRICT);
  `hudpulse += 128` helps update_menu_cursor/dobonus but costs cameratext/main.
- NEGATIVE ~870 gametext variants (local names have no effect), update_menu_cursor shade forms, lotsofglass/EGS
  store orders, displayrooms ang/look_ang operand swap (identical code), main declaration-order search (timed out).

## Other game units round 4 (r4units, 2026-11-27; build/workers/r4units/NOTES.md, integrated)
- PROVEN (mini test) Watcom 9.5 merges an identical block into one that falls through to the same join point, but
  does not merge two identical blocks when neither falls through. So the oracle's separate copies of identical
  bodies mean each ends in its own jump: menus pages each end with their own `update_menu_cursor(614); break;`
  (content .945 -> .962, layout 1.000; size 5232 vs oracle 5216).
- moveexplosions: prologue order (nexti, sect, `t = hittype[i]`, findplayer), final `else if (++t[0] == 2)
  deletesprite(i); else ...` restoring the oracle's 10 separate deletesprite calls, `if (xvel > 0)` first in
  1201-1205, split WATERSPLASH deletes, `yrepeat = xrepeat = v`, if/else for ternaries, else-if debris chain,
  SHELL `hittype[i][1]`, gib `t[2]`/`t[4]`: content .475 -> .677, fuzzy .945, skeleton .998.
- movestandables: loop-level `t` with `t[n]` and `ps[p].field` (no pointer): content .579 -> .729, skeleton 1.000.
- checkhitswitch case 405/406 sprite loops top-tested `while` (standalone identical; the inlined copy in
  checksectors gains the oracle's shape: checksectors layout .952 -> .976).
- Not adopted (loses a STRICT function): `unsigned char s` in menutext + new menus makes draw_and_probe STRICT
  (+896 B) but menutext NEAR (-352 B; start_x/ac stack-home swap unresolved after 300+ variants).
- NEGATIVE spritesound, movefta, newgame, checkhitceiling store orders, checkhitwall, 26 checkhitswitch wall-toggle
  forms, old-style prototypes in sector.h (no code change), moveweapons/render_mirror forms, for->while over all
  loops; moveactors `t`/`ps[p]` raises content to .58 but shrinks it so that guts' table target moves (reverted).
- Next lead: apply the identical-block rule to processinput (-184 B), checksectors (-224 B), prelevel (-32 B).

## ACTORS/PREMAP round 5 (r5cx-actors, Codex, 2026-11-27; build/workers/r5cx-actors/NOTES.md, integrated)
- No STRICT change (ACTORS 11/18, PREMAP 6/12; guts stays STRICT). prelevel now has the oracle's exact size (9,872)
  after the tag-store postfix increment restores tile 570's separate tail (identical-block rule).
- moveactors: separate OOZ deletes, slime and flicker loop exits and the bomb crush path restored (content .401 ->
  .409, fuzzy .626 -> .648; size 12,496 vs oracle 12,320). An exploratory loop-level `t[n]`/`ps[p]` candidate reaches
  .751/.929 with guts STRICT, but its last case target is still 32 B early (not adopted yet).
- moveweapons: full-width distance output and explicit short copy: byte diffs 1,036 -> 815 (size 1,440 vs 1,456).
- NEGATIVE movefta (cansee register conflict traced; baseline best), spawn exact-size pointer variant (worse).

## PLAYER and SECTOR round 5 (r5cx-player, r5cx-sector, Codex, 2026-11-27; integrated)
- No STRICT change (PLAYER 4/8 with animateknuckles; SECTOR 11/18). The identical-block hypothesis does not explain
  processinput's 184 missing bytes (the suspected blocks exist in both builds).
- processinput: earlier `tics2` computation and declaration order recover one spill slot (frame 0x100 -> 0x104 vs
  oracle 0x110); size 15,508 -> 15,581 of 15,692; content .586 -> .603, fuzzy .894 -> .906.
- STRONG PLAYER calls myos without a prototype (`extern void myos();` in player.h; promoted arguments), as with
  EGS/strget/getscorename: displayweapon reaches the oracle's exact size (4,180) and keeps animateknuckles STRICT;
  content .222 -> .244, fuzzy .657 -> .713. spawn_pistol_tracer fuzzy .580 -> .789.
- PROVEN cheatkeys calls qsetmode640350 (1:199eb -> 1:43f42): the call was missing from our source. cheatkeys and
  checksectors also regain the lift-success tail; checksectors size 10,976 -> 11,072 of 11,184, cheatkeys 7,584 vs
  7,568 (frame 0x64 vs 0x60). checkhitceiling 16 bytes from STRICT (boundary depends on checksectors' table).
- SECTOR follow-up (r5cx-sector-2): checkhitceiling STRICT (+856 B) after reordering its palette writes and
  wall-bound loads; its table-confirmed boundary now holds against checksectors' new extent. checksectors,
  operateactivators and cheatkeys reach the oracle's exact sizes (11,184 / 4,912 / 7,568); checksectors content .294
  -> .425 (frame 0xb4 vs oracle 0xa8); operatesectors reaches the oracle frame 0x1c4. Door layout recovered with a
  dedicated case 9 loop index, the case 21 ceiling-height operand and case 22 midpoint initialisation. SECTOR 12/18.

## Engine round 6 (r6cx-engine, Codex, 2026-11-27; build/workers/r6cx-engine/NOTES.md, integrated)
- No STRICT change (85/103). getcliplines recovers indexed sprite loads (content .253 -> .276); getzrange recovers
  the shared face- and wall-sprite height checks (.170 -> .257); grouvline projection and declaration order (fuzzy
  .884 -> .899); hitscan local order (-3 bytes). drawsprite/draw2dscreen trials that scored higher changed extents
  and regressed STRICT neighbours (not adopted).
- ACTORS/PREMAP follow-up (r5cx-actors-2): moveactors rewritten with loop-level `t[n]`/`ps[p].field`, the historical
  inline `ksgn` and restored late cases reaches the oracle's exact size (12,320) with content .791 / fuzzy .941 (was
  .41/.65); its last case target lands exactly at +12,127 so guts stays STRICT; seven other targets within 3 B; frame
  0x4c vs 0x48. STRONG ACTORS saw `getangle` returning int (ENGINE.C defines it without a return type) and
  getincangle without a prototype (actors.h). spawn reaches the oracle's size (8,736) via the lotag-23 index and
  repeat-store order (sprite-index stack slot restored).

## GAMEDEF round 6 (r6cx-gamedef, Codex, 2026-11-27; build/workers/r6cx-gamedef/NOTES.md, integrated)
- No STRICT change (10/14; CONST/_DATA/_BSS verified). With jump tables assigned to their dispatchers: parse content
  .322 -> .670 (fuzzy .962; 6,608 vs 6,580 B), execute .346 -> .798 (7,376 vs 7,424 B), parsecommand .719 -> .830,
  move_actor 1.000/1.000 (all 31 block shapes; player index and movement flags in swapped stack slots, 768 vs 776 B).
  Restored hit-result branches and the shoot/sound arguments in execute; reusing `j` for visibility restores parse's
  entry allocation.
- NEGATIVE explicit inventory tails and movement declaration variants.

## PLAYER follow-up (r5cx-player-2, Codex, 2026-11-27; build/workers/r5cx-player/followup/NOTES.md, integrated)
- PROVEN shoot STRICT (+1,728 B) after saving the pre-decrement z and ordering the scoped locals; player.h declares
  `EGS` returning int (implicit-int call of an unprototyped function; GAME's definition returns short). PLAYER 5/8.
- processinput regains the bullet-frame reload and separate air-reset stores: 15,649 of 15,692 B, content .603 ->
  .661, fuzzy .906 -> .945 (frame 0x104 vs 0x110). spawn_pistol_tracer content .035 -> .138, fuzzy .789 -> .910.
- PLAYER follow-up 2 (r5cx-player-3): processinput jump-counter load moved (one oracle reference recovered; 15,656 of
  15,692 B, content .665); spawn_pistol_tracer angle bias applied last restores its frame 0x20 (fuzzy .934); two
  missing findplayer homes located in processinput (OPEN). NEGATIVE short player index (breaks shoot), direct pistol
  field accesses, RPG/HANDREMOTE branch rewrites in displayweapon.
- SECTOR follow-up 2 (r5cx-sector-3): checkhitswitch 1,070 -> 6 differing bytes (content/fuzzy 1.000, all fixups
  verified; keeping the wall displacement live across the jump table leaves three register choices); checkhitwall
  87 -> 78 bytes (declaration order restores the sign extension after the second EGS call); cheatkeys frame 0x64 vs
  0x60, content .624; checksectors frame 0xb0 vs 0xa8 (content .411; the new inlining merges one lift tail).

## GAMEDEF follow-up (r6cx-gamedef-2, Codex, 2026-11-27; build/workers/r7cx-gamedef/NOTES.md, integrated)
- PROVEN move_actor STRICT (776 B): two byte tests and a function-scope hover temporary resolve the swapped movement
  slots (6 B), the hover ADD (1 B) and alignment (1 B). GAMEDEF 11/14.
- parse reaches the oracle size 6,580 (differing bytes 4,492 -> 1,459; content .699, fuzzy .971); execute 7,422 of
  7,424 (content .863, fuzzy .971); parsecommand 5,508 vs 5,476 (content .842).
- NEGATIVE volatile flags and address aliases for move_actor; shared-return variants for getincangle break its
  STRICT match.

## ACTORS/PREMAP follow-up 3 (r5cx-actors-3, Codex, 2026-11-27; build/workers/r5cx-actors/NOTES.md, integrated)
- PROVEN movefta STRICT (416 B) through direct height subtraction and a 32-bit `findplayer` declaration in actors.h
  (SECTOR defines it returning short: another implicit-int-style call; it lengthens NEAR moveexplosions by 32 B).
  ACTORS 12/18, guts STRICT.
- moveweapons reaches the oracle size (1,456) with all 66 blocks and fixups equal (content/fuzzy 1/1); 17 bytes of
  stack-slot displacements left. moveactors frame 0x4c -> 0x48 (oracle), four case targets exact (deltas +1,+1,-3,-3),
  byte differences 7,949 -> 6,141. spawn: repeat-store and declaration order, content .705 -> .789 (252/276 blocks).
- NEGATIVE the slime cstat temporary reproduces the byte load/OR/store in isolation but shifts case targets.
- SECTOR follow-up 3 (r5cx-sector-4): checkhitswitch 6 -> 2 differing bytes (content/fuzzy 1.000): a signed byte
  offset raises the priority of both inlined master-switch conversions and selects the oracle's EAX; case 405 still
  selects EAX where the oracle uses ECX. checkhitwall unchanged at 78 bytes (two glass arms match in isolation;
  combined they shift neighbouring code).
- GAMEDEF follow-up 2 (r6cx-gamedef-3): execute reaches the oracle size 7,424 (widened saved player index; byte diffs
  5,067 -> 4,560; content .863 -> .815); parsecommand tests the final music index before incrementing (3,063 -> 3,049
  bytes); parse unchanged (first register difference in the inlined ifrnd at 1:30900; cg95 cannot attribute it across
  the indirect dispatch). NEGATIVE animation temporaries, parser pointer locals, fill loops.
- ACTORS follow-up 4 (r5cx-actors-4): moveexplosions reaches the oracle size 3,984 (ssp call; distance slot reused
  for the FLAIR counter; content .663 -> .681, fuzzy .929 -> .961; frame 0x20 vs 0x1c); moveactors five exact case
  targets (deltas +1, +1, -2; frame 0x48 as oracle); spawn non-player casing offset first: 5,313 -> 4,646 differing
  bytes. moveweapons 17 bytes unresolved: cg95 shows the 32-bit distance sorting late and its 16-bit alias early.
- PROVEN (cg95, r5cx-sector-5) checkhitswitch's last 2 bytes: in case 405 the conversion t116 and the scale t117
  both have savings 564; the conversion is visited first and takes EAX on the tie, so the scale keeps EAX where the
  oracle uses ECX. Moving case 406's next-sprite load earlier reverses the visit order and fixes the 2 bytes but
  changes case 406 and loses checkhitceiling's table boundary. NEGATIVE signed offset, local scope, loop order.

## PLAYER on gpt-6.2-astra (r7astra-player, 2026-11-27; build/workers/r7astra-player/NOTES.md, integrated)
- No STRICT change (5/8; shoot, animateknuckles STRICT). processinput reaches the oracle frame 0x110 (was 0x104;
  15,664 of 15,692 B; content .665 -> .682) by staging the tracer aim adjustment; displayweapon reaches the oracle
  frame 0x60 (case-local pistol x, regrouped drawing expressions; content .244 -> .283). The oracle's raw y spill
  is unexplained.
- PROVEN (witness build) a function-scoped `short` in shoot gives the first and fifth inlined findplayer results
  distinct stack slots and reproduces both oracle offsets (0x94, 0x108) with the signed low-word reloads; that
  variant is 73 B short overall (not adopted; build/workers/r7astra-player/address_pi/).

## ACTORS/PREMAP on gpt-6.2-astra (r8astra-actors, 2026-11-27; build/workers/r8astra-actors/NOTES.md, integrated)
- PROVEN moveweapons STRICT (1,456 B; all 83 references verified) with a `short distance` local whose address is
  passed to findplayer's `long *` output: Watcom 9.5 gives the short a 4-byte slot at ESP+0xc, findplayer writes the
  whole slot and the projectile tests use the signed low word. Undefined in portable C (a 4-byte write into a 2-byte
  object), so it is documented in the source; 4-byte array/union variants keep all 17 differences. ACTORS 13/18.
- moveexplosions frame restored (FLAIR fallthrough, gib ssp calls): 2,590 -> 2,019 differing bytes, content .681 ->
  .777, fuzzy .984. prelevel recovers its 0x1c frame and 13/28 exact jump-table entries (was 3). spawn 4,646 -> 4,592.
  moveactors keeps five exact targets incl. +12,127; slime flag update still open.

## SECTOR on gpt-6.2-astra (r8astra-sector, 2026-11-27; build/workers/r8astra-sector/NOTES.md, integrated)
- No STRICT change (12/18). checksectors restores both missing lift calls with direct player-field arguments and a
  wide initiator (8,004 -> 7,542 differing bytes; fuzzy .825 -> .869; frame 0xb8 vs 0xa8). cheatkeys reuses the decoy
  index and reads the menu flag earlier: 5,230 -> 3,605 differing bytes at the exact extent. checkhitswitch still 2
  bytes (case 405 allocation tie), checkhitwall 78.

## GAMEDEF on gpt-6.2-astra (r8astra-gamedef, 2026-11-27; build/workers/r8astra-gamedef/NOTES.md, integrated)
- PROVEN parsecommand STRICT (5,476 B; all 495 references verified): direct lexer calls, separate read and fill
  indices, actor-header writes, and case-specific `break` / `return` exits. GAMEDEF 12/14.
- execute passes the widened actor index to deletesprite and move_actor (4,560 -> 4,519 differing bytes; content
  .815 -> .842); parse unchanged (first register divergence in the inlined IFRND at 1:30900).
- PLAYER astra follow-up (r7astra-player-2): processinput reaches the oracle's exact 15,692-byte extent with the 0x110
  frame, the raw x/y spills at 0x24/0x20 and both findplayer result slots at 0x94/0x108 (signed reloads); expanding
  the tracer angle at each use recovers the raw y spill. Content .682 -> .702; first difference +0x5b -> +0x1e9.
  displayweapon reproduces all 11 CLUB jump-table targets and all 23 myos sites (3,431 -> 2,994 differing bytes).
- ACTORS astra follow-up (r8astra-actors-2): moveactors uses the oracle's SHARK comparison order and score-addition
  spelling (6,066 -> 5,904 differing bytes; five exact case targets incl. +12,127). moveexplosions gains one exact
  arm-piece block (160/167; content .806): Watcom reproduces the oracle's `shl` by 0x40 from a shift whose count
  is outside the C-defined range (undefined in portable C; reproduced under the pinned compiler, noted in source).
  spawn local reorder helps both PREMAP functions. findplayer audit: of 15 emitted calls one reads the distance as
  a short, four use the full width, ten ignore it.
- GAMEDEF astra follow-up (r8astra-gamedef-2): parse 1,459 -> 495 differing bytes: a local-scope change gives all 40
  instructions of the inlined IFRND at 1:30900 the oracle's registers and order; two exits still branch one byte
  early because IFSTRENGTH is one byte short. execute 4,519 -> 2,948 differing bytes at the exact size: the low-byte
  GET_H test gives the inlined HOVER the oracle's five-byte `add eax, 0x2000`; its frame is still 4 bytes too large.

## GAME on gpt-6.2-astra (r9astra-game, 2026-11-27; build/workers/r9astra-game/NOTES.md, integrated)
- PROVEN five new STRICT (game_game 31 -> 36/49, +5,792 B): playback (screenpeek captured in a short before
  displayrooms restores the 16 missing bytes), getpackets (staged shift count of the fourth flag), cameratext (updated
  HUD pulse kept in a short), checkcommandline (`i` initialised before clearing the global flags), gametext (incoming
  x saved before narrowing the line origin).
- main 1,891 -> 449 differing bytes at the exact size; strget reaches 1,024 B; gamenumber regresses 6 -> 219 bytes
  in its inlined gametext copy (NEAR either way). moveeffectors recovers the 0x60 frame (content .649 -> .664; 80 B
  over its proven 14,016-byte body; the next 112 bytes are spawn's jump table).
- SECTOR astra follow-up (r8astra-sector-2): scoping the sector index and staging the key latch recover checksectors'
  exact frame 0xa8 with both lift paths (content .419 -> .603, fuzzy .912); storing the animation pointer before its
  goal recovers 20 operatesectors blocks (content .672 -> .786). checkhitswitch (2 B tie) and checkhitwall unchanged.
- PLAYER astra follow-up (r7astra-player-3): only the displayweapon change is adopted (separate HANDREMOTE reads feed
  one shared draw; 2,994 -> 2,949 differing bytes; all 23 draw calls and 11 CLUB targets verify). Alternatives kept in
  build/workers/r7astra-player/followup2/: a processinput candidate matching 388/422 blocks (.753/.960) that moves the
  fifth findplayer home, and a tracer prefix variant that moves both inlined findplayer homes.

## Unit-wide declaration experiment (decls, Codex, 2026-11-27; build/workers/decls/NOTES.md) — NEGATIVE
- Hypothesis: the 1994 game headers declared all cross-unit functions old-style (no parameter lists) and engine
  functions as Ken defines them (implicit int). Tested per unit on the DOS host (STRICT / NEAR differing bytes,
  canonical -> A all old-style -> B plus implicit-int engine -> C per-callee bisection): GAME 36/19,676 -> 36/19,676
  -> 35/19,833 (B loses EGS) -> 36/19,673; PREMAP 6/11,702 -> ... -> 6/11,686; ACTORS 13/10,430 -> 13/12,987 (A, B)
  -> 13/10,430; GAMEDEF 12/3,443 -> 12/3,443 -> 12/9,466 -> 12/3,443; SECTOR, PLAYER, SOUNDS, MENUES unchanged.
- STRONG the evidence supports CALLER-SPECIFIC declarations, not one global header: ACTORS needs findplayer returning
  32 bits while PLAYER needs a short return; SECTOR compares syncbits unsigned; GAME's 3-byte C gain was rejected
  (tests AL where the oracle tests EAX). The PREMAP-only proposal (new premap.h, tentative short getangle, -16 NEAR
  bytes, no STRICT change) was not integrated.

## Automated allocation search (permute, Codex, 2026-11-27; tools/permute/, build/workers/permute/REPORT.md)
- tools/permute/permute.py: nine conservative C transforms, bounded exhaustive/beam search, whole-unit STRICT
  regression checks, DOS confirmation, deduplicated trial log. Calibration: reproduces movetransports' declaration
  order fix (11 trials) and hline's stack-home fix (5 trials) from their pre-fix sources, both DOS-confirmed STRICT;
  ~0.5 s per NT trial. Live checkhitswitch (2-byte case-405 tie): no better variant in 60 trials.

## First tools/permute sweep (integrator, 2026-11-27; build/permute/sweep1/)
- 23 near-miss functions in engine, ACTORS, PLAYER, PREMAP, MENUES, SOUNDS and MULTI, 150 trials each: no new STRICT.
  The closest allocation ties (scansector 7 B, hitradius 4 B, comsend 5 B, setview 9 B) were not beaten; newgame,
  comsend and draw_and_probe had no applicable transform. Seven DOS-confirmed improvements (local declaration orders
  selected by search, i.e. COMPILER_STEERED) were applied: drawmaskwall, screencapture, neartag, spawn_pistol_tracer
  (418 -> 336 differing bytes), displayweapon (2,949 -> 2,850), spawn (4,590 -> 4,569), getpacket.
- Conclusion: the current transform set (declaration order, temporaries, commutative operands, independent
  statements, loop forms) does not reach the remaining ties; they need new transform kinds (scope/lifetime changes,
  type widths, expression shape) guided by the cg95 trace.

## Watcom 10.0 CONST residue solver (residue, Codex, 2026-11-27; build/workers/residue/NOTES.md) — sound library
- STRONG source-read buffer model: residue text sits at buffer offset 4096 x chunk + 2153 - round_up_4(full DOS source
  path length); it predicted all seven held-out offsets. With C:\PRG\AUDIO\source + C:\LN\WATCOM, compiling BLASTOLD
  immediately before MUSIC reproduces 12 of MUSIC's residue bytes and BLASTOLD before FX_MAN reproduces four (MUSIC
  with the 1.04 include order). The dated libraries show the dpmi.h pattern 24 bytes earlier than the oracle.
- NEGATIVE no further pool verified (differences 70 -> 45 at best: ADLIBFX 7, BLASTOLD 4, FX_MAN 2, GUSMIDI 3,
  GUSWAVE 7, MUSIC 2, PAS16 6, PCFX 5, SNDSRC 9); WMAKE, full/reverse make order, predecessor searches and historical
  header swaps tried. The 14 dependent ASS functions stay CODE_BYTES_MATCH (exact code). Sound-library work is
  deprioritised (user, 2026-11-27): the game units carry the historical interest.
- SECTOR astra follow-up 2 (r8astra-sector-3): sharing a full-width menu flag recovers four cheatkeys sliding-door
  blocks (3,596 -> 3,332 differing bytes); checksectors, operatesectors, operateactivators, checkhitwall,
  checkhitswitch unchanged (case-21 control loses two checksectors lift tails; glass and case-405 trials fail).
  SECTOR paused: all six NEAR functions have exact extents; residue is allocation/scheduling.
- GAMEDEF astra follow-up 2 (r8astra-gamedef-3): two width-qualified IFP flag tests restore all 172 bytes of
  IFSTRENGTH, all 142 of IFRND and both exit destinations; all 52 parse switch destinations align: parse 495 -> 196
  differing bytes (first difference now IFCANSEE's index-load order). execute: the exact-size variant (frame 48 vs
  oracle 44, 2,948 bytes) is integrated; a frame-exact variant is 25 B short (build/workers/r8astra-gamedef/round3/).
- GAME astra follow-up (r9astra-game-2): NEAR differing bytes 19,676 -> 17,692, no STRICT change (36/49).
  operatefta 440 -> 4 bytes (content 1/1; the 4 bytes are swapped stack slots of the two inlined minitext line
  origins); nonsharedkeys 320 -> 31 and displayhighscores 544 -> 153 (glyph-width and shade locals); dobonus 2,275 ->
  1,483 with all 159 blocks matched; waitforeverybody exact size 1,952 (short ready counter); moveeffectors 14,096 ->
  14,028 (12 B over; wall bounds reused, promoted indices; 434 blocks matched); main 449 -> 441.
- permute v2 (permute2, Codex, 2026-11-27; build/workers/permute2/REPORT.md): cg95-guided focus plus checked rewrites
  for scope, live ranges, widths, address identity, temporaries, narrowing, parameter saves and store order.
  Calibration: from their pre-fix sources it reproduces four STRICT matches that took a reasoning worker ~40 min
  (gametext, getpackets, checkcommandline, cameratext; 2,608 B, DOS-confirmed); resetplayer stays at 133 bytes.
  Live: setview 9 -> 8 bytes; checkhitswitch 2, hitradius 4, scansector 7, comsend 5 unchanged. Usage:
  `python tools/permute/permute.py UNIT FUNC --cg95 --out DIR`.
- permute v2 sweep (integrator, 2026-11-27; build/permute/sweep2/): 12 close game near misses, 200 trials each with
  cg95 focus: only sync improved (1,310 -> 1,079 differing bytes; applied). For 9 of 12 the tool found NO applicable
  edit (its parser/safety guards refuse most constructs of this game code; incl. operatefta at 4 bytes). Conclusion
  (shared with the user): the permuter is a last-step helper; reasoning with the idiom index and quirks catalogue is
  the main path.

## Reverse search and imported Watcom rules (quirks-2, Codex, 2026-11-27; docs/WATCOM95_QUIRKS.md, docs/IDIOMS.md)
- Reverse search over the 61 non-STRICT game/engine/MULTI functions: 2,351 oracle blocks have exact normalised twins
  inside STRICT functions (1,406 of those bytes are code our candidates lack); 738 candidate bytes have STRICT twins but
  no oracle counterpart (context effects); 83 differing inline windows across 37 caller-callee pairs (e.g. gametext in
  gamenumber: 33 aligned differences). `python -B tools/idioms/idioms.py reverse UNIT FUNC`; worklist
  build/idioms/shared_blocks.md (regenerable, not committed).
- Watcom 10.x knowledge from rayman_recon, cyberstorm_recon, kegg_recon and the matching-decompilation skill: 575
  claims audited against the 9.5 STRICT corpus: 125 confirmed for 9.5 (with examples), 36 refuted, 414 untested (no
  occurrence). PROVEN version differences: 9.5 pools repeated 30-byte string literals where 10.0 splits them; a double
  constant outside the 10.x 16-digit grid; sparse switches emit REPNE SCASW under the ENGINE and MULTI profiles.
- GAMEDEF astra follow-up 3 (r8astra-gamedef-4): parse 196 -> 141 differing bytes (IFDEAD's conditional health load;
  all 139 bytes of IFWASWEAPON; all 52 switch destinations agree); execute 2,948 -> 2,909. Alternatives kept in
  build/workers/r8astra-gamedef/round4/: an IFCANSEE form matching 1,085 consecutive bytes from parse's entry (but
  2,354 total after later case shifts), and a 44-byte-frame execute at exact size (4,343 bytes).

## Measured tool-first round: ACTORS/PREMAP (r10-actors, astra, 2026-11-27; build/workers/r10-actors/NOTES.md)
- PROVEN hitradius STRICT (304 B): reusing `dy` for the getangle result fixes its four stack-slot bytes. ACTORS 14/18.
- moveexplosions 2,035 -> 673 differing bytes (arm movement, blood angle, FLAIR mask, local scopes); newgame 49 -> 38
  (shared short for the weapon clears); prelevel 13/28 exact table entries restored (the permute sweep-1 spawn
  declaration order had silently cost prelevel's inlined copy all 13 — inlining makes callee edits cross-function);
  spawn content .772 -> .793.
- Attribution (signed positional bytes / matched blocks; depends on edit order): quirks catalogue +1,883/+4, prior
  notes +606/+2, idioms reverse +273/-1, own reasoning +41/-1, idioms near -773/-1 (but its FLAIR-mask hit is load-
  bearing: removing it raises moveexplosions from 673 to 2,610), donors 0, permute 0.

## External C<->code corpus (extcorpus, Codex, 2026-11-27; docs/IDIOMS_EXTERNAL.md)
- 320/339 historical C files compiled with LameDuke's Watcom 9.5 and -d1 (Duke 1.5 12/12, Duke 1.3D 11/11, Ken
  snapshots 60/62, Witchaven 14/24, TekWar 18/18, ROTT 49/53, Shadow Warrior 74/75 + addendum 82/84): 16,124 function
  variants, 456,655 searchable blocks (build/idioms/external.json.gz, not committed; rebuild with
  tools/idioms/build_external.py + build_external_index.py). `idioms.py reverse/near/query --external[-loose]`.
- Measured gain over the STRICT corpus for the 61 non-STRICT game/engine/MULTI functions: +73 blocks / 1,109 B exact,
  +32 blocks / 648 B loose (field displacements abstracted) — under 1% of the remaining bytes: LameDuke's own 581
  STRICT functions already cover most idioms. Three DOS trials recovered blocks (overwritesprite palette offset,
  hitscan `intz` first in both comparisons, draw2dscreen signed visibility guard) without new STRICT.

## Measured tool-first round: GAME (r10-game, astra, 2026-11-27; build/workers/r10-game/NOTES.md)
- PROVEN gamenumber STRICT (272 B): glyph and line-origin declaration order in gametext (quirks-catalogue rule;
  its inlined copies first worsened two callers). GAME 37/49. nonsharedkeys 31 -> 14 bytes (111/111 blocks, every
  fixup verified); sync regains its 2,832-byte extent, 1,079 -> 730; waitforeverybody 1,100 -> 687 (separate
  broadcast index); dobonus 1,483 -> 958; strget 541 -> 525; main 2,929 -> 1,338 (main had regressed from 441
  because the permute sweep-2 sync temporary changed main's inlined sync copy). NEAR total 19,472 -> 16,335.
- Attribution (net raw bytes removed): idioms reverse 1,871, idioms near 1,827, own/prior reasoning 92, quirks -653
  but all 272 new STRICT bytes, donors 0, permute 0.
- LESSON: tools/permute's regression guard protects only STRICT functions; its patches have twice worsened NEAR
  inlined copies elsewhere (prelevel via spawn, main via sync). Permute must also guard NEAR functions' differing
  bytes, or its patches must be checked unit-wide before adoption.

## Measured tool-first round: PLAYER (r10-player, astra, 2026-11-27; build/workers/r10-player/NOTES.md)
- No STRICT change (5/8). displayweapon 2,850 -> 2,478 differing bytes (content .299 -> .396, fuzzy .853; pistol
  frame-27 backward branch restored); processinput 10,514 -> 10,512 (an alternative reaching 9,843 bytes moves the
  fifth findplayer home off the oracle's +0x108; kept in build/workers/r10-player/alternative/).
- Attribution (bytes / blocks): own reasoning +508/+8, idioms reverse -133/+5 (alternative +425/+7); near, quirks,
  donors, permute 0.

## Blocker census (blockers, astra, 2026-11-27; docs/BLOCKER_CENSUS.md, docs/BLOCKER_RULES.md)
- First blocker of all 85 non-STRICT functions, ranked by function extent: switch-table targets 11 fns / 73,520 B;
  stack-slot displacement 15 / 53,054; frame reservation 11 / 34,325; instruction/access order 11 / 20,669; branch
  displacement 7 / 13,342; register choice 9 / 5,927; CONST contents 14 / 3,084 (sound library); equal-savings tie
  1 / 1,740; saved-register set 3 / 1,303; BSS binding 1 / 292.
- PROVEN by 16 traced experiments: a 3-byte instruction growth early in a function shifts every later switch target
  (the largest class is a CASCADE: fixing the first local size difference fixes many bytes); declaration order
  exchanges stack homes of address-taken locals; reusing one local across loops shrinks the frame. cg95 identified
  an allocator mechanism at the first difference in 12 of 58 traced 9.5 NEAR functions.
- PROVEN render_camera_tile (816 B) and render_sprite_camera (864 B) STRICT: counter reuse, declaration order, update
  order and reset placement (build/workers/blockers/camera.patch). ms: 106 -> 89 bytes (first mismatch earlier; not
  adopted). Next lead: render_mirror (reserves 40 stack bytes vs the oracle's 36).
- GAMEDEF astra follow-up 4 (r8astra-gamedef-5): execute 2,909 -> 2,899 (ticks read before delay, delay compared
  first: player stack slot recovered; frame still 48 vs 44); parse unchanged at 141 bytes (IFCANSEE +0x1f8). A
  movement-pointer alternative (2,873 bytes, 3 B long) is kept in round5/reload/. GAMEDEF paused: its residues are the
  census's frame-reservation and stack-slot classes; hand to the census-rule worker.
- ACTORS/PREMAP follow-up (r10-actors-2): PROVEN newgame STRICT (272 B: byte-sized weapon-ownership local and the
  order of independent stores select BL); moveactors 5,889 -> 4,421 differing bytes, six of eight case targets exact
  incl. +12,127 (two one byte late); moveexplosions 673 (register interference traced at 1:29847). Attribution:
  quirks +1,943 bytes, near +5 blocks, own reasoning incl. cg95 the 272 STRICT bytes; reverse, donors, permute 0.
- GAME follow-up (r10-game-2): no STRICT change (37/49); NEAR targets 14,034 -> 13,280 differing bytes with no
  collateral increase. moveeffectors reaches its confirmed 14,016-byte extent (9,625 -> 9,324); main 1,338 -> 1,032
  (weapon view index scoped to the HUD branch); waitforeverybody 687 -> 544 (widened ready-count comparison; one extra
  CWDE left); strget 525 -> 521. nonsharedkeys (14 B from +0x4d0) and operatefta (4 stack displacements from +0x74)
  unchanged with all blocks and fixups matched; guarded permute tried 55 variants on operatefta. Attribution: reverse
  306, near 188, quirks 39, own reasoning 221, donors 0, permute 0.

## Census rules applied (blockers-2, astra, 2026-11-27; build/workers/blockers/cascade/)
- PROVEN menus STRICT (5,216 B, all 319 references): a switch on the high-scores page restores the earlier
  descriptor-copy layout, and corrected pause-menu case labels resolve the last three jump targets. MENUES 10/11.
- getzrange and grouvline regain their exact frames and extents (2,412 -> 2,288 and 1,626 -> 1,478 differing bytes).
- checksectors prediction held locally (initiator/sector local reuse restores `mov edi,eax` at +0xc) but shortens it
  by 128 B and costs checkhitceiling's boundary proof (rejected). Next: operatesectors case 26 (first displaced
  destination one byte early).
- PROVEN render_mirror STRICT (976 B, 50 references; r11-frames, astra): saving viewer y alongside viewer x before the
  midpoint restores the oracle's 36-byte frame. PREMAP 10/12. GAMEDEF execute/parse and PLAYER processinput unchanged
  this round (a PREMAP trial lowering spawn/prelevel byte counts dropped exact prelevel table targets 13 -> 3: rejected).

## Allocator decision flipping (tieflip, Codex, 2026-11-27; tools/cg95/flip95.py, climb95.py; docs/TIEFLIP.md)
- cg95 FLIP mode forces equal-priority/conflict swaps, stack-home swaps and register choices during a real compile;
  the objects are diagnostics only. Minimal flip sets reaching the oracle bytes (match.py-verified, no regression):
  operatefta: swap homes t15_left/t102 (4 -> 0); nonsharedkeys: three home swaps t190_ac/t218_ac, t160_ac/t190_ac,
  t159_left/t160_ac (14 -> 0); checkhitswitch: swap equal-savings t116/t117 (2 -> 0); scansector: t92 -> EDX and
  t91 -> EDI (7 -> 0); comsend: t27 -> EDX in the ESC2 arm (5 -> 0); setview: t37 -> EDX (9 -> 3; viewoffset store /
  xdimen load order remains).
- 84 DOS source trials did not yet reproduce those decisions naturally (0 new STRICT). The flip sets now state exactly
  which decision each source lever must change.
- ACTORS follow-up 3 (r10-actors-3): moveactors lands all 8 case targets exactly (separate SHARK state stores, grenade
  temporary reuse, two masked slime indices): 4,421 -> 4,300 differing bytes, 484/521 blocks; moveexplosions matches
  the movement sequence at 1:29847 (673 -> 555). Attribution: blocker rules +2,036 bytes, quirks -1,919 / +3 blocks
  (interacting switch-layout edits), own reasoning +122.
- Census round 3 (blockers-3): PROVEN setview STRICT (334 B, 26 relocations): the view-offset calculation gets its own
  `span` local, which yields the oracle's register choices and store order (the flip tool's t37 -> EDX). spritesound
  149 -> 56 differing bytes (all relocations verified); grouvline 1,478 -> 1,459. Rejected: operatesectors case 26
  candidate (restores both displaced destinations but worsens four other SECTOR functions) and draw_and_probe STRICT
  via a byte shade formal (costs menutext 6 bytes). Next: EBX sector-index calculation at operatesectors +0x97.

## From flip sets to source (flip2src, astra, 2026-11-27; build/workers/flip2src/NOTES.md) — no integration
- PROVEN (flip diagnostics) the allocator stage matters: operatefta's 4 bytes are one exchange of t15_left/t102 in
  the SECOND CANDIDATE SORT (the same exchange in the later conflict sort fixes nothing); nonsharedkeys needs two
  candidate-sort exchanges plus one stack-home exchange (any single one leaves 10, any pair 6).
- parse: three decisions take 141 -> 71 bytes (first difference +0x1f8 -> +0x50f); a natural `short angle` local in
  the later IFP case selects EDX and matches IFCANSEE's first 119 bytes but worsens parse overall. execute: swapping
  the inlined i/p homes 2,899 -> 2,888; passing `index` to parse restores the 44-byte frame naturally but raises it to
  4,698. processinput: swapping xvect with the divisor temporary restores both ESP+88h accesses (first difference
  +0x1e9 -> +0x20e) but the closest scoped source loses a verified findplayer stack home.
- ACTORS with flip95 (r10-actors-4): moveexplosions 555 -> 127 differing bytes (165/167 blocks; first difference
  +0x15 -> +0x59c): flip95 identified the FLAIR mask's AX allocation and a shared `short angle` reproduces it in plain
  C; six diagnostic flips leave 3 bytes (sector.floorz held in EBP instead of ECX). moveactors 4,300 -> 4,267 with all
  eight switch targets exact. Attribution: flip95/climb95 +364 B, blocker rules +1,865 B.
- PROVEN (flip2src-2, 63 observed orders / 1,087 scored records) Watcom 9.5's SECOND CANDIDATE SORT key: flag 0x100
  clear first; then conflict present first; two conflict-backed temporaries by descending unsigned savings; two
  without conflicts by descending signed temp ID; equal keys have no guaranteed order (the sort is not stable: two
  1,600-savings glyphs in nonsharedkeys cross in the gap-7 pass). Savings = optimised IR operands and results, each
  weighted 20^min(loop depth, 5). A fixture reproduces operatefta's 42 -> 21/21 split; one extra outer use reverses
  the ranks. 58 whole-unit variants did not yet fix operatefta/nonsharedkeys without collateral (rule in
  docs/BLOCKER_RULES.md).
- Census round 4 (blockers-4): natural C reproduces each flip-tool decision, but with collateral: checkhitswitch's
  case-406 prefetch reverses the case-405 tie (both temps ECX) yet loses checkhitceiling; scansector's March-1995
  predicate gives t92->EDX / t91->EDI yet loses 11 STRICT results; operatesectors recovers EBX at +0x97 but grows its
  frame by 16 B. Adopted: comsend 5 -> 4 (producer cursor through ESC2), spritesound 56 -> 43 (widened signed owner,
  reused listener y delta), getzrange 2,288 -> 2,270 (function-scope floor_x2).
- SECTOR census round (blockers-5): checksectors 7,670 -> 7,522 differing bytes; confirmed jump-table entries 3/66 ->
  37/66 (all 20 targeting PUBLIC+0x2b9c); frame 4 bytes short. checkhitwall 78 -> 46 (source list advance reproduces
  the flip tool's forced EAX; glass cases reordered). cheatkeys/operateactivators: source controls reach their oracle
  frames (96 / 92) but lose their own extent proofs (not adopted). Next: checksectors' first near-lift dispatch
  (jump and destination 45 bytes late).
- ACTORS follow-up 5 (r10-actors-5): moveexplosions 127 -> 74 differing bytes (166/167 blocks; a separate FLAIR
  random-word local recovers the arm-movement block; one diagnostic y/z spill choice leaves 5 bytes); moveactors
  4,267 -> 4,211 with all eight targets (six diagnostic stack-home swaps move its first difference to +0xbc).
  Attribution: flip95/climb95 +60 B / +1 block, own reasoning +49 B.
- GAME follow-up 3 (r10-game-3): displayhighscores 153 -> 10 differing bytes, 50/50 blocks, all fixups verified
  (scoped row counter, pulse scratch reused for the displayed rank; two diagnostic stack-home swaps resolve the
  last 10); main 1,032 -> 1,021; dobonus 958 -> 942. operatefta / nonsharedkeys: diagnostic flips match, source not
  yet. Attribution: flip95/climb95 +143 B, quirks +16, own +11.

## Permute v3 (permute3, Codex, 2026-11-27; tools/permute/, docs/PERMUTE_V3.md)
- Body-only pycparser edits (coverage 73/85 -> 77/85 historical, every archived guided target now has an edit),
  allocator-margin scoring from flip95 decision sets, deterministic beam. Calibration: rediscovers setview's STRICT
  fix (DOS, no collateral); reproduces moveexplosions' FLAIR BX -> AX (555 -> 127) but not the shared angle.
- Live: 0 new STRICT on operatefta (4), nonsharedkeys (14), checkhitswitch (2), scansector (7), comsend (4),
  moveexplosions (74): the decisions are known (diagnostic flips reach the oracle for four) but no automated rewrite
  yet makes the compiler take them.
- SECTOR census round (blockers-6): PROVEN checkhitwall STRICT (1,648 B, 85 references): split case-790 stores plus the
  restored glass-case order together remove all 46 bytes (either alone made it worse). checksectors' first near-lift
  jump and destination match (were 45 B late): 7,522 -> 7,135, verified references 96 -> 139; frame 176 vs 168;
  next lead the `first` wall-index store at +0x3d1 (ESP+0x78 vs ESP+0x90). SECTOR 13/18.
- GAME tie round (r10-game-4): unforced cg95 traces show each tie CAN be flipped by natural source (narrowing the pulse
  in place reorders displayhighscores' score homes; reusing a spacing temporary flips operatefta's 21/21 tie; staging
  the caption column puts nonsharedkeys' three glyphs at oracle ranks 11, 9, 10), but every such edit changes other
  functions through shared inlined helpers (minitext/gametext copies): best case nonsharedkeys 14 -> 12 while
  strget, main and dobonus change. Not adopted. These ties need a coordinated multi-function change of the inlined
  helpers, not local edits.
- ACTORS follow-up 6 (r10-actors-6): moveactors 4,211 -> 3,524 differing bytes (slime state updates, reactor flare
  coordinate evaluation; 57 reference problems cleared; all eight targets exact). moveexplosions stays at 74: natural
  C reproduces the y/z spill only at a cost of 2,568 bytes; forcing spill + leg sine index leaves 3 floor-register
  bytes.
- ACTORS follow-up 7 (r10-actors-7): moveactors 3,524 -> 3,135 differing bytes (slime, turret, bomb, reactor edits;
  flip95-guided declarations match the actor and next-sprite stack slots; all eight targets exact); next mismatch the
  player index at ESP+0x30 vs ESP+0x28.
- NEGATIVE GAME helper family (helpers, astra; build/workers/helpers/NOTES.md, matrix.csv over all 49 publics): 43 DOS
  configurations, none improves the family without a regression. strget reaches 318 differing bytes at the exact size
  (61/65 blocks) but costs minitext and numtext STRICT; a follow-up restores both but five cursor-palette blocks
  regress. Passed to the trade root-cause investigation.

## Root causes of the apparent trades (trades, astra, 2026-11-27; docs/TRADES.md, docs/TRADE_METHODS.md)
- None of the four was a genuine trade between two correct reconstructions:
  - SECTOR: the checkhitswitch prefetch only fixed two case-405 bytes (checkhitswitch stayed 299 bytes off); its inlined
    expansion shortened checksectors so 20 jump-table entries left the span that proves checkhitceiling. A caller-only
    edit restores checkhitceiling. Verdict: size cascade, coupled-but-solvable.
  - MENUES: a candidate keeping all 10 MENUES STRICT functions reduces draw_and_probe 395 -> 4 differing bytes (stack
    displacements from +0x88; 896-byte extent, 45 references verified) — integrated; no trade needed.
  - ENGINE: the March-1995 scansector predicate gets the flip-set registers but grows the function by one byte,
    shifting 13 jumps into shared return sequences of 11 STRICT peers: wrong reconstruction for December 1994.
  - GAME: shared text helpers allocate glyphs/line origins differently per caller (unavoidable for now);
    nonsharedkeys 14 -> 12 is possible while preserving all 37 STRICT.
- Method (from jng_recon islands/two-build, rayman CAUSES): isolate the cause in a reduced unit, then price the edit
  with a full-unit DOS build; count a gain only when a whole function reaches STRICT. Apparent trades so far were
  size cascades or wrong reconstructions — accepting them would have locked in mistakes.

## Engine round (r12-engine, astra, 2026-11-27; build/workers/r12-engine/NOTES.md)
- PROVEN screencapture STRICT (1,511 B): Ken's historical PCX write lengths and palette handling (donor: dated Build
  sources) plus a scoped next-pixel pointer. hitscan 993 -> 991. ENGINE 87/103.
- REJECTED the worker's grouvline variant: it needed a ksgn #pragma body found in NO historical PRAGMAS.H (every dated
  copy, 1994-1995, uses add ebx,ebx / sbb eax,eax / cmp eax,ebx / adc), i.e. invented inline assembly; only the two
  functions were transplanted onto the canonical ENGINE.C/PRAGMAS.H.
- ACTORS follow-up 8 (r10-actors-8): moveactors' player index, i and nexti in their oracle slots (ESP+0x28...) via a
  separate signed turret height step; 3,135 -> 3,125 differing bytes, first difference +0x73 (sect at ESP+0x30 vs
  ESP+0x24). ACTORS paused pending the lock-in audit.
- Engine follow-up (r12-engine-2, canonical PRAGMAS.H): PROVEN draw2dscreen STRICT (3,202 B; a top-tested
  sprite-list while closes it; 33/65 -> 65/65 blocks). drawmaskwall 276 -> 7 bytes (dax reused for the wall repeat
  count; xb1[z] in EBP vs ESI remains); neartag 201 -> 110. ENGINE 88/103. Attribution: idioms reverse 1,673 B /
  +32 blocks, own reasoning 1,053, near 269, donors 91.

## Lock-in audit (lockin, astra, 2026-11-27; docs/LOCKIN.md, docs/COUPLINGS.md) — NEGATIVE for wrong lock-ins
- 19 compiler-steered STRICT functions, 73 differently declared names, all 60 NEAR functions, 137 DOS caller/callee
  controls: no change unblocks a NEAR function while preserving every STRICT match; existing STRICT matches are not
  wrongly locked in. shoot does constrain processinput (a donor-supported declaration order fixes five processinput
  stack operands but breaks six others). moveweapons' 4-byte write into a 2-byte local is genuine (removing its body
  leaves the other ACTORS functions byte-identical).
- STRONG ACTORS saw findplayer as an OLD-STYLE `extern int findplayer();` (reproduces the whole ACTORS DOS object);
  replaces the compiler-steered prototype in actors.h (byte-neutral). Giving ACTORS the defining unit's short return
  loses movefta and moveweapons (1,872 B).

## Open Watcom code generator source (2026-11-27; external/x/open-watcom-v2 @ b97dd4e, sparse bld/cg + cc)
- PROVEN-BY-SOURCE the second candidate-sort key derived from 9.5 traces is Open Watcom's dataflo.c AllocBefore
  (RoughSortTemps): CONST_TEMP temps last; temps with a conflict node first, by descending conflict savings; others by
  descending temp id; savings accumulated by AddTempSave -> Weight(1, blk) with loop weights capped at MAX_LOOP (the
  measured x20 per loop level, depth <= 5). The 11.0-lineage source is therefore a reliable map of the 9.5 allocator;
  each further rule is verified against 9.5 before use (worker owcg). Stack homes: temps.c TempAllocBefore /
  AssignOtherLocals.
- Engine follow-up 3 (r12-engine-3): PROVEN neartag STRICT (1,644 B): the March-28-1995 donor's repeated wall-endpoint
  reads and dot-product operand order close all 110 bytes. ENGINE 89/103. drawmaskwall still 7 bytes (xb1[z] load
  after candidate sorting; 20 flip probes do not help).

## MULTI round (r13-multi, astra, 2026-11-27; build/workers/r13-multi/NOTES.md)
- PROVEN netsend STRICT (Ken's low-byte masks on both ECB fragment offsets and segments) and comsend STRICT (a cursor
  advance in each branch lets Watcom merge the tails — the flip set t27 -> EDX realised naturally). MULTI 22/25.
- neton 298 -> 10 (two initialisation loops differ in register choice; all fixups verify); sendpacket 128 -> 61 (all
  50 blocks; separate timeout, Ken's CRC high-byte expression); getpacket 695 -> 499.

## Unit-wide flag and type audit (levers, Codex, 2026-11-27; build/workers/levers/NOTES.md) — NEGATIVE
- Constraint: options per translation unit only, historically plausible (AGENTS.md). 523 NT flag variants and 22 DOS
  controls over game, premap, sector, player, actors, gamedef and engine: no option set preserves every STRICT
  function and improves the NEAR functions. -5r cuts STRICT 179 -> 33 (game units are -4r, unlike MULTI); -ol is
  neutral for the game units and cuts ENGINE 88 -> 26. Current profiles confirmed.
- 32 DOS type controls: none qualifies (volatile wall.cstat gives word accesses in getcliplines/getzrange but costs 17
  ENGINE STRICT; signed sector wall indices cost 2 SECTOR + 15 ENGINE). 8,850 oracle accesses traced; 281 lack a typed
  binding and 273 memory operands an anchor (field attribution incomplete, OPEN).
- Conclusion: the large functions' low register agreement is not a hidden unit-wide flag or struct-width cause.

## Open Watcom cg source vs 9.5 traces (owcg, astra, 2026-11-27; docs/CG_SOURCE.md, build/workers/owcg/EXPLAIN.md)
- PROVEN: the 9.5 traces agree with the Open Watcom v2 candidate/conflict/stack-home sort for all 52 orders and
  1,302 scored register choices checked. OW v2 differs from 9.5 in register rotation, conversion scoring,
  stack-home ordering, inline depth and switch costs, so OW v2 source explains ties but cannot be compiled as a 9.5 model.
- NEGATIVE: 53 whole-unit DOS trials on the stuck ties (checkhitswitch, moveexplosions, drawmaskwall, ...) gave
  0 new STRICT. checkhitswitch: both tied conflicts score 160 raw savings + 404 adjustment (a genuine tie, broken by
  temp id order). moveexplosions: one FLAIR local change restores ECX but the function worsens 74 -> 127 bytes.
  drawmaskwall: ESI still holds the quotient when EBP is assigned to xb1[z]; scheduling moves the load afterwards.

## Ken-style idioms (kenstyle, sol, 2026-11-27; docs/KENSTYLE.md, build/workers/kenstyle/DEVIATIONS.md)
- 20 dated idioms, 25 reduced probes; 68 whole-unit DOS trials, 0 new STRICT.
- Applied: PLAYER processinput multiplication operand order restored to the attested spelling (byte-identical).
- Queued: ENGINE drawline16 operand order (935 -> 934 bytes) and MULTI comma-operator spelling (byte-identical),
  held until the running engine/multi workers return.
- NEGATIVE/trade: getpacket CRC form 499 -> 232 bytes but breaks the shared return of STRICT processreservedmessage
  (not adopted).

## Structure inference (structinfer, sol, 2026-11-27; docs/STRUCTS.md, build/workers/structinfer/attributions.tsv)
- PROVEN: all 554 flagged oracle operands attributed; 33 audit labels corrected; sampled record layouts confirmed.
- Applied: records.h/BUILD.H type corrections and consistent input-bit declarations (byte-identical; gate OK).
- NEGATIVE: signed weapon_pos worsens processinput; unifying the two declarations of the actor scratch array keeps
  every proof but changes execute's stack allocation (trial patch held). OPEN: score-table signedness, unused
  menu/settings fields.

## Shadow Warrior Classic prototypes acquired (2026-11-27)
- external/steam-swclassic (user's Steam install, app 238070): SW 1994-05-23, 1995-01-15, 1995-02-10 (+ BUILD.EXE,
  EDITART.EXE, GAME.EXE), 1995-09-08, Ninja 1993-09-16. Hashes in config/references.json. Donor scan pending.

## ENGINE round 4 (r12-engine-4, astra, 2026-11-27; build/workers/r12-engine/NOTES.md)
- PROVEN: drawsprite (9,875 B), getcliplines (3,589 B), getzrange (2,938 B) STRICT. Decisive: March-1995 local order,
  removal of three later guards and planar address order (drawsprite); older quadrant tests, a shared endpoint
  temporary and the May-1995 floor comparison (getcliplines); queue index reuse, byte-local order and operand order in
  four edge tests (getzrange). Attribution: donors 1,924 B / 107 blocks, oracle-guided reasoning 10,300 B / 43 blocks;
  reverse/near/quirks/permute contributed nothing here. Engine 92/103.
- OPEN: rotatesprite (first difference +0x5, frame 4 bytes short), grouvline (+0xc3).

## Research pass 2026-11-27 (user request; build/workers/{synth,vibesynd,extsrc}/REPORT.md)
- synth (targeted synthetic corpus, 57 variants / 14 families from real blockers): rediscovered all three positive
  controls (stopsound, cacheit, setview; 2,382 B) but gained 0 STRICT on live blockers (scansector 7 B at +0x12a;
  checkhitswitch: a second way to give both temporaries ECX worsens it and its caller; stays 2 B at +0x374).
  NEGATIVE for expansion: allocation decisions depend on whole-function and caller context that kernels lack.
  The index stays a diagnostic (build/workers/synth/INDEX.md).
- vibesynd (Syndicate, same 9.5 GA compiler by size/banner): 21 recurring transformations; 16 KNOWN in our catalogues;
  5 NEW (callee clobber declarations, offset local reused for the loaded result, volatile formal + widened local, a
  reassembly read-only check, a comparable-link operational technique); 38 full-unit DOS trials on six blockers:
  0 STRICT, 0 CODE_BYTES_MATCH. Four of their claims contradict our stricter verification and are not imported.
- extsrc (Descent, ACK-3D, Raptor x2, Duke2Reconstructed, Doom recreation): 15 compiled TUs add 0 new twins across 739
  unmatched LameDuke blocks; nothing displaces an existing xscan donor on 40 NEAR targets. NEGATIVE for ingest.
  Toolchain control: patched Watcom 9.5b and 9.5c reproduce all 20,725 CODE bytes of two Raptor GFX members while the
  unpatched 9.5 GA reproduces 86/106 extents: patch levels produce different code, so the GA identification of our
  compiler is meaningful (LameDuke's STRICT set needs GA). Descent: 168 files with RCS dates 1993-1994 (code donor
  value nil). Doom recreation: technique of checking function order against a related port's debug symbols.

## MULTI round 2 (r13-multi-2, astra, 2026-11-27; build/workers/r13-multi/NOTES.md)
- sendpacket 61 -> 10 bytes: test the volatile ECB in-use byte before decrementing the timeout, and byte-sized serial
  header fields (resolved all eight fixup problems). getpacket 499 -> 498 (first IPX length block recovered).
- neton and sendpacket: diagnostic allocator replays match every byte; source builds keep ten register-encoding
  differences each (allocation-only). The exact serial-path trial for getpacket costs processreservedmessage its
  STRICT (shared return) and is excluded. MULTI 22/25.
- inverse (decision-targeted inverse search, build/workers/inverse/{inverse.py,model.py,REPORT.md}): rediscovered the
  source fixes of comsend, netsend, moveweapons, hitradius and setview from pre-fix source (2,828 B, fresh DOS
  builds, no STRICT lost) - positive controls pass. Live: 209 NT variants + 49 DOS confirmations on seven targets,
  0 accepted reductions. checkhitswitch: a case-406 conflict priority change (568 -> 488) suffices to reverse the
  case-405 order; the source witness restores both instructions but breaks the neighbouring switch table.
  drawmaskwall: a stock source build reaches the desired ESI allocation and order, but its extent is four bytes
  short, which displaces cross-public branches and costs 18 STRICT (rejected; not a trade).
  CONCLUSION for the allocation-only class (neton, sendpacket, scansector, checkhitswitch, drawmaskwall): every
  method so far (permute, flip/climb, synth, vibesynd, Open Watcom model, inverse) fails; parked unless new evidence.
- histhunt (build/workers/histhunt/REPORT.md; downloads in external/dl/histhunt, 18 files hashed in references.json):
  Wacky Wheels 1.1 (1994-10-17) holds a 192-byte TS_Startup with identical instruction bytes outside address operands
  and all 21 sites aligned (our TS_Startup is NEAR from +3); PowerSlave demo 1995-10-31 has a Watcom debug trailer
  (2,390 symbols, 363 ENGINE, 90 MULTI; its MULTI equals buil0723/MULTI.OBJ already held); ROTT shareware 1995-02-15
  identifies ASS 1.03 (between held 1.01 and 1.04). No STRICT gained yet.
- setvesamode stays CODE_BYTES_MATCH: its eight references go to the function's static RMI block in the engine _BSS,
  and the _BSS layout cannot be proven because eight engine publics (startposx/y/z, startang, startsectnum,
  oldzerohandler, posfil, hitcnt) are never referenced by LameDuke code, so no independent binding exists. Not a
  verifier problem; leave as is unless their existence/positions can be evidenced.

## Cross-version comparison (xver, astra, 2026-11-27; docs/CROSSVERSION.md, build/workers/xver/REPORT.md)
- PROVEN AL_SetVoiceVolume STRICT: the LameDuke and ROTT 1.0 (1994-12-21) bodies differ by one signed branch, which
  predicts a min/max swap in the velocity clamp; the max form is STRICT in D3D and the min form is exact+sites in ROTT.
- raytrace/makepalookup: Feb-95 SW executables carry the December shapes; dated sources place the later changes
  (bounded retry and inline abs by 1995-07-19; reverse scan and four-argument API by 1995-05-11). Remaining
  differences are register copies/spills; no later algorithm should be backported.
- getpacket: whole-unit compiler controls reproduce January's wider stack spill with the same short declaration; the
  two-packet retry bound is already in December. Owner constraints: build/workers/xver/constraints.md.

## ENGINE round 5 (r12-engine-5, astra, 2026-11-27; build/workers/r12-engine/NOTES.md, sw95/comparison.json)
- PROVEN drawline16 (April clipping and Bresenham forms + kenstyle operand order), overwritesprite (March scaled column
  pointers, signed centring offsets) and hitscan (April direct wall endpoint loads, shifted sprite-height bound)
  STRICT. Attribution: donors 2,650 B / 24 blocks (the SW 1995 prototypes located the December-era forms), reasoning
  361 / 4, kenstyle 1 / 1; reverse/near/quirks/permute 0. Engine 95/103.
- wallfront 414 -> 79 (entry block only), makepalookup 194 -> 130 (May palette pointers, RGB order). raytrace 108
  (December body persists into Jan/Feb-95 SW), rotatesprite 1,225 (Feb-95 GAME frame 0x5c vs December 0x60),
  grouvline 1,459, scansector 7, drawmaskwall 7.

## Assumption check: compiler patch level of the December units (integrator, 2026-11-27) — NEGATIVE
- Re-tested because every source method failed on the parked residuals (docs/PARKED.md): could Ken have patched his
  compiler between April and December 1994? Current canonical sources, NT host, each unit's own flags:
  ENGINE (-4r -s -or) GA 95/103 STRICT, 9.5a 36, 9.5b-patched 35, 9.5c 35; MULTI (-5r -s) GA 22/25, a/b/c 15.
  The patched compilers also blow up the parked functions (scansector 7 -> 484 B, drawmaskwall 7 -> 341, neton 10 -> 243,
  sendpacket 10 -> 711). PROVEN: the December units were built with unpatched 9.5 GA; the parked residuals are not a
  compiler-version effect.

## Sound-library CONST residue is a property of the original library build (constres, astra, 2026-11-27)
- PROVEN: LameDuke's PCFX and SNDSRC CONST blocks (with their padding residue) occur byte-identically in Wacky Wheels
  1.1 GAME and SETUP (1994-10-17); SW 1995-01-15 contains both plus ADLIBFX (431 distinct bytes, 26 padding bytes).
  ROTT 1.0 / 1.03 match none of the nine open blocks. So the residue was produced once, when Apogee compiled the
  AUDIO_WF.LIB members (by October 1994), and LameDuke linked those members.
- SW's Watcom debug trailer names C:\PRG\AUDIO\source for these modules (confirms our guest path). A fresh DOS wc100
  build there leaves 6 (PCFX), 9 (SNDSRC), 9 (ADLIBFX) differing residue bytes: the residue contains text of a
  historical DPMI.H revision we do not have. NEGATIVE for reproduction from available evidence; parked.
- xver-2 (2026-11-27): AL_Init STRICT by restoring `AL_LeftPort = 0x388` in the PAS/SoundMan16 branch; small source
  changes also reproduce ROTT 1.01 (561 B) and 1.03 (431 B) AL_Init bodies, and moving the interrupt disable
  reproduces Wacky Wheels' 368-byte GUSWAVE_PlayVOC (LameDuke's still 5 B off at +07). Eight other ASS targets
  stay NEAR (stopping decisions in build/workers/xver/REPORT.md). Sound-library rounds stop here (game priority).

## Small GAME function sweep (smallgame, sol, 2026-11-27; build/workers/smallgame/REPORT.md)
- 0 new STRICT of nine; integrated byte progress: ms 106 -> 90, update_menu_cursor 227 -> 138 (independent cursor
  button checks), spritesound 43 -> 38 (named x/y/z in the wrapper). lotsofglass variant (210) rejected: worsens the
  inlined copy in moveeffectors.
- COMMON CAUSE: operatefta, displayhighscores and draw_and_probe match every block and fixup; the residue is only
  stack-home exchanges between locals of an inlined text helper (minitext/menutext style) and caller locals. Flipping
  the tied home pair in the trace gives exact bytes (draw_and_probe accepted by the verifier as a diagnostic).
  Hypothesis under test (worker handcopy): the text loops were hand-copied or macros in December, not -oe inlined.
- handcopy (sol, 2026-11-27; build/workers/handcopy/REPORT.md): hypothesis "text loops hand-copied or macros"
  REJECTED as tested: STRICT playback keeps two minitext calls and STRICT menus ten menutext calls, so the helpers are
  real functions; replacing them by loops/macros loses those proofs. A per-caller hand copy with chosen declaration
  order DOES reproduce the oracle's stack homes in operatefta and draw_and_probe, but the copied body's code differs
  from the inlined shape. displayhighscores best copy 10 -> 308 B. 15 full-unit DOS trials, 0 STRICT.
  Same signature (all blocks + fixups match, only font-helper homes differ): nonsharedkeys (111/111 blocks, 14 B).
  Class "inlined font-helper home ties": operatefta, displayhighscores, draw_and_probe, nonsharedkeys - parked.

## Large-function round: sectorbig + rootcause (sol, 2026-11-27)
- sectorbig: checksectors 268 -> 269/387 blocks (underfoot lift argument order; PROVEN), no target STRICT. PROVEN facts
  recorded in build/workers/sectorbig/NOTES.md (operateactivators prologue homes; cheatkeys debug-door dword
  reloads; operatesectors case-19 single speed load and case-29 DX index). Inline coupling example: a block-local
  `short sect` in operateactivators changes nothing standalone but costs its inline copy in checkhitswitch 734 B.
- rootcause (build/workers/rootcause/semir_clusters.py, WORKLIST.md): zero clusters on all 602 STRICT controls; on nine
  historical fixes 71 source candidates for 536 differing blocks (locates several accepted edits, misses others, e.g.
  hitradius' dy reuse). Live: 208 blocks with direct source leads, 248 downstream-only, 1,300 allocation/lifetime,
  890 unresolved. Useful as a lead list, not yet as an error count.
- WORKFLOW BOTTLENECK (both workers): correct-looking changes were discarded because positional byte differences rose
  (size/layout change) or a size change shifted later functions (checkhitceiling STRICT -> CODE_BYTES_MATCH with
  identical code bytes). Examples: checksectors unsigned range form 268 -> 308 blocks discarded; an earlier 302-block
  source abandoned; movestandables 64 -> 47 differing blocks discarded. Test (sectorbig-2): progress branch measured by
  matched blocks, tolerating address-shift cascades only; integration rules unchanged.

## ENGINE round 6 (r12-engine-6, astra, 2026-11-27)
- PROVEN makepalookup STRICT: reuse one signed channel difference, then swap the red/green local declarations
  (stack displacements). Engine 96/103.
- rotatesprite: December's extra frame dword holds the signed column increment for asm2 at ESP+38h (Feb-95 GAME keeps
  it in ESI; Sep-94 L7P spills it at ESP+40h).
- grouvline: all three December drawslab expansions use LOOP. That body is attested verbatim in Ken's April-1994
  ENGINE.C local pragmas (BUIL0422/ENGINE.C:409); every dated PRAGMAS.H (PTEX0726 Jul-94, buil1995) uses DEC/JNZ.
  The canonical header was kept; using the April form needs a decision on the pragma rule (AGENTS.md).
- wallfront 79, raytrace 108 unchanged (raytrace's retry-bearing July object dated 1994-07-19).
- grouvline drawslab test (integrator, 2026-11-27, after the user widened the pragma rule): Ken's April-1994 local
  pragma (BUIL0422/ENGINE.C:409, verbatim, `loop startdraw`) inserted among ENGINE.C's local pragmas. The oracle's
  grouvline has exactly three sub/loop sequences. Result (NT host): grouvline 75 -> 78/89 blocks, fuzzy .898 -> .912,
  size 2,169 -> 2,166. The original is 2,169 bytes WITH loop, so the current grouvline source carries 3 compensating
  wrong bytes elsewhere. The 3-byte shift displaces 17 later engine functions (96 -> 79 STRICT, each 1-2 byte call
  displacements, code otherwise identical): an address-shift cascade, not a trade. Not integrated until grouvline's
  extent returns to 2,169; progress branch build/workers/r12-engine/slab/ENGINE.C.
- sectorbig-2 (progress-branch policy test, 2026-11-27; build/workers/sectorbig/round2/): checksectors 269 -> 311/387
  blocks on the progress branch (extent 128 B short); integrated candidate 302/387 at the exact 11,448-byte extent;
  cheatkeys debug-door dword reloads restored (content .6262 -> .6715). checkhitceiling in the progress state loses only
  its boundary proof (alignment padding and two relocated table references; body and all 24 table destinations
  identical). POLICY CONFIRMED: one block per round before, +42 with progress branches.

## ENGINE round 7 (r12-engine-7, astra, 2026-11-28; progress branch)
- grouvline 1,459 -> 471 bytes, 75 -> 84/89 blocks, extent back to 2,169 (all 17 displaced neighbours returned):
  Ken's April-1994 local drawslab pragma (LOOP; BUIL0422/ENGINE.C:409, verbatim, provenance comment in ENGINE.C) gave
  3 blocks; page-address order, reusing tempx for the swap and array declaration order gave 6. First difference +0x0d.
- rotatesprite: a control reproduces both ESP+38h stores and the asm2 reload but is 1,488 B with a 0x5c frame.
  No dated source for December's ksgn immediate pair. wallfront 79, raytrace 108 unchanged.

## Unit rounds 2026-11-28 (progress branches)
- GAME: moveeffectors case-3 wall-bound operand order (9,324 -> 9,260 B at exact extent). Packet-decoder census
  (build/workers/u-game/round2/DECODER.md): five inline copies; staging the player index cuts sync's master shift
  5 -> 2 B and gives sync 120/125 but drops main 302 -> 296 (shared decoder coupling). waitforeverybody 90/94 on a
  branch with a long ready counter (+16 B extent).
- PREMAP: spawn+prelevel scored as one problem (539/596 blocks) - no candidate beat canonical in 30 evaluations.
  BLOCKING DECISION (cg95): the pass at compiler RVA 0x3f1b7 hoists the endwall reload into the second loop's
  preheader in both copies; the oracle keeps EDI for coordinate arithmetic and reloads the bound at the latches
  1:10ad3 / 1:13cbd. Changing the earlier lotag-23 wall-list cursor makes both copies use EDI and recovers both latches
  (+15/-19 blocks). Open: which source form prevents the hoist without the losses (loop-invariant hoisting rule).
- ENGINE round 8 (2026-11-28): rotatesprite 1,225 -> 96 B (53 -> 73/75 blocks): December spills the widened tile
  height, first projection product and destination pointer while keeping angle and xstep in registers (frame 0x60;
  Sep-94 L7P 0x64; build/workers/r12-engine/r8/FRAMES.md). grouvline 461 (folding the swap negation), wallfront 67
  (save point2 before each wall's y). raytrace branch 22/24 at 607 B (6 B short, 11 neighbours displaced only).
  No further attested pragma substitutions among the six NEAR engine functions. Attribution: reasoning 1,131 B.
- SECTOR round 4: joint goal-read + speed-cache form at exact extent raises the unit's matched blocks 1,128 -> 1,146
  (checksectors 303 -> 313, cheatkeys 227 -> 241, operatesectors 394 -> 388); remaining register conflict at the
  downward elevator's speed load 1:17407.

## Decompilation-research survey (dsurvey, astra, 2026-11-28; build/workers/dsurvey/REPORT.md)
- Watcom projects (Theme Hospital decomp, ReverseApoc, retrokit, wcdctool) target Watcom 10.x and duplicate what we
  have (per-unit compile/verify, block lifting, convention detection, WDUMP parsing); nothing new for 9.5.
- Research tools: retypd (type constraints) and SAILR (structuring metrics) overlap structinfer/blockdiff; mizuchi and
  DecompileAnything add nothing applicable. ONE idea ported as an experiment: D-helix-style point-wise equivalence
  (compare the value consumed at a specific instruction; search inputs that make the two builds disagree; replay on
  machine code). Controls: krand equal; AL_SetVoiceVolume's min/max clamp detected (velocity 64: D3D 127, ROTT 64).
  Live: both of moveactors' flagged argument differences (EGS tile number at 1:27940, myos shade at 1:2852b) agree for
  all 65,536 inputs -> semir's two SOURCE clusters there are false alarms (allocation/narrowing form only).
  Value: eliminates wrong hypotheses cheaply; no direct gain. Rayman's difftest is the full-function version.
- GAME round 3: decoder group (sync+main+copies) holds at 607/623 blocks over 84 trials. BLOCKING DECISION (cg95,
  build/workers/u-game/round3/DECISION.md): in backend block 125 the allocator scores the master angle flag's AND result
  before the packet-byte temporary gets ESI, so ECX wins 2-0; staging the player index fixes it but costs main 6
  blocks. Parked with the allocation-tie class. moveeffectors 436/492 on a branch (+47 B); displayrooms' +32 B extent:
  31 B accumulate inside its inlined drawmasks-related code.
- SECTOR round 5: unit 1,146 -> 1,170 blocks (operateactivators 121 -> 137 by staging the downward elevator's signed
  speed and assigning both inactive case-22 goals in their branches; checksectors 315 at exact extent).
- PLAYER: processinput 391/422 (15,691 B, 1 B short; all STRICT kept); fifth findplayer spill +0xfc vs +0x108.
- GAMEDEF r2: a bound IFDEAD form reproduces the first 1,619 bytes of parse exactly (101 references, 82 fixup sites;
  opcode read at 1:30ced before storing insptr) but loses blocks later (189/202); first difference moves to CACTOR at
  1:30f03. Not integrated (net blocks lower); build/workers/u-gamedef/r2/.
- cevidence (evidence cards, build/workers/cevidence/{CARDS.md,card.py,REPORT.md}): 4/4 historical controls replayed to
  STRICT with cards pointing at the right regions (retrospective). Live: cards produce correct LOCAL hypotheses
  (moveactors scoped short +2 exact blocks; checksectors reset cursor +6 camera blocks, EAX->EDX confirmed by cg95) but
  whole-function pairing falls (moveactors 388 -> 315 exact normalized; checksectors 313 -> 289): local fixes perturb
  the function-wide allocation. Recommended card: 6-10 lines (named dataflow, one concrete difference, one precedent
  or trace, two DOS-tested hypotheses). Verdict: useful orientation for workers; not a source of gains by itself.

## Blind reconstruction test (blind, sol, 2026-11-28; build/workers/blind/REPORT.md, hashes written before reveal)
- NEGATIVE for anchoring: no incorrect canonical gameplay assumption found. hitradius (control) blind 8/8 blocks, 1 B
  off (STRICT with canonical's y-square and temporary reuse); lotsofglass blind = canonical body (7/9 both);
  spawn_pistol_tracer blind 3/5 vs canonical 4/5; displayweapon blind 70/101 vs canonical 79/101.
- One new idea: caching the RPG frame in displayweapon gains 104 matched block bytes (all PLAYER STRICT kept) but leaves
  it 80 B short - queued for the PLAYER worker. Use blind reconstruction as a targeted check when semantics or control
  flow are disputed, not routinely.

## Rebuilt executable and demo playback (linkrun, sol, 2026-11-28; build/workers/linkrun/REPORT.md) - diagnostic only
- Watcom 9.5 GA WLINK links all 36 units with ZERO undefined symbols in the worker snapshot (two SOUNDS references
  resolved via existing ud fields there, a diagnostic edit costing two STRICT; canonical ownership gap under study).
- Original D3D.EXE plays MYDEMO_1 deterministically (sound off): two runs agree on all 2,958 sampled simulation states
  (only the IRQ-driven totalclock differs). The rebuilt EXE plays the same demo.
- First divergences: tick 194 is a timer-phase effect (rebuild one timer count ahead takes an extra simulation step
  before rendering); a LASERSITE difference is shared stale-slot behaviour after hitscan misses. REAL difference: at
  the end of MYDEMO_1 the rebuild runs past the recorded inputs in the catch-up loop and never opens MYDEMO_2.
  Follow-up (linkrun-2): tick-aligned sampling, trace of the overrun, all eight demos.

## Sound System leftovers (misc, astra, 2026-11-28; build/workers/misc/REPORT.md)
- PROVEN STRICT via version pairs (Wacky Wheels 1.1, ROTT 1.0/1.03, SW Jan-95): TS_SetTimerToMaxTaskRate, TS_Startup,
  MV_SetMixMode, MV_PlayVOC, FX_SetupCard, GUSWAVE_GetNextVOCBlock (+2,228 B). Remaining NEAR: GUSWAVE_PlayVOC (5 B at
  +07), AL_SetVoiceTimbre (OPL3 feedback test corrected on a branch, 46/50), spritesound (38 B at +09).
- linkrun-2 (all eight demos, 18,690 simulation steps aligned by demo input index; build/workers/linkrun/FOLLOWUP_REPORT.md):
  NO simulation divergence attributable to our game code. MYDEMO_1's first in-simulation difference (step 370) is the
  shared stale-coordinate behaviour of the pistol tracer after a hitscan miss (both images read stale slots); the
  step-194 sprite flip is written by a render pass. The demo-end overrun is timing: main's inlined catch-up loop sees
  totalclock/lockclock 12539/12540 (original) vs 12541/12540 (rebuild); the ORIGINAL overruns MYDEMO_0 the same way.
  Behavioural evidence: the rebuilt game logic (incl. the parked sync/main) behaves like the original on all demos.
- SOUNDS ownership gap: _SoundToggle and _camerasprite are GLOBAL's packed ud fields at 2:a57ab / 2:a57b5; the canonical
  SOUNDS unit references them by these names (no unit defines them) - a byte-preserving source form is open.
- GAMEDEF r3: parse's exactly-verified prefix grows 1,619 -> 1,852 B (CACTOR, SHOOT, ADDSCORE, SOUND at original
  addresses); next difference in FALL at 1:30fec (sector offset EDX vs EAX). Canonical still leads on blocks.
- misc-3 (2026-11-28): SOUNDS ownership gap fixed - the five accesses are ud.SoundToggle / ud.camerasprite (GLOBAL's
  packed ud fields at 2:a57ab / 2:a57b5) and reproduce the original instructions, fixup sites and targets; the 36-object
  natural link now has ZERO undefined symbols with canonical sources. spritesound regresses 38 -> 138 B (stays NEAR;
  accepted: the old form referenced symbols that do not exist in the original). AL_SetVoiceTimbre 685 -> 14 B at exact
  extent (residual +0x70..+0x89: Watcom interleaves the slot lookup with the bank-address calculation).
- misc-4 (2026-11-28): spritesound STRICT (natural declaration order + direct xyzsound call, ud accesses kept) and
  GUSWAVE_PlayVOC STRICT (staged dataOffset / gf1pan locals; Wacky Wheels body) - 613 STRICT.
  REJECTED AL_SetVoiceTimbre's STRICT candidate: it replaced the attested `int slotVoice[NUM_VOICES][2]` array (all
  surviving ASS sources) with an invented struct carrying a `volatile` member only to steer Watcom 10's load order.
  Bytes exact, but not historically authentic; AL_SetVoiceTimbre stays NEAR (14 B) with the attested array.
- GAME round 10: waitforeverybody reaches 94/94 blocks at exact 1,952 B with only 2 B different (final slave-side sum:
  Watcom keeps ECX on a 2:2 preference tie, oracle ESI) - but the shared decoder edit costs wait_for_players its STRICT
  (393 B): a 1-for-1 trade, not adopted (build/workers/u-game/round10/high-control). Case 24: the oracle pushes the
  clipmove clearance first (+0x2d7b) and materializes &ps later (+0x2d9e); earlier player-field reads use indexed
  operands with embedded addresses.

## Edit-set combination search (combine, sol, 2026-11-28; build/workers/combine/REPORT.md, FOLLOWUP_REPORT.md)
- Pair screening / hunk isolation over edits already present in workers' sources, scored by unit matched blocks with all
  STRICT preserved. PREMAP 545 -> 547 (one hunk isolated from a lower-scoring bundle; integrated). GAMEDEF +1 only on
  fixed windows (parse 8 B short; not integrated). SECTOR 1,201 -> 1,202 and PLAYER 479 -> 480 only via variants that
  shorten checksectors / displayweapon by 16 B (not integrated: exact extents are worth more than one block).
  ACTORS ties canonical. Verdict: small, real value for isolating single hunks; not a general unblocker. Closed.
- NEGATIVE (integrator, 2026-11-28): local variable NAMES do not influence Watcom 9.5 allocation tie-breaking. Two full
  renamings of checkhitswitch's locals (i/j/lotag/displacement -> zq/aq/mm/bb and a/b/c/d) compile to objects identical
  in all 18 SECTOR functions (game_oe, NT host). Ties follow declaration order, creation order and use counts only.

## LameDuke variants and late-1994 material (histhunt2, astra, 2026-11-28; build/workers/histhunt2/REPORT.md)
- NEGATIVE: no second public LameDuke build. Eight more distributions carry the oracle D3D.EXE, all three CON files and
  all 31 maps byte-identical (a 1997 Czech magazine repack only adds saves and two SETUP.DAT bytes).
- LEAD (not acquired; commercial): Blood: Refreshed Supply ships Monolith's Blood development snapshots; the November
  1994 one lists KENGAME.C, BSTUB.C, two headers and editor/game executables (Ken's Build test game ~1 month before
  LameDuke); January 1995 adds BLOOD.EXE. None match the held corpus by size/MD5.

## Blood: Refreshed Supply early snapshots (blood94, sol, 2026-11-28; build/workers/blood94/REPORT.md)
- Source: the user's licensed install; DOS/EARLY/19941103 and 19950115 copied to external/steam-bloodrs (read-only).
  KENGAME.C (1994-11-08, Ken's Build test game as given to Monolith), KENGAME.EXE / BUILD.EXE (1994-11-08/09),
  EDITART.EXE, BLOOD.EXE (1995-01-15). KENGAME/BLOOD carry Watcom debug trailers (public symbols for ENGINE and MULTI).
- PROVEN: KENGAME.EXE contains relocation-aware exact copies of all 25 LameDuke MULTI functions (8,619 B), including
  the NEAR neton, sendpacket, getpacket: MULTI did not change between 1994-11-09 and LameDuke, so those residues are
  pure allocation-tie questions in our C (no newer source exists to copy; the Nov-94 MULTI source is not included).
- STRONG, adopted: eight ENGINE BSS bindings (startposx/y/z, oldzerohandler, hitcnt, posfil, startang, startsectnum)
  from BLOOD.EXE's named debug symbols, translated through 9-19 already-bound D3D anchors per window with one constant
  displacement each; the verifier now proves the full 1,097,937-byte ENGINE _BSS layout. setvesamode stays
  CODE_BYTES_MATCH (match.py checks private BSS-segment references separately; review open).
- Better donors: wallfront (.68 -> .72), drawmaskwall (.63 -> .68) from Nov-94 KENGAME/BUILD.
- NEGATIVE: Nov-94 KENGAME.C source forms (decoder condition, inline shift, casts, login count, argc width, sync send
  traversal, strget tests) gave no new STRICT; shared inlining regressions as before. SOURCE_ANCESTRY.md lists the
  Sep->Nov changes.

## Structural review 2026-11-28: compiler memory pressure (integrator) - NEGATIVE
- Hypothesis: the original 1994 build machine had less memory, so Watcom 9.5's memory-pressure fallbacks (block-by-block
  allocation, sort-merge fallback; docs/CG_SOURCE.md UNTESTED) changed the large game functions. Test: DOS host memsize
  (new diagnostic env LAMEDUKE_DOS_MEMSIZE, default 32) for PLAYER and GAME. 32, 8, 4 and 3 MB give identical PLAYER
  code (processinput/displayweapon unchanged); 3 MB kills GAME and 2 MB kills PLAYER with "E1118 ***FATAL*** Out of
  memory". No intermediate degraded mode or optimisation warning appears: the compiler either has enough memory or
  aborts. Memory pressure does not explain the residues.

## Structural review: authentic lab (lab, sol, 2026-11-28; build/workers/lab/REPORT.md)
- PROVEN: Ken's BUIL0422/GAME.OBJ reproduces from BUIL0422/GAME.C with DOS Watcom 9.5 GA -4r (13,685 code bytes, 260
  CONST bytes, 972 fixups; only five dependency timestamps differ). With BUIL0422/ENGINE (88 functions) this gives two
  authentic same-lineage source/object labs.
- NEGATIVE (translation-unit context): swapping definition order of a callee and its caller, and prototype vs K&R
  declarations, preserved all 88 ENGINE function extents and both inline copies. An earlier body edit only moved shared
  tails / a jump table across neighbouring extents, and an earlier string edit only shifted literal references - known
  layout effects. No hidden compiler state carries across functions in 9.5.
- Blind-reconstruction control on the authentic pair: cansee exact blind; clipinsidebox needed operand order;
  nextsectorneighborz needed a sentinel initialisation plus declaration order; with those, 88/88 functions and 2,950/2,950
  fixups match. The lost information is local source detail (expression form/operand order, initialisation,
  declaration order), not hidden state - the family our searches already cover.

## Verifier: references into a proven BSS layout (user-authorised 2026-11-28; build/workers/bssref/REPORT.md)
- Rule (tools/match.py): an unnamed absolute off32 reference into a BSS contribution is verified when (1) that segment's
  layout is independently proven - every public of the segment is bound, all imply one base, no foreign bound symbol
  inside, no initialisers, the oracle span is all zero and carries no relocations - (2) the offset lies inside the
  segment, (3) the fixup is an absolute off32 of the oracle's kind, and (4) base + offset equals the oracle's relocation
  target exactly. Rationale: BSS has no file-backed contents to compare; the independently bound publics fix the address
  of every byte of the segment, which is the same evidentiary standard as a contents-verified data segment. The proof
  covers addresses only; the identity of private storage still rests on the source (as for all private data).
- Controls (tests/test_match.py BssReferenceControls, 9 tests): positive setvesamode (8 RMI references verify at
  2:1bde9f.. ); rejected: unbound public, conflicting public, foreign global before the first public, consistent wrong
  base (8 address problems), offset one past the segment even with an equal oracle target, another module without its
  own BSS proof, wrong fixup kind of the same width, initialised BSS as layout proof.
- Result: setvesamode CODE_BYTES_MATCH -> STRICT (+292 B); no other status changed (614 STRICT, 14 CODE_BYTES_MATCH);
  gate OK, blockdiff selftest 614/614.
- NEGATIVE (multiown, 2026-11-28; build/workers/multiown/REPORT.md): co-locating MULTI's globals in multi.c (declaration
  order reproducing all 55 named BSS offsets; Nov-94 public names) leaves neton 10 B, sendpacket 10 B, getpacket 4 B
  unchanged; 22 STRICT, CONST/_DATA/_BSS verified. Data ownership is not the cause of the MULTI ties. The co-located
  build is a natural-ownership integration candidate (needs units.json + three binding renames); deferred.

## Structural review: global live-set bit saturation (bits, sol, 2026-11-28; build/workers/bits/{REPORT,CENSUS}.md)
- PROVEN (9.5 binary trace): Watcom 9.5 assigns 128 global live-set bits per batch; eligible temps are ranked by
  weighted use before memory names; temps missing the cutoff can receive bits in later passes, but the first-batch holder
  set shapes the allocation. Control: adding one early local to STRICT drawsprite (175 candidates) moves bit 127 from xs
  to y2 and reverses two distant register-vs-spill decisions.
- Saturated NEAR functions (candidates > 128): main 458, moveeffectors 411, moveactors 379, prelevel 291, operatesectors
  274, dobonus 219, checksectors 194, processinput 180, moveexplosions 148, displayrooms 147, movestandables 146,
  cheatkeys 140, execute 129. These are exactly the large parked functions whose correct local fixes could not coexist:
  in a saturated function any temp/variable added, removed or re-weighted anywhere changes the first-batch holder set
  and hence distant allocation. Unsaturated parked functions (font helpers, rotatesprite, getpacket, update_menu_cursor,
  parse, spawn, displayweapon, operateactivators) are NOT explained by this.
- Implication: for saturated functions the target is the original's candidate set and weighted-use ranking (number of
  source variables/temps, their uses and loop weights), especially around the cutoff - not local register choices.
- bitsfix (2026-11-28; build/workers/bitsfix/{LEDGER,CUTOFF,TRIALS}.md): 31 full-unit DOS probes on the five
  near-threshold saturated functions, 0 integration candidates. execute: the only deferred value was t949 (an unused cache
  of 176); caching the script lookup brings demand 129 -> 128 but costs 2 blocks (223 -> 221). cheatkeys: promoting the
  shield-menu player index into bit 122 leaves the menu flag in DL (oracle BH), 263 -> 260. movestandables /
  moveexplosions: shedding one candidate by local reuse loses blocks. displayrooms reaches the oracle extent but costs
  playback STRICT. CONCLUSION: saturation explains WHY local fixes interact globally, but merely reaching or crossing the
  cutoff does not converge; it requires the original's exact candidate set and weights, which local evidence does not
  determine.

## Search research 2026-11-28 (user request; build/workers/{research3,bench,msearch,varstruct,reach}/)
- bench (build/workers/bench/{REPORT,TAXONOMY,BASELINE}.md, bench.py): 100 DOS-verified ground-truth cases (69 dev, 31
  held out; truths of the held-out split kept outside the repository): Ken's April-1994 pairs, Duke 1.3D/1.5 and Ken
  sources compiled by the pinned compiler, and historical NEAR bodies of functions that are STRICT now; classes
  var-identity, frame, coupled, inlined, saturated, expression, init-control, negative controls.
  Taxonomy of 86 historical NEAR->STRICT edits: control 36, init 26, access 20, expression 19, statement order 18, call
  17, variable-add 16 ... declaration order 6; tools/permute v3 could express 5 fully, 12 conditionally, 36 partly,
  33 not at all. Baseline: permute v3 at 500 variants solves 14 of 66 positive dev cases (13 with --cg95), 0/13 frame,
  0/7 coupled; 68 % of its compiles repeat an object already seen.
- varstruct pass 1 (REPORT.md): PROVEN by DOS fixtures: a reused local and two separate locals can compile to
  identical code and fixups with different allocator weights and first-batch bits - emitted code underdetermines source
  variable identity. Machine-code proxies recover all stack-home starts (116/116 on six STRICT controls) but the
  global-candidate count in 0/18. A ranked home diff names the consequence, not the cause (named-cause hit 1/7).
- varstruct pass 2 (REPORT2.md): PROVEN home allocation rules of 9.5 GA (sort at 4d5bc: flag 0200h, ascending unrounded
  width, alias offset; gap sort 4c22d/4c3c5 unstable on ties; reservations rounded to 4 at 4d6a5; interval sharing
  4dcc2). A pure replay from the list at 4d51a reproduces the home tables of all 113 home-bearing STRICT functions of
  the ten 9.5 units (4,356 emitted stack accesses accounted for). Inverse search in allocator-input space (6.6 M single
  edits, no compiles): exact inputs for operatefta, displayhighscores, draw_and_probe, nonsharedkeys, moveactors; a
  unique five-cycle for rotatesprite. Realisation in C is the open step: 52 hand-written variants, 0 STRICT; on dev
  truths the top solution names the lost fact in 1/43. Conditional register replay: 23/23 conflict sorts and
  1,785/1,785 choices on 11 STRICT controls GIVEN traced eligibility/scores/vetoes.
- varstruct pass 3 (REPORT3.md): objectives compared on 45 dev cases at 500 attempts, same proposals: bytes+fixups,
  matched blocks, paired stack-site misses, allocator-input distance, Pareto(blocks, input distance) = 15 / 15 / 15 /
  12 / 14 DOS-proven solves. NEGATIVE: the compiler-internal distance is not a better search objective than emitted
  code. Rough-sort replay keeps the surviving row order in 113/113 but predicts the complete pre-home list in only
  7/113: register allocation prepends rows (3,238 in total), so the home input cannot be computed from declaration
  order and reference counts alone. Use the replay to generate/check proposals; rank and accept by emitted code.
- RESULT draw_and_probe STRICT (896 B; MENUES 11/11, 9,530 B): joint search over menutext + draw_and_probe + menus with
  both as objectives (proposal 2,650 of the grammar): a staged glyph advance and a byte shade copy in menutext, a
  staged m.y in menus (COMPILER_STEERED, marked in the source). The earlier trade (draw_and_probe vs menutext) was a
  symptom of treating the STRICT helper as finished. Engine total 615/666.
- RESULT moveactors 497 -> 501/521 at exact extent: `sprite[j].owner != i` in the STRICT helper ifhitbyweapon (its
  standalone bytes and movestandables are unchanged; only the inlined copies in moveactors move) plus the bomb-timer
  operand order. The four entry homes are unchanged. LESSON: text compiled at several sites (inlined helpers) is pinned
  differently at each site; a STRICT standalone copy does not confirm the helper's spelling.
- GAME font group (operatefta/displayhighscores/nonsharedkeys with helpers, 20,000 proposals, 8,939 distinct extents):
  no gain (4/10/14 B). update_menu_cursor: 6,859-proposal grammar exhausted, stays 2 B. rotatesprite 17 -> 16 B.
- msearch (build/workers/msearch/{REPORT,REPORT2,MEASUREMENTS2,AUDIT,CATALOGUES}.md): unguarded natural-edit catalogue
  (variable merge/split/reuse, temp introduce/inline, init move, store splitting, switch-arm moves, loop/branch
  spelling, call staging; helpers in scope) with beam / Pareto / MAP-Elites retention, object-hash dedup, parallel NT
  pool (40-145 compiles/s on 8 slots; reduced units valid for 43 of 62 STRICT controls), every exact result DOS-proven.
  Eight parked functions: 1,300 target-extent hashes outside permute v3's complete neighbourhoods.
  Dev benchmark (64 positives): 48 distinct extents: beam 7, Pareto 13, MAP 9; 500: 22 / 21 / 15, union 25 (permute v3
  at the same source limit 14). Held-out test (frozen): 16/28 positives exact, 0/2 unreachable controls "solved".
  Budget beyond 500 rarely helps: of 19 cases taken to 5,000 and two to 50,000, one more solved (e075 at 6,634);
  b011 stayed 412 B away after 50,000 distinct extents. Reachability: 11 cases with a literal operator path to the
  truth, 20 with a proven obstruction (7 of them need a change OUTSIDE the function body: signature or other text),
  33 unresolved. PROVEN on h001 (checkhitwall): both edits regress the byte score alone; Pareto keeps the block-gaining
  intermediate and solves at 94 distinct extents, beam evicts it. Strategies are complementary (4 solves beam-only,
  2 Pareto-only). CONCLUSION: the limit is proposal coverage and edit scope, not compute or acceptance rule.
- msearch live (14 groups x 10,000 proposals, 63,833 distinct extents, 54 CPU hours in total for the pass): 0 new
  STRICT. Integrated: prelevel 288 -> 296/320 at exact extents with spawn unchanged at 259/276 (reuses `k` for the
  overpicnum switch value, removing the earlier steered `int tile`; PREMAP 555 blocks). Not integrated (kept as
  progress branches under build/workers/msearch/scale2/): moveeffectors 450/492 (needs `for (; i >= 0; )` and staged
  player fields), displayweapon 84/101 (negated range test + goto), movestandables 151/155 (sector kept in `p`),
  rotatesprite 16 B (operand order unlike its neighbours) - each gains <= 2 blocks with spelling a 1994 programmer
  would not plausibly write; execute 227/236 costs parse 11 blocks (trade). No movement: getpacket 4 B (4,885
  distinct extents), update_menu_cursor 2 B, raytrace 27 B, wait pair, moveexplosions, SECTOR group (7,020 extents).
  The 2-27 byte residues do not respond to body edits at all.
- profile (build/workers/profile/; docs/EDIT_EFFECTS.md, docs/SYMPTOM_GUIDE.md): effect of 106,382 isolated edits
  (msearch cache + 705 replays) by edit class: 27.6 % change nothing, 4.7 % one block, 53.1 % several blocks of the
  function, 14.5 % code of another public (44 % displace another public's layout). EMPIRICAL no-effect classes
  (>= 97 % identical objects): prototype vs old-style header declaration with equal promotions (187/187), formal /
  return / type spelling of the same type, address identities, ternary-vs-branch store, `x += 1` vs `x = x + 1`
  update spelling, comma splitting, loop header-to-guard, declaration grouping; PROVEN no effect: renaming locals and
  formals, whitespace/comments, independent file-scope declaration order, redundant macro parentheses.
  Mostly local when effective: operand commutation (74-85 % quiet; effect usually within one line), statement order
  (48 % one block). Global: variable merge (median 81 blocks), index-to-pointer (104), switch-arm order (52), temp
  inlining (26), variable reuse (20), narrowing (17), staging (8), declaration order (5; 43 in saturated functions vs
  3 in unsaturated). Staging inside an -oe helper changes another public in 51 % of cases (7.6 % elsewhere).
  Distance by kind of change (238 replays): register changes median 1 line from the edit, homes 40, frame 48, control
  52, branch width 154. Mechanism rules (temp IDs by reverse declaration traversal, rough sort, 128-bit batches,
  colouring ties via the gap sorter, home sort, late cyclic scratch selection) are in docs/EDIT_EFFECTS.md with RVAs.
  Validation: class+context predicts held-out effect scope at 70.9 % (majority baseline 52.3 %). As a proposal prior
  on the frozen test: 17/28 vs 16/28 for uniform sampling, 1.15 vs 0.89 solves per 1,000 compiles (dev at 500: 6/15
  vs 8/15) - a modest efficiency gain, not a new capability. No inverse map from a residual register byte to a
  unique source edit exists; the guide ranks what to try and what to skip. Its PREMAP candidate (staged random angle)
  only realigns positional bytes (555 blocks unchanged) and was not integrated.
- reach (build/workers/reach/{REPORT,MEASUREMENTS}.md; matrices live/<unit>/matrix.jsonl.gz): every single-edit
  alternative of all ten 9.5 units compiled as whole units (129,697 attempts, 128,144 objects) with per-public /
  per-block effects, plus 62,072 guarded pairs. Site classes (8,413 anchors): FREE 4,880 (no alternative changes any
  public), PROVISIONAL 477 (every alternative breaks a matched block), OPEN 2,411, CONDITIONAL 645.
  NEGATIVE (islands inside a function): every NEAR function is one giant influence component (91.5-99.8 % of its
  bytes; median 99.0 % saturated, 98.6 % unsaturated; zero OPEN components of 1-25 sites in any unit; a typical edit
  touches 136 blocks in saturated and 19 in unsaturated functions). Removing the top hub sites or hub variables
  leaves the component connected; conditioning on hub spellings gives no tractable split (SECTOR full control:
  1,225 of 1,244 sites stay in one component; MULTI/ENGINE conditioned samples show non-additive pairs).
  POSITIVE (independence between functions): sampled cross-island pairs are additive in 179/180 (the outlier is a
  mechanical shared-tail displacement on DOS); 137/180 within-island pairs are not. FREE edits combined with OPEN
  edits never changed the OPEN footprint (240/240). So the function, extended by its inlined helpers, is the unit of
  independence - not a region of it.
  Freeze reliability: 0/179 compensating pairs and 0/179 triples in PROVISIONAL strata (upper bound 2.1 %); on dev
  truths 59 of 1,418 truth-difference runs touched only frozen anchors (4.2 % false freeze). Individually neutral
  edits must be rechecked in combination (144 of 3,618 ACTORS combinations broke a STRICT public).
  Hidden freedom: 12,523 alternatives keep every STRICT public byte-identical while changing a NEAR public; 253 of
  them sit inside STRICT helpers (e.g. 57 in shoot -> processinput, 51 in getpackets-family -> sync, 9 in menutext,
  8 in ifsquished). Benchmark, sealed split: helper edits solve 3/4 inlined cases, caller-only edits 0/4; overall
  13/28 vs msearch 16/28 at 500 distinct. Wrong-variable-model hypothesis: NOT supported - structural edits (variable
  identity, pointer cache, width of hub variables moveactors.i / processinput.snum / parse.j) touch as many residual
  regions as local spellings and all lose blocks. Mechanism traces: an inlined helper's operand swap changes only IR
  operand roles in the caller copies with all first-pass weights and 1,589 allocation decisions unchanged; two
  same-function effects travel through frame homes; ENGINE size shifts propagate to 32 publics purely as relative
  branch fields (mechanical).
- RESULT (reach): sync 114 -> 119/125 and main 295 -> 302/308 at exact extents by passing the packet length `j`
  directly (removes the earlier COMPILER_STEERED `packet_length` local); all 37 GAME STRICT kept. Not integrated:
  drawmaskwall 79/79 blocks, 7 -> 5 B via reuse of the dead local `bot` and grouvline 448 -> 444 via `col` (steered
  reuse of unrelated locals; build/workers/reach/live/engine/proof-29287-51317/); SECTOR/PREMAP positional-only gains.
- judge (build/workers/judge/REPORT.md; sealed truths, predictions hash verified): reach's frozen predictions on the 31
  held-out cases: OPEN recall 253/301 changed token runs (84.1 %) with 43.8 % of anchors kept (2.28x reduction;
  dev 84.5 % / 44.1 %); the true lost fact is in the top 1 / 3 / 10 of the ranked suspects in 17 / 21 / 28 of 28
  changed cases. 141/301 changed runs overlap FREE anchors (truth and start compile alike there); 21 runs overlap
  ONLY frozen anchors and three of those are jointly binary-relevant: FREE sites are deprioritised, never locked.
  Predicted separators coincide with no erased fact.
- websurvey (build/workers/websurvey/REPORT.md, 2026-11-28): online survey of Watcom and other matching projects.
  Daggerfall (Watcom 10.0a, -od: 2,297/2,297 functions; unoptimised, so no allocator coupling), KKND (patched Open
  Watcom, asm fallback), Warcraft I, Blood-RE / Redneck-RE, NY00123's SW recreation, Dethrace, LEGO Island (reccmp,
  ReproBit), Wind Waker (regalloc guide: review inline helpers with their callers), MWCC debugger notes, decomp.me,
  EED/lexicase, Echo, Decaf. Nearly everything is KNOWN here or FORBIDDEN by our rules (asm fallback, patched
  compiler, per-function options, manufactured padding). Three NEW ideas tested (693 compiles): build-path length
  (LineWars II reports it changes Open Watcom 16-bit -oe code) - NEGATIVE for 9.5 GA, identical code and fixups on
  NT and DOS; top-level `const` on scalar inline formals - NEGATIVE, identical; lexicase parent selection by oracle
  block - ties the byte-score beam (351/377 on the saturated dev case). No external project documents a systematic
  answer for optimised Watcom allocator residuals; the common practice is to carry them as non-matching debt.
- ledger (build/workers/ledger/ledger.py, re-runnable; docs/FUNCTION_LEDGER.md, docs/WORKSHEETS.md, docs/QUEUE.md):
  271 Watcom 9.5 functions: 33 SETTLED (no alternative in the body changes any NEAR public's code, no shared inline
  text, no conditional site), 202 STRICT-SHARED (54 measurably connected to OPEN code - these stay editable; 148 held
  only for incomplete coverage, no observed NEAR edge), 36 OPEN in 17 groups. Freeze check: 0 NEAR code changes in
  209 pair/triple builds inside non-OPEN functions (upper bound 1.8 %). ENGINE cross-public effects reclassified as
  pure displacement in 991 of 1,143 signatures. Every OPEN function has a work sheet: residual, symptoms per block,
  conflicts, hubs, ten ranked single edits compared against the oracle block, classes with zero footprint on the
  residual (skip lists), what was tried, next experiment. Seven groups (getpacket, neton, sendpacket, scansector,
  raytrace, wallfront; partly others) end in "no source-level lever known".
- RESULT (ledger): spawn 259 -> 261/276 and prelevel 296 -> 297/320 at exact extents (x/y declaration order in spawn,
  already a steered line; an independent owner store moved after two hittype stores); PREMAP 558 blocks, 10 STRICT.
- unsteer (build/workers/unsteer/REPORT.md): 129 compiler-steering sites inventoried (COMPILER_STEERED comments plus
  unmarked ones from history), 139 single reversions to the natural form: 26 unneeded, 51 needed by a STRICT function,
  60 lose NEAR blocks, 1 gain, 1 trade (packet decoder). NEGATIVE for the hypothesis that earlier steering holds the
  source in local optima: the fully un-steered source loses 393 matched blocks and 51 STRICT functions, and a
  combination search over 42 lanes returns only the single gain. Both controls (prelevel `tile`, sync
  `packet_length`) are rediscovered. Integrated: moveactors 501 -> 502/521 (`sprite[i].yvel++` replaces the staged
  bomb timer) and 11 byte-identical restorations of natural C in ACTORS, GAME, PREMAP (newgame's `owned` byte) and
  MULTI (getpacket's function-scope position/address) - same bytes, steering removed.
- donorlat (build/workers/donorlat/REPORT.md): donor spellings (Duke 1.3D/1.5, Ken 2000, Apogee) substituted into 30
  STRICT functions, 84 DOS trials: 43 keep the match, 41 break it (78 of the 84 are declaration lists/variables) -
  the later sources' declaration order is NOT a reliable prior for the 1994 order. Only 119 donor alternatives exist
  across the 13 open groups (our text already follows the donors; 11 groups have none): 457 distinct outcomes,
  0 new STRICT. Integrated: cheatkeys 263 -> 264/290 from the donor declaration order `short i, p;` in
  operateforcefields (Duke 1.5).
- RESULT drawmaskwall STRICT (1,890 B; ENGINE 98/103) - astra-engine, 2026-11-28 (build/workers/astra-engine/): the
  right reciprocal is computed into its own local `y2` (as in Ken's April-1994 text `hinc = (y2-y1)/(xb2[z]-xb1[z]+1)`)
  from a staged `yb = yb2[z]`, and the tile-height test has the shifted value on the left
  (`(1<<globalshiftval) != tilesizy[globalpicnum]`, the order both the April-1994 and March-1995 ENGINE.C use).
  1,044 whole-unit variants; six spellings give the oracle bytes (y2 or hplc2, declaration placement), so the
  literal December text is not determined. The earlier 5-byte witness (reuse of dead `bot`) pointed at the missing
  local.
- RESULT nonsharedkeys STRICT (2,080 B; GAME 38) - astra-game, 2026-11-28: the end-of-list test in the screenpeek
  key path compares against an unsigned all-ones constant (`screenpeek == -1U`; hex all-ones, UINT_MAX and ~0U give
  the same bytes), which changes the inlined font helpers' stack homes. COMPILER_STEERED and marked in the source:
  Ken's September-1994 GAME.C writes the signed -1 there. The lead came from the context search (the type of an
  all-ones comparison moved these homes). Total 617/666.
- NEGATIVE (integrator, 2026-11-28): compiler version is not the systemic factor. ACTORS/PLAYER with the game flags:
  Watcom 10.0 and 10.0a match 0 of 26 functions (also none of the small ones); 9.5a, 9.5b-patched and 9.5c match 7/18
  in ACTORS and shrink moveactors to 11,432-11,448 B (oracle and 9.5 GA: 12,360 B, 502/521 blocks). The `register`
  keyword is ignored by 9.5 (identical object). WCGMEMORY 1..2000 KB on the DOS host gives the default object for
  ACTORS (the DOS compiler reports "Maximum WCGMEMORY=31182" at 32 MB, 2566 at 4 MB; open: is there a low-memory
  path at all - worker sysfactor). Diagnostic env LAMEDUKE_WCGMEMORY added to tools/wcc.py and tools/doshost.py
  (default unset).
- RESULT rotatesprite STRICT (1,497 B, 27 references; ENGINE 99/103, 76,903 B) - astra-engine: `-gy` used directly in
  both multiplications, the first product named, the tile sizes copied to xoff/yoff before the projection, and a
  declaration order found by allocator-guided search resolve the last stack-offset bytes (COMPILER_STEERED, marked).
  drawmaskwall rewritten in the natural April-1994 form (y1, y2, `hplc = y1`, slope from y2-y1; no staging local):
  still STRICT. Open in ENGINE: scansector 7 B, raytrace 27 B, wallfront 67 B, grouvline 448 B. Total 618/666.
- NEGATIVE (callsite, build/workers/callsite/{CENSUS,MODELS,REPORT}.md): declaration visibility at call sites is a
  local cause, not a systemic one. 2,273 oracle calls, 2,213 paired; all 1,098 calls inside STRICT functions pass
  arguments with the oracle's widths; 58 call sites distinguish the models and the existing mixed per-file
  declarations explain all of them; removing prototypes wholesale does not compile GAME and, with three declarations
  restored, loses 6 STRICT functions and 95 blocks; no declaration variant raises any NEAR block count.
- RESULT neton STRICT (1,079 B; MULTI 23/25) - astra-multi: the three initialisation loops use long counters with
  signed 16-bit subscripts and tests in do-while form; reusing one long counter raises its savings to 328, ahead of
  the widened index at 280. COMPILER_STEERED (marked): Ken's later text supports long counters and indexed copies,
  the narrowing casts are not attested. Not integrated: sendpacket 10 -> 3 B (source/destination address tie at 120;
  needs volatile-pointer staging), getpacket stays 4 B (header-first write recovers the shift/count order; the raw
  header then favours EDX over EAX by 2). Total 619/666.
- msearch pass 3 (REPORT3.md): context operators (global types, callee declarations, signatures, macro/function,
  include order): 2/14 dev cases restored, all seven out-of-body obstructions reached; planted global-type faults
  recovered 10/12 with 24 DOS-confirmed false friends (target exact, another STRICT function lost). Live, 17 small
  residues, 20,000 proposals: 0 protected STRICT gains; one trade (nonsharedkeys vs playback) whose lead astra-game
  turned into the in-body `-1U` match. Neutral diversity r=1/3/10: 13/11/11 of 64 at 500 and 11/13/10 of 28 at
  5,000 - no general benefit; same-object sources diverge on only 2.77 % of aligned edits.
- steerroot (build/workers/steerroot/{REPORT,STEERING_TABLE,CLUSTERS,COUNTERFACTUAL,COMPILER_BUILDS}.md): all 111
  steering alternatives traced. Common mechanism: Watcom 9.5 GA carries temporary identities (from declaration order)
  and list positions into decisions between equally ranked values. Changing only that order inside the compiler
  recovers the whole steered function in 22 of 27 pairs whose normalised optimiser input agrees (12 of 83 where the
  input already differs); a sufficient mechanism is isolated for 46 of 110 cases, 64 stay open. Confirmed on authentic
  code: reversing one declaration group in Ken's April-1994 cansee breaks the match with his object. No global rule:
  17 whole-unit rule changes (sort stability, ID order, tie register, weight bases, live-set capacity ...) and eight
  compiler builds make none of the 36 residuals identical (stable rough sort fixes 2 functions and breaks 40).
  9.5 GA beats 10.0 GA 114:19 STRICT on canonical game source and 97:18 on fully un-steered source. So much of the
  steering compensates for declaration orders the binary only records through ties; it is lost source detail, not a
  build fault. A COMPILER_STEERED marker therefore means "not attested and compiler-driven", not "known wrong".
- envcheck (build/workers/envcheck/{REPORT,SWRESULTS}.md; shareware archives under external/dl/envcheck, fetched by
  the integrator with the user's permission): our DOS host reproduces authentic optimised code. Ken's April-1994 GAME
  main (13,685 B, 157 eligible temporaries, saturated) from untouched source; Doom v1.9 shareware with patched 9.5b:
  693/719 extents incl. M_Responder (3,264 B, inlined helpers); Raptor 1.0 408/419 incl. all 8 large functions;
  Raptor 1.2 GFX 184/195; ROTT with 10.0a: all 18 large functions; Witchaven with 10.5: seven large functions
  (one of 27,307 B). `-bt=dos` is needed on the NT host for some units (April BUILD 39/42 -> 42/42). Open: no
  authentic 9.5 control is both saturated AND built with -oe inlining.
- nondet (build/workers/nondet/REPORT.md): the two "same compiler, same source, different code" observations are
  explained and do NOT reach LameDuke. (1) April ENGINE with the game flags: MoveHead overwrites a known loop count of
  one with an UNINITIALISED estimate, which moves a nine-byte alignment pad in record_ (path-dependent on NT); the
  triggering combination occurs in 0 of 304 header moves in LameDuke. (2) Doom D_DoomMain under the trace harness: the
  Windows debug heap changes a block-splitting decision via an unnumbered compiler-generated PUSH (_NO_DEBUG_HEAP=1
  restores ordinary code, 4/4); its difference from the original DOOM.EXE persists (reconstructed source). Across
  6,390 NT and 180 DOS builds (path lengths, file names, INCLUDE/TMP, environment size, debug heap, memory size,
  dirtied memory, Phar Lap DOSX switches, WCGMEMORY) every setting gives the same public code for all 271 LameDuke
  functions. NEGATIVE: the build environment is not the missing factor.
- PHASE CHANGE (user, 2026-11-29): no further matching / compiler-research campaigns for now; establish behavioural
  equivalence (workers semaudit: per function by differential execution; exeval: complete executable built, played
  and compared with the original state by state, incl. new recordings, multiplayer and coverage). Behavioural
  equivalence is a separate certificate and never replaces STRICT.
- permfix (build/workers/permfix/; docs/SEARCH_RETROSPECTIVE.md, docs/MSEARCH_HYPOTHESES.md; tool installed as
  tools/msearch/): why automated search missed five small fixes. ANSWER: proposal generation and site selection,
  not search strategy or evaluation - no recorded run wrongly rejected a protected exact solution.
  nonsharedkeys: 0 of 160 body edits changed a literal's signedness (missing operator). neton: none of 370 single
  edits supplied a wide counter WITH its short subscripts/tests and ownership (missing coordinated operator; the
  wide-only step worsens 10 -> 283 B). drawmaskwall: endpoint form and comparison each cost 4 bytes of extent and
  22 STRICT neighbours alone, both together are exact (coupled proposal + barrier). rotatesprite: six coupled
  factors (named vs anonymous values, repeated consumers, declaration layout); 30,000 journalled proposals never
  came closer than 16 B. draw_and_probe was a search SUCCESS once helper and caller were editable together.
  New in tools/msearch: integer-sentinel spellings, a coordinated counter/subscript/latch loop operator, and scoped
  HYPOTHESIS SPACES (JSON: targets, protected publics, per site a list of spellings or an operator with a scope)
  that a reasoning agent writes and the engine enumerates or searches. Retrospective from pre-fix sources: automatic
  mode 2/5, hypothesis spaces 5/5 (7,442 STRICT bytes on DOS; e.g. neton at proposal 4 of a 25-state space,
  nonsharedkeys at 2, drawmaskwall at 7 of 10, draw_and_probe at 44, rotatesprite at 190 of 288 given the earlier
  six-byte layout). Benchmark at 48 / 500 distinct: dev 17 / 25 of 64, frozen test 13 / 18 of 28 (msearch 6 / 16,
  profile prior 9 / 17). Live: 32 OPEN functions x 48 proposals, 17 DOS finalists, 0 new STRICT.
  The effective workflow is the hybrid one: a donor, trace or witness identifies the source decision; a small scoped
  space is searched mechanically.

## Behavioural equivalence (phase from 2026-11-29; docs/BEHAVIOUR.md is the per-function table)
- semaudit pass 1 (build/workers/semaudit/{AUDIT,REPORT}.md, audit.py): whole-function differential execution of the
  oracle's and our machine code (same registers, stack and data snapshot; identical deterministic stubs for every
  callee; compared: call sequence with arguments, external writes, I/O, return value). Control: 20 STRICT functions,
  0 divergences in 6,063 runs. Of the 33 NEAR functions: 19 EQUIVALENT-TESTED (all oracle blocks ran, or every
  residual lies in exercised blocks, or invariant data accounts for the omitted blocks), 1 BEHAVIOUR DIFFERS, 13
  UNDECIDED for lack of coverage (moveactors 41.7 % of oracle blocks, movestandables 40.3 %, main 31.2 %,
  processinput 55.6 %, checksectors 56.8 %, moveeffectors 60.1 %, execute 68.5 %, operatesectors 77.0 %, spawn
  77.5 %, parse 80.3 %, cheatkeys 81.8 %, prelevel 87.4 %, grouvline 96.6 %) - no divergence was observed in any
  of them on the paths that ran.
- operateactivators (96 B longer than the oracle) and checkhitswitch (16 B longer) are EQUIVALENT-TESTED at 169/169
  and 84/84 oracle blocks: the size difference is code generation, not behaviour. The suspected missing effect in
  checksectors (door-speed write) agrees in both directions.
- FIXED dobonus: with zero secret rooms both binaries read `pct` uninitialised, but ours read a different stack
  word and could award a different score (26 of 321 runs). Declaring `pct` short puts it in the word the original
  reads: 768/768 replays agree. Integrated although matched blocks fall 157 -> 156/159 (behaviour has priority over
  code-generation similarity; all 38 GAME STRICT functions kept).
- exeval pass 1 (build/workers/exeval/; docs/BEHAVIOUR_EXE.md): complete executable built twice from all 36 units with
  Watcom 9.5 WLINK, 0 undefined symbols, identical SHA-256 8623e139...086d (685,121 B, the original's size); it starts
  all 29 version-5 maps (both programs reject the version-4 L9 and M8), menus, save/load, text entry, high scores,
  items, AdLib initialisation work in both. Paired replay of 8 shipped and 40 new recordings made in the original:
  29,981 steps; player records, sectors, scripts, ENGINE RNG and the simulation clock agree at every step.
  DIVERGENCE (real, reproducible): demo 2, input 63 - the inlined pistol tracer's ray misses, X/Y/Z stay unwritten
  and both programs pass STALE STACK WORDS to EGS: the laser-sight sprite (tile 214) lands at different
  coordinates. The stale words are a drawsprite register save and return addresses left by the previous render;
  our displayrooms reserves 24 bytes where the original reserves 20, and return addresses differ wherever code is
  displaced. All 2,419 in-step sprite differences of the suite are this sprite's position/size. It can only be
  reproduced with the original's frame depths AND code addresses (i.e. by the byte match itself); a guard or an
  initialisation would change the original's behaviour. Other differences between steps are render-schedule timing
  (one vs two animation passes per step at fixed emulated speed). Original block coverage 8,958 / 20,004 (44.8 %).
  NOT VERIFIED: multiplayer (six serial/IPX pairings log in but no pairing - not even original with original -
  advances a simulation step in this setup), enemy-by-kind death matrix, crane transport, mirrors, slime.
- RESULT checkhitswitch STRICT (1,740 B, 124 relocation sites; SECTOR 14/18, 7,342 B; total 620/666) - hy-secpre,
  overnight hybrid pass (48 hypothesis spaces, 5,836 NT compiles): block-scoped `j`/`displacement` in the wall loop
  and `short i, lotag;` at function scope in checkhitswitch, plus coordinated changes in three functions that share
  its inlined text (a long `sect` in operateactivators in place of the steered sprite pointer, a block-scoped `i`
  in operateforcefields, a function-scope `scuba_flags` byte in cheatkeys). All 13 earlier STRICT functions kept.
  Cost accepted: diagnostic blocks of NEAR neighbours fall (operateactivators 139 -> 132, cheatkeys 264 -> 260,
  checksectors 339 -> 326); verified bytes outrank diagnostic block counts. Not integrated: PREMAP positional-only
  change (-189 differing bytes, same blocks), GAMEDEF diagnostics (parse 141 B residual; execute exact extent at
  221/236), a SECTOR build with operateactivators at 5,040 B (original 4,996).
- hybrid pass, first returns: hy-enginemulti (39 spaces, 9,506 compiles): no STRICT; getpacket diagnostic reproduces
  the serial comparison and the IPX copy at exact extent with five differing instructions. hy-actplay (2,793
  alternatives): no STRICT; processinput's +6 bytes located: in an inlined copy of shoot the oracle shares one
  eight-byte sector reload across three paths where ours emits it three times (+16 locally) - a source-structure
  fact, handed back for a second pass. Their +1-block candidates need implausible spelling and stay as branches.
- sweep2 (build/workers/sweep2/{RESULTS,REPORT}.md): complete census of the NEW operator families - every integer
  literal form and every recognised loop in all ten 9.5 units: 51,684 single-edit builds + 3,052 best-single pairs
  (90,313 NT builds, 83 minutes), 54 DOS finalists: 0 new STRICT. NEGATIVE: the constant-signedness lever that
  solved nonsharedkeys solves nothing else as a single edit. Block-only COMPILER_STEERED results not integrated
  (main 302 -> 304/308 at exact extent via a +16/-16-byte compensating pair, positional differences 586 -> 1,709;
  spawn 262 at the cost of 4-7 prelevel blocks; 45 dobonus gains rejected because they break the zero-secret-room
  behaviour fix). Additions: tie-aware declaration order KEEP (trace-directed swap solves dev e023 in 1 proposal vs
  173; 1 of 19 frame-order cases; misses rotatesprite's layout in 96 builds; no live gain), extent-compensating
  pairs KEEP (the main result above), automatic donor statement groups DROP (reproduces the drawmaskwall control,
  0 further solves in 333 dev + 17 live proposals). The dev solve set stays 25/64. Both kept additions live in
  build/workers/sweep2/tools_proposed/ and still import varstruct's replay modules; not installed into
  tools/msearch until packaged (payoff so far: speed on one case, no new solve).
- semaudit pass 2 (docs/BEHAVIOUR.md updated; build/workers/semaudit/REPORT.md): 31 of the 33 functions are
  EQUIVALENT-TESTED under the complete criterion (successors paired; every oracle block accounted for by completed
  equal execution or by a local proof), 2 UNDECIDED: processinput (327/435 oracle blocks executed equal, 69 proven
  statically, rest open) and checksectors (259/389 executed, 70 static). Closed since pass 1: cheatkeys, execute,
  grouvline, main, moveactors, moveeffectors, movestandables, operatesectors, parse, prelevel, spawn. Evidence:
  59,937 entry states captured in the ORIGINAL (88 sessions: 8 demos, 40 recordings, feature scripts, all maps,
  network peers; complete data object and caller stack at function entry) replayed through both machine codes -
  59,851 equal, 86 incomplete, 0 differing; 26,992 directed mutations; 168/168 packet-history trials for the
  network functions (CRC, escapes, counter wrap, retransmission, out-of-order); static block proofs by symbolic
  comparison (Z3) with paired successors, and frame proofs for private slots. Limits stated by the audit: executed
  blocks may accept live-in values not observed; equal-entry replay does not cover the linked-game laser-sight
  difference, which comes from different incoming stack histories. The worker's run ended on a provider content
  flag after writing these results; the two open functions are being resumed.
- exeval pass 2 (docs/BEHAVIOUR_EXE.md updated; tools installed as tools/exe/): `python -B tools/exe/build_exe.py`
  builds all 36 units and links the complete executable (0 undefined symbols, 666 placements, 685,121 B,
  SHA-256 215c3bed...b590 at 620 STRICT; reproduced by the integrator from the installed location in 74 s);
  play.py (interactive, all 29 version-5 maps), record.py (recordings in the original with scripted input),
  replay-compare.py (paired state comparison; `--controlled` supplies the timer through the emulated PIC so both
  programs run the same render/timer schedule), network_test.py / network_compare.py, coverage.py.
  Results: 84 recordings, 46,299 paired simulation steps under matched schedules; the remaining real differences
  reduce to four short reproducers, all from a pistol ray that hits nothing (values read before being written):
  the laser-sight sprite, an active projectile's hit-wall value, and unused storage reached through negative
  indices. Multiplayer now runs: serial and IPX, original+original, rebuilt+rebuilt and mixed, 1,421 common peer
  steps with both peers agreeing on player positions and simulation clocks (the prototype's network loop only
  advances in menu mode, which clears movement and firing input - interactive multiplayer combat is unverified).
  Original block coverage 46.35 % (witnessed: crane ride on N2, slime attachment on L2, mirror on O1, all four
  wall-switch directions, remote detonation). Open: the enemy-by-weapon and squish matrix; exhaustive detection of
  stack reads before write (38 original instruction addresses flagged so far); 107,941 original entry snapshots
  from 182 sessions are on disk for the function audit.
- sysfactor (build/workers/sysfactor/REPORT.md + tables/; 33,398 unit/object results): build factors that the matched
  functions do not pin down. PROVEN: Watcom 9.5 GA changes the code of a LARGE function under memory pressure while
  every STRICT neighbour stays identical: when CGAlloc(length*4) for a sort workspace fails (NT 4c289; the allocator
  grows in 64 KiB chunks, DOS 88375), the compiler falls back to its recursive sort/merge with a different tie
  order. Real DOS windows: PREMAP at 2,417-2,480 KiB (conflict-savings list of 1,256 entries) gives prelevel
  9,912 B and 284/320 blocks (normal 9,992 B, 297); PLAYER at 2,609-2,672 KiB gives processinput 15,686 B and
  382/422 (normal 15,698 B, 392); also with 4 MiB + `DOSX=-MAXPGMMEM 1581056` or a SMARTDrive cache. This corrects
  the earlier "no degraded mode" result (integer-megabyte steps missed the 64 KiB windows). BUT every physical
  configuration moves the affected function AWAY from the oracle, and no setting improves the canonical or the
  best-per-function totals. Forced fallbacks: all three sorts above 1,024 entries: natural (un-steered) source
  keeps its 182 STRICT and gains 20 blocks; candidate sort above 512: natural source reaches the exact extents of
  moveactors, displayweapon and spawn (+575 exact-extent blocks) but loses parsecommand; canonical source loses
  23-24 STRICT under either. WCGMEMORY itself is neutral with the game flags (a 1 KiB request reproduces every
  object); with `-oo` it changes code massively and establishes EBP frames the oracle does not have (ruled out).
  Options: every documented option and letter singly and 43,290 pairs: none keeps all STRICT and raises the large
  functions (`-oe=100` keeps PLAYER's five STRICT but drops its NEAR blocks 479 -> 280, i.e. small functions do leave
  options undetermined, and the measured -oe plateaus are in tables/threshold-plateaus.csv). Unit shape: merging
  GAME units changes main but not moveeffectors. Environment variables read by the compiler: FORCE, INC386,
  INCLUDE, WCC386, WCGMEMORY, WCGBLIPON - none matters. Open (bounded follow-up running): the fallback is a
  threshold mechanism and only thresholds 512 and 1,024 were tried.
- RESULT (hy-enginemulti, overnight hybrid pass, second run 2 h 22 min; build/workers/hy-enginemulti/{REPORT,LEDGER}.md):
  five functions STRICT, +4,401 bytes, all 122 protected functions kept. ENGINE 102/103 (78,826 B): scansector,
  raytrace, wallfront. MULTI 25/25 (8,619 B): sendpacket, getpacket. Total 625/666.
  SOURCE QUALITY: these matches are COMPILER_STEERED to SYNTHETIC, not natural 1994 C - e.g. scansector reads
  point2 through `*(short *)((char *)&wall[0].point2 + walloff)`, raytrace's loop test is `(short)(z < clipnum)`
  and products are staged in dx/dy/product, wallfront embeds assignments in its determinant and needs a specific
  order of four equal-credit coordinate declarators, the packet functions stage payload stores through
  volatile-pointer sums. They are verified witnesses of the compiler's inputs (which value owns which register,
  which temporary exists), found by trace-directed hypothesis spaces; the natural spellings behind them are not
  known. Mechanisms recorded per function in the worker's DECISIONS.md (equal-credit ties, creation order of
  products, a late scratch rotation).
- grouvline: 448 -> 313 differing bytes at exact extent, 85/89 blocks (not integrated yet). Its two ksgn sites need a
  fixed instruction sequence that November-1994 Blood binaries share over 59 bytes; all 50 EAX-returning SBB/ADC
  definitions in the held sources (7,506 texts) have a different body, so under the pragma rule an authenticated
  Ken definition of that helper is required - open historical lead.
- TOOL GAPS logged by the worker, each with an implementation under build/workers/hy-enginemulti/tools_proposed/:
  one C value bound across distinct live ranges (role_bindings), coupled product/operand ownership
  (bind_expression), tied scalar declarators across declaration lists (order_slots, order_typed_declarators),
  reuse of a local after its last use (recycle_temporaries), a narrow value held during a disjoint interval of a
  wide local (narrow_lifetime), combining measured witnesses of separate experiments (join_witnesses), scalar
  transfer through a record's first member, routing a terminal block, guard/continue forms. To be packaged into
  tools/msearch and measured (user instruction: improve the permuter when a wrong search space is found).
- sysfactor threshold sweep (REPORT.md "Threshold sweep"): every distinct list-length boundary for each of the three
  sorts in all ten units, natural and canonical source: 7,995 threshold intervals. No threshold improves the
  canonical or the best-per-function STRICT count or block total in any unit. Best on NATURAL source: candidate
  sort falling back above 850 entries keeps all 182 natural-source STRICT functions (parsecommand included) and
  raises matched blocks 5,051 -> 5,080 (exact-extent 961 -> 975; seven large functions gain a few blocks; differing
  bytes +1,538); separate per-unit thresholds recover natural hitradius and checkhitwall (1,952 B). Real DOS
  reproduces none of the 329 beneficial diagnostic intervals (2,028 program-cap settings, 318 compile; the genuine
  fallbacks lose blocks). NEGATIVE: the memory-pressure sort fallback exists but is not what separates our large
  functions from the original (+29 blocks of 398 missing on natural source at best, and not physically reachable
  in the tested configurations). Build factors are closed as an explanation.
- hy-game (overnight hybrid pass on GAME, 5 h 27 min: 198 hypothesis spaces, 71,500 NT compiles;
  build/workers/hy-game/{REPORT,LEDGER}.md): 0 new STRICT; all 38 STRICT kept. displayhighscores 10 -> 8 B,
  operatefta stays 4 B, update_menu_cursor stays 2 B. Block-only candidates at exact extents, NOT integrated
  (steered spellings, a changed strget formal type, and dobonus declaration changes next to the behavioural pct
  fix): dobonus 158/159 (a 159/159 variant keeps the behaviour on all 321 audit cases but raises operatefta to
  7 B; the variants that keep operatefta read the wrong percentage), strget 62/65, main 305/308 (differing bytes
  586 -> 968), moveeffectors 451/492, sync 120/125, lotsofglass 228 -> 198 B. waitforeverybody 94/94 with 2 B left
  only as a trade against wait_for_players. The GAME small residues are exhausted for trace-directed spaces as
  well: the remaining ties (font-helper homes in operatefta/displayhighscores, the late scratch choice in
  update_menu_cursor) have no source lever found in 198 spaces.
- permfix pass 2 (build/workers/permfix/{REPORT2,MEASUREMENTS2}.md; tools/msearch replaced by the measured package,
  docs/MSEARCH_HYPOTHESES.md updated): the transformations the overnight worker had to build were measured on all
  ELEVEN recent fixes from their pre-fix sources (all reach DOS STRICT with every protected function kept; three
  replay an earlier witness as a stage) and on the benchmark. KEEP: `role-bindings` (one identity bound across
  non-contiguous statements; wallfront at proposal 87 of a 480-state space, sendpacket at 3), `value-schedule`
  (which local owns a product/sum, accumulate or inline, reuse after last read; scansector at 3, raytrace at 739,
  getpacket at 25), `order-slots` (selected declarator positions incl. typed/array declarators; wallfront, MENUES,
  raytrace; grouvline 81 -> 85/89), `tie-order` (a named equal-priority pair from a trace; dev e023 in 1 proposal
  instead of 173; automatic only when exactly one simple scalar pair fits). DROP: scalar transfer through a record
  (288 variants, no finalist), terminal-block routing (286), guard/continue (1,110), a separate witness-join
  operator (independent `choices` sites already form the product), extent-compensating pairs for exact solving
  (175 dev pair builds, 0 exact; kept as an opt-in block diagnostic). Automatic benchmark unchanged in solves
  (dev 17 / 25 of 64, test 13 / 18 of 28 at 48 / 500) and 166 NT builds cheaper on dev. Every operator's README
  entry states whether its output is NATURAL, COMPILER_STEERED or SYNTHETIC (invented aggregates, forced
  object-word aliases and introduced volatile accesses are SYNTHETIC).
- RESULT (hy-actplay second pass, 6 h 12 min; build/workers/hy-actplay/{REPORT,LEDGER,PROCESSINPUT_SIZE}.md):
  processinput now has the ORIGINAL extent, 15,692 B (was 15,698), 392 -> 394/422 blocks (9 gained, 7 lost; first
  difference +0x1e9). The +6 bytes were +16 from two extra sector reloads in the third inlined shoot (Watcom emits
  the original's shared reload from three separate EGS calls) and -10 elsewhere; exact extent needed coordinated
  edits in shoot (the club arm passes `sz + 2048` after the decrement, removing the steered old_sz local), in the
  tracer (statement order of the start coordinates, a named squared distance) and in the caller (plain
  `sector[...]` access in place of the steered `sec` pointer; a named `&ps[snum].cursectnum`). shoot stays STRICT
  (1,728 B). moveactors 502 -> 504/521 at exact extent with no block lost: the FALL macro written out as ordinary
  gravity statements beside the slime flag update, and the kill count incremented before the turret state change
  (removes a steering comment). Both integrated after re-running the behavioural harness on the new build:
  moveactors 1,722/1,722 equal, processinput 1,194 equal + 2 qualified and spawn_pistol_tracer 247 equal + 16
  qualified (the known reads before stack initialisation) - unchanged from the audit. Not integrated: movestandables
  151/155 five bytes long, displayweapon 84/101 sixteen bytes short, a steered PLAYER branch with all six tracer
  output addresses. moveexplosions stays 166/167, 74 B.
- RESULT (hy-secpre second pass, 6 h 35 min; build/workers/hy-secpre/{REPORT,LEDGER}.md): SECTOR callers recovered
  with checkhitswitch still STRICT: both lift arms of operatesectors assign the destination floor to `daz` and
  return, so Watcom emits their common success path ONCE (the duplicated path was why operateactivators was 96
  bytes long); the sliding-door loop reuses `daz` as its index. operateactivators 132 -> 156/171 (4,992 B, 5,096
  before), cheatkeys 260 -> 266/290, checksectors 326 -> 343/387; all 30 blocks lost at the checkhitswitch
  integration are back and the three callers are above their state before it. operatesectors 383 -> 380/447 and
  72 bytes longer in its standalone copy (cost accepted for +47 blocks net and the right shared-path structure).
  Behaviour re-checked on the new build with the audit harness: operateactivators 861/861, cheatkeys 506/506,
  checksectors 776/776, operatesectors 776/776 runs equal. SECTOR 14/18 STRICT unchanged. Not integrated:
  GAMEDEF (both dispatch offsets, continuation assignments and all 58 parser table entries reproduced; parse 140 B
  from +0x1f8, execute 3 bytes long) and PREMAP (all five standalone stack slots of spawn and three of five inline
  slots; the two remaining inline words exchange ESP+4 and ESP+16) - diagnostics without block gains at exact
  extents.
- REGRESSION FOUND AND REVERTED (integrator, 2026-11-29): the processinput change integrated in 0a610ce (exact
  15,692-byte extent, 394/422) altered behaviour while the player rides a crane. processinput jumps to its move
  step past `xvect = yvect = 0` when `on_crane >= 0`, so clipmove receives a STALE STACK WORD as the X movement; the
  original reads 1,695,772 there on the N2 crane recording, the 0a610ce build read 2,255,501 (29 of 96 entry states
  of that recording differ; Y agrees). Replaying the same 96 original entry states through the build before
  0a610ce gives 96/96 equal, so the edit moved xvect's stack home. player.c is back at its 4210d18 text
  (processinput 15,698 B, 392/422; shoot STRICT; 625/666 unchanged). LESSONS: (1) the synthetic fixtures of
  build/workers/semaudit/audit.py did not cover the crane path - before integrating an edit to an audited function,
  replay the ORIGINAL entry states (build/workers/exeval/entries; run_audit.py native) through the new build;
  (2) this is a third instance of behaviour that depends on an unwritten stack word (after dobonus' pct and the
  pistol-ray coordinates): frame layout of processinput is behaviourally significant on the crane path;
  (3) a fresh gpt-6.2-sol session for the audit was stopped by the provider's content filter after 3.5 minutes -
  after it had reported this divergence - so the check was completed by the integrator with the harness on disk.
- Entry-state replay of the current tree (integrator, 2026-11-29, bcdd211; build/workers/audit-check-all/): every
  captured ORIGINAL entry state of 175 recorded sessions replayed through the original's and our machine code for
  the functions edited overnight: processinput 10,572 equal, checksectors 10,572 equal, moveactors 10,572 equal,
  cheatkeys 10,621 equal, operatesectors 848 equal; 0 different, 0 incomplete. The ACTORS and SECTOR integrations
  of 0a610ce / 34fdd5f hold on all real states, and the reverted processinput agrees on the crane recordings again.
- audit-open2 (gpt-6.1-sol, 15 min; docs/BEHAVIOUR_OPEN.md; tree efd1b95): the two undecided functions are closed -
  all 824 original blocks classified, 0 open. checksectors: EQUIVALENT-TESTED (16,064 runs, 15,856 equal, 208
  budget-limited lift cycles, 0 different; 258 blocks executed equal, 70 static with paired successors, 61 without
  a feasible path). processinput: NOT equivalent in one documented respect - after a pistol ray that hits nothing,
  `sprite[EGS(...)].yvel = hitwall` stores an unwritten stack word: the original reads its hitwall at entry-ESP-72
  (128 in the reproducer), ours at ESP-128 (0). Everything else agrees: 16,253 runs, 16,155 equal, 69 incomplete,
  29 different (all 29 in the conditional ray-output test); all 10,572 captured entries equal incl. the crane
  recordings; 331 blocks executed equal, 65 static, 39 without a feasible path. Same class as the laser-sight
  difference: it needs the original's frame layout in processinput, i.e. the byte match.

## Feasibility pass 2026-11-29 (user request; build/workers/research4/COMMON.md)
- databind (docs/DATA_ACCOUNTING.md, docs/PROPOSAL_LITERAL_REFERENCES.md): exact accounting of the 14
  CODE_BYTES_MATCH functions: 86 unverified references, all to the START of one of 82 string literals in nine
  Watcom 10.0 CONST literal pools; every literal (2,128 B incl. terminators) equals the original and each pool has
  exactly one base in the original's data; the whole-segment rule rejects them only because 70 of 126 alignment
  bytes BETWEEN literals differ (residue of the 1994 library build; no held material reproduces it). Ten further
  _DATA differences are padding too. PROPOSAL (not implemented - a verifier change needs the user's
  authorisation): accept a reference to the start of a literal whose full bytes are equal at an independently
  and uniquely established address, without marking the segment verified or counting its data; 14 controls
  specified. It would make the 14 functions eligible for STRICT (625 -> 639, +3,084 B); CONST stays MISMATCH.
- Binding added: __OpenStreams at 2:1c8930 (Watcom CLIB stinit public; 11 agreeing references from six
  byte-matched library members): the library iob _DATA (529 B) verifies. Library identity, no reconstruction credit.
- multictx (build/workers/multictx/REPORT.md; docs/SECTOR_COPY_CONSTRAINTS.md): all five oracle copies of
  operatesectors aligned by their relocated 21-entry switch tables (15 active case regions each; 130 case-bounded
  copy-to-copy comparisons) and their facts intersected. RESULT: inlined copies DO carry information the
  standalone copy lacks - e.g. the fifth inline copy of shoot in processinput separates two helper spellings whose
  standalone output is identically STRICT; in SECTOR the closing-Y ordinate spill (activator copy), goal reloads
  present only in the activator/debug copies, a single store in the near case-21 copy, exact centre and iterator
  homes, and caller-specific lift-path sharing. Known-answer checks pass (checkhitswitch's inlined copy agrees with
  its STRICT source; the lift-path fix of 34fdd5f is predicted from the pre-fix source). BUT the extra information
  is a joint constraint on emitted code, not an inverse to C: it does not determine declaration order or local
  identity from home/register permutations, and the one new candidate it suggested (centre order) passed 22,041
  entry replays yet lost blocks and was rejected. 0 new STRICT. Use: a discrete REJECTION test for proposed
  repairs (a fix must hold in every copy), not a generator.
- constraints (build/workers/constraints/{REPORT,FRAME}.md): discrete constraints solved jointly. CONTROL on a
  STRICT function: of 5,040 declaration orders of the tested local group, 20 compile to the exact bytes, and 19 of
  21 pairwise orders stay ambiguous - exact whole-function bytes do NOT determine declaration order. processinput:
  complete oracle frame map with the behaviourally fixed slots as hard constraints (missed-ray hitwall and
  coordinates, crane xvect); the hard constraints reject our current home for the missed-wall word outright and
  guard the crane/tracer slots; but 0 of 13,824 joint source models and 0 of 362,880 conditional shoot-order
  models satisfy all constraints, and at the level of the home allocator's INPUT 40,320 schedules remain (one, if
  eight merely STRONG owner identifications are accepted). The source family across unknown local counts, widths,
  scopes and sharing could not be enumerated: such changes alter the upstream population the home model assumes.
  VERDICT: stack-dependent behaviour adds real, discrete constraints (useful as hard rejection tests), but they do
  not select a C declaration structure; the inversion boundary is the map from source to the allocator's input.
- denat (build/workers/denat/REPORT.md; 27,165 NT variants): natural C behind the synthetic exact matches -
  NEGATIVE for NATURAL restorations: no artificial construct in scansector, raytrace, wallfront, sendpacket,
  getpacket or neton could be replaced by ordinary 1994 C with every byte kept. Each construct's compiler property
  is now measured (e.g. scansector's packed address gives the scaled ordinal one named full-width owner with
  conflict savings 2,000 where a natural named ordinal has 800; raytrace's unused `nearer` word occupies home
  input 82 and removing it exchanges two homes; wallfront needs y-direction, first product, x-direction created in
  that order; in the packet functions a typed pointer swaps two 80/80 or 800/800 tied identities). The natural
  spellings reach the same record counts and frame sizes but a different ORDER of tied values - the same
  boundary as elsewhere. Two milder COMPILER_STEERED forms integrated (all STRICT kept): raytrace uses one short
  `test` local for the loop and winner tests instead of a cast; neton uses a short `index` with its long counters
  instead of casts in subscripts. "Necessary" is bounded by the tested spaces, not an impossibility proof.
- audit-rerun2 (gpt-6-luna, 2 h 29 min; build/workers/audit-rerun2/{AUDIT,BEHAVIOUR_EXE_DELTA,REPORT}.md): the
  behavioural comparisons re-run on revision dade8af. Complete executable: 685,121 B, 0 undefined symbols,
  SHA-256 7da9572b...e4a057. Function level: all 43,185 indexed original entry states of the five priority
  functions agree; the six functions matched overnight are byte-identical and show no difference as controls.
  Whole program: 84/84 controlled recordings, 46,299 paired steps, six network pairings; no new differing field or
  recording; 31 recordings keep the known stale-stack sprite differences, with 14 byte counters shifted slightly
  (e.g. 758 -> 757) because code and frames moved. Coverage of the original 7,878 / 20,004 blocks in this run
  (39.4 %; the published 46.35 % included sessions this re-run's generic reader could not decode: 45 sessions).
  Incomplete in this run: the static proof step for checksectors was refused by its allocator model (closed
  separately by audit-open2, docs/BEHAVIOUR_OPEN.md).

## Verifier: references to verified string literals (user-authorised 2026-11-29; build/workers/databind/LITERALREF_REPORT.md)
- Rule (tools/match.py: decoded_literals, literal_schema, literal_pool_proof, literal_reference): an absolute off32
  reference to the START of a string literal in a pure literal pool is verified when (1) the pool's complete
  schema - every literal with its full compiled extent and the alignment gaps between them - is authenticated from
  the registered source and the pinned compiler, (2) the pool has exactly one base in the original established
  from all its literals jointly and from independent bindings, never from the reference being certified, (3) every
  byte of every literal equals the original at that base, with no relocations in the pool, (4) the reference is an
  absolute off32 at an oracle offset32 site and base+offset equals the oracle target exactly.
  This refines the GRANULARITY of the proof (object instead of segment); it does not relax matching: the segment
  stays MISMATCH, padding bytes are not masked, verified_data and verified_bss are unchanged, and the result says
  nothing about a byte-identical executable.
- Controls (tests/test_match.py LiteralReferenceControls, 46 tests; suite 72/72): positives DMA pool known answer,
  PCFX_ErrorString, the sound-source macros, all fourteen; rejected: changed literal byte / terminator / final
  character, changed unreferenced anchor literal, matching prefix of a longer object, embedded-NUL tail, moved
  start, bytes hidden as padding, truncated pool, omitted final object, overlapping objects, duplicate valid base,
  repeated generic literal alone, removed sole binding, conflicting anchors, consistent wrong base, reference into
  a gap or one past, wrong fixup kind or width, outgoing or oracle fixups in the pool, pointer initialisers, proofs
  reused across modules or oracles, a reference selecting its own base, real content differences.
- Result: the 14 Apogee Sound System functions CODE_BYTES_MATCH -> STRICT (+3,084 B): 639/666 STRICT, 211,295 B,
  0 CODE_BYTES_MATCH. All nine CONST pools still MISMATCH (70 of 126 alignment bytes differ: residue of the 1994
  library build). verified_data 10,630 and verified_bss 1,812,142 unchanged. Gate OK.

## Feedback from the native port LameDuke32 (2026-11-30; D:/Prog/LameDuke32/docs/lameduke/RECON_FEEDBACK.md)
- The port imported our sources on 2026-11-29 and ran them natively against the DOS captures. It reports NO
  reconstruction logic error; every item is original undefined or layout-dependent behaviour, or a port issue.
  All of it is consolidated in docs/ORIGINAL_BUGS.md. Checked here:
- R7 (nested `include` terminator): RESOLVED as an original bug at instruction level - the branch
  `textptr = bootleg_cache_alloc(j); textptr[j] = 0;` is inside parsecommand (STRICT, 5,476 B) and the allocator
  (STRICT, 112 B) advances by exactly `j`; the original writes the terminator one byte past the allocation. The
  runtime consequence the port saw (duplicate-definition warning) was not replayed under DOS.
- R4 (checkhitceiling declared long in PLAYER, char in SECTOR; `test eax,eax` on a char return): original
  cross-unit mismatch; both functions are STRICT and our headers keep the two declarations.
- R1 (`<< 64` -> `shl ecx,0x40`), R3 (short passed as long* to findplayer), R6 (draw_water_distortion reads
  before the frame buffer): original, inside matched code or already commented in the source.
- O2-O5: four out-of-bounds accesses whose effect is fixed by the spacing of globals (sector[-1] = last sprite + 1
  byte, sprite[-1].ang = extra[4094].tag[0], wall[-1] = tail of sector 1023, headspritesect[-1] = saved keyboard
  vector selector). PROVEN preserved in our rebuilt executable: all four gaps equal the original's (the block is
  displaced by 40 bytes as a whole). New regression check: `python -B tools/exe/check_layout.py`.
- New facts from the port's writer traces: on the crane path the Y movement is the incoming ECX (X a caller-stack
  word); the stale hitwall of 128 on L3 cursor 71 is the walldist argument pushed by moveexplosions' movesprite
  call; with `cursectnum == -1` hitscan assigns nothing and hitsect is a stale script pointer pushed by
  deletespritesect. These confirm that the remaining behavioural differences of our executable are exactly the
  stale-stack reads tied to processinput's frame.


## Single-pass review of the unmatched functions (2026-11-30; supervisor alone, no workers; build/workers/deeplook/)
Method: full side-by-side listings of the small NEAR functions, the cg95 trace of two of them, and about 2,000
NT-host probe compiles; the one integrated change was confirmed on the DOS host and through the gate.
- PROVEN `EGS` was a false fit. moveeffectors calls EGS for the glass shards with real pushes: the original computes
  `1024 - (krand() & 2047)` in 32 bits and pushes it unnarrowed (`and eax,0x7ff; sub ebx,eax; push ebx` at
  1:0ef65-0ef6c), and the copy inlined in lotsofglass does the same. So the zvel parameter is `long`, as in Duke
  Nukem 3D 1.3D (`short s_a, short s_ve, long s_zv, short s_ow`). Our STRICT EGS had `short zvel` and a reordered
  body (y first, z and x last, three separate zero stores); gamefix4 had seen the lead and dropped it because
  `long zvel` alone broke the standalone body. The Duke 1.3D text - position first, `hittype[i][0] = hittype[i][2]
  = hittype[i][3] = 0;`, `else hittype[i][1] = hittype[i][4] = 0;`, long zvel - is ALSO byte-exact standalone
  (288 B, DOS host). Integrated: EGS is now NATURAL instead of COMPILER_STEERED.
  Effect: lotsofglass needs no steering (plain call, the comma expression is gone) and goes 8/9 -> 9/9 blocks,
  228 -> 109 differing bytes, all of them stack homes (x/zvel and i/n/ang order). moveeffectors' glass loop is now
  equal including registers (it differed before), but the function as a whole goes 448 -> 441 blocks and 14,016 ->
  14,015 B: its sizes had been balanced around the wrong EGS (gamefix4: "about 1 byte per call"). It needs
  refitting on this base. With `short zvel` neither function could ever have become STRICT. Gate OK, 639/666.
- LESSON. A standalone body cannot show (a) the type of a stack-passed parameter that is only stored to a narrower
  field (short and long both compile to a dword load and a word store), (b) chained versus separate assignments,
  (c) statement order where the scheduler moves the stores. So a STRICT helper can be wrong, and then every copy
  inlined from it is wrong with it. The discriminating evidence is in the same unit's callers and inline copies. A
  caller-side lead that "breaks the helper" needs a joint test of type x donor text, not rejection: 27 statement
  orders and 8 of 256 type vectors keep EGS exact, only the donor form also repairs the caller.
- Screen for the same ambiguity (NT host, whole unit): myos - 63 type alternatives, every one loses myos; gametext
  and minitext x/y/shade types - 30 alternatives, every one loses a STRICT function; spawn_gib - 5 alternatives,
  every one loses it. These signatures are pinned by their own bodies; EGS was the one ambiguous case among the
  game functions with stack parameters (the others are menutext, render_camera_tile, checkhitwall, xyzsound, in
  units without NEAR callers).
- OPEN, same pattern (STRICT helper that carries steering marks and is inlined into NEAR functions): getpackets
  (sync, main, waitforeverybody), animatesprites (displayrooms), shoot (processinput), checkhitswitch and
  operatemasterswitches (sector group), minitext (font group). Rejected leads worth a joint re-test: `hudpulse +=
  128` (helps update_menu_cursor/dobonus, cost cameratext/main), the strget form that cost minitext/numtext, the
  staged player index that fixes sync and cost main.
- NEGATIVE unused and dead locals in a caller (14 forms in operatefta) change nothing. A char or short return type
  for next_text_shade with natural callers (25 forms): no caller improves without losing playback or cameratext.
  Local forms of lotsofglass after the EGS fix (22: `a`, `zv`, `sect` locals as in 1.3D, declaration orders, long
  j): none beats the plain call. Its remaining home order needs two independent changes of the allocator's list
  (ang after i and n; zvel before x); no single list edit gives both.
- operatefta, restated from the trace: the locals of an inlined function are ONE temporary across all copies in
  the first candidate pass (`left` scores 42), the copies are split afterwards (21 + 21), the first copy keeps
  the name and the second becomes a new anonymous record at the head of the list. The original's homes follow if
  the two halves enter the home sort in the opposite order. This is the mechanism already in BLOCKER_RULES; no
  natural source form for it was found here either.
- Overall: the remaining gap is not one missing global fact. It is a mix of tie outcomes and of early steering
  that froze wrong details into matched helpers. The second kind is findable from evidence, as EGS shows.

## Re-check of the steered helpers that are inlined into NEAR functions (2026-11-30, user request; same day)
- getpackets: NEGATIVE. 384 forms from Ken Silverman's August-1994 text (uniform bit tests in either operand order,
  six spellings of the four-byte syncbits sum, for/while, with or without the separate shift) - only the current
  form and its code-identical spellings keep all 38 STRICT functions. Its text is pinned in this family.
- animatesprites: the Duke 1.3D declarations (`short i, j, k, sect; long l;`, also with the 1.3D `p`) are byte-exact
  too, so the block-scoped `short i` is not needed for the helper. Not changed: the copy inlined in displayrooms
  keeps the same wrong priority either way (loop counter spilled, `sect` in DI; original: counter in EDI, `sect` at
  [esp+8]) and goes 3,268 -> 3,316 B (original 3,300), 120 -> 119 blocks. No evidence decides between the two.
- shoot: its three parameters are register parameters, so their types are fixed by its own body; its steering is
  declaration scoping that also fixes the stale-stack homes of processinput. Not touched (needs the entry-state
  replay).
- Sector helpers: the `(short)` cast on the lotag switches is code-neutral (short, unsigned short and no cast give
  identical objects; unsigned and long lose checkhitceiling). The original's `sub eax,9; cmp ax,0x14; movzx ebp,ax;
  jmp [ebp*4+T]` against our `sub ax,9; ...; and eax,0xffff; lea ebp,[eax*4]` in the copy inlined in cheatkeys is
  therefore an allocation outcome, not a type. The natural list walk in operatemasterswitches costs checkhitswitch
  (79/83 blocks).
- minitext / gametext: parameter types pinned (30 alternatives); function-scope locals keep minitext exact in 7 of
  10 forms but make operatefta and displayhighscores worse.
- NEW TOOL `tools/widthscan.py` (operand-width screen) and `tools/sbs.py` (side-by-side listing with named targets).
  The screen led straight to a second consequence of the EGS error:
- PROVEN moveeffectors case 13 carried a hand-written copy of EGS (40 lines, locals sz/drop/pic/a/xv/actor and a
  `short zv`) written when the real call did not reproduce. The original has an inlined EGS there: it reads
  sprite[i].x/y directly, takes `sect` from its home and computes `-(krand() & 511) - 512` in 32 bits
  (`and eax,0x1ff; neg eax; sub eax,0x200` at 1:0d419), which a short can never give. Duke 1.3D has an EGS call at
  the same place (RANDOMSCRAP). Replaced by `nuke(sprite[i].x, sprite[i].y, x, i);` and one natural EGS call; the
  krand order is unchanged (z, tile, angle, xvel, zvel), so behaviour is the same. Gate OK, 639/666.
  Numbers for moveeffectors: matched blocks 441 -> 424 of 492 and 14,015 -> 14,029 B (original 14,016), but the
  bytes that agree including registers and stack offsets rise from 25.5 % to 35.4 %. The hand-written body had
  been tuned for block count on a fact that cannot be true; the function now stands on the right source and needs
  refitting. A variant that reads `sector[sprite[i].sectnum]` scores 444 blocks but contradicts the original's
  operand (it uses the `sect` local), so it was not taken: block count alone would have chosen the wrong source.
- Width screen, still to read (may be allocation artefacts): execute (three `and r32,imm` we lack), checksectors
  (eight `movsx r,word` we lack), displayweapon (the original reloads the byte locals weapon_pos and gun_pos with
  movzx at seven sites where we keep a widened copy in a dword home), cheatkeys, operateactivators, main, dobonus.

## grouvline: the December-1994 ksgn body and Ken's plain text (2026-12-01; supervisor alone, user request)

Request: try to match grouvline with the Shadow Warrior prototype of 1995-01-15 (external/steam-swclassic/sw950115/
SW.EXE, the closest binary donor: 2,167 B, same block counts). Scratch: build/workers/grouv/ (candidate in fin/,
patches grouvline_engine.patch and grouvline_pragmas.patch against src/engine). The result depends on an
inline-assembly body that no dated Ken source attests. INTEGRATED the same day after the user's decision: AGENTS.md
now has a narrow exception for reconstructed inline primitives (identical body at every site of the target and in
another dated binary, calling convention read from the sites, one declaration for the whole tree, recovered body and
inferred syntax documented apart); the helper was replaced in src/engine/PRAGMAS.H and in the local pragmas of
game.c, actors.c and premap.c.

- PROVEN (binary) The sign helper of December 1994 is five instructions: mov ebx,eax / add ebx,0x80000000 /
  sbb eax,eax / add ebx,0x7fffffff / adc eax,0. Every site in D3D.EXE has exactly this sequence including the
  leading mov ebx,eax (10 of 10: grouvline +0x25c and +0x286, moveeffectors x7, moveactors x1; scan:
  build/workers/grouv/sites.py). SW.EXE 1995-01-15 has it at both grouvline sites (2 of 2). The November-1994
  Blood binaries were already known to share it. A helper declared with its argument in EBX can never produce
  the leading copy at every site (our build loaded the argument straight into EBX), so the argument register was
  EAX and the copy is part of the body.
- NEGATIVE (source) No held text has this body: every ksgn/sgn definition in external/ (106 copies in the held source trees) is
  the later add ebx,ebx / sbb eax,eax / cmp eax,ebx / adc form with the argument in EBX. The Capstone trees
  (TekWar, Witchaven) and the PowerSlave demo carry Ken's engine as objects only, from mid-1995, after the change.
- PROVEN (candidate, DOS host) With the body written as a pragma in Ken's style (argument in EAX, modify EBX) and
  grouvline restored to Ken's own text, the ENGINE unit verifies STRICT 103/103, 80,995 bytes, CONST/_DATA/_BSS
  VERIFIED (python -B tools/match.py --profile engine -i=build/workers/grouv/fin build/workers/grouv/fin/ENGINE.C).
  The text is: Ken's March-1995 declarations and loops (y, temp, the two-statement swap, grid/dist updates in one
  statement each), the April-1994 projection lines (x2 and y2 written out in full, then incr[0] and incr[1] repeat
  the two expressions; xdimen for XDIM, the global angle and position names) and the April-1994 order of the
  chained-mode page address (+0xa0000 before the page shift); the 320 and 640 lines are March's single statements.
  All five steering devices of the previous candidate disappear (reordered declarations, gx/gy, the reused tempx,
  the split page and projection statements): they were compensating for the wrong helper body.
- RECOVERED versus INFERRED. Recovered from the binaries: the five instructions and their order, that the
  argument arrives in EAX and the result leaves in EAX, and that EBX is destroyed. Inferred: the source-level
  declaration. Adopted spelling, in the style of Ken's other pragmas (mulscale: parm ... modify [edx]): argument
  list [eax], modify [ebx]. Equivalent spellings that compile grouvline to the same bytes: modify exact [eax ebx],
  and parm nomemory [eax] modify exact [eax ebx]. Not equivalent: no modify clause (the compiler keeps a live value
  in EBX across the helper; 81 of 89 blocks). Whether Ken's file spelled it as one of these, or under another
  helper name, is unknown; the game units keep their own local copy of the pragma as before, with the same body.
- INTEGRATION CHECKS (2026-12-01): full DOS gate OK, 640/666 STRICT (213,464 bytes; ENGINE 103/103, GAME 38/49,
  PREMAP 10/12, ACTORS 15/18 as before), no regression, every data-segment proof kept. Entry-state replay of the
  audited functions rebuilt from the new sources (build/workers/audit-check-all, native, 175 recordings): moveactors
  10,572 / 10,572 equal, processinput 10,572, checksectors 10,572, cheatkeys 10,621, operatesectors 848 - identical
  to the run of 2026-11-29.
- GAME units (scratch copies in build/workers/grouv/g): replacing the present local ksgn pragma (immediate pair
  with the argument in EBX, written before the pragma rule existed and equally unattested) by the EAX form loses
  no STRICT function; moveeffectors 424 -> 426 of 492 blocks at the same size, moveactors unchanged (504 of 521).
  No STRICT function uses ksgn: all ten sites are in the three unmatched functions.
- The SW donor itself is not a closer text than ours: 500 of 634 instructions equal after masking (short umost and
  dmost, a half-width global, dec/jnz slab loop). Its value was the second dated witness of the helper body.
- METHOD: a body that differs at every site by the same leading instruction is a declaration fact (argument
  register), not an allocation outcome. Check all sites of an inline helper in the binary before fitting a
  function that uses it; three rounds of workers had tuned grouvline around the wrong body.

## AL_SetVoiceTimbre: the tail written in both arms (2026-12-01; supervisor alone, user request)

Scope: the last unmatched function outside the game units (Apogee Sound System, al_midi.c, 1:60b24, 1,112 B;
14 differing bytes at +0x70 since 2026-11-28; the only exact form known needed an invented volatile struct and
was rejected). Scratch: build/workers/alst/.

- PROVEN (independent evidence) The Shadow Warrior prototype SW.EXE 1995-01-15 has Watcom line records for
  51 modules: 24 of the Apogee Sound System (C:\PRG\AUDIO\source\*.c) and 27 of the Gravis GF1 library; its
  AL_SetVoiceTimbre body is byte-identical to D3D's. The 38 records (lines 171..252 of the original al_midi.c)
  show: (a) five declaration lines, so no extra locals; (b) two source lines in the percussion arm (192, 193) and
  two lines after the else arm's code (205, 206) that carry no record; (c) the bank address (line 204) is emitted
  as one uninterrupted run before the slot lookup (207), while later statements are freely interleaved by
  Watcom 10's scheduler - the pattern of a block boundary between 204 and 207.
- PROVEN (source) All three facts follow from one text: the statements `Voice[ voice ].timbre = patch;` and
  `timbre = &ADLIB_TimbreBank[ patch ];` stand at the end of BOTH arms of `if ( channel == 9 )` (lines 192-193
  and 203-204; the else arm has a blank line before them). The compiler merges the two identical tails into the
  else arm's copy (hence one copy, the jump at +0x41 and no records for 192-193) and schedules that block apart
  from the join block that starts with the slot lookup.
- RESULT With that text and nothing else - plain Voice[ voice ] accesses, the percussion patch read in one
  statement, plain AL_SendOutput calls - the unit verifies STRICT 26/26 (5,066 B) on the DOS host, CONST and
  _BSS VERIFIED. The same natural text with the tail joined after the if gives 1,116 B and 696 differing bytes:
  the earlier devices (CURRENT_VOICE byte-offset macro, drumPatch, value temporaries in WRITE_TIMBRE_BYTE) were
  compensating for the joined form, exactly as grouvline's steering compensated for the wrong ksgn.
- PROVEN (second oracle) Compiled with the unit's -d1, our function produces 38 line records with the same code
  offsets and the same line numbers as January's after a constant shift of 64 lines (our file carries the
  restoration's version conditionals above it): every statement, blank line and brace of the function sits on
  the original line. This is source-level evidence independent of the code bytes.
- Not reproduced: the two alignment bytes after the 18-byte offsetSlot table in _DATA (original 20 20, ours
  72 20; source-read buffer residue, FINDINGS 2026-11-27). The unit's _DATA was never claimed verified.
- LINE-RECORD AUDIT of the whole sound library (build/workers/alst/lineaudit.py; our build/verify objects against
  SW.EXE 1995-01-15, relative line steps per function): 189 of 289 comparable functions have identical records.
  The other 100 are a mixture of (a) version conditionals inside our functions that add lines, (b) January bodies
  that already differ from December's (13 are shorter in SW), (c) real differences of statement layout in STRICT
  functions. Class (c) marks where a matched function may still be a fitted text. Not pursued here.
- METHOD (applies to the game code too): when a function's residue starts at the join of an if/else and both arms
  end the same way in the original, try the tail written out in both arms before any allocation fitting. The
  binary shows one copy either way; only allocation (and, with Watcom 10, scheduling) tells the forms apart.
- INTEGRATION CHECKS: full DOS gate OK, 641/666 STRICT (214,576 bytes), no regression, verified data 10,630 and
  verified _BSS 1,812,142 bytes unchanged. Build engine + A.ASM 123/123, MULTI 25/25, Apogee Sound System 375/375:
  all 25 remaining non-STRICT functions are in the game units (GAME 11, SECTOR 4, PLAYER 3, ACTORS 3, GAMEDEF 2,
  PREMAP 2).
- PROVEN (compiler, 9.5b game profile; probe build/workers/alst/tm/tm.c, two functions that differ only in where
  the common statements stand): Watcom 9.5 merges identical tails of the two arms of an if/else into one copy as
  well, and the two source forms get different register allocations (tail in both arms: 96 B, one scratch
  register saved; tail joined after the if: 104 B, three saved, the two global reads staged through registers).
  So the lesson transfers to the game units: a join whose following code is allocated "wrongly" may be a tail that
  the original wrote twice. 3D Realms' game code repeats statements across branches habitually (Duke 1.3D
  ACTORS.C/SECTOR.C), which makes this a first-rank hypothesis for the 25 remaining functions.

## Inline-helper-first review of the 25 unmatched game functions (2026-12-01; supervisor alone, user request)

New tools: tools/inlinegraph.py (docs/INLINE_GRAPH.md) and tools/inlineblame.py (docs/INLINE_BLAME.md).
Scratch: build/workers/inl/. No source change was integrated in this pass; everything below is evidence.

- PROVEN (graph) For every function of the six game units the number of direct calls to each same-unit helper is
  the same in our objects and in the original (no row in "direct calls that differ", matched or unmatched). So
  Watcom's inline decisions are already reproduced everywhere: which call sites are expanded is not an open
  question, and no helper is expanded in one build and called in the other. Note the -oe budget in action: dobonus
  expands 3 of its 9 minitext calls and calls the other 6, in both builds.
- METHOD (blame) Watcom 9.5 labels the instructions of an inlined helper with the line of the call. Compiling a
  unit with -d1 (code unchanged, checked) therefore gives, for every instruction of an unmatched caller, the helper
  call it belongs to. Differing rows per owner, largest first: animatesprites in displayrooms 740 (the caller's own
  text: 37), spawn in prelevel 735 (own 108), minitext in dobonus 553 (own 98), setanimation in operatesectors 560
  and activatewarpelevators 444 (own 730), shoot in processinput 493 and spawn_pistol_tracer 117 (own 156),
  getpackets in sync 175 and in waitforeverybody 159 (own 90 and 22). Functions whose differences are almost all
  in their own text: execute, parse, checksectors, cheatkeys, operateactivators, displayweapon, moveeffectors,
  spawn, moveactors.
- PROVEN (contexts) Several helpers are exact in more contexts than their standalone copy, which bounds what can be
  wrong with their text: displayrooms' own text and one expanded animatesprites are exact inside STRICT
  nonsharedkeys and STRICT playback; getpackets is exact inside STRICT wait_for_players; myos and next_text_shade
  inside STRICT displaystatus and cameratext; minitext differs by 6 of 78 rows in operatefta and 16 of 231 in
  displayhighscores but 553 of 485 in dobonus. For these the remaining differences belong to the caller's context
  (which values get registers), not to a second wrong fact like EGS's zvel. No STRICT context exists for shoot,
  setanimation, activatewarpelevators, ifhitbyweapon, ssp, move_actor, getincangle, numtext and operateforcefields
  beyond their standalone copies: those are the helpers where a wrong text can still hide.
- PROVEN (decoder copies) In waitforeverybody and in sync the two expanded copies of getpackets differ from the
  original only in a handful of two-way choices (bit-test result in ECX or ESI at four sites, the final byte
  shifted in ECX or ESI). Original, master copy then slave copy: C C S S s / C C C C c. Ours: C S C S c /
  C C S C s. The choice pattern travels with the structure around the calls: slave written first gives it
  C C C C c (the original's slave pattern) with the layout reversed; `if (!=) goto slave; master; return; slave:`
  gives master-first layout with C S S C c / C C C C c, the slave copy right and the master copy two sites off.
  Six structures tested (build/workers/inl/w1..w3.py), none reproduces both copies; the canonical form stays
  (989 differing bytes; the alternatives 1,169 to 1,257). The pattern is a per-copy tie outcome, as in
  docs/TIEFLIP.md, now characterised per site.
- PROVEN (displayrooms) Both expanded copies of animatesprites keep the loop counter j in EDI and the sector on
  the stack in the original; ours keeps j on the stack and the sector in a register (frame 0x18 against 0x14).
  Writing drawmasks() (Duke 1.3D has it in both arms) into both arms changes nothing.
- NEGATIVE (spawn_pistol_tracer, 592 B, no donor) The original computes the aim angle once (ang - 16 +
  ((6 - gun position) << 4)), keeps it in a stack home, adds 1024 to it for the dot and reuses the home for the
  dot's size; it widens the parameter in place (cwde) and has one more stack slot than any natural text gives,
  holding the player's x across the evaluation of the y argument. So the present macro that re-expands the angle
  at each use is not what the original did. 72 arrangements of the natural statements, 28 type combinations and 24
  forms with a separate vertical-aim local were tried: the best natural text has fewer differing bytes (337
  against 413) but FEWER matched blocks, standalone (3 of 5 against 4) and inside processinput (354 of 422 against
  392), so it was not taken. Open; the byte count alone would have chosen it.
- Whole executable (tools/link/link.py after the engine and sound fixes): the natural link resolves with no
  undefined symbol and the image has exactly the original's length, 685,121 bytes. Agreement at fixed offsets is
  21.8 % because every size deviation in a game function displaces all later code; with the engine, MULTI, A.ASM
  and the sound library exact, the only code whose size differs is in the game units (processinput +6,
  moveeffectors +13, operatesectors +100, execute +5, displayrooms +32, operateactivators -4).

## MULTI as one translation unit; the real-mode routine (2026-12-01; worker netsrc, integrated by the supervisor)

- PROVEN src/multi/multi.c is the whole MULTI object (no multi_data.c, no private header): STRICT 25/25, CONST 118,
  _DATA 396 and _BSS 3,870 bytes VERIFIED, every global at its original address. Full DOS gate OK; verified _BSS
  1,812,142 -> 1,816,012 bytes.
- RECOVERED the declaration groups (Ken's surviving MULTI.C) and the ownership of each object (November-1994 debug
  information). INFERRED the order of the groups in the file: one order allowed by the December addresses and the
  Watcom 9.5 BSS rule, not recovered text (docs/units/multi_declarations.md).
- PROVEN the December rmbuffer (384 bytes) equals the arrays in BUIL0801/ENGINE.OBJ (1994-08-01) and KENGAME.EXE
  (1994-11-09); Ken's later arrays differ. It is his C byte array, kept as ORIGINAL_DATA. src/multi/realcom.asm
  assembles to the same bytes but is a modern reconstruction (documentation, not a build input). UNDERDETERMINED
  with the held material: Ken's assembly text for it, his assembler and options.

## Sound sources restored to their layout from the January-1995 line records (2026-12-01; worker sndlines, reviewed and integrated by the supervisor)

Evidence: Watcom line records of 24 sound modules in SW.EXE 1995-01-15 (original directory C:/PRG/AUDIO/source).
Worker material: build/workers/sndlines/ (REPORT.md, LEDGER.md, GAPS.md, BODY_CHANGES.md, LINE_SHIFTS.csv,
DATA_SEGMENTS.md). Audit: build/workers/alst/lineaudit.py.

- RESULT src/audiolib is a single-version December text: 216 version conditionals resolved, 212 restoration, HACK
  and FIXME markers removed (about 2,800 lines), no fitted construct left because a natural one failed. Full DOS
  gate OK: 375/375 sound functions STRICT (641/666 in all), every verified data segment still verified, verified
  data 10,630 and verified _BSS 1,816,012 bytes unchanged.
- PROVEN (layout) Functions whose line records equal January's (same code offsets, same line steps): 189 -> 225 of
  the 289 my audit compares (the worker's wider audit: 237 -> 284 of 354). Of the functions whose code is the same
  in December and January, only four still differ: InitMPU, ShutdownMPU (awe32.c), GUS_Init, LL_RemoveNode. In
  each, January had 6 to 126 more source lines at one place that produced no code. Their text is not known, so the
  place carries a short reconstruction note instead of blank padding; one more such note is in
  AL_SendOutputToPort (3 lines). Single blank lines that the records require between statements (48 places) were
  restored as ordinary spacing.
- Natural forms corroborated by the records and still exact: AL_MIDI's helper takes ( reg, data ) and VoiceLevel /
  VoiceKsl are one-dimensional (the three-argument adapter and the second index were restoration artefacts);
  AL_Init calls BLASTER_GetEnv and tests the result in two statements; MIDI_LoadTimbres uses a plain if for meta
  events; _MIDI_ResetTracks and TS_ServiceTasks are ordinary top-tested while loops; TS_FreeTaskList resets the
  list before restoring the flags; TS_AddTask tests TaskList.end->priority directly; SS_ServiceInterrupt
  initialises callback in its declaration.
- PROVEN (December-to-January changes, not reconstruction errors) 47 of the compared functions have different
  code in the two libraries. Established from both binaries: BLASTER's CardNotReady error value is 8 in December
  and 9 in January (an enum entry was added before it); January adds USER_CheckParameter / printf / exit paths and
  SoundScape dispatch to FX_SetupCard, FX_Init and MUSIC_Init; January's TS_Startup and TS_Shutdown add
  LL_LockMemory / LL_UnlockMemory calls; MIDI_SetMidiFuncs returns a status in December and nothing in January;
  the generic Play entries of GUSWAVE and MULTIVOC were reorganised. For those functions January's records only
  constrain the unchanged statement runs (127 of 200 runs agree; 73 runs in 47 functions were not resolved).
- No held binary has sound line records older than December: SW 1994-05-23 has a debug trailer but no sound
  module records; the other witnesses carry later libraries (1.04, 1.09, 1.12).
- PROVEN (padding is independent of the .c layout) Not one byte of the nine open string pools or of the small
  _DATA pads changed although some 2,800 source lines were removed and moved. Together with the earlier model
  (FINDINGS 2026-11-27: the bytes sample header text read last, earlier CONST packets and heap left by the
  previous compile of the same DOS session) this settles what the remaining differences depend on: the byte
  layout of the December headers and the order and memory history of the original build session. Line records
  say nothing about either. UNDERDETERMINED with the held material; no padding was fitted.
- Left as found: GUS_ErrorString (one source line more than January before the INI error arm) and MV_Kill (one
  line fewer before the final MV_SetErrorCode); both STRICT, both noted here rather than adjusted by guess.

## Game helpers, round of 2026-12-01 (workers h-sector, h-premap, h-tails)

- PROVEN (spawn, crane tile 1175): the stores `msy[tempwallptr + 2] = s;` and `hittype[i][1] = sprite[s].sectnum;`
  stand before the repeats and the coordinate copy, as in the Duke 1.5 text. spawn 261 -> 262/276 blocks, prelevel
  297/320 unchanged; integrated. Seven other differences shared by the standalone spawn and its copy in prelevel
  (casing coordinates, effector-3 palette packing, moving-wall offsets, subway argument, loop form and final
  stores) were tested with 60 wordings: no effect or a loss (build/workers/h-premap/followup/REPORT.md).
- PROVEN: the "tile-1404 divisor hoist" recorded for spawn/prelevel no longer exists in the current source.
- PROVEN (stack roles, spawn): the original has no local that ours lacks; our `s` holds the slot the original
  gives to `i` (standalone), `endwall` the inline one. Allocation outcome, not a missing or extra variable.
- PROVEN (setanimation): its sector parameter is short. All 23 inline copies in the original reuse the incoming
  sector bits without extension; a long parameter keeps the standalone helper STRICT but adds 23 sign extensions
  (+152 B in operatesectors). Not a false fit of the EGS kind (build/workers/h-sector/CALL_SITES.md).
- PROVEN (operatesectors, +100 B): 19 B in the setanimation windows, 8 B in the warp windows, 10 B in the
  animation lookups, 64 B outside. The 22 extra instructions outside are 21 register transfers of different values
  and no extensions: no single declaration explains them (build/workers/h-sector/INSTRUCTION_DELTA.md). 23 width
  controls tested; closest 10,364 B (original 10,288) at 362 instead of 380 blocks and losing checkhitceiling.
- PROVEN (Watcom 9.5, game_oe): a tail copied into the arms of an if/else is NOT merged back when it contains a
  call that is expanded inline (displayrooms 3,300 -> 6,100 B, four drawrooms calls instead of two). The
  both-arms form is therefore only a candidate for small tails without inlined calls. 29 single-site tail forms in
  game.c and player.c: none admissible (build/workers/h-tails/LEDGER.md); the rest of the 191 ranked forms is run
  by h-tails2.
- PROVEN (moveeffectors, 2026-12-01, worker h-effect): the rising/falling sector case keeps the address of the
  height in the general variable `l` (`l = (long)&sector[sect].ceilingz; ... *(long *)l += ...`), as Duke 1.5
  ACTORS.C writes it (`l = (long) &sc->ceilingz;`); our separate `long *height` and three block-local temporaries
  (j, newx, newy) were not in the original. 426 -> 453/492 blocks, frame 0x54 -> 0x60 (original 0x60), 14,047 B
  against 14,016. The many unrelated tail rewrites that raised blocks (h-tails2) were perturbing an unstable
  allocation order, not finding source facts. Open: case 4 (+30 B), cases 23, 13, 17b.
- STRONG (moveeffectors case 11, worker h-effect round 2): the swinging-door case uses the function's shared `j`
  and `k` and `short startwall, endwall` (Ken's wall-loop wording), not block-local `step`, `last`, `j`; the case
  reaches 11/11 blocks and the original instruction count. HYPOTHESIS (case 13): the active branch (`if (t[2])`)
  is written first and the velocity is `-512 - (krand() & 511)`. moveeffectors 453 -> 461/492, 14,047 B, frame
  0x60; integrated. Open: cases 4 and 23 (+31 B in total).
- NEGATIVE (donor reading of how values are carried, 2026-12-01): ACTORS 21 wordings (moveactors 504/521,
  moveexplosions 166/167, movestandables 150/155 unchanged; build/workers/h-dv-actors/REPORT.md), PLAYER 58
  wordings (build/workers/h-dv-player/REPORT.md): the Duke 1.5 direct ceiling clamp in processinput diverges on
  all 29 captured crane entry states; a single aim angle in spawn_pistol_tracer shrinks the frame to 0x1c and
  costs 46 blocks in processinput; removing `old_sz` from shoot keeps it STRICT standalone and costs two caller
  blocks. Lead: the turret tile cast in moveactors adds a narrowing the original lacks; removing it alone loses
  nine blocks.
- Donor reading, second round (2026-12-01; workers h-dv-gbig, h-dv-gsmall, h-dv-gamedef). Integrated: main calls
  `displayweapon(screenpeek);` directly as Duke 1.5 does; the COMPILER_STEERED local `view` is gone (main 302 ->
  304/308 blocks, extent 7,456 B, 16 B short of the original). NEGATIVE: displayrooms, dobonus, sync,
  waitforeverybody, operatefta, strget, update_menu_cursor, displayhighscores, lotsofglass unchanged by donor
  wordings (reports in the worker directories); parse 198/202, execute 223/236, prelevel 297/320 unchanged over 19
  DOS trials. Leads: (HYPOTHESIS) moveeffectors case 23 reuses `j` (22 -> 25/26 blocks in the case, three blocks
  lost elsewhere); (PROVEN at the site) the direct GPSPEED store of Duke 1.5 in prelevel reproduces 46 bytes and
  four references of the original, but the function drops to 293/320 through displaced blocks of the inlined
  spawn (build/workers/h-dv-gamedef/REPORT.md).
- prelevel (2026-12-01, worker h-dv-gamedef round 2; 37 DOS trials): integrated three donor wordings, 297 ->
  300/320 blocks, spawn 262/276 unchanged, PREMAP 10/12 STRICT kept. (1) STRONG: the GPSPEED tag is stored as
  `sector[sprite[i].sectnum].extra = sprite[i].lotag;` (Duke 1.5); our pointer local `sc` did not exist.
  (2) STRONG: lotag 2 writes `sector[i].floorpal = 1; sector[i].ceilingpal = 1;` as two statements. (3)
  HYPOTHESIS: `animwall[numanimwalls].tag = wall[i].picnum; numanimwalls++;` (Duke 1.5 PREMAP.C 854-855 increments
  in its own statement). Evidence against (3) as the right third piece: with (1)+(2) only the function has 296
  blocks, but the GPSPEED site equals the original in all 46 bound bytes and all seven stack homes of the original
  are reproduced; with (3) added the store compiles to 38 bytes and homes move
  (build/workers/h-dv-gamedef/f2/REPORT.md, HOMES.md, palette/premap.c).
- moveeffectors (2026-12-01, worker h-dv-gsmall round 2): 461 -> 467/492 blocks, 14,047 -> 14,031 B (original
  14,016), frame 0x60; integrated. STRONG: case 23 is complete (26/26): the highest-neighbour search reuses `j`
  (not `q`) and the deletion test is `sprite[i].z > sector[sect].floorz`. Case 3 (7/8): no `palette` temporary;
  `sector[sect].ceilingpal = sprite[i].owner >> 8; sector[sect].floorpal = sprite[i].owner & 0xff;` as in Duke 1.5,
  wall loop `endwall = wallptr + wallnum; for (x = (short)wallptr; x < endwall; x++)`. `j` alone gives frame 0x5c;
  the combination restores 0x60. Open: case 4, 18 B and three instructions long
  (build/workers/h-dv-gsmall/f2/REPORT.md).
- Joint helper round (2026-12-01; workers j-spawn, j-shoot, j-text): no candidate adopted.
  - CORRECTION: dobonus contains nine expanded minitext loops, not three of nine (build/workers/j-text/REPORT.md).
  - dobonus: a natural text without steering pairs all 159 blocks but reads the percentage at entry ESP-108
    where the original uses ESP-104 (not exact, not proposed). minitext and the other text helpers are not the
    cause; open question: the homes of the percentage and of `shade` together. 58 wordings recorded.
  - shoot / spawn_pistol_tracer / processinput: 33 more wordings (91 with h-dv-player). Removing the firing scope
    of shoot keeps it STRICT standalone, costs 16 caller blocks and fails all 29 captured crane entry states; the
    direct decoy test fails the same 29. Open: the tracer's extra lifetime of the raw X. Needs new evidence.
  - spawn / prelevel: 56 trials, canonical stays best (562/596 over both). PROVEN: the two-change prelevel
    (direct GPSPEED store + split palette writes, without the split counter increment) reproduces all seven
    caller stack homes and the 46-byte GPSPEED window; a tile-1360 control reproduces GPSPEED and the 74-byte
    tile-761 window but merges stores the original emits in both arms (546/596). Source-first casing restores
    three standalone homes of spawn and moves the caller homes (build/workers/j-spawn/REPORT.md, dos-audit.txt,
    drip-audit.txt). STRONG: the two-change text is the base for further work on the caller's entry and case-13
    exits; the split counter increment stays a HYPOTHESIS.

## Build-folder cleanup and retention (2026-12-01)
- `build/` had grown to 82 GB and 1.4 million files (51 GB raw `.bin` state dumps, about 24 GB of per-trial copies
  of whole translation units with objects and result files, copied inputs, nothing ever deleted). It was reduced
  to 3.3 GB: reports, small cited sources, downloads and tool outputs were kept; the gate passes on the reduced tree.
- LOST in the cleanup (integrator error): the captured original entry states, `build/workers/exeval/entries/corpus/
  <recording>/entries.bin` (182 recordings, 1.59 GB), with the recordings made in the original that produced 174
  of them. The retention check covered cited files but not a cited directory, and `run_audit.py` reads the corpus
  from `exeval`, not from `audit-check-all`. Still present: `entries/manifest.json` (SHA-256 of every stream and of
  its input recording), the indexes' README, the exeval scripts and the semaudit harness. Consequence: the replay
  required before integrating a change to moveactors, processinput, checksectors, cheatkeys or operatesectors
  cannot run until the corpus is regenerated (exeval REPRODUCE.md; a regenerated deterministic stream can be
  checked against `raw_sha` in the manifest). OPEN until regenerated; regenerate into `build/evidence/entries/`.
- Retention from now on: AGENTS.md "Disk discipline", `tools/prune.py`, `build/evidence/`, `.keep` markers;
  msearch keeps full source only for successful DOS confirmations and removes its compile scratch;
  `replay_compare.py` drops `steps.bin` when no semantic difference was found.
- Entry states regenerated (2026-12-01, worker regen-entries, 56 min): 182/182 cases captured again from the
  original into `build/evidence/entries/` (1.83 GiB; README with the commands, new manifest). All 182 streams are
  NEW captures: no stream hash equals the old manifest (sampling schedule, mount paths and observer build differ;
  not localisable without the old streams); 83 input recordings are byte-identical to the old ones, 59 scripted
  recordings were not reproduced byte for byte, 40 live-key cases have no recording. Every stream passed its
  independent first-main register/data check; six stream hashes re-checked by the integrator against the new
  manifest. Replay of the current tree (sources and objects identical to the pre-cleanup receipts): moveactors
  10,500, processinput 10,500, checksectors 10,500, cheatkeys 10,569, operatesectors 848 equal; 0 different,
  0 incomplete (before the loss: 10,572 / 10,572 / 10,572 / 10,621 / 848). The audit driver
  `build/workers/audit-check-all/run_audit.py` now reads `build/evidence/entries`. The loss above is CLOSED; the
  old corpus's individual records (e.g. the 29 crane entries by ordinal) are replaced, not restored.
