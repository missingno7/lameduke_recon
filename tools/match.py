"""Strict function verifier: compiled Watcom OMF object vs. the pinned LE oracle.
Ported from rayman_recon/tools/match.py (GPLv2); PMW1 specifics replaced by the LE image (tools/image.py).

    python tools/match.py [--oracle NAME] [--profile P | --install I FLAGS...] [-i=INCDIR ...] SRC.c [FUNC...] [--json OUT]
    python tools/match.py [--oracle NAME] --obj OBJ [FUNC...]
    --symbols EXTRA.json   overlay of hypothesised bindings (never conflicts with config/symbols.json)

For every public function of the object's CODE segment (or only FUNC...):
  placement   config/symbols.json binds the function name to an oracle address (the claim under test);
              intra-segment references of a function resolve through that function's own placement. Whether all
              publics of the object imply one contiguous _TEXT base is reported separately ("object _TEXT layout")
              and is a unit-level property, not part of a function's status;
  extent      candidate: public offset .. next public / segment end (includes intra-TU alignment padding);
  bytes       every byte outside fixup fields must equal the oracle;
  fixup sites candidate absolute (off32) fixup sites == oracle LE fixup sites inside the extent;
  references  rel32: oracle target decoded from original bytes == bound address of the candidate target;
              off32: oracle (object, offset) == bound address of the candidate target + displacement.
              Targets resolve through (a) publics of this object placed consistently in the same segment,
              (b) config/symbols.json game bindings, (c) build/oracles/<o>/libsyms.json library bindings,
              (d) the object's own initialised data segments, located from the first reference and accepted
              only if their entire contents equal the oracle bytes there and every reference agrees.
              An authenticated pure literal pool may instead prove the complete source objects
              at one independent physical-data placement. Only correctly typed absolute off32
              references to object starts qualify. This proves referenced literal addresses and
              bytes, never the surrounding segment, padding or whole executable; data totals and
              full segment comparisons remain unchanged.
              An unnamed off32 into a verified BSS contribution uses the independently public-anchored
              base and an in-range offset, checked against the oracle relocation at that site.
              Unplaced data segments can also be located by unanimous off32 relocations in data segments
              anchored by consistent bound publics; the complete segment checks still apply.
Status: STRICT (all of the above), CODE_BYTES_MATCH (bytes + sites equal, some reference unverified),
NEAR_MATCH (differences, reported), UNPLACED (no binding). Masked equality is never reported as STRICT.
"""
import hashlib
import json
import re
import tempfile
import os
import struct
import sys
from pathlib import Path

import capstone

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omf  # noqa: E402
import wcc  # noqa: E402
from common import BUILD, CONFIG, dump_json, load_json  # noqa: E402
from image import Image, parse_addr  # noqa: E402

MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)

# Linker model for bytes a DATA segment leaves uncovered (no LEDATA): Watcom 9.5 WLINK `system dos4g` writes zeros
# there (PROVEN by a natural link of the GAMEDEF object, docs/FINDINGS.md 2026-11-26). Holes therefore compare as 0
# against the oracle (OMF segment buffers are zero-initialised). CODE extents must still be fully covered.
DATA_HOLES_ARE_ZERO = True


def object_end_confirmed(img, obj, oend, cand, binds=None):
    """Extent end of a segment's LAST public (2026-11-26): the object's code ends there and the linker zero-pads
    up to the next module's aligned contribution. True only when every oracle byte from oend up to an
    independently known boundary B is zero and carries no fixup, B is exactly oend rounded up to an alignment of
    2, 4, 8 or 16 (minimal padding, so no code can hide in it), and the candidate does not itself end in a zero
    byte (otherwise a candidate could absorb padding and claim a longer extent)."""
    if not cand or cand[-1] == 0:
        return False
    data = img.obj[obj]
    for gap in range(1, 16):
        p = oend + gap - 1
        if p >= len(data) or data[p] != 0 or (obj, p) in img.fixups:
            return False
        b = oend + gap
        if img.is_boundary(obj, b, binds):
            return any(b == -(-oend // a) * a for a in (2, 4, 8, 16))
    return False


def jump_table_tail(mod, si, seg, pubs, k):
    """(table_start, entry_sites) when the span of public k ends with a jump table of public k+1: a run of >= 2
    absolute 4-byte fixups into this segment whose targets all lie inside public k+1's span, followed only by
    < 16 bytes without fixups (alignment before k+1's label). Else None."""
    if k + 1 >= len(pubs):
        return None
    start, end = pubs[k][0], pubs[k + 1][0]
    nend = pubs[k + 2][0] if k + 2 < len(pubs) else seg.size
    entries, covered = {}, set()
    for f in mod.fixups:
        if f.seg != si:
            continue
        covered.update(range(f.off, f.off + f.size()))
        if not f.self_rel and f.size() == 4 and f.kind() in ("off32", "off32l") and (f.target[0] & 3) == 0 \
                and f.target[1] == si:
            entries[f.off] = f.disp + struct.unpack_from("<i", seg.data, f.off)[0]
    for pad in range(16):
        t = end - pad
        if any(p in covered for p in range(t, end)):
            break
        sites = []
        while t - 4 >= start and (t - 4) in entries and end <= entries[t - 4] < nend:
            t -= 4
            sites.append(t)
        if len(sites) >= 2:
            return t, sorted(sites)
    return None


def oracle_table_confirmed(img, pobj, oend, tail, vend, end_pub, nxt_bound, next_size):
    """The oracle confirms a trailing jump table: the next public is bound exactly after the table (and its
    padding), and every table entry is an oracle fixup into the next function's span."""
    t, sites = tail
    if nxt_bound != (pobj, oend + (end_pub - vend)):
        return False
    lo, hi = nxt_bound[1], nxt_bound[1] + next_size
    for s in sites:
        ofx = img.fixups.get((pobj, oend + (s - t)))
        if not ofx or ofx[1] != pobj or not lo <= (ofx[2] & 0xFFFFFFFF) < hi:
            return False
    return True


def data_covered(seg, a=0, b=None):
    """True when [a, b) of a data segment is defined: emitted bytes, or holes the linker zero-fills."""
    b = seg.size if b is None else b
    if seg.cls.upper() == "CODE":
        return bytes(seg.covered[a:b]) == b"\x01" * (b - a)
    return DATA_HOLES_ARE_ZERO or bytes(seg.covered[a:b]) == b"\x01" * (b - a)


def oracle_sites_in(img, obj, start, end):
    """Oracle fixup sites of obj in [start, end): indexed on a real Image, plain scan for minimal test doubles."""
    index = getattr(img, "sites_in", None)
    if index:
        return index(obj, start, end)
    return sorted(s for (o, s) in img.fixups if o == obj and start <= s < end)


def demangle(n):
    """Watcom __watcall: functions 'name_', data '_name'. Returns the plain C name."""
    if n.endswith("_") and not n.startswith("_"):
        return n[:-1]
    if n.startswith("_") and not n.endswith("_"):
        return n[1:]
    return n


class Bindings:
    extra = None        # optional overlay file (worker hypotheses); same layout as config/symbols.json

    _cache = {}         # (oracle, files with mtime/size) -> (game, lib): parsed once per process per file state
    registries = None   # tests: replace the canonical registry files (config/symbols.json, library_symbols.json)

    @classmethod
    def registry_files(cls):
        if cls.registries is not None:
            return list(cls.registries)
        return [CONFIG / "symbols.json", CONFIG / "library_symbols.json"]

    def __init__(self, img):
        files = self.registry_files() + ([Path(self.extra)] if self.extra else []) +             ([BUILD / "oracles" / img.name / "libsyms.json"] if self.registries is None else [])
        key = (img.name,) + tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size) if p.exists() else (str(p),)
                                  for p in files)
        if key not in Bindings._cache:
            self._load(img)
            Bindings._cache.clear()
            Bindings._cache[key] = (self.game, self.lib)
        self.game, self.lib = Bindings._cache[key]

    def _load(self, img):
        self.game = {}
        for p in self.registry_files() + ([Path(self.extra)] if self.extra else []):
            if not p.exists():
                continue
            for kind in ("functions", "data"):
                for name, ent in load_json(p).get(img.name, {}).get(kind, {}).items():
                    a = parse_addr(ent["addr"])
                    if name in self.game and self.game[name] != a:
                        raise SystemExit(f"binding conflict for {name}: {self.game[name]} vs {a} ({p})")
                    self.game[name] = a
        self.lib = {}
        lp = BUILD / "oracles" / img.name / "libsyms.json"
        if lp.exists() and self.registries is None:
            for name, ent in load_json(lp).items():
                self.lib[name] = parse_addr(ent["addr"])

    def lookup(self, raw):
        """raw = OMF symbol name. Returns ((obj, off), source) or (None, None)."""
        if raw in self.lib:
            return self.lib[raw], "lib"
        c = demangle(raw)
        if c in self.game:
            return self.game[c], "symbols.json"
        if raw in self.game:
            return self.game[raw], "symbols.json"
        # MASM 5.10 without /mx exports upper-case names (A.ASM); WLINK resolved them case-insensitively
        if c.lower() in self.game and c.isupper():
            return self.game[c.lower()], "symbols.json"
        return None, None


def dis1(code, off, base):
    for ins in MD.disasm(code[off:off + 16], base + off):
        return ins
    return None


def side_by_side(cand, orig, start, base, n=10):
    """Instruction listing from `start` (candidate-relative) for both streams."""
    out = []
    pc = po = start
    for _ in range(n):
        a = dis1(cand, pc, 0) if pc < len(cand) else None
        b = dis1(orig, po, 0) if po < len(orig) else None
        sa = f"{a.bytes.hex():14s} {a.mnemonic} {a.op_str}" if a else "-"
        sb = f"{b.bytes.hex():14s} {b.mnemonic} {b.op_str}" if b else "-"
        mark = "  " if a and b and a.bytes == b.bytes else "!="
        out.append(f"   +{pc:04x} {sa:44.44s} {mark} 1:{base + po:05x} {sb}")
        pc += a.size if a else 1
        po += b.size if b else 1
    return out


def infer_data_bases(img, mod, seg_base, binds, data_si):
    """Place missing initialized segments from unanimous, publicly anchored data fixups.

    This is placement evidence only: segment_report still checks complete contents, coverage,
    fixup sites and targets. Inferred segments never become anchors for further inference.
    Existing placements (including CODE-fixup inference) are left alone.
    """
    anchors = {}
    for si in data_si:
        seg = mod.segments[si]
        if seg.cls.upper() == "BSS":
            continue
        bases = set()
        for n, s, off, _ in mod.publics:
            if s == si:
                addr, _src = binds.lookup(n)
                if addr:
                    bases.add((addr[0], addr[1] - off))
        if len(bases) == 1 and seg_base.get(si) == next(iter(bases)):
            anchors[si] = seg_base[si]
    votes = {}
    for f in mod.fixups:
        if f.seg not in anchors or (f.target[0] & 3) != 0:
            continue
        target = f.target[1]
        if target in seg_base or target not in data_si or mod.segments[target].cls.upper() == "BSS":
            continue
        seg = mod.segments[f.seg]
        if f.self_rel or f.kind() not in ("off32", "off32l") or not (0 <= f.off <= seg.size - 4):
            continue
        if bytes(seg.covered[f.off:f.off + 4]) != b"\x01" * 4:
            continue
        obj, base = anchors[f.seg]
        if obj not in img.obj or base < 0 or base + seg.size > len(img.obj[obj]):
            continue
        oracle_fixup = img.fixups.get((obj, base + f.off))
        if oracle_fixup is None:
            continue
        _, tobj, toff = oracle_fixup
        field = struct.unpack_from("<i", seg.data, f.off)[0]
        votes.setdefault(target, []).append((tobj, toff - f.disp - field))
    evidence = {}
    for si, candidates in votes.items():
        bases = set(candidates)
        evidence[si] = {"placement_votes": len(candidates)}
        if len(bases) == 1:
            seg_base[si] = next(iter(bases))
        else:
            evidence[si]["placement_problem"] = "data relocation votes imply inconsistent bases " + ", ".join(
                f"{o}:{b:x}" for o, b in sorted(bases))
    return evidence


def bss_layout(img, mod, si, binds):
    """Place this BSS contribution from its own bound publics, independently of incoming references."""
    seg = mod.segments[si]
    pubs = [(n, off) for n, s, off, _ in mod.publics if s == si]
    bound = [(n, off, binds.lookup(n)[0]) for n, off in pubs]
    missing = [n for n, _, addr in bound if addr is None]
    if not pubs or missing:
        return {"status": "BSS", "problem": "unbound BSS publics: " + ", ".join(missing)[:200] if pubs else ""}

    bases = {(addr[0], addr[1] - off) for _, off, addr in bound}
    if len(bases) != 1:
        return {"status": "MISMATCH", "problem": "BSS publics imply different bases (order/size differs from the oracle)"}
    obj, base = bases.pop()
    end = base + seg.size
    placement = {"oracle": f"{obj}:{base:05x}"}
    if obj not in img.obj or not 0 <= base < end <= len(img.obj[obj]) or any(
            not 0 <= off < seg.size for _, off in pubs):
        return {**placement, "status": "MISMATCH", "problem": "BSS extent or public outside the object"}
    if any(seg.covered) or any(f.seg == si for f in mod.fixups) or \
            img.obj[obj].count(0, base, end) != seg.size or oracle_sites_in(img, obj, base, end):
        return {**placement, "status": "MISMATCH", "problem": "BSS span has initialisers, nonzero bytes or relocations"}

    # Preserve the layout report's field-alias convention. Between public starts a bound name can
    # denote a field/element. Names at a public start or before the first public require a definition.
    names = {demangle(n) for n, _ in pubs} | {n for n, _ in pubs}
    starts = {base + off for _, off in pubs}
    first = min(starts)
    foreign = [n for n, (o, a) in binds.game.items() if o == obj and base <= a < end
               and n not in names and (a < first or a in starts)]
    if foreign:
        return {**placement, "status": "MISMATCH",
                "problem": "bound globals inside this BSS span not defined here: " + ", ".join(sorted(foreign)[:6])}
    return {**placement, "status": "VERIFIED", "layout_only": True}


def segment_report(img, mod, seg_base, binds):
    """Status of the object's data segments: VERIFIED (whole contents equal the oracle at one consistent base and
    every relocation inside the segment is verified), MISMATCH, UNPLACED (no reference or binding fixes a base),
    BSS (contents not checkable here).

    Relocations inside data (pointer initialisers): each candidate off32 fixup must coincide with an oracle obj2
    fixup at the same site, the oracle must have no extra fixups in the segment, and the target must resolve to the
    oracle target through (a) config/symbols.json / library bindings of the referenced symbol + addend or (b) one of
    this object's own segments whose base is already established."""
    out = []
    data_si = [si for si, seg in enumerate(mod.segments)
               if seg and seg.cls.upper() != "CODE" and seg.size and not seg.name.startswith("$$")]
    for si in data_si:
        seg = mod.segments[si]
        for n, s2, o, _ in mod.publics:          # defined data bound in config/symbols.json
            if s2 == si:
                a, _src = binds.lookup(n)
                if a and si not in seg_base:
                    seg_base[si] = (a[0], a[1] - o)
    placement = infer_data_bases(img, mod, seg_base, binds, data_si)
    for si in data_si:
        seg = mod.segments[si]
        ent = {"segment": seg.name, "class": seg.cls, "size": seg.size}
        ent.update(placement.get(si, {}))
        bases = set()
        if si in seg_base:
            bases.add(seg_base[si])
        for n, s2, o, _ in mod.publics:
            if s2 == si:
                a, _src = binds.lookup(n)
                if a:
                    bases.add((a[0], a[1] - o))
        if seg.cls.upper() == "BSS":
            ent.update(bss_layout(img, mod, si, binds))
        elif ent.get("placement_problem"):
            ent["status"] = "MISMATCH"
            ent["problem"] = ent.pop("placement_problem")
        elif not bases:
            ent["status"] = "UNPLACED"
        elif len(bases) > 1:
            ent["status"] = "MISMATCH"
            ent["problem"] = "inconsistent bases " + ", ".join(f"{o}:{b:x}" for o, b in sorted(bases))
        else:
            o, b = next(iter(bases))
            ent["oracle"] = f"{o}:{b:05x}"
            if b < 0 or b + seg.size > len(img.obj[o]):
                ent["status"] = "MISMATCH"
                ent["problem"] = f"segment ({seg.size} bytes at {o}:{b:x}) extends past the initialised bytes of oracle object {o}"
                out.append(ent)
                continue
            covered = data_covered(seg)
            problems = []
            masked = set()
            cand_sites = set()
            for f in (f for f in mod.fixups if f.seg == si):
                if f.self_rel or f.size() != 4:
                    problems.append(f"+{f.off:x}: unsupported data fixup {f.kind()}")
                    continue
                cand_sites.add(f.off)
                masked.update(range(f.off, f.off + 4))
                ofx = img.fixups.get((o, b + f.off))
                if not ofx:
                    problems.append(f"+{f.off:x}: candidate relocation, oracle has none")
                    continue
                _, tobj, toff = ofx
                field = struct.unpack_from("<i", seg.data, f.off)[0]
                addend = f.disp + field
                tm = f.target[0] & 3
                taddr = None
                if tm == 2:
                    taddr, _src = binds.lookup(mod.target_name(f))
                elif tm == 0 and f.target[1] in seg_base:
                    taddr = seg_base[f.target[1]]
                if taddr is None:
                    problems.append(f"+{f.off:x}: target {mod.target_name(f)} unbound (oracle {tobj}:{toff:x})")
                elif (taddr[0], taddr[1] + addend) != (tobj, toff):
                    problems.append(f"+{f.off:x}: -> {mod.target_name(f)}+{addend:x} = {taddr[0]}:{taddr[1] + addend:x}, "
                                    f"oracle {tobj}:{toff:x}")
            extra = sorted(s - b for s in oracle_sites_in(img, o, b, b + seg.size) if s - b not in cand_sites)
            if extra:
                problems.append("oracle relocations without candidate relocation at +" + ",".join(f"{x:x}" for x in extra[:8]))
            diffs = [i for i in range(seg.size) if i not in masked and img.obj[o][b + i] != seg.data[i]]
            if diffs:
                problems.append(f"first byte difference at +{diffs[0]:x} ({len(diffs)} bytes differ)")
            if not covered:
                problems.append("segment has uncovered bytes")
            ent["relocations"] = len(cand_sites)
            ent["status"] = "VERIFIED" if not problems else "MISMATCH"
            if problems:
                ent["problem"] = "; ".join(problems[:4])
        out.append(ent)
    return out


def code_prefix_problems(img, mod, si, base, binds, seg_base):
    """Problems of a CODE segment's prefix: the bytes before its first public (Watcom puts private initialisers of
    local arrays and switch data there). A reference into the prefix is verified only when every prefix byte equals
    the oracle at the segment's base and every prefix relocation coincides with an oracle relocation to the same
    target (gap_code 2026-10-24: select_level_prg was STRICT while its local initialiser differed)."""
    seg = mod.segments[si]
    first = min((o for _, s, o, _ in mod.publics if s == si), default=seg.size)
    o, b = base
    problems, masked, sites = [], set(), set()
    if bytes(seg.covered[:first]) != b"\x01" * first:
        problems.append("prefix has uncovered bytes")
    for f in (f for f in mod.fixups if f.seg == si and f.off < first):
        if f.self_rel or f.size() != 4:
            problems.append(f"prefix +{f.off:x}: unsupported fixup {f.kind()}")
            continue
        sites.add(f.off)
        masked.update(range(f.off, f.off + 4))
        ofx = img.fixups.get((o, b + f.off))
        if not ofx:
            problems.append(f"prefix +{f.off:x}: candidate relocation, oracle has none")
            continue
        _, tobj, toff = ofx
        addend = f.disp + struct.unpack_from("<i", seg.data, f.off)[0]
        tm = f.target[0] & 3
        taddr = binds.lookup(mod.target_name(f))[0] if tm == 2 else seg_base.get(f.target[1]) if tm == 0 else None
        if taddr is None and tm == 0:
            # own data segment not placed yet: the oracle relocation implies its base; accept only when that whole
            # segment's contents equal the oracle there (same rule as references into own segments)
            tseg = mod.segments[f.target[1]]
            implied = (tobj, toff - addend)
            if tseg.size and tseg.cls.upper() not in ("BSS", "CODE") and \
                    data_covered(tseg) and \
                    img.obj[implied[0]][implied[1]:implied[1] + tseg.size] == bytes(tseg.data):
                taddr = implied
        if taddr is None or (taddr[0], taddr[1] + addend) != (tobj, toff):
            problems.append(f"prefix +{f.off:x}: relocation target not verified (oracle {tobj}:{toff:x})")
    extra = [s - b for s in oracle_sites_in(img, o, b, b + first) if s - b not in sites]
    if extra:
        problems.append("prefix: oracle relocations without candidate relocation")
    orig = img.obj[o][b:b + first]
    diffs = [i for i in range(first) if i not in masked and (i >= len(orig) or orig[i] != seg.data[i])]
    if diffs:
        problems.append(f"prefix: first byte difference at +{diffs[0]:x} ({len(diffs)} bytes differ)")
    return problems, first


_literal_source_cache = {}


def decoded_literals(text):
    """Complete ordinary byte strings from *compiler-preprocessed* C, never a first-NUL scan.

    The deliberately small lexer rejects wide/unknown escapes. Directives (including pragma
    assembly strings) are not C literal objects. Adjacent tokens concatenate before the one
    implicit NUL; explicit NULs and their tails remain part of the object.
    """
    text = re.sub(r"\\\r?\n", "", text)
    text = re.sub(r"^\s*#.*$", "", text, flags=re.M)
    tokens = re.findall(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_]\w*|\S',
                        text, flags=re.S)
    tokens = [t for t in tokens if not t.startswith(("/*", "//"))]
    result, i = [], 0
    escapes = dict(zip("abfnrtv", (7, 8, 12, 10, 13, 9, 11)))
    while i < len(tokens):
        if not tokens[i].startswith('"'):
            if tokens[i] in ("L", "u", "U", "u8") and i + 1 < len(tokens) and tokens[i + 1].startswith('"'):
                raise ValueError("wide literal")
            i += 1
            continue
        data = bytearray()
        while i < len(tokens) and tokens[i].startswith('"'):
            token = tokens[i]
            if not token.endswith('"') or len(token) < 2:
                raise ValueError("incomplete string token")
            s, p = token[1:-1], 0
            while p < len(s):
                c = s[p]; p += 1
                if c != "\\":
                    if ord(c) > 255 or c in "\r\n":
                        raise ValueError("non-byte literal")
                    data.append(ord(c)); continue
                if p == len(s):
                    raise ValueError("incomplete escape")
                c = s[p]; p += 1
                if c in escapes:
                    value = escapes[c]
                elif c in "\\\"'?":
                    value = ord(c)
                elif c in "01234567":
                    digits = c
                    while p < len(s) and len(digits) < 3 and s[p] in "01234567":
                        digits += s[p]; p += 1
                    value = int(digits, 8)
                elif c == "x":
                    digits = ""
                    while p < len(s) and s[p] in "0123456789abcdefABCDEF":
                        digits += s[p]; p += 1
                    if not digits:
                        raise ValueError("empty hex escape")
                    value = int(digits, 16)
                else:
                    raise ValueError("unattested escape")
                if value > 255:
                    raise ValueError("escape outside byte range")
                data.append(value)
            i += 1
        value = bytes(data) + b"\0"
        if value not in result:                 # pinned wc100 exact-string coalescing
            result.append(value)
    return result


def pooled_literals(text, witness, si):
    """Exclude only simple source char-array initializers authenticated in another segment.

    Such an array is an object in _DATA, not a pooled C string (GUSMIDI ConfigFileName).
    No literal is dropped merely because it is missing from CONST or absent in the oracle.
    Unrecognized initializer syntax makes the complete-pool reconciliation fail closed.
    """
    text = re.sub(r"\\\r?\n", "", text)
    text = re.sub(r"^\s*#.*$", "", text, flags=re.M)
    pattern = (r'(?m)^[ \t]*(?:static\s+)?(?:const\s+)?(?:unsigned\s+|signed\s+)?char\s+'
               r'([A-Za-z_]\w*)\s*\[\s*(\d*)\s*\]\s*=\s*'
               r'((?:"(?:\\.|[^"\\])*"\s*)+);')
    def array(m):
        values = decoded_literals(m[3])
        if len(values) != 1:
            raise ValueError("ambiguous array initializer")
        value = values[0]
        length = int(m[2]) if m[2] else len(value)
        if length < len(value):
            raise ValueError("truncated char array")
        definitions = [(s, off) for name, s, off, _ in witness.publics if name == "_" + m[1]]
        if len(definitions) != 1:
            raise ValueError("array has no unique compiler object")
        s, off = definitions[0]
        seg = witness.segments[s]
        if s == si or seg.cls.upper() != "DATA" or not 0 <= off <= seg.size - length or \
                bytes(seg.covered[off:off + length]) != b"\1" * length or \
                bytes(seg.data[off:off + length]) != value + b"\0" * (length - len(value)):
            raise ValueError("named array is not authenticated outside CONST")
        return "\n" * m[0].count("\n")
    return decoded_literals(re.sub(pattern, array, text))


def literal_schema(mod, si):
    """Authenticate a complete pool with current registered source and the pinned wc100 compiler.

    A separate -p pass supplies active full literal tokens, and an ordinary full-unit compile
    authenticates their order/length against actual OMF. The candidate must have that module's
    structure and exact non-CONST bytes; incoming CONST fixups are checked separately, not used
    to locate the pool. Unregistered/changed-source objects retain the old whole-segment rule.
    No oracle bytes, incoming oracle references, padding values or binding enter this schema.
    """
    seg = mod.segments[si]
    if seg.name != "CONST" or seg.cls.upper() != "DATA" or not seg.size:
        return None
    from common import ROOT
    units = load_json(CONFIG / "units.json")["units"]
    stem = mod.name.replace("\\", "/").rsplit("/", 1)[-1].lower() if mod.name else ""
    candidates = [u for u in units.values() if u.get("kind", "c") == "c" and
                  Path(u["source"]).name.lower() == stem]
    if len(candidates) != 1:
        return None
    ent = candidates[0]
    prof = wcc.profile(ent["profile"])
    flags = list(ent.get("flags_override", prof["flags"])) + ent.get("extra_flags", [])
    if prof["install"] != "wc100" or not any(f.startswith("-o") and "t" in f for f in flags) or "-zc" in flags:
        return None
    src = ROOT / ent["source"]
    include = [ROOT / p for p in ent.get("include", [])] + [src.parent]
    inputs = sorted({p for d in include + [src.parent] for p in d.iterdir()
                     if p.is_file() and p.suffix.lower() in (".c", ".h", ".inc")})
    key = (str(src), tuple(flags), prof["install"], tuple(str(d.resolve()) for d in include),
           tuple((str(p), hashlib.sha256(p.read_bytes()).digest()) for p in inputs),
           hashlib.sha256((CONFIG / "toolchain.json").read_bytes()).digest())
    if key not in _literal_source_cache:
        tmpdir = BUILD / "tmp"
        tmpdir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="lit", dir=tmpdir) as td:
            pp, obj = Path(td) / "pp.obj", Path(td) / "src.obj"
            # Both invocations use the pinned, isolated wrapper; -p writes active C to -fo.
            rc, _log = wcc.compile_c(src, pp, flags + ["-p"], prof["install"], include)
            if rc:
                return None
            active_source = pp.read_text(encoding="latin1")
            rc, _log = wcc.compile_c(src, obj, flags, prof["install"], include)
            if rc:
                return None
            witnesses = omf.load(obj)
            if len(witnesses) != 1:
                return None
            witness = witnesses[0]
        target = next((i for i, s in enumerate(witness.segments) if s and s.name == "CONST"), None)
        strings = pooled_literals(active_source, witness, target)
        objects, end = [], 0
        for value in strings:
            start = (end + 3) & ~3
            objects.append((start, value))
            end = start + len(value)
        if target is None or not objects or end != witness.segments[target].size or any(
                s == target for _, s, _, _ in witness.publics) or any(f.seg == target for f in witness.fixups):
            return None
        ws = witness.segments[target]
        starts = {start for start, _ in objects}
        refs = {f.disp + struct.unpack_from("<i", witness.segments[f.seg].data, f.off)[0]
                for f in witness.fixups if f.size() == 4 and (f.target[0] & 3) == 0 and f.target[1] == target}
        if refs != starts or any(bytes(ws.data[start:start + len(value)]) != value or
                                bytes(ws.covered[start:start + len(value)]) != b"\1" * len(value)
                                for start, value in objects):
            return None
        _literal_source_cache[key] = (witness, target, tuple(objects))
    witness, target, objects = _literal_source_cache[key]
    if target != si or len(mod.segments) != len(witness.segments):
        return None
    # Authentication only; complete literal bytes are checked in literal_pool_proof. There is
    # no padding mask in the matcher and no change to the function's byte/fixup comparison.
    for left, right in zip(mod.segments, witness.segments):
        if left is None or right is None:
            if left is not right:
                return None
            continue
        if (left.name, left.cls, left.align, left.combine, left.size, left.use32, left.frame, left.covered) != \
                (right.name, right.cls, right.align, right.combine, right.size, right.use32, right.frame, right.covered):
            return None
        if left is not seg and left.data != right.data:
            return None
    if any(getattr(mod, name) != getattr(witness, name) for name in
           ("lnames", "groups", "externs", "publics", "comdefs", "chunks", "dialect", "easy", "unsupported")):
        return None
    def other_fixups(m):
        return [vars(f) for f in m.fixups if not ((f.target[0] & 3) == 0 and f.target[1] == si)]
    if other_fixups(mod) != other_fixups(witness):
        return None
    return objects


def literal_pool_proof(img, mod, si, objects, binds):
    """Full literal-object contents and independent addresses, NOT segment/padding/exe equality.

    Only a complete authenticated source schema may call this. All objects at their compiled
    offsets must match at one independent physical-data base. Public anchors are mandatory
    when present, otherwise the full-object conjunction must have one unique placement.
    Incoming references and padding never select a base. Segment reports remain untouched.
    """
    seg = mod.segments[si]
    fail = lambda reason: {"problem": reason}
    if seg.name != "CONST" or seg.cls.upper() != "DATA" or not objects:
        return fail("not a pure literal pool")
    if any(f.seg == si for f in mod.fixups):
        return fail("pool has outgoing fixups")
    end, starts = 0, set()
    for start, value in objects:
        if not isinstance(value, bytes) or not value or value[-1] != 0 or start != ((end + 3) & ~3):
            return fail("source object schema/ordering")
        end = start + len(value)
        starts.add(start)
        if end > seg.size or bytes(seg.covered[start:end]) != b"\1" * len(value):
            return fail("source object extent/coverage")
        if bytes(seg.data[start:end]) != value:
            return fail("source literal bytes differ")
    if end != seg.size:
        return fail("pool extent differs from complete schema")
    pubs = [(n, off) for n, s, off, _ in mod.publics if s == si]
    if any(off not in starts for _, off in pubs):
        return fail("public outside a source object start")
    anchors = [binds.lookup(n)[0] for n, _ in pubs]
    if any(a is None for a in anchors):
        return fail("unbound independent literal anchor")
    bases = {(a[0], a[1] - off) for a, (_, off) in zip(anchors, pubs)}
    if len(bases) > 1:
        return fail("conflicting independent literal anchors")
    # LE logical page bounds include zero-fill. Use only bytes physically in the file.
    physical = {}
    for o in img.le.objects:
        if o.is_code:
            continue
        physical[o.index] = min(o.vsize, max((k * img.le.hdr["page_size"] +
            min(img.le.page_file_range(o.page_index + k)[1],
                max(0, len(img.le.file) - img.le.page_file_range(o.page_index + k)[0]))
            for k in range(o.page_count)), default=0))
    if not bases:
        for obj, limit in physical.items():
            possible = None
            data = img.obj[obj][:limit]
            for start, value in objects:
                found, at = set(), data.find(value)
                while at != -1:
                    base = at - start
                    if 0 <= base <= limit - seg.size:
                        found.add(base)
                    at = data.find(value, at + 1)
                possible = found if possible is None else possible & found
                if not possible:
                    break
            bases.update((obj, base) for base in possible or ())
        if len(bases) != 1:
            return fail("literal placement is absent or ambiguous")
    obj, base = next(iter(bases))
    if obj not in physical or not 0 <= base <= physical[obj] - seg.size or base + seg.size > 0x100000000:
        return fail("literal extent outside physical data")
    if any(img.obj[obj][base + start:base + start + len(value)] != value for start, value in objects):
        return fail("oracle literal bytes differ at independent base")
    if oracle_sites_in(img, obj, base, base + seg.size):
        return fail("oracle relocation inside literal pool")
    return {"base": (obj, base), "objects": {start: len(value) for start, value in objects}}


def literal_reference(proof, f, addend, ofx):
    """Check one absolute reference against a proof independent of this reference."""
    if f.self_rel or f.kind() not in ("off32", "off32l") or f.size() != 4 or ofx[0] != 7:
        return "expected absolute off32 literal relocation"
    if addend not in proof["objects"]:
        return "literal reference is not an object start"
    obj, base = proof["base"]
    target = base + addend
    if not 0 <= target < 0x100000000 or (obj, target) != ofx[1:]:
        return "literal reference disagrees with independent address"
    return None


def literal_proofs(img, mod, binds):
    """No cross-module/ordinal cache: recheck current objects and oracle for every verification."""
    out = {}
    for si, seg in enumerate(mod.segments):
        if not seg or seg.name != "CONST" or not seg.size:
            continue
        try:
            objects = literal_schema(mod, si)
        except (ValueError, OSError, IndexError, struct.error):
            objects = None
        if objects:
            proof = literal_pool_proof(img, mod, si, objects, binds)
            if "problem" not in proof:
                out[si] = proof
    return out



def verify_object(img, mod, only=None, seg_report=None):
    binds = Bindings(img)
    code_si = [i for i, s in enumerate(mod.segments) if s and s.cls.upper() == "CODE"]
    results = []
    seg_base = {}          # segment index -> oracle (obj, base) inferred or placed
    seg_votes = {}
    # Only reported (non-debug) BSS contributions are eligible. Keep these bases local to
    # absolute segment references; prefix, data-initialiser and named-target rules are separate.
    object_proofs = literal_proofs(img, mod, binds)
    bss_bases = {}
    for idx, segment in enumerate(mod.segments):
        if segment and segment.size and segment.cls.upper() == "BSS" and not segment.name.startswith("$$"):
            layout = bss_layout(img, mod, idx, binds)
            if layout["status"] == "VERIFIED":
                bss_bases[idx] = parse_addr(layout["oracle"])

    def prefix_unverified(si_, base_, addend_):
        """First problem of the CODE prefix that a reference at addend_ points into, else None."""
        problems_, first_ = code_prefix_problems(img, mod, si_, base_, binds, seg_base)
        return problems_[0] if addend_ < first_ and problems_ else None

    def segment_contents_ok(si_, base_):
        s_ = mod.segments[si_]
        return (s_.size > 0 and s_.cls.upper() != "BSS" and data_covered(s_) and
                img.obj[base_[0]][base_[1]:base_[1] + s_.size] == bytes(s_.data))
    # Prepass (2026-11-26, gamemerge): an own initialised data segment referenced from several bound functions may
    # receive conflicting implied bases when some referencing function is still NEAR (its reference can land on an
    # unrelated oracle fixup). Placement must not depend on which function is examined first, so when the implied
    # bases disagree, the unique base whose complete segment contents equal the oracle is preset. Every reference is
    # still checked against that base below; references implying another base remain problems.
    implied = {}
    for si in code_si:
        for o, n in sorted((o, n) for n, s, o, _ in mod.publics if s == si):
            place, _src = binds.lookup(n)
            if not place:
                continue
            for f in mod.fixups:
                if f.seg != si or f.self_rel or f.size() != 4 or (f.target[0] & 3) != 0 or f.off < o:
                    continue
                tseg = f.target[1]
                ts = mod.segments[tseg]
                if not ts or ts.cls.upper() in ("CODE", "BSS"):
                    continue
                ofx = img.fixups.get((place[0], place[1] + f.off - o))
                if not ofx:
                    continue
                field = struct.unpack_from("<i", mod.segments[si].data, f.off)[0]
                implied.setdefault(tseg, set()).add((ofx[1], ofx[2] - f.disp - field))
    for tseg, bases in implied.items():
        if len(bases) > 1:
            ok = [b for b in bases if segment_contents_ok(tseg, b)]
            if len(ok) == 1:
                seg_base[tseg] = ok[0]

    for si in code_si:
        seg = mod.segments[si]
        pubs = sorted((o, n) for n, s, o, _ in mod.publics if s == si)
        # segment base from bound publics (all must agree)
        for o, n in pubs:
            a, _src = binds.lookup(n)
            if a:
                seg_votes.setdefault(si, set()).add((a[0], a[1] - o))
        if len(seg_votes.get(si, ())) == 1:
            seg_base[si] = next(iter(seg_votes[si]))
        tails = [jump_table_tail(mod, si, seg, pubs, k) for k in range(len(pubs))]
        for k, (o, n) in enumerate(pubs):
            name = demangle(n)
            if only and name not in only and n not in only:
                continue
            end = pubs[k + 1][0] if k + 1 < len(pubs) else seg.size
            # Jump-table attribution (2026-11-27): Watcom 9.5 emits a function's switch tables (and the alignment
            # padding after them) just before its entry label, i.e. inside the previous public's span. Such a
            # trailing table is verified as part of the function that owns it; this function's own extent ends
            # at the table start, which counts as a boundary only when the oracle has the same relocated table.
            o_pub, end_pub = o, end
            own_tail = tails[k]
            prev_tail = tails[k - 1] if k > 0 else None
            if prev_tail:
                o = prev_tail[0]
            if own_tail:
                end = own_tail[0]
            res = {"function": name, "symbol": n, "segment": seg.name, "seg_offset": o_pub, "size": end - o,
                   "status": None, "problems": [], "unverified": [], "references": []}
            if o != o_pub:
                res["leading_table"] = o_pub - o
            if own_tail:
                res["trailing_table_of_next"] = end_pub - end
            results.append(res)
            place, _ = binds.lookup(n)
            if not place:
                res["status"] = "UNPLACED"
                res["problems"].append("no binding in config/symbols.json")
                continue
            votes = seg_votes.get(si, set())
            res["unit_text"] = ("contiguous" if len(votes) == 1 else
                                f"CONFLICT: publics of {seg.name} imply bases " +
                                ", ".join(f"{a}:{b:05x}" for a, b in sorted(votes)))
            pobj, paddr = place
            # this function's own placement fixes its segment's base for its own intra-segment references
            seg_base[si] = (pobj, paddr - o_pub)
            res["oracle"] = f"{pobj}:{paddr:05x}"
            paddr -= o_pub - o                      # oracle address of the verified extent's first byte
            cand = bytes(seg.data[o:end])
            orig = img.obj[pobj][paddr:paddr + len(cand)]
            if bytes(seg.covered[o:end]) != b"\x01" * len(cand):
                res["problems"].append("candidate segment has uncovered (undefined) bytes in extent")
            fx = [f for f in mod.fixups if f.seg == si and o <= f.off < end]
            masked = set()
            cand_abs_sites = set()
            for f in fx:
                rel = f.off - o
                size = f.size()
                for q in range(size):
                    masked.add(rel + q)
                field = struct.unpack_from("<i", seg.data, f.off)[0] if size == 4 else 0
                tname = mod.target_name(f)
                tm = f.target[0] & 3
                taddr, tsrc = None, None
                if tm == 2:
                    taddr, tsrc = binds.lookup(tname)
                    if not taddr:
                        # a public of this object?
                        for n2, s2, o2, _ in mod.publics:
                            if n2 == tname and s2 in seg_base:
                                taddr, tsrc = (seg_base[s2][0], seg_base[s2][1] + o2), "same-object"
                elif tm == 0:
                    tseg = f.target[1]
                    if tseg in seg_base:
                        taddr, tsrc = seg_base[tseg], "segment"
                ref = {"site": rel, "kind": f.kind(), "self_rel": f.self_rel, "target": tname,
                       "disp": f.disp, "field": field}
                if f.self_rel:
                    if size != 4:
                        res["problems"].append(f"+{rel:x}: unsupported self-relative size {size}")
                        continue
                    if (pobj, paddr + rel) in img.fixups:
                        res["problems"].append(f"+{rel:x}: oracle has an absolute fixup at a rel32 field")
                    otgt = paddr + rel + 4 + struct.unpack_from("<i", img.obj[pobj], paddr + rel)[0]
                    ref["oracle_target"] = f"1:{otgt:05x}"
                    # Watcom stores rel32 fields as 0 with no displacement; anything else is reported.
                    if field not in (0,):
                        res["problems"].append(f"+{rel:x}: unexpected rel32 field contents {field}")
                    if taddr is None:
                        res["unverified"].append(f"+{rel:x} call/jmp -> {tname} (unbound; oracle 1:{otgt:05x})")
                    elif taddr != (1, otgt - f.disp):
                        res["problems"].append(f"+{rel:x}: rel32 -> {tname} bound {taddr[0]}:{taddr[1]:05x}, "
                                               f"oracle 1:{otgt:05x}")
                    else:
                        ref["verified_by"] = tsrc
                else:
                    if size != 4:
                        res["problems"].append(f"+{rel:x}: unsupported fixup location {f.kind()}")
                        continue
                    cand_abs_sites.add(rel)
                    ofx = img.fixups.get((pobj, paddr + rel))
                    if not ofx:
                        res["problems"].append(f"+{rel:x}: candidate off32 fixup, oracle has none")
                        continue
                    _, tobj, toff = ofx
                    ref["oracle_target"] = f"{tobj}:{toff & 0xFFFFFFFF:x}"
                    addend = f.disp + field
                    if tm == 0 and f.target[1] in bss_bases:
                        tseg = f.target[1]
                        taddr, tsrc = bss_bases[tseg], "BSS layout"
                        if not 0 <= addend < mod.segments[tseg].size:
                            res["problems"].append(f"+{rel:x}: {tname} offset {addend:#x} outside segment")
                            res["references"].append(ref)
                            continue
                        if f.kind() not in ("off32", "off32l") or ofx[0] != 7:   # LE 7 = offset32
                            res["problems"].append(f"+{rel:x}: expected an absolute off32 BSS relocation")
                            res["references"].append(ref)
                            continue
                    if tm == 0 and taddr is None:
                        tseg = f.target[1]
                        cseg = mod.segments[tseg]
                        base = (tobj, toff - addend)
                        if tseg in seg_base and seg_base[tseg] != base:
                            res["problems"].append(f"+{rel:x}: segment {cseg.name} reference disagrees")
                            continue
                        seg_base[tseg] = base
                        ok = cseg.size > 0 and cseg.cls.upper() != "BSS" and \
                            data_covered(cseg) and \
                            img.obj[tobj][base[1]:base[1] + cseg.size] == bytes(cseg.data)
                        if ok:
                            ref["verified_by"] = f"segment {cseg.name} contents ({cseg.size} bytes) equal oracle"
                        else:
                            res["unverified"].append(f"+{rel:x} -> segment {cseg.name}+{addend:x} "
                                                     f"(oracle {tobj}:{toff:x}; contents not verified)")
                        res["references"].append(ref)
                        continue
                    if taddr is None:
                        res["unverified"].append(f"+{rel:x} -> {tname}+{addend:x} (unbound; oracle {tobj}:{toff:x})")
                    elif (taddr[0], taddr[1] + addend) != (tobj, toff):
                        res["problems"].append(f"+{rel:x}: off32 -> {tname}+{addend:x} = {taddr[0]}:"
                                               f"{taddr[1] + addend:x}, oracle {tobj}:{toff:x}")
                    elif tsrc == "segment" and mod.segments[f.target[1]].cls.upper() != "CODE" and \
                            not segment_contents_ok(f.target[1], taddr):
                        # the segment's placement was inferred earlier, but its bytes do not equal the oracle: a
                        # reference into it is not verified (placement alone is not content; worker sfin_action)
                        res["unverified"].append(f"+{rel:x} -> segment {mod.segments[f.target[1]].name}+{addend:x} "
                                                 f"(oracle {tobj}:{toff:x}; contents not verified)")
                    elif tsrc == "segment" and mod.segments[f.target[1]].cls.upper() == "CODE" and \
                            prefix_unverified(f.target[1], taddr, addend):
                        # a reference into the CODE prefix (private initialisers) needs the prefix contents too
                        res["unverified"].append(f"+{rel:x} -> {mod.segments[f.target[1]].name} prefix+{addend:x} "
                                                 f"(oracle {tobj}:{toff:x}; "
                                                 f"{prefix_unverified(f.target[1], taddr, addend)})")
                    else:
                        ref["verified_by"] = tsrc
                res["references"].append(ref)
            # Refine only anonymous literal-reference obligations after the stock checks.
            # Leave seg_base, segment_report, function bytes, sites and extents untouched.
            for f in fx:
                if (f.target[0] & 3) != 0 or f.target[1] not in object_proofs:
                    continue
                rel = f.off - o
                ofx = img.fixups.get((pobj, paddr + rel))
                if ofx is None:
                    continue
                addend = f.disp + (struct.unpack_from("<i", seg.data, f.off)[0] if f.size() == 4 else 0)
                proof = object_proofs[f.target[1]]
                problem = literal_reference(proof, f, addend, ofx)
                if problem:
                    res["problems"].append(f"+{rel:x}: {problem}")
                    continue
                pending = (f"+{rel:x} -> segment {mod.segments[f.target[1]].name}+{addend:x} "
                           f"(oracle {ofx[1]}:{ofx[2]:x}; contents not verified)")
                res["unverified"] = [u for u in res["unverified"] if u != pending]
                for ref in res["references"]:
                    if ref["site"] == rel:
                        ref["verified_by"] = "literal object (independent address + full bytes)"
                        ref["literal_size"] = proof["objects"][addend]
                        ref["literal_base"] = f"{proof['base'][0]}:{proof['base'][1]:05x}"
            orig_sites = {s - paddr for s in oracle_sites_in(img, pobj, paddr, paddr + len(cand))}
            extra = sorted(orig_sites - cand_abs_sites)
            if extra:
                res["problems"].append("oracle fixups without candidate fixup at +" + ",".join(f"{x:x}" for x in extra))
            diffs = [i for i in range(len(cand)) if i not in masked and (i >= len(orig) or cand[i] != orig[i])]
            res["byte_diffs"] = len(diffs)
            if diffs:
                res["first_diff"] = diffs[0]
                # align to an instruction start in the candidate stream
                ins_start = 0
                for ins in MD.disasm(cand, 0):
                    if ins.address > diffs[0]:
                        break
                    ins_start = ins.address
                res["diff_view"] = side_by_side(cand, img.obj[pobj][paddr:paddr + len(cand) + 32], ins_start, paddr)
            # Extent end must be an independently known boundary, or a shorter candidate could pass as a prefix
            # (game worker 2026-11-26: a truncated ispecial was reported STRICT). Accepted: the next candidate
            # public bound exactly there, a bound symbol or oracle function start there (tools/funcmap.py), or the
            # end of the oracle object.
            oend = paddr + len(cand)
            nxt_bound = binds.lookup(pubs[k + 1][1])[0] if k + 1 < len(pubs) else None
            object_end_ok = k + 1 >= len(pubs) and end == seg.size and \
                object_end_confirmed(img, pobj, oend, cand, binds)
            table_end_ok = bool(own_tail) and nxt_bound is not None and \
                oracle_table_confirmed(img, pobj, oend, own_tail, end, end_pub, nxt_bound,
                                       (pubs[k + 2][0] if k + 2 < len(pubs) else seg.size) - end_pub)
            # a table-shortened extent ends only by the oracle's table confirmation: a funcmap "start" there may be
            # the table itself (code-referenced data), so the generic boundary sources do not apply to it
            generic_ok = nxt_bound == (pobj, oend) or img.is_boundary(pobj, oend, binds) or object_end_ok
            if not (table_end_ok if own_tail else generic_ok):
                res["unverified"].append(f"extent end {pobj}:{oend:05x} is not a confirmed function boundary")
            if diffs or res["problems"]:
                res["status"] = "NEAR_MATCH"
            elif res["unverified"]:
                res["status"] = "CODE_BYTES_MATCH"
            else:
                res["status"] = "STRICT"
            res["verified_bytes"] = len(cand) if res["status"] == "STRICT" else 0
    if seg_report is not None:
        seg_report.extend(segment_report(img, mod, seg_base, binds))
    return results


def report(results, stream=sys.stdout):
    units = sorted({r["unit_text"] for r in results if r.get("unit_text")})
    for u in units:
        print(f"# object _TEXT layout: {u}", file=stream)
    for r in results:
        loc = r.get("oracle", "?")
        print(f"{r['status']:16s} {r['function']:28s} {loc:9s} size {r['size']:4d}"
              + (f"  byte diffs {r['byte_diffs']}" if r.get("byte_diffs") else ""), file=stream)
        for p in r["problems"]:
            print(f"    problem: {p}", file=stream)
        for u in r["unverified"]:
            print(f"    unverified: {u}", file=stream)
        if r.get("diff_view"):
            print(f"    first difference at +{r['first_diff']:x} (candidate | oracle):", file=stream)
            for ln in r["diff_view"]:
                print(ln, file=stream)


def main(argv):
    argv = list(argv[1:])
    opts = {}
    for k in ("--oracle", "--profile", "--install", "--obj", "--json", "--symbols"):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            del argv[i:i + 2]
    img = Image(opts.get("--oracle"))
    Bindings.extra = opts.get("--symbols")
    if "--obj" in opts:
        obj = opts["--obj"]
        only = argv
    else:
        src_i = next(i for i, a in enumerate(argv) if not a.startswith("-"))
        src = Path(argv[src_i])
        only = argv[:src_i] + argv[src_i + 1:]
        include = [a[3:] for a in only if a.startswith("-i=")]
        flags = [a for a in only if a.startswith("-") and not a.startswith("-i=")]
        only = [a for a in only if not a.startswith("-")]
        if "--install" in opts:
            inst = opts["--install"]
        else:
            prof = wcc.profile(opts.get("--profile", "game"))
            inst, flags = prof["install"], list(prof["flags"]) + flags
        out = BUILD / "match" / f"{src.stem}.{os.getpid()}.obj"
        out.parent.mkdir(parents=True, exist_ok=True)
        rc, text = wcc.compile_c(src.resolve(), out, flags, inst, include + [str(src.resolve().parent)])
        if rc:
            print(text)
            return 2
        print(f"# compiled {src} with {inst} {' '.join(flags)}")
        obj = out
    mods = omf.load(obj)
    if "--obj" not in opts:
        Path(obj).unlink()
    results = []
    segs = []
    for m in mods:
        results += verify_object(img, m, set(only) if only else None, segs)
    report(results)
    for g in segs:
        print(f"# data segment {g['segment']:7s} {g['size']:5d} bytes: {g['status']}"
              + (f" at {g['oracle']}" if g.get("oracle") else "")
              + (f" ({g['placement_votes']} anchored data relocation votes)" if "placement_votes" in g else "")
              + (f" ({g['problem']})" if g.get("problem") else ""))
    strict = [r for r in results if r["status"] == "STRICT"]
    print(f"# STRICT {len(strict)}/{len(results)} functions, {sum(r['verified_bytes'] for r in strict)} bytes")
    if "--json" in opts:
        dump_json(opts["--json"], results)
    return 0 if len(strict) == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
