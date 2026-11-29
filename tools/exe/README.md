# Whole-executable tools for LameDuke

Copy this directory's contents to `tools/exe/` in the checkout. Run the commands from the repository root on Windows with Python, NumPy and Capstone. These tools use the repository's `config`, `src` and `tools`, the read-only assets, registered stock library, and pinned historical installations. The host observer recipe also requires the local VS 2022 x64 and DOSBox-X observation source installations, including the latter's stock objects and MSBuild logs.

```powershell
python -B tools/exe/build_exe.py
python -B tools/exe/build_observer.py
python -B tools/exe/play.py --map N2 --adlib
python -B tools/exe/play.py --map N2 --adlib --smoke
python -B tools/exe/record.py --map N2 --keys tools/exe/example.keys --out build/exe/N2.DMO
python -B tools/exe/replay-compare.py build/exe/N2.DMO --map N2 --name N2-natural
python -B tools/exe/replay-compare.py assets/MYDEMO_2.DMO --name pistol --controlled --stack --audit 96
python -B tools/exe/coverage.py
```

Output defaults to `build/exe`. Set `$env:LAMEDUKE_EXE_WORK` to an absolute scratch directory for independent builds. Use a fresh workspace after source or toolchain changes. Each replay needs a new label. A separately built host observer can be selected by setting `$env:LAMEDUKE_EXE_OBSERVER` to the directory containing its `observe.exe` and `identity.json`.

## Commands and evidence

- **build_exe** compiles or assembles each registered unit serially and links its object with the specified stock vendor/runtime members under DOS/4GW WLINK. Undefined references stop the build. `run/inputs.json` identifies the revision, inputs, flags, header hashes and pins. `run/verified-objects.json` retains the standard verifier's function and segment rows for every source-built object. `run/comparison.json` and `run/placements.json` describe the image and public addresses from its WLINK map. `run/d/game.exe` is the playable output.
- **build_observer** checks `observer-pins.json`, recovers the original MSVC options, redirects outputs to scratch and rebuilds three *emulator* translation units. It links the pinned host objects and libraries and produces `observer/identity.json`. Each guest receipt identifies the actual host EXE hash. Link timestamps can change that host hash.
- **play** opens the rebuilt executable interactively. Audio defaults to muted. `--adlib` selects the tested sound option. `--smoke` injects movement and Escape and checks for a native screenshot. All 29 version-5 boards are supported. WAR1 and WAR2 use a private L1 filename alias. The L9 and M8 v4 boards have a different disk format. Settings, screenshots and saves use a write overlay on a read-only base.
- **record** runs the original with its native `/r` switch. Supply a text file of ordered decimal milliseconds, followed by `key`, `keydown` or `keyup` and a mapper key name. Finish with `<milliseconds> exit`. The sample uses the game's own quit path so the DMO is flushed. The command checks recording size, volume, level and skill and records SHA-256. `--normal` selects non-debug settings. `--course FILE` steers using keyboard events toward JSON `route` waypoints of the form `[x,y,sector]` and writes achieved positions, crane ownership and slime attachment to `course.tsv`. DMO files store synchronized controls. Local menu and text input need the live key script.
- **replay-compare** calibrates the flat addresses of each EXE with a RAM probe and agreeing LE fixups, uses equal-length mount paths and samples entry and return from the same simulation call. Each snapshot contains the complete LE data object. The decoder checks the DMO cursor, eight effective input bytes, instruction address and object size. `comparison.json` reports raw and normalized differences for 92 named extents, translating only typed pointer slots. A gzip log retains per-step results. The stock outer playback test decrements the disk count. Both sides must provide at least `N−1` valid inputs from an `N`-entry recording.
- **Controlled playback** supplies timer IRQ0 through the emulated PIC at the attract frame's return from `nextpage`. The original guest timer ISR advances the game clock. Automatic timer pulses are withheld during controlled playback. `schedule.tsv` records frame cursor, game and simulation clocks, IRQ requests and ISR entries. The command checks both schedules and completion. This is an additional execution condition. `--stack` records observed stack reads with undefined lanes. `--audit N` samples up to N original entries per selected site, with registers, RAM, cursor and an independent full data-object check at `main`.
- **coverage** builds the original block catalog and combines original instruction bitmaps. It checks their dimensions and oracle hash. The default input roots are `replay`, `record` and `network`. Optional directory arguments replace those defaults. `coverage.json` records unique observed leaders, missing PCs and per-test counts for the whole program and each of the 34 tracked functions. A block hit alone establishes execution of the leader. A death, switch operation or crane ride requires its own state evidence.

## Multiplayer

```powershell
python -B tools/exe/network_test.py oo --cold --name first --transport serial --port 39131
python -B tools/exe/network_test.py rr --cold --name first --transport serial --port 39132
python -B tools/exe/network_test.py or --cold --name first --transport serial --port 39133
foreach ($pair in 'oo','rr','or') {
    $dir = "build/exe/network/first/serial/$pair"
    python -B tools/exe/network_compare.py "$dir/s" "$dir/c" "$dir/peer.json"
}
python -B tools/exe/across_network.py build/exe/network/first/serial
```

Use `--transport ipx` to repeat with DOSBox-X IPX. The cold-start script holds W before the first attract tick, confirms the debug warp, then presses Escape during the first gameplay render still in attract mode. The emulator releases the physical key when the game enters the menu. The local game mode reaches 5 and the application's own network loop advances. `packets.tsv` records native sends and positive receives at the game packet boundary. `network.bin` captures live state after the bound store clearing `synctics` in all five compiled copies of the simulation tail. The comparison retains peer-local fields. Across pairings, only the common authoritative packet prefix establishes equal network input.


The `suite/` inventory preserves the eight shipped DMO identifiers and all 40 original recording scripts from the accepted comparison, including level flags, effective SETUP bytes and overlay alias hashes. Live scripts may produce different DMO hashes when a different host path changes the game start time. Replaying a saved DMO compares its exact input bytes. The N2 crane and O1 mirror courses and their key scripts are also included.

The package builds its private verified library-binding table from pinned library members and checks its digest before using the repository's verifier. The foreground emulator slots are shared by all jobs using the same LAMEDUKE_EXE_WORK. Two-peer tests reserve both slots before the guests start. Add --controlled to each network_test command for deterministic master packets. The observer then supplies real timer IRQs at native master getinput to produce 64 tics on the first authoritative step and six on each following step. network_compare checks delivery and the peer field differences. across_network writes per-step comparisons for each corresponding role, including the actual common packet prefix.

The native recorder also samples function entries by default. Use --audit 0 to omit them or --audit 128 for the denser schedule used by the targeted paired tests. The first native main entry is checked with an independent full-data dump. Run each command in a fresh output directory for a new capture. Suite recordings and the follow-up's scripted courses are indexed under suite/.

The archived controlled replay observer can be rebuilt with `build_observer.py --profile replay`. Its clock extension matches the recorded replay source SHA-256. The default `--profile network` also supports master packet pacing. The build writes the new PE digest, compiler and link response digests and generated-source digest to observer/identity.json. MSVC and LINK may embed build-environment metadata.
Use `python -B tools/exe/read_entry.py ORIGINAL_TRIAL LOADED_EIP HIT_ORDINAL NEW_DIRECTORY` for the original data object, registers and top 64 stack bytes at a sampled entry. The record index is one-based per site. A paired comparison always classifies a pointer once from its unmodified source address, even when the translated value lands inside a different source array.

The peer sending native type-2 packets is the authoritative master. IPX can elect the DOSBox-X client. Across-run comparisons match the native master with the master and slave with slave regardless of socket-server role.
