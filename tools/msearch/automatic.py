"""Fixed first-neighbour coverage, followed by the msearch Pareto walk."""
from functools import lru_cache
from itertools import islice
from aimed import Aimed
from scale2 import Walk


class AimedWalk(Walk):
    def pick(self):
        if not hasattr(self, "_first"):
            raw = self.prep.ops.lanes(self.prep.full, self.initial.grade, getattr(self.prep, "hints", ()))
            self._first = list(islice(raw, 192))
        if self.seed_cursor < len(self._first):
            i,e = self._first[self.seed_cursor]
            self.seed_cursor += 1
            pieces = list(self.initial.fragments)
            pieces[i] = e.apply(pieces[i])
            return tuple(pieces), [self.prep.full.names[i], e.kind, e.detail], 1, ()
        return super().pick()

    @lru_cache(maxsize=192)
    def groups(self, name, text):
        groups = dict(super().groups(name, text))
        groups.pop("drop-redundant-parens", None)
        for edit in self.prep.ops.extra(name, text):
            groups.setdefault(edit.kind, []).append(edit)
        return groups

