import json
import tempfile
import unittest
from pathlib import Path

from external_validation import HERE, metrics, report


class External(unittest.TestCase):
    def test_missing_is_not_negative(self):
        with self.assertRaises(ValueError):
            metrics({1: True}, {})
        with self.assertRaises(ValueError):
            metrics({1: False}, {1: None})
        self.assertIsNone(metrics({1: True}, {1: False})['precision'])

    def test_no_credit_for_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/'Main.lean'
            path.write_text('theorem ok : True := True.intro')
            partial = report(root, {})
            self.assertEqual(partial['coverage'], 'partial')
            pin = dict(source_index=partial['source_index'], lean_files=1)
            self.assertEqual(report(root, pin)['dependency_closure'], 'unknown')
            path.write_text('theorem ok : True := by sorry')
            with self.assertRaises(ValueError):
                report(root, pin)

    def test_receipts(self):
        pins = json.loads((HERE/'pins.json').read_text())
        for key, pin in pins.items():
            r = json.loads((HERE/'results'/(key+'.json')).read_text())
            self.assertEqual(r['pin'], pin)
            self.assertEqual(r['scanned'], sum(p.endswith('.lean') for p in r['inputs']))
            self.assertEqual(sum(r['counts'].values()), sum(map(len, r['signals'].values())))
            if pin.get('source_index'):
                self.assertEqual(r['source_index'], pin['source_index'])
                self.assertEqual(r['scanned'], pin['lean_files'])
            self.assertEqual(r['dependency_closure'], 'unknown')
            self.assertEqual(r['semantic_verdict'], 'unknown')

    def test_proofnet_accounting(self):
        result = json.loads((HERE/'results/proof.json').read_text())['benchmark']
        self.assertEqual(sum(result['verdicts'].values()), 205)
        for name, row in result['modes'].items():
            self.assertEqual(row['tp']+row['fn'], 205)
            self.assertEqual(row['fp']+row['tn'], 162)
            self.assertEqual(len(set(row['flagged'])), row['tp']+row['fp'])
        self.assertEqual(result['modes']['statement']['flagged'], [])
        self.assertEqual(result['modes']['whole']['specificity'], 0)

    def test_residue_contract(self):
        # ProofNet 29. The intended operation is fixed, not existential.
        from itertools import product
        for n in range(2, 17):
            g = range(n)
            add = lambda x, y: (x + y) % n
            self.assertTrue(all(add(x, 0) == add(0, x) == x and
                                add(x, -x % n) == add(-x % n, x) == 0 for x in g))
            self.assertTrue(all(add(add(x, y), z) == add(x, add(y, z))
                                for x, y, z in product(g, repeat=3)))
            self.assertFalse(any((0*y) % n == 1 for y in g))
