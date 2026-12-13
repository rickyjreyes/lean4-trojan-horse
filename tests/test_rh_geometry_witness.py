import copy
import json
import os
from pathlib import Path
import unittest

from rh_geometry_witness import MANIFEST, check_manifest, git_blob, source_path


class RHGeometryWitnessTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text())

    def test_manifest_root_to_geometry_continuity(self):
        edges = self.manifest['steps']
        self.assertEqual(edges[0]['declaration'], 'riemannHypothesis')
        self.assertEqual(edges[-1]['reference'], 'geoDegenerate')
        for a, b in zip(edges, edges[1:]):
            self.assertEqual(a['reference'].split('.')[-1], b['declaration'].split('.')[-1])
        self.assertEqual(len(edges), 21)
        self.assertEqual(len(self.manifest['sources']), 17)

    def test_wrong_bytes_rejected(self):
        with self.assertRaisesRegex(ValueError, 'blob mismatch'):
            check_manifest(self.manifest, lambda _: b'tampered source')

    def test_path_escape_and_git_blob(self):
        for path in ('../src/f.lean', 'src/../f.lean', '/src/f.lean'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                source_path(path)
        self.assertEqual(git_blob(b''), 'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391')

    def test_receipt_scope_and_witness(self):
        receipt = json.loads(MANIFEST.with_name('rh-original-geometry-receipt.json').read_text())
        self.assertEqual(receipt['commit'], self.manifest['commit'])
        self.assertEqual(receipt['source_path'], self.manifest['steps'])
        self.assertEqual(receipt['terminal_theorem_invalidity'], 'not_established')
        w = receipt['effectivity_witness']
        self.assertTrue(w['d_nonzero'] and w['model_Eff_d'] and w['model_Eff_minus_d'])
        self.assertFalse(w['ordinary_effective_minus_d'])
        d = receipt['degree_zero_dimension_witness']
        self.assertEqual((d['actual_section_finrank'], d['declared_hdim_at_zero']), (1, 0))

    @unittest.skipUnless(os.getenv('RH_SOURCE_SNAPSHOT'), 'requires independently obtained pinned snapshots')
    def test_actual_pinned_source_and_mutation(self):
        root = Path(os.environ['RH_SOURCE_SNAPSHOT'])
        report = check_manifest(self.manifest, lambda p: (root/p).read_bytes())
        self.assertEqual(report['explicit_source_body_edges'], 21)
        self.assertEqual(report['verified_field_anchors'], 26)
        mutated = copy.deepcopy(self.manifest)
        mutated['steps'][6]['reference_line'] -= 1
        with self.assertRaises(ValueError):
            check_manifest(mutated, lambda p: (root/p).read_bytes())


if __name__ == '__main__':
    unittest.main()
