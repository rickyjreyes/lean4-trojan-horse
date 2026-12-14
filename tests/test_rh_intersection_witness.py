import copy
import json
import os
from pathlib import Path
from fractions import Fraction
from itertools import product
from math import factorial
import unittest

from rh_intersection_witness import (
    MANIFEST, check_manifest, dimension, flag_degree, intersection, evaluate_witnesses,
)


class RHIntersectionWitnessTests(unittest.TestCase):
    def test_exact_degree_against_independent_product(self):
        for n in (1, 2, 3):
            for weights in product(range(-2, 3), repeat=n):
                with self.subTest(weights=weights):
                    expected = factorial(dimension(n))
                    for i in range(n):
                        for j in range(i + 1, n):
                            expected *= Fraction(weights[i] - weights[j], j - i)
                    self.assertEqual(flag_degree(weights), expected)

    def test_concrete_mixed_intersection_failure(self):
        d, z = (2, 1, 0), (0, 0, 0)
        self.assertEqual(intersection(3, (d, z, z)), 6)
        self.assertEqual(intersection(3, (z, d, z)), 0)
        self.assertEqual(intersection(3, ((4, 2, 0), z, z)), 48)
        self.assertEqual(intersection(2, ((0, 1),)), -1)
        with self.assertRaises(ValueError):
            intersection(3, (d, z))

    def test_receipt_scope(self):
        receipt = json.loads(MANIFEST.with_name('rh-original-intersection-receipt.json').read_text())
        self.assertEqual(receipt['counterexamples'], json.loads(json.dumps(evaluate_witnesses())))
        self.assertEqual(receipt['terminal_theorem_invalidity'], 'not_established')
        self.assertEqual(receipt['independent_kernel_replay'], 'not_performed')

    def test_wrong_source_rejected(self):
        manifest = json.loads(MANIFEST.read_text())
        with self.assertRaisesRegex(ValueError, 'blob mismatch'):
            check_manifest(manifest, lambda _: b'not source')

    @unittest.skipUnless(os.getenv('RH_SOURCE_SNAPSHOT'), 'requires pinned upstream snapshot')
    def test_pinned_source_and_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        root = Path(os.environ['RH_SOURCE_SNAPSHOT'])
        read = lambda p: (root / p).read_bytes()
        report = check_manifest(manifest, read)
        self.assertEqual(report['verified_source_blobs'], 12)
        self.assertEqual(report['verified_source_anchors'], 34)
        modified = copy.deepcopy(manifest)
        victim = next(p for p in modified['sources'] if p.endswith('Inhabited.lean'))
        with self.assertRaisesRegex(ValueError, 'blob mismatch'):
            check_manifest(modified, lambda p: read(p) + b'\n' if p == victim else read(p))


if __name__ == '__main__':
    unittest.main()
