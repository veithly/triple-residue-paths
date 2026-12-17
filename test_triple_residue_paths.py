"""Differential tests against direct enumeration of position triples."""
import itertools
import random
import unittest

from triple_residue_paths import MAX_MODULUS, triple_mask, triple_witnesses


def reference(xs, q):
    # A first-seen witness minimizes (last, middle, first), in that order.
    best = {}
    for i, j, k in itertools.combinations(range(len(xs)), 3):
        r = (xs[i] + xs[j] + xs[k]) % q
        if r not in best or (k, j, i) < best[r][::-1]:
            best[r] = (i, j, k)
    return best


class TriplePaths(unittest.TestCase):
    def check(self, xs, q):
        expected = reference(xs, q)
        actual = triple_witnesses(iter(xs), q)
        self.assertEqual(expected, actual)
        self.assertEqual(list(actual), sorted(actual))
        self.assertEqual(triple_mask(iter(xs), q), sum(1 << r for r in expected))

    def test_exhaustive(self):
        for length in range(7):
            for xs in itertools.product((-2, 0, 1, 3), repeat=length):
                for q in range(1, 10):
                    self.check(xs, q)

    def test_random(self):
        rng = random.Random(12357)
        for _ in range(256):
            q = rng.randrange(1, 300)
            xs = [rng.randrange(-(1 << 200), 1 << 200) for _ in range(rng.randrange(32))]
            self.check(xs, q)

    def test_equal_values_have_distinct_positions(self):
        self.assertEqual(triple_mask([1, 1], 8), 0)
        self.assertEqual(triple_witnesses([1] * 1000, 8), {3: (0, 1, 2)})
        self.assertEqual(triple_witnesses([2, 5, 8, 11, 14, 17], 3), {0: (0, 1, 2)})

    def test_rotation_and_zero(self):
        self.check([0, 1024, -2048, 1023, 1], 1024)
        self.check([0, 0, 0, 0], 1)
        self.check([-1, 0, -1, -2, -1], MAX_MODULUS)

    def test_all_items_validated_after_saturation(self):
        for fn in (triple_mask, triple_witnesses):
            for wrong in (True, None, 1.0, "1"):
                with self.assertRaises(TypeError):
                    fn([0, 0, 0, wrong], 1)
                with self.assertRaises(TypeError):
                    fn([], wrong)
            for wrong in (0, -1, MAX_MODULUS + 1):
                with self.assertRaises(ValueError):
                    fn([], wrong)

    def test_translation(self):
        xs = [9, 1, 7, 2, 3, 9, 4]
        for q in (8, 12, 17, 97):
            moved = triple_witnesses((x - 5 for x in xs), q)
            original = triple_witnesses(xs, q)
            self.assertEqual(moved, {(r - 15) % q: v for r, v in original.items()})


if __name__ == "__main__":
    unittest.main()
