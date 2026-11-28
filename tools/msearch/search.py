"""Budgeted search over source mutations, with replayable compile/score cache."""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher, unified_diff
from hashlib import sha256
import json
from math import exp
from random import Random
import sqlite3
from time import perf_counter


from core import ROOT, WORK, Pool, Unit, digest, dos_compile, dump_json, extent_hash, load_json, named_extents
import blockdiff
from mutate import Catalogue

STRATEGIES = ("beam", "anneal", "map", "pareto")
SCORES = ("bytes", "blocks", "structural")
BATCH = 8


class Comparison:
    def __init__(self, target, names):
        self.names = set(names)
        self.extents = named_extents(target, self.names)
        self.bodies = {name: item.body() for name, item in self.extents.items()}
        if self.extents.keys() != self.names:
            raise ValueError(f"missing targets {self.names - self.extents.keys()}")

    def grade(self, data):
        extents = named_extents(data, self.names)
        if extents.keys() != self.names:
            return None
        return self.compare(extents)

    def compare(self, extents):
        result = []
        for name in sorted(self.names):
            actual, want = extents[name], self.extents[name]
            cb, ob = actual.body(), self.bodies[name]
            pairs = blockdiff.pair_blocks(ob, cb)
            matched = [i for i, j in enumerate(pairs) if j is not None]
            registers = [i for i in matched if ob.exact[i] == cb.exact[pairs[i]]]
            changes = (sum(a != b for a, b in zip(want.raw, actual.raw)) +
                       abs(len(want.raw) - len(actual.raw)))
            fixes = len(set(want.fixups).symmetric_difference(actual.fixups))
            frame = blockdiff.frame(cb)
            frame_diff = abs(frame["size"] - blockdiff.frame(ob)["size"])
            mapping = blockdiff.renaming(ob, cb, pairs)
            homes = Counter(slot for block in cb.exact for ins in block for slot in blockdiff.SLOT.findall(ins))
            n_regions = min(8, max(1, len(ob.blocks) // 2))
            regions = [0] * (n_regions + 1)
            for i in matched:
                regions[i * n_regions // len(ob.blocks)] += 1
            for i in registers:
                regions[i * n_regions // len(ob.blocks)] += 1
            regions[-1] = -changes - fixes
            result.append(dict(name=name, diff=changes, fixes=fixes, matched=matched, registers=registers,
                               frame=frame, frame_diff=frame_diff, mapping=mapping,
                               homes=sorted([list(key) for key in homes]), extent=len(actual.raw),
                               regions=regions, blocks=sum(bool(k) for k in ob.keys),
                               reg_bytes=sum(ob.sizes[i] for i in registers)))
        return result


def rank(result, objective):
    differences = sum(r["diff"] + r["fixes"] for r in result)
    blocks = sum(len(r["matched"]) for r in result)
    structure = sum(r["reg_bytes"] - 2 * r["frame_diff"] - r["mapping"]["reg_conflicts"] -
                    r["mapping"]["slot_conflicts"] - r["mapping"]["slot_moves"] for r in result)
    options = {
        "bytes": (-differences, blocks, structure),
        "blocks": (blocks, -differences, structure),
        "structural": (structure, blocks, -differences),
    }
    return (differences == 0, *options[objective])


def cell(result):
    return digest(repr([(r["frame"], r["homes"], r["matched"], r["mapping"]["reg_map"], r["extent"])
                        for r in result]).encode())


def vector(result):
    return tuple(v for row in result for v in row["regions"])


def dominates(a, b):
    return a != b and all(x >= y for x, y in zip(a, b))


