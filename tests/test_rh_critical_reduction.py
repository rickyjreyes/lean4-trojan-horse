import json
import os
from pathlib import Path
from fractions import Fraction as Q
import unittest

from rh_critical_reduction import (
    MANIFEST, checked_report, comparison, comparison_controls,
    polynomial_certificate, product_formula_controls, validate_two_cutoffs,
)


class CriticalReductionTests(unittest.TestCase):
    def test_exact_polynomial_certificate(self):
        self.assertEqual(polynomial_certificate(), {'Rn': -1, 'En': 56})
        h, result = comparison(8, 7, 0, Q(391, 7), 1, Q(45, 2))
        self.assertTrue(all(h.values()) and result)

    def test_mutations_falsify_only_weakened_comparison(self):
        self.assertEqual(len(comparison_controls()), 7)

    def test_two_cutoffs(self):
        count, mutations = validate_two_cutoffs()
        self.assertEqual(count, 3456)
        self.assertEqual(set(mutations), {'share', 'B_positive'})

    def test_height_and_nonzero_matrix(self):
        result = product_formula_controls()
        self.assertEqual(result['rational_product_formula_checks'], 625)
        self.assertEqual(result['zero_determinant_rejections'], 32)

    def test_wrong_source_rejected(self):
        manifest=json.loads(MANIFEST.read_text())
        with self.assertRaisesRegex(ValueError, 'blob mismatch'):
            checked_report(manifest, lambda p,f: b'wrong bytes')

    def test_receipt_scope(self):
        receipt=json.loads(MANIFEST.with_name('rh-condensed-critical-receipt.json').read_text())
        self.assertEqual(receipt['actual_target_falsification'],'not_found_in_inspected_obligations')
        self.assertEqual(receipt['kernel_replay'],'not_performed')
        self.assertEqual(receipt['comparison']['removed_hypothesis_counterexamples'],comparison_controls())

    @unittest.skipUnless(os.getenv('RH_CONDENSED_SNAPSHOT'),'requires pinned candidate and dependency snapshots')
    def test_actual_sources(self):
        root=Path(os.environ['RH_CONDENSED_SNAPSHOT'])
        manifest=json.loads(MANIFEST.read_text())
        result=checked_report(manifest, lambda p,f:(root/p/f).read_bytes())
        committed=json.loads(MANIFEST.with_name('rh-condensed-critical-receipt.json').read_text())
        self.assertEqual(result,committed)
        self.assertEqual(result['verified_source_blobs'],23)
        self.assertEqual(result['verified_source_anchors'],73)


if __name__=='__main__': unittest.main()
