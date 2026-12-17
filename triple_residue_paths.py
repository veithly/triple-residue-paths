"""All residues of sums of exactly three distinct input positions.

>>> triple_mask([2, 2, 2, 5], 7)
68
>>> triple_witnesses([2, 2, 2, 5], 7)
{2: (0, 1, 3), 6: (0, 1, 2)}
>>> triple_witnesses(iter([-1, 9]), 4)
{}
"""
from __future__ import annotations

from operator import index
from typing import Iterable

__all__ = ["MAX_MODULUS", "triple_mask", "triple_witnesses"]
MAX_MODULUS = 262_144


def _integer(value: int) -> int:
    if isinstance(value, bool):
        raise TypeError("expected an integer, not a boolean")
    return index(value)


def _solve(values: Iterable[int], modulus: int, record: bool):
    q = _integer(modulus)
    if not 1 <= q <= MAX_MODULUS:
        raise ValueError(f"modulus must be in 1..{MAX_MODULUS}")
    full = (1 << q) - 1
    used = bytearray(q)
    bits = [1, 0, 0, 0]
    paths = [{0: ()}, {}, {}, {}] if record else None
    for pos, value in enumerate(values):
        shift = _integer(value) % q
        if bits[3] == full or used[shift] == 3:
            continue
        used[shift] += 1
        # Descending layers read only the previous prefix, never this item.
        for size in (3, 2, 1):
            prev = bits[size - 1]
            rotated = ((prev << shift) & full) | (prev >> (q - shift))
            if paths is not None:
                fresh = rotated & ~bits[size]
                while fresh:
                    low = fresh & -fresh
                    r = low.bit_length() - 1
                    paths[size][r] = paths[size - 1][(r - shift) % q] + (pos,)
                    fresh ^= low
            bits[size] |= rotated
    return bits[3], paths


def triple_mask(values: Iterable[int], modulus: int) -> int:
    """Return the integer whose bit r is set iff some triple sums to r mod q."""
    return _solve(values, modulus, False)[0]


def triple_witnesses(values: Iterable[int], modulus: int) -> dict[int, tuple[int, int, int]]:
    """Return a sorted residue-to-indices map, retaining the first finishing triple."""
    _, paths = _solve(values, modulus, True)
    return dict(sorted(paths[3].items()))
