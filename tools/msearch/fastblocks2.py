"""Use the stock tokenizer with indexed relocation lookup in large bodies."""
from inspect import getsource

from core import WORK
import blockdiff


def tokenizer():
    stock=getsource(blockdiff.tokenize)
    line="inside = [s for s in relocs if ins.address < s < ins.address + ins.size]"
    setup="out, leaders = [], set()"
    if stock.count(line)!=1 or stock.count(setup)!=1:
        return blockdiff.tokenize
    indexed=stock.replace(setup,setup+"\n    sites = sorted(relocs)").replace(
        line,"inside = sites[bisect.bisect_right(sites, ins.address):"
             "bisect.bisect_left(sites, ins.address + ins.size)]")
    # Keep the project's normalization and Capstone setup. Only the lookup of
    # relocation sites strictly inside this instruction changes.
    scope=vars(blockdiff).copy()
    exec(compile(indexed,str(WORK/"fastblocks2.py"),"exec"),scope)
    return scope["tokenize"]


tokenize=tokenizer()
