"""Worker-local Watcom builds and OMF extent measurements."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from threading import local
from time import perf_counter, thread_time

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "tools/wcc.py").is_file())
WORK = Path(os.environ.get("PERMUTE_WORK", str(ROOT / "build/permute/msearch"))).resolve()
WORK.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/permute")]
import doshost
import match
import omf
import wcc
from blockdiff import Body, frame, renaming, tokenize
from c_subset import IDENT, Source
from common import dump_json, load_json

UNITS = load_json(ROOT / "config/units.json")["units"]
doshost.WORKER = WORK / "d"
LOCAL = local()


class TimedCompiler:
    """Capture the actual native compiler CPU time before closing its handle."""
    @staticmethod
    def run(cmd, *, env, capture_output, text, timeout, cwd):
        import ctypes
        from ctypes import wintypes

        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=env, text=text, cwd=cwd) as child:
            try:
                out, err = child.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                child.kill()
                child.communicate()
                raise
            get_times = ctypes.WinDLL("kernel32", use_last_error=True).GetProcessTimes
            get_times.argtypes = [wintypes.HANDLE, *([ctypes.POINTER(wintypes.FILETIME)] * 4)]
            values = [wintypes.FILETIME() for _ in range(4)]
            ok = get_times(int(child._handle), *(ctypes.byref(v) for v in values))
            LOCAL.compiler_cpu = (sum((v.dwHighDateTime << 32) | v.dwLowDateTime for v in values[2:])
                                  * 1e-7) if ok else None
            return subprocess.CompletedProcess(cmd, child.returncode, out, err)


def digest(data):
    return sha256(data).hexdigest()


@dataclass(frozen=True)
class Unit:
    source: Path
    install: str
    flags: tuple
    includes: tuple
    names: tuple
    filename: str | None = None

    @classmethod
    def live(cls, name):
        row = UNITS[name]
        profile = wcc.profile(row["profile"])
        path = ROOT / row["source"]
        includes = tuple(dict.fromkeys((path.parent, *(ROOT / p for p in row.get("include", [])))))
        flags = tuple(row.get("flags_override", profile["flags"])) + tuple(row.get("extra_flags", []))
        return cls(path, profile["install"], flags, includes, tuple(row["functions"]))

    def headers(self):
        return [p for d in self.includes for p in sorted(d.iterdir())
                if p.is_file() and p.suffix.lower() in (".h", ".inc")]


class Pool:
    """Each thread owns its full compiler source, output, stage and TMP tree."""
    def __init__(self, jobs):
        self.jobs = jobs
        self.executor = ThreadPoolExecutor(jobs)
        self.scratch = WORK / f"n{os.getpid()}"
        self.scratch.mkdir(exist_ok=True)
        root = LOCAL
        # wcc.staged reads STAGE_ROOT at entry. Dispatch the lookup by thread.
        class StageRoot:
            def mkdir(self, *args, **kwargs):
                root.stage.mkdir(*args, **kwargs)

            def __truediv__(self, key):
                return root.stage / key

        wcc.STAGE_ROOT = StageRoot()
        wcc.subprocess = TimedCompiler
        os.environ["LAMEDUKE_HOST"] = "nt"

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.executor.shutdown()
        shutil.rmtree(self.scratch, ignore_errors=True)

    def compile(self, unit, text, output=None):
        import threading
        begin = perf_counter()
        cpu = thread_time()
        slot = self.scratch / f"{threading.get_native_id():x}"
        slot.mkdir(exist_ok=True)
        LOCAL.stage = slot / "w"
        LOCAL.compiler_cpu = None
        source = slot / (unit.filename or unit.source.name)
        source.write_bytes(text.encode("latin1"))
        obj = slot / "x.obj"
        rc, log = wcc.compile_c(source, obj, unit.flags, unit.install, unit.includes)
        data = obj.read_bytes() if rc == 0 else None
        if output is not None and data is not None:
            Path(output).write_bytes(data)
        return data, perf_counter() - begin, (LOCAL.compiler_cpu or 0) + thread_time() - cpu, log

    def map(self, jobs):
        return self.executor.map(lambda job: self.compile(*job), jobs)


def dos_compile(unit, text, folder):
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / (unit.filename or unit.source.name)
    source.write_bytes(text.encode("latin1"))
    obj = folder / "x.obj"
    start = perf_counter()
    rc, log = doshost.compile_c(source, obj, unit.flags, unit.install, unit.includes)
    return (obj.read_bytes() if not rc else None), perf_counter() - start, log


def definitions(raw):
    src = Source(raw, ())
    value = src.values
    first = 0
    out = {}
    for i in src.next_top(0, len(value)):
        item = value[i]
        if item == "(" and first < i and IDENT.fullmatch(value[i - 1]):
            after = src.pairs[i] + 1
            if value[after:after + 1] == ["{"] and "=" not in value[first:i]:
                name = value[i - 1]
                end = src.pairs[after] + 1
                if name in out:
                    raise ValueError(f"ambiguous definition for {name}")
                out[name] = (first, after, end)
        if item in (";", "{") or src.tokens[i].kind == "directive":
            first = src.pairs.get(i, i) + 1
    return src, out


def reduce(unit, raw, targets, dependencies="closure"):
    src, defs = definitions(raw)
    keep = set(targets)
    if not keep <= defs.keys():
        raise ValueError(f"unsupported function headers: {sorted(keep - defs.keys())}")
    # Retain address-taken static helpers and recursively retain direct callees
    # in an inline-enabled unit. Keep macros in removed bodies as directives.
    bodies = {name: set(src.values[a:b]) for name, (_, a, b) in defs.items()}
    outside = set(src.values[:min(a for a, _, _ in defs.values())])
    for (_, _, b), (a2, _, _) in zip(defs.values(), list(defs.values())[1:]):
        outside.update(src.values[b:a2])
    static = {n for n, (a, b, _) in defs.items() if "static" in src.values[a:b]}
    if dependencies == "closure":
        # A following definition preserves alignment fill and, where present,
        # the following function's table in this public-to-public extent.
        ordered = list(defs)
        for name in targets:
            i = ordered.index(name) + 1
            if i < len(ordered):
                keep.add(ordered[i])
        keep |= static & outside
        inline = any(flag.startswith(("-oe", "-oi")) for flag in unit.flags)
        while True:
            refs = set().union(*(bodies[n] for n in keep)) & defs.keys()
            extra = (refs if inline else refs & static) - keep
            if not extra:
                break
            keep |= extra
    result = raw
    for n, (_, a, b) in reversed(tuple(defs.items())):
        if n in keep:
            continue
        start, end = src.span(a, b)
        directives = [t.value for t in src.tokens[a:b] if t.kind == "directive"]
        result = result[:start] + ";" + "\n".join(["", *directives, ""]) + result[end:]
    return result, sorted(keep), len(defs)


@dataclass
class Extent:
    raw: bytes
    fixups: tuple
    diagnostic: bytes
    refs: dict
    branches: dict
    issues: tuple

    def identity(self):
        # Relocation sites, widths, modes, frames, targets and addends are data.
        return (self.raw.hex(), self.fixups)

    def body(self):
        refs = {i: (r[:2] if r[0] == "local" else repr(r)) for i, r in self.refs.items()}
        instructions, leaders = tokenize(self.raw, refs, lambda t, call:
                                          repr(self.branches[t, call]) if (t, call) in self.branches else None)
        return Body(instructions, leaders)


def named_extents(data, names, diagnostic_blocks=True):
    if data is None:
        return {}
    module, = omf.parse_object(data)
    pubs = defaultdict(list)
    for name, si, offset, _ in module.publics:
        pubs[si].append((offset, name))
    for entries in pubs.values():
        entries.sort()
    found = {}
    import blockdiff
    for si, entries in pubs.items():
        segment = module.segments[si]
        if segment is None or segment.cls.upper() != "CODE":
            continue
        positions = dict(entries)
        for i, (start, name) in enumerate(entries):
            public = match.demangle(name)
            if public not in names:
                continue
            end = entries[i + 1][0] if i + 1 < len(entries) else segment.size
            raw = bytes(segment.data[start:end])
            diagnostic = bytearray(raw)
            fixups, refs, branches, issues = [], {}, {}, []
            for f in module.fixups:
                if f.seg != si or not start <= f.off < end:
                    continue
                at = f.off - start
                width = f.size()
                tm, td = f.target
                field = int.from_bytes(raw[at:at + width], "little", signed=True)
                addend = f.disp + field
                symbol = module.target_name(f)
                fm, fd = f.frame
                frame_name = fd
                if fd and fm in (0, 1, 2):
                    frame_name = (module.segments[fd].name if fm == 0 else
                                  module.groups[fd][0] if fm == 1 else module.externs[fd])
                fixups.append((at, f.kind(), f.self_rel, (fm, frame_name), tm, symbol, f.disp, field))
                if tm & 3 == 0:
                    if td == si and start <= addend < end:
                        symbol, addend = "local", addend - start
                    elif addend in dict(pubs.get(td, [])):
                        symbol, addend = dict(pubs[td])[addend], 0
                    elif module.segments[td].cls.upper() == "CODE":
                        issues.append(f"unnamed code relocation at +{at:x}")
                refs[at] = symbol, addend, f.kind(), f.self_rel
                if width:
                    diagnostic[at:at + width] = b"\0" * width
            for ins in blockdiff.MD.disasm(raw, start) if diagnostic_blocks else ():
                x86 = blockdiff.x86
                if not (ins.group(blockdiff.capstone.CS_GRP_CALL) or
                        ins.group(blockdiff.capstone.CS_GRP_JUMP)):
                    continue
                if not ins.operands or ins.operands[0].type != x86.X86_OP_IMM:
                    continue
                imm = ins.operands[0].imm
                call = ins.group(blockdiff.capstone.CS_GRP_CALL)
                if ins.address - start + ins.imm_offset in refs:
                    continue
                if imm in positions and (call or not start <= imm < end):
                    branches[imm - start, call] = positions[imm], 0, "relative", True
                    at = ins.address - start + ins.imm_offset
                    diagnostic[at:at + ins.imm_size] = b"\0" * ins.imm_size
                elif not start <= imm < end:
                    issues.append(f"out-of-extent branch +{ins.address-start:x} to {imm:x}")
            found[public] = Extent(raw, tuple(sorted(fixups)), bytes(diagnostic), refs, branches, tuple(issues))
    return found


def extent_hash(extents):
    return digest(repr([(name, value.identity()) for name, value in sorted(extents.items())]).encode())
