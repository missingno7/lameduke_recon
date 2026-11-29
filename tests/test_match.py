"""Positive and negative controls for tools/match.py on the LE oracle.

Control object: Ken's Aug-94 BUIL0801/ENGINE.OBJ (external reference). Its functions ksqrt/krand/getcrc are
byte-identical to the target. Bindings come from an overlay written into a temporary file.
Each negative control mutates one property and must never yield STRICT/CODE_BYTES_MATCH.
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import match  # noqa: E402
import omf  # noqa: E402
from image import Image  # noqa: E402

OBJ = ROOT / "external/x/kenbuild-20241213/kenbuild-related-archives-20241213/BUIL0801/ENGINE.OBJ"
FUNCS = {"ksqrt": "1:3bb6c", "krand": "1:45647", "getcrc": "1:4965b"}
DATA = {"sqrtable": "2:100e90", "randomseed": "2:1bce1c", "crctable": "2:1be6d4"}


@unittest.skipUnless(OBJ.exists() and (ROOT / "assets/D3D.EXE").exists(), "needs external/ and assets/")
class MatchControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.img = Image()
        cls.mod = omf.load(OBJ)[0]

    def run_with(self, funcs, data, mod=None, only=("ksqrt", "krand", "getcrc")):
        ov = {"d3d": {"functions": {k: {"addr": v} for k, v in funcs.items()},
                      "data": {k: {"addr": v} for k, v in data.items()}}}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(ov, f)
        match.Bindings.extra = f.name
        match.Bindings.registries = []          # isolate the controls from the canonical registries
        match.Bindings._cache.clear()
        try:
            res = match.verify_object(self.img, mod or self.mod, set(only))
        finally:
            match.Bindings.extra = None
            match.Bindings.registries = None
            match.Bindings._cache.clear()
            Path(f.name).unlink()
        return {r["function"]: r for r in res}

    def test_positive_strict(self):
        r = self.run_with(FUNCS, DATA)
        for n in FUNCS:
            self.assertEqual(r[n]["status"], "STRICT", r[n])

    def test_unbound_data_is_not_strict(self):
        r = self.run_with(FUNCS, {})
        self.assertEqual(r["ksqrt"]["status"], "CODE_BYTES_MATCH")

    def test_wrong_function_address(self):
        r = self.run_with({**FUNCS, "ksqrt": "1:3bb6d"}, DATA)
        self.assertEqual(r["ksqrt"]["status"], "NEAR_MATCH")

    def test_wrong_global_binding(self):
        r = self.run_with(FUNCS, {**DATA, "randomseed": "2:1bce20"})
        self.assertEqual(r["krand"]["status"], "NEAR_MATCH")

    def test_wrong_instruction_byte(self):
        mod = copy.deepcopy(self.mod)
        pubs = {n: o for n, s, o, _ in mod.publics}
        off = pubs["krand_"] + 1                  # inside the function, not a fixup field? check below
        fixed = {f.off + k for f in mod.fixups if f.seg == 1 for k in range(f.size())}
        while off in fixed:
            off += 1
        mod.segments[1].data[off] ^= 0x01
        r = self.run_with(FUNCS, DATA, mod)
        self.assertEqual(r["krand"]["status"], "NEAR_MATCH")

    def test_missing_relocation(self):
        mod = copy.deepcopy(self.mod)
        pubs = {n: o for n, s, o, _ in mod.publics}
        start = pubs["krand_"]
        victim = next(f for f in mod.fixups if f.seg == 1 and start <= f.off < start + 32 and not f.self_rel)
        mod.fixups.remove(victim)
        r = self.run_with(FUNCS, DATA, mod)
        self.assertEqual(r["krand"]["status"], "NEAR_MATCH")

    def test_wrong_relocation_target(self):
        mod = copy.deepcopy(self.mod)
        pubs = {n: o for n, s, o, _ in mod.publics}
        start = pubs["krand_"]
        for f in mod.fixups:
            if f.seg == 1 and start <= f.off < start + 32 and not f.self_rel:
                f.disp += 4
                break
        r = self.run_with(FUNCS, DATA, mod)
        self.assertEqual(r["krand"]["status"], "NEAR_MATCH")

    def test_wrong_boundary(self):
        # ksqrt extent grown by moving the next public: extra bytes must be compared and fail or extend into a
        # region whose fixups/bytes differ
        mod = copy.deepcopy(self.mod)
        pubs = sorted((o, n) for n, s, o, _ in mod.publics if s == 1)
        i = next(k for k, (o, n) in enumerate(pubs) if n == "ksqrt_")
        nxt = pubs[i + 1][1]
        mod.publics = [p for p in mod.publics if p[0] != nxt]
        r = self.run_with(FUNCS, DATA, mod, only=("ksqrt",))
        self.assertNotIn(r["ksqrt"]["status"], ("STRICT", "CODE_BYTES_MATCH"))

    def test_truncated_candidate(self):
        # a candidate whose public extent ends early (prefix of the real function) must not be STRICT
        mod = copy.deepcopy(self.mod)
        pubs = {n: o for n, s, o, _ in mod.publics}
        mod.publics.append(("fake_cut_", 1, pubs["krand_"] + 0x10, False))
        r = self.run_with(FUNCS, DATA, mod, only=("krand",))
        self.assertNotEqual(r["krand"]["status"], "STRICT")

    def test_data_hole_model(self):
        # holes in DATA segments are linker zero fill; holes in CODE are never accepted
        seg = omf.Segment("CONST", "DATA", 5, 2, 4, True, None, bytearray(b"ab\x00\x00"), bytearray(b"\x01\x01\x00\x00"))
        self.assertTrue(match.data_covered(seg))
        self.assertEqual(bytes(seg.data[2:]), b"\x00\x00")       # a hole compares as zero against the oracle
        code = omf.Segment("_TEXT", "CODE", 1, 2, 4, True, None, bytearray(4), bytearray(b"\x01\x01\x00\x00"))
        self.assertFalse(match.data_covered(code))


DPMI = ROOT / "build/verify/ass_dpmi.obj"      # fresh build of src/audiolib/dpmi.c by tools/verify.py


@unittest.skipUnless(DPMI.exists() and (ROOT / "assets/D3D.EXE").exists(), "needs a built ass_dpmi.obj and assets/")
class ObjectEndControls(unittest.TestCase):
    """DPMI_UnlockMemory is the last public of DPMI.C's _TEXT (1:5eb24, 86 bytes); the oracle has two zero
    padding bytes and then the next module at the 4-aligned 1:5eb7c."""

    @classmethod
    def setUpClass(cls):
        cls.img = Image()
        cls.mod = omf.load(DPMI)[0]

    def ext_unverified(self, mod):
        match.Bindings._cache.clear()
        r = {x["function"]: x for x in match.verify_object(self.img, mod, {"DPMI_UnlockMemory"})}["DPMI_UnlockMemory"]
        return r, [u for u in r["unverified"] if u.startswith("extent end")]

    def test_object_end_positive(self):
        r, ext = self.ext_unverified(self.mod)
        self.assertEqual(ext, [])
        self.assertEqual(r["status"], "STRICT", r)

    def test_object_end_truncated(self):
        # candidate segment cut by two bytes: the gap now holds real code bytes and must not be accepted
        mod = copy.deepcopy(self.mod)
        seg = mod.segments[1]
        seg.size -= 2
        del seg.data[-2:], seg.covered[-2:]
        r, ext = self.ext_unverified(mod)
        self.assertNotEqual(r["status"], "STRICT")
        self.assertTrue(ext, r)

    def test_object_end_helper(self):
        cand = bytes(self.img.obj[1][0x5eb24:0x5eb7a])
        self.assertTrue(match.object_end_confirmed(self.img, 1, 0x5eb7a, cand))
        # absorbing one padding byte (candidate ending in 00) is refused
        self.assertFalse(match.object_end_confirmed(self.img, 1, 0x5eb7b, cand + b"\x00"))
        # an end inside the function, followed by non-zero bytes, is refused
        self.assertFalse(match.object_end_confirmed(self.img, 1, 0x5eb70, cand[:-10]))


GAME = ROOT / "build/verify/game_game.obj"


@unittest.skipUnless(GAME.exists() and (ROOT / "assets/D3D.EXE").exists(), "needs a built game_game.obj and assets/")
class JumpTableControls(unittest.TestCase):
    """draw_water_distortion (1:03f50) ends with displayrooms' two switch tables plus alignment padding; its own
    code ends at the table start and the tables are verified with displayrooms."""

    @classmethod
    def setUpClass(cls):
        cls.img = Image()
        cls.mod = omf.load(GAME)[0]

    def results(self, mod, moved=None):
        match.Bindings._cache.clear()
        if moved:          # a modified copy of the canonical registry (overlays may not contradict it)
            sym = json.load(open(ROOT / "config/symbols.json", encoding="utf-8"))
            for name, addr in moved.items():
                sym["d3d"]["functions"][name]["addr"] = addr
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(sym, f)
            match.Bindings.registries = [Path(f.name), ROOT / "config/library_symbols.json"]
        try:
            return {r["function"]: r for r in match.verify_object(self.img, mod, {"draw_water_distortion",
                                                                                 "displayrooms"})}
        finally:
            match.Bindings.registries = None
            match.Bindings._cache.clear()

    def test_table_attribution_positive(self):
        r = self.results(self.mod)
        w = r["draw_water_distortion"]
        self.assertEqual(w["status"], "STRICT", w)
        self.assertGreater(w["trailing_table_of_next"], 8)
        self.assertEqual(r["displayrooms"]["leading_table"], w["trailing_table_of_next"])

    def test_table_not_attributed_without_entries(self):
        # remove the table relocations: no run of fixups -> the span is not shortened and cannot verify
        mod = copy.deepcopy(self.mod)
        pubs = {n: (s, o) for n, s, o, _ in mod.publics}
        s, o = pubs["displayrooms_"]
        mod.fixups = [f for f in mod.fixups if not (f.seg == s and o - 0x50 <= f.off < o)]
        r = self.results(mod)
        self.assertNotIn("trailing_table_of_next", r["draw_water_distortion"])
        self.assertNotEqual(r["draw_water_distortion"]["status"], "STRICT")

    def test_table_end_needs_oracle_boundary(self):
        # binding displayrooms elsewhere breaks the oracle confirmation of the table boundary
        r = self.results(self.mod, {"displayrooms": "1:04060"})
        self.assertNotEqual(r["draw_water_distortion"]["status"], "STRICT")


ENGINE = ROOT / "build/verify/engine.obj"
PITCH = ROOT / "build/verify/ass_pitch.obj"


@unittest.skipUnless(ENGINE.exists() and (ROOT / "assets/D3D.EXE").exists(), "needs a built ENGINE and assets/")
class BssReferenceControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.img = Image()
        cls.mod = omf.load(ENGINE)[0]
        cls.si = next(i for i, seg in enumerate(cls.mod.segments) if seg and seg.name == "_BSS")

    def check_function(self, mod, name="setvesamode"):
        segments = []
        r, = match.verify_object(self.img, mod, {name}, segments)
        layout, = [s for s in segments if s["segment"] == "_BSS"]
        refs = [ref for ref in r["references"] if ref["target"] == "seg:_BSS"]
        return r, layout, refs

    def test_rmi_addresses(self):
        r, layout, refs = self.check_function(self.mod)
        self.assertEqual((layout["status"], layout["oracle"], layout["size"]), ("VERIFIED", "2:b1e00", 1097937))
        self.assertEqual((r["status"], r["verified_bytes"]), ("STRICT", 292))
        sites = {0x43: 0, 0x63: 0x22, 0x6e: 0, 0x74: 0x1c, 0x79: 0x18, 0x7f: 0, 0x99: 0, 0xb9: 0x1c}
        self.assertEqual({f["site"]: (f["oracle_target"], f.get("verified_by")) for f in refs},
                         {site: (f"2:{0x1bde9f + off:x}", "BSS layout") for site, off in sites.items()})

    def test_unbound_public(self):
        mod = copy.deepcopy(self.mod)
        mod.publics = [("_unknown" if n == "_startang" else n, s, o, local) for n, s, o, local in mod.publics]
        r, layout, refs = self.check_function(mod)
        self.assertEqual(layout["status"], "BSS")
        self.assertIn("_unknown", layout["problem"])
        self.assertEqual(r["status"], "CODE_BYTES_MATCH")
        self.assertEqual(sum("verified_by" not in ref for ref in refs), 8)

    def test_conflicting_public(self):
        mod = copy.deepcopy(self.mod)
        mod.publics = [(n, s, o + 1 if n == "_startang" else o, local) for n, s, o, local in mod.publics]
        r, layout, refs = self.check_function(mod)
        self.assertEqual((layout["status"], r["status"]), ("MISMATCH", "CODE_BYTES_MATCH"))
        self.assertTrue(all("verified_by" not in ref for ref in refs))

    def test_foreign_global_before_first_public(self):
        mod = copy.deepcopy(self.mod)
        mod.publics = [p for p in mod.publics if p[0] != "_localtilestart"]
        r, layout, refs = self.check_function(mod)
        self.assertEqual((layout["status"], r["status"]), ("MISMATCH", "CODE_BYTES_MATCH"))
        self.assertIn("localtilestart", layout["problem"])
        self.assertTrue(all("verified_by" not in ref for ref in refs))

    def test_consistent_wrong_base(self):
        # Each anchor still implies the same base. The additional prefix byte lies in oracle padding.
        mod = copy.deepcopy(self.mod)
        mod.publics = [(n, s, o + 1 if s == self.si else o, local) for n, s, o, local in mod.publics]
        r, layout, refs = self.check_function(mod)
        self.assertEqual((layout["status"], layout["oracle"]), ("VERIFIED", "2:b1dff"))
        self.assertEqual(r["status"], "NEAR_MATCH")
        self.assertEqual(sum("oracle 2:" in p for p in r["problems"]), 8)
        self.assertTrue(all("verified_by" not in ref for ref in refs))

    def test_one_past_segment_with_equal_oracle_target(self):
        # Retain all public anchors and shorten only the private tail, exactly to the ES field.
        mod = copy.deepcopy(self.mod)
        seg = mod.segments[self.si]
        seg.size = 0x10c0c1
        del seg.covered[seg.size:], seg.data[seg.size:]
        r, layout, refs = self.check_function(mod)
        self.assertEqual(layout["status"], "VERIFIED")
        self.assertEqual(r["status"], "NEAR_MATCH")
        self.assertEqual([f["site"] for f in refs if "verified_by" not in f], [0x63])
        self.assertIn("outside segment", r["problems"][0])

    @unittest.skipUnless(PITCH.exists(), "needs a built ass_pitch.obj")
    def test_other_module_requires_its_own_bss_proof(self):
        self.assertEqual(self.check_function(self.mod)[0]["status"], "STRICT")
        # PITCH uses the same SEGDEF ordinal/name. Express its two named PitchTable references
        # as equivalent segment-relative fixups (the public is at offset zero).
        mod = omf.load(PITCH)[0]
        idx, offset = next((s, o) for n, s, o, _ in mod.publics if n == "_PitchTable")
        self.assertEqual((idx, offset), (self.si, 0))
        for f in mod.fixups:
            if mod.target_name(f) == "_PitchTable":
                f.target = (4, idx)
        r, layout, refs = self.check_function(mod, "PITCH_GetScale")
        self.assertEqual((r["status"], layout["status"], len(refs)), ("STRICT", "VERIFIED", 2))
        mod.publics = [p for p in mod.publics if p[1] != idx]
        r, layout, refs = self.check_function(mod, "PITCH_GetScale")
        self.assertEqual((r["status"], layout["status"]), ("CODE_BYTES_MATCH", "BSS"))
        self.assertEqual(sum("verified_by" not in ref for ref in refs), 2)

    def test_wrong_fixup_kind_same_width(self):
        mod = copy.deepcopy(self.mod)
        entry = next(o for n, _, o, _ in mod.publics if n == "setvesamode_")
        fx = next(f for f in mod.fixups if f.seg == 1 and f.off == entry + 0x43)
        fx.loc = 3  # OMF ptr16:16 occupies four bytes too
        r, layout, refs = self.check_function(mod)
        self.assertEqual((layout["status"], r["status"]), ("VERIFIED", "NEAR_MATCH"))
        self.assertEqual([f["site"] for f in refs if "verified_by" not in f], [0x43])

    def test_initialised_bss_is_not_a_layout_proof(self):
        mod = copy.deepcopy(self.mod)
        mod.segments[self.si].covered[-1] = 1
        r, layout, refs = self.check_function(mod)
        self.assertEqual((layout["status"], r["status"]), ("MISMATCH", "CODE_BYTES_MATCH"))
        self.assertTrue(all("verified_by" not in ref for ref in refs))


@unittest.skipUnless((ROOT / "assets/D3D.EXE").exists() and
                     (ROOT / "build/verify/ass_pcfx.obj").exists(), "needs oracle and registered DOS objects")
class LiteralReferenceControls(unittest.TestCase):
    """Source authentication, independent placement, full objects and reference/segment scopes.

    Real controls use pinned -p + ordinary full-unit compilation. Small synthetic pool fixtures
    exercise each rejection independently, so an earlier authentication failure cannot conceal
    a missing address/extent/fixup check. They never replace expected oracle bytes in real tests.
    """
    @classmethod
    def setUpClass(cls):
        cls.img = Image()
        cls.units = json.loads((ROOT / "config/units.json").read_text(encoding="utf-8"))["units"]
        cls.mods = {u: omf.load(ROOT / "build/verify" / (u + ".obj"))[0]
                    for u in cls.units if (ROOT / "build/verify" / (u + ".obj")).exists()}
        cls.binds = match.Bindings(cls.img)

    def real(self, unit="ass_pcfx", mod=None, only=None, img=None):
        segments = []
        result = match.verify_object(img or self.img, mod or self.mods[unit], only, segments)
        return {r["function"]: r for r in result}, segments

    def schema(self, unit="ass_pcfx", mod=None):
        mod = mod or self.mods[unit]
        si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
        objects = match.literal_schema(mod, si)
        self.assertIsNotNone(objects, unit)
        return mod, si, objects

    def fixture(self, values=(b"alpha\0", b"beta\0")):
        from types import SimpleNamespace
        objects, end = [], 0
        for value in values:
            start = (end + 3) & ~3
            objects.append((start, value)); end = start + len(value)
        data = bytearray(b"~" * end)
        for start, value in objects:
            data[start:start + len(value)] = value
        mod = omf.Module()
        mod.segments.append(omf.Segment("CONST", "DATA", 3, 2, end, True,
                                        data=data, covered=bytearray(b"\1" * end)))
        original = bytearray(b"\xcc" * 256)
        original[64:64 + end] = data
        # Numeric padding values do not enter the address or object proof.
        pads = set(range(end)) - {p for start, value in objects for p in range(start, start + len(value))}
        for p in pads:
            original[64 + p] = 0x23
        le = SimpleNamespace(objects=[SimpleNamespace(index=2, is_code=False, vsize=256,
                                                     page_index=1, page_count=1)],
                             hdr={"page_size": 256}, file=bytes(256), page_file_range=lambda p: (0, 256))
        img = SimpleNamespace(obj={2: bytes(original)}, fixups={}, le=le)
        class Anchors:
            def __init__(self): self.values = {}
            def lookup(self, name): return self.values.get(name), "fixture independent public"
        return img, mod, tuple(objects), Anchors()

    def proof(self, fixture):
        img, mod, objects, binds = fixture
        return match.literal_pool_proof(img, mod, 1, objects, binds)

    def rejects(self, fixture, reason):
        proof = self.proof(fixture)
        self.assertIn(reason, proof.get("problem", ""), proof)

    def anchored(self, values=(b"alpha\0", b"beta\0")):
        fixture = self.fixture(values)
        img, mod, objects, binds = fixture
        mod.publics.append(("_literal_anchor", 1, 0, False))
        binds.values["_literal_anchor"] = (2, 64)
        return fixture

    def test_dma_known_answer(self):
        mod, si, objects = self.schema("ass_dma")
        proof = match.literal_pool_proof(self.img, mod, si, objects, self.binds)
        self.assertEqual(proof["base"], (2, 0x1b18))
        self.assertEqual(len(proof["objects"]), 4)
        got, segs = self.real("ass_dma")
        self.assertTrue(all(r["status"] == "STRICT" for r in got.values()))
        self.assertEqual(next(s["status"] for s in segs if s["segment"] == "CONST"), "VERIFIED")

    def test_pcfx_errorstring(self):
        got, segs = self.real(only={"PCFX_ErrorString"})
        r = got["PCFX_ErrorString"]
        self.assertEqual((r["status"], r["verified_bytes"]), ("STRICT", 84))
        refs = [ref for ref in r["references"] if ref["target"] == "seg:CONST"]
        self.assertEqual(len(refs), 5)
        self.assertTrue(all(ref["verified_by"].startswith("literal object") for ref in refs))
        const = next(s for s in segs if s["segment"] == "CONST")
        self.assertEqual((const["status"], const["oracle"]), ("MISMATCH", "2:0152c"))
        self.assertIn("6 bytes differ", const["problem"])

    def test_soundsource_macros_and_init(self):
        mod, si, objects = self.schema("ass_sndsrc")
        self.assertEqual(dict(objects)[0x84], b"ss1\0")
        self.assertEqual(dict(objects)[0x88], b"ss2\0")
        self.assertEqual(dict(objects)[0x8c], b"ss3\0")
        self.assertEqual(dict(objects)[0x90], b"sst\0")
        got, segs = self.real("ass_sndsrc")
        self.assertEqual(got["SS_DetectSoundSource"]["status"], "STRICT")
        self.assertEqual(got["SS_Init"]["status"], "STRICT")
        self.assertEqual(next(s["status"] for s in segs if s["segment"] == "CONST"), "MISMATCH")

    def test_all_fourteen_and_whole_source_totals(self):
        from unittest import mock
        expected = {("ass_" + u, n) for u, names in {
            "adlibfx": ["ADLIBFX_ErrorString"], "blastold": ["BLASTER_ErrorString", "BLASTER_GetEnv"],
            "fx_man": ["FX_ErrorString"], "gusmidi": ["GUS_ErrorString", "GUS_GetPatchMap", "GUSMIDI_LoadPatch"],
            "guswave": ["GUSWAVE_ErrorString"], "music": ["MUSIC_ErrorString"], "pas16": ["PAS_ErrorString"],
            "pcfx": ["PCFX_ErrorString"], "sndsrc": ["SS_ErrorString", "SS_DetectSoundSource", "SS_Init"]
        }.items() for n in names}
        self.assertEqual(len(expected), 14)
        # Do not depend on stale CODE_BYTES_MATCH entries in config/units.json: the
        # supervisor will update accepted statuses after applying this patch.
        before = {}
        with mock.patch.object(match, "literal_proofs", return_value={}):
            for unit in self.units:
                before[unit] = self.real(unit)
        before_functions = sum(len(got) for got, _ in before.values())
        before_strict = sum(r["status"] == "STRICT" for got, _ in before.values() for r in got.values())
        before_bytes = sum(r["verified_bytes"] for got, _ in before.values() for r in got.values())
        before_data = sum(s["size"] for _, segs in before.values() for s in segs
                          if s["status"] == "VERIFIED" and s["class"].upper() != "BSS")
        before_bss = sum(s["size"] for _, segs in before.values() for s in segs
                         if s["status"] == "VERIFIED" and s["class"].upper() == "BSS")
        strict = strict_bytes = functions = data = bss = refs = changed_bytes = 0
        mismatching = set()
        for unit in self.units:
            got, segs = self.real(unit)
            for name, r in got.items():
                functions += 1
                if r["status"] == "STRICT":
                    strict += 1; strict_bytes += r["size"]
                if (unit, name) in expected:
                    self.assertEqual(before[unit][0][name]["status"], "CODE_BYTES_MATCH")
                    self.assertEqual(r["status"], "STRICT", (unit, name, r))
                    self.assertFalse(r["unverified"])
                    self.assertEqual(r["byte_diffs"], 0)
                    changed_bytes += r["size"]
                    refs += sum(ref.get("verified_by", "").startswith("literal object") for ref in r["references"])
                else:
                    self.assertEqual(r["status"], before[unit][0][name]["status"], (unit, name))
            self.assertEqual(segs, before[unit][1], unit)
            for seg in segs:
                if seg["status"] == "VERIFIED":
                    if seg["class"].upper() == "BSS": bss += seg["size"]
                    else: data += seg["size"]
                if seg["segment"] == "CONST" and seg["status"] == "MISMATCH": mismatching.add(unit)
        self.assertEqual((functions, strict, strict_bytes, data, bss, refs, changed_bytes),
                         (before_functions, before_strict + 14, before_bytes + 3084,
                          before_data, before_bss, 86, 3084))
        self.assertEqual(len(mismatching), 9)

    def test_changed_gap_preserves_object_proof_and_segment_mismatch(self):
        mod, si, objects = self.schema(mod=copy.deepcopy(self.mods["ass_pcfx"]))
        mod.segments[si].data[0xa] ^= 0x80
        self.assertNotIn("problem", match.literal_pool_proof(self.img, mod, si, objects, self.binds))
        got, segs = self.real(mod=mod, only={"PCFX_ErrorString"})
        self.assertEqual(got["PCFX_ErrorString"]["status"], "STRICT")
        self.assertEqual(next(s["status"] for s in segs if s["segment"] == "CONST"), "MISMATCH")

    def test_changed_literal_byte_nul_and_final_character(self):
        for offset in (0, 8, 9):
            with self.subTest(offset=offset):
                mod, si, objects = self.schema(mod=copy.deepcopy(self.mods["ass_pcfx"]))
                mod.segments[si].data[offset] ^= 1
                proof = match.literal_pool_proof(self.img, mod, si, objects, self.binds)
                self.assertEqual(proof["problem"], "source literal bytes differ")
                got, _ = self.real(mod=mod, only={"PCFX_ErrorString"})
                self.assertEqual(got["PCFX_ErrorString"]["status"], "CODE_BYTES_MATCH")

    def test_changed_unreferenced_anchor_literal(self):
        f = self.anchored()
        img, mod, objects, binds = f
        # A function could reference only alpha. The complete schema still includes beta.
        data = bytearray(img.obj[2]); data[64 + objects[1][0]] ^= 1; img.obj[2] = bytes(data)
        self.rejects(f, "oracle literal bytes differ")

    def test_extended_object_matching_prefix_is_not_enough(self):
        f = self.anchored((b"alpha\0EXPLICIT\0",))
        img = f[0]; data = bytearray(img.obj[2]); data[64 + 6] ^= 1; img.obj[2] = bytes(data)
        self.rejects(f, "oracle literal bytes differ")

    def test_embedded_nul_tail_is_checked(self):
        self.assertEqual(match.decoded_literals(r'"a\0" "tail";'), [b"a\0tail\0"])
        f = self.anchored((b"a\0tail\0",))
        img = f[0]; data = bytearray(img.obj[2]); data[64 + 4] ^= 1; img.obj[2] = bytes(data)
        self.rejects(f, "oracle literal bytes differ")

    def test_compiler_authenticated_nul_tail_cannot_be_padding(self):
        from unittest import mock
        tmpdir = ROOT / "build/tmp"
        tmpdir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="litctrl", dir=tmpdir) as td:
            td = Path(td); source = td / "litctrl.c"; obj = td / "litctrl.obj"
            source.write_text('char *literal_fixture(void) { return "a\\0Q"; }\n', encoding="ascii")
            prof = match.wcc.profile("audiolib")
            rc, log = match.wcc.compile_c(source, obj, prof["flags"], prof["install"], [td])
            self.assertEqual(rc, 0, log)
            mod, = omf.load(obj)
            si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
            original_loader = match.load_json
            def config(path):
                if Path(path) == match.CONFIG / "units.json":
                    return {"units": {"literal_fixture": {"source": str(source), "profile": "audiolib", "include": [str(td)]}}}
                return original_loader(path)
            with mock.patch.object(match, "load_json", config):
                objects = match.literal_schema(mod, si)
                self.assertEqual(objects, ((0, b"a\0Q\0"),))
                # A first-NUL scan would mislabel Q/NUL as two alignment bytes.
                # The actual compiler-preprocessed source authenticates all four bytes.
                mod.segments[si].data[2] ^= 1
                self.assertEqual(match.literal_schema(mod, si), objects)
                proof = match.literal_pool_proof(self.img, mod, si, objects, self.binds)
                self.assertEqual(proof["problem"], "source literal bytes differ")

    def test_moved_start(self):
        img, mod, objects, binds = self.fixture()
        self.rejects((img, mod, (objects[0], (9, objects[1][1])), binds), "schema/ordering")

    def test_hidden_bytes_cannot_be_called_padding(self):
        img, mod, objects, binds = self.fixture()
        # Claim a short matching prefix while leaving real source bytes between objects.
        self.rejects((img, mod, ((0, b"a\0"), objects[1]), binds), "source literal bytes differ")

    def test_truncated_pool(self):
        f = self.fixture(); seg = f[1].segments[1]
        seg.size -= 1; del seg.data[-1:]; del seg.covered[-1:]
        self.rejects(f, "source object extent/coverage")

    def test_omitted_final_object(self):
        img, mod, objects, binds = self.fixture()
        self.rejects((img, mod, objects[:1], binds), "pool extent differs")

    def test_unexplained_tail_data(self):
        f = self.fixture(); seg = f[1].segments[1]
        seg.size += 1; seg.data.append(0); seg.covered.append(1)
        self.rejects(f, "pool extent differs")

    def test_overlapping_objects(self):
        img, mod, objects, binds = self.fixture()
        self.rejects((img, mod, (objects[0], (4, objects[1][1])), binds), "schema/ordering")

    def test_duplicate_valid_pool_base(self):
        f = self.fixture(); img, mod, _, _ = f
        data = bytearray(img.obj[2]); data[160:160 + mod.segments[1].size] = mod.segments[1].data
        img.obj[2] = bytes(data)
        self.rejects(f, "absent or ambiguous")

    def test_repeated_generic_literal_alone(self):
        f = self.fixture((b"No error.\0",)); img = f[0]
        data = bytearray(img.obj[2]); data[160:170] = b"No error.\0"; img.obj[2] = bytes(data)
        self.rejects(f, "absent or ambiguous")

    def test_removed_sole_independent_binding(self):
        f = self.anchored(); img, mod, _, binds = f
        data = bytearray(img.obj[2]); data[160:160 + mod.segments[1].size] = mod.segments[1].data
        img.obj[2] = bytes(data)
        self.assertEqual(self.proof(f)["base"], (2, 64))
        binds.values.clear()
        self.rejects(f, "unbound independent literal anchor")

    def test_conflicting_anchors(self):
        f = self.anchored(); _, mod, objects, binds = f
        mod.publics.append(("_other_anchor", 1, objects[1][0], False))
        binds.values["_other_anchor"] = (2, 64 + objects[1][0] + 1)
        self.rejects(f, "conflicting independent literal anchors")

    def test_consistent_wrong_base(self):
        f = self.anchored(); f[3].values["_literal_anchor"] = (2, 65)
        self.rejects(f, "oracle literal bytes differ")

    def reference_fixture(self):
        fixture = self.fixture()
        proof = self.proof(fixture)
        self.assertNotIn("problem", proof)
        fixup = omf.Fixup(2, 0, 9, False, (0, 1), (4, 1), 0)
        return proof, fixup

    def test_object_start_is_required_for_gap_interior_onepast(self):
        proof, f = self.reference_fixture()
        for offset in (1, 6, 7, 13, -1, 0x100000000):
            with self.subTest(offset=offset):
                self.assertEqual(match.literal_reference(proof, f, offset, (7, 2, 64 + offset)),
                                 "literal reference is not an object start")

    def test_wrong_fixup_kind_width_selfrel_or_le_kind(self):
        proof, f = self.reference_fixture()
        self.assertIsNone(match.literal_reference(proof, f, 0, (7, 2, 64)))
        for loc, self_rel, le_kind in ((3, False, 7), (1, False, 7), (9, True, 7), (9, False, 3)):
            with self.subTest(loc=loc, self_rel=self_rel, le_kind=le_kind):
                bad = copy.deepcopy(f); bad.loc = loc; bad.self_rel = self_rel
                self.assertEqual(match.literal_reference(proof, bad, 0, (le_kind, 2, 64)),
                                 "expected absolute off32 literal relocation")

    def test_wrong_oracle_target_and_wrap(self):
        proof, f = self.reference_fixture()
        self.assertIn("independent address", match.literal_reference(proof, f, 0, (7, 2, 65)))
        proof["base"] = (2, 0x100000000)
        self.assertIn("independent address", match.literal_reference(proof, f, 0, (7, 2, 0)))

    def test_real_wrong_kind_is_not_strict(self):
        mod = copy.deepcopy(self.mods["ass_pcfx"])
        si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
        f = next(f for f in mod.fixups if (f.target[0] & 3) == 0 and f.target[1] == si)
        f.loc = 3
        got, _ = self.real(mod=mod, only={"PCFX_ErrorString"})
        r = got["PCFX_ErrorString"]
        self.assertEqual(r["status"], "NEAR_MATCH")
        self.assertTrue(any("expected absolute off32 literal relocation" in p for p in r["problems"]))

    def test_real_missing_incoming_fixup(self):
        mod = copy.deepcopy(self.mods["ass_pcfx"])
        si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
        mod.fixups.remove(next(f for f in mod.fixups if (f.target[0] & 3) == 0 and f.target[1] == si))
        got, _ = self.real(mod=mod, only={"PCFX_ErrorString"})
        self.assertEqual(got["PCFX_ErrorString"]["status"], "NEAR_MATCH")
        self.assertTrue(any("oracle fixups without candidate fixup" in p for p in got["PCFX_ErrorString"]["problems"]))

    def test_real_wrong_le_kind_is_not_strict(self):
        got, _ = self.real(only={"PCFX_ErrorString"})
        r = got["PCFX_ErrorString"]
        ref = next(ref for ref in r["references"] if ref["target"] == "seg:CONST")
        site = (1, int(r["oracle"].split(":")[1], 16) + ref["site"])
        img = copy.copy(self.img)
        img.fixups = dict(self.img.fixups)
        _, obj, target = img.fixups[site]
        img.fixups[site] = (3, obj, target)
        got, _ = self.real(only={"PCFX_ErrorString"}, img=img)
        self.assertEqual(got["PCFX_ErrorString"]["status"], "NEAR_MATCH")
        self.assertTrue(any("expected absolute off32 literal relocation" in p for p in got["PCFX_ErrorString"]["problems"]))

    def test_real_extra_incoming_fixup(self):
        mod = copy.deepcopy(self.mods["ass_pcfx"])
        si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
        f = copy.deepcopy(next(f for f in mod.fixups if (f.target[0] & 3) == 0 and f.target[1] == si))
        f.off += 1; mod.fixups.append(f)
        got, _ = self.real(mod=mod, only={"PCFX_ErrorString"})
        self.assertEqual(got["PCFX_ErrorString"]["status"], "NEAR_MATCH")
        self.assertTrue(any("oracle has none" in p for p in got["PCFX_ErrorString"]["problems"]))

    def test_outgoing_pool_fixup(self):
        f = self.fixture(); f[1].fixups.append(omf.Fixup(1, 0, 9, False, (0, 1), (4, 1), 0))
        self.rejects(f, "outgoing fixups")

    def test_oracle_fixup_in_object_and_padding(self):
        for offset in (0, 6):
            with self.subTest(offset=offset):
                f = self.fixture(); f[0].fixups[(2, 64 + offset)] = (7, 1, 123)
                self.rejects(f, "oracle relocation inside literal pool")

    def test_pointer_initializer_is_not_pure_literal_pool(self):
        f = self.fixture(); f[1].segments[1].name = "_DATA"
        self.rejects(f, "not a pure literal pool")

    def test_uncovered_literal_is_not_proven(self):
        f = self.fixture(); f[1].segments[1].covered[1] = 0
        self.rejects(f, "source object extent/coverage")

    def test_virtual_loader_zeros_are_not_physical_strings(self):
        f = self.anchored((b"\0",)); img, mod, _, binds = f
        # Address lies in the virtual object, but beyond its physical file data.
        img.obj[2] = img.obj[2] + b"\0" * 64
        img.le.objects[0].vsize = 320
        binds.values["_literal_anchor"] = (2, 260)
        self.rejects(f, "outside physical data")

    def test_negative_independent_base(self):
        f = self.anchored(); f[3].values["_literal_anchor"] = (2, -1)
        self.rejects(f, "outside physical data")

    def test_proof_is_not_cached_by_segment_ordinal(self):
        first = self.fixture()
        self.assertEqual(self.proof(first)["base"], (2, 64))
        second = self.fixture(); second[1].segments[1].data[0] ^= 1
        self.rejects(second, "source literal bytes differ")

    def test_proof_is_rechecked_for_current_oracle(self):
        f = self.fixture(); self.assertNotIn("problem", self.proof(f))
        data = bytearray(f[0].obj[2]); data[64] ^= 1; f[0].obj[2] = bytes(data)
        self.rejects(f, "absent or ambiguous")

    def test_real_module_proof_not_reused_for_same_segment_ordinal(self):
        mod, si, _ = self.schema()
        self.assertIn(si, match.literal_proofs(self.img, mod, self.binds))
        other, other_si, _ = self.schema("ass_dma", copy.deepcopy(self.mods["ass_dma"]))
        self.assertEqual(si, other_si)
        other.segments[other_si].data[0] ^= 1
        self.assertNotIn(other_si, match.literal_proofs(self.img, other, self.binds))

    def test_real_oracle_proof_is_not_reused(self):
        mod, si, _ = self.schema()
        self.assertIn(si, match.literal_proofs(self.img, mod, self.binds))
        img = copy.copy(self.img); img.obj = dict(self.img.obj)
        data = bytearray(img.obj[2]); data[0x152c] ^= 1; img.obj[2] = bytes(data)
        self.assertNotIn(si, match.literal_proofs(img, mod, self.binds))

    def test_incoming_reference_never_selects_base(self):
        f = self.fixture(); proof = self.proof(f)
        f[0].fixups[(1, 9999)] = (7, 2, 190)
        self.assertEqual(self.proof(f), proof)

    def test_class_b_real_content_difference_is_not_padding(self):
        f = self.fixture(); f[1].segments[1].data[2] ^= 1
        self.rejects(f, "source literal bytes differ")

    def test_unbound_function_is_still_unplaced(self):
        mod = copy.deepcopy(self.mods["ass_pcfx"])
        mod.publics = [("_unknown_literal_function" if n == "PCFX_ErrorString_" else n, s, o, local)
                       for n, s, o, local in mod.publics]
        got, _ = self.real(mod=mod)
        self.assertEqual(got["unknown_literal_function"]["status"], "UNPLACED")

    def test_unresolved_extent_is_not_fixed_by_literal_proof(self):
        from unittest import mock
        mod = self.mods["ass_pcfx"]
        pubs = sorted((o, n) for n, s, o, _ in mod.publics if mod.segments[s].cls.upper() == "CODE")
        k = next(i for i, (_, n) in enumerate(pubs) if n == "PCFX_ErrorString_")
        next_raw = pubs[k + 1][1]
        real_lookup = match.Bindings.lookup
        def without_next(self_, raw):
            return (None, None) if raw == next_raw else real_lookup(self_, raw)
        with mock.patch.object(match.Bindings, "lookup", without_next), \
                mock.patch.object(self.img, "is_boundary", return_value=False), \
                mock.patch.object(match, "object_end_confirmed", return_value=False):
            got, _ = self.real(only={"PCFX_ErrorString"})
        self.assertEqual(got["PCFX_ErrorString"]["status"], "CODE_BYTES_MATCH")
        self.assertTrue(any("extent end" in u for u in got["PCFX_ErrorString"]["unverified"]))

    def test_source_authentication_rejects_different_unit_code_and_named_const(self):
        for kind in ("name", "code", "named"):
            with self.subTest(kind=kind):
                mod = copy.deepcopy(self.mods["ass_pcfx"])
                si = next(i for i, s in enumerate(mod.segments) if s and s.name == "CONST")
                if kind == "name": mod.name = "unregistered.c"
                elif kind == "code": mod.segments[1].data[0] ^= 1
                else: mod.publics.append(("_invented_named_array", si, 0, False))
                self.assertIsNone(match.literal_schema(mod, si))

    def test_complete_escape_decoding_and_unsupported_wide_literals(self):
        self.assertEqual(match.decoded_literals(r'"a\000b" "\x43"; "q\n"; "q\n";'),
                         [b"a\0bC\0", b"q\n\0"])
        for source in (r'L"wide";', r'"\x100";', r'"\z";'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                match.decoded_literals(source)

    def test_gus_named_data_array_does_not_enter_const(self):
        _, _, objects = self.schema("ass_gusmidi")
        self.assertEqual(len(objects), 13)
        self.assertNotIn(b"ULTRAMID.INI\0", dict(objects).values())



if __name__ == "__main__":
    unittest.main()
