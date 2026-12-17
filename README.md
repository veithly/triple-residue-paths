# Triple Residue Paths

Find every reachable remainder of a sum of **exactly three distinct positions**.
The input can be a one-pass iterable, values can repeat, and the modulus need
not be prime. Python 3.10+, no dependencies.

~~~python
from triple_residue_paths import triple_mask, triple_witnesses

weights = [2, 2, 2, 5]
mask = triple_mask(weights, 7)
assert mask == (1 << 2) | (1 << 6)
assert triple_witnesses(weights, 7) == {2: (0, 1, 3), 6: (0, 1, 2)}
~~~

The map is keyed by remainder in ascending order. Each value is a zero-based
increasing triple (i, j, k). Among ties the implementation minimizes k, then
j, then i. Use the mask if you do not need indices. Inputs shorter than three
positions return 0 or an empty map.

## Algorithm

Track one bitset per chosen count 0, 1, 2, 3. Bit zero starts set only for
count zero. A new item cyclically rotates the previous layer by its remainder
before merging it into the next layer. Updating counts in descending order
ensures no position can be used twice. The path version records only the first
arrival at each state, extending the previously saved path by the current
position. This gives the stated tie break by induction over the layers.

Only the first three occurrences of any remainder can matter: any later
occurrence in a triple could be replaced by an unused earlier one. All items
are still consumed and validated, even once every remainder is reachable.

For N items and modulus q there are at most min(N, 3q) updates, each using a
constant number of operations on q-bit integers. Path recording processes at
most 3q newly set bits, also using q-bit operations, and sorts up to q keys.
The mask uses q bytes for multiplicity counts plus a constant number of
bitsets. The path version additionally keeps O(q) tuples and dictionary
entries. Use a moderate q; sparse huge moduli are not a good fit.

Integer-like objects supporting __index__ are accepted, except booleans.
Signed values are reduced modulo q. The supported modulus range is
1..262144, inclusive. Non-integers raise TypeError; out-of-range integer
moduli raise ValueError.

## Verify

~~~sh
python -B -m doctest triple_residue_paths.py
python -B -m unittest -v
~~~

The tests compare masks and exact tie-broken paths with direct combination
enumeration on 49,149 exhaustive sequence/modulus cases and 256 seeded random
cases. Separate tests cover large signed values, wraparound, duplicates,
translation, one-pass consumption and input validation.

MIT licensed.
