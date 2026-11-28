"""Treat unsupported scalar-bound queries as rejected proposals."""
from core import WORK,digest
import c_subset

_stock=c_subset.converted


def converted(bounds,typ):
    if bounds is None:
        raise c_subset.Unsupported("conversion of unmodelled scalar bounds")
    return _stock(bounds,typ)


def install():
    c_subset.converted=converted


