import json
from pathlib import Path
import unittest
from rh_placeholder_witness import MANIFEST, check

SNAPSHOT = Path(__file__).resolve().parents[1] / 'rh-snapshot'


@unittest.skipUnless(SNAPSHOT.exists(), 'requires independently obtained original tree')
class PlaceholderWitnessTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text())

    def test_actual_source(self):
        out = check(self.manifest, lambda p: (SNAPSHOT/p).read_bytes())
        self.assertEqual(out['verified_source_blobs'], 19)
        self.assertEqual(out['terminal_theorem_invalidity'], 'not_established')

    def test_changed_blob_fails_closed(self):
        first = next(iter(self.manifest['sources']))
        def read(p):
            return (SNAPSHOT/p).read_bytes() + (b'\n' if p == first else b'')
        with self.assertRaisesRegex(ValueError, 'blob mismatch'):
            check(self.manifest, read)

    def test_broken_chain_fails_closed(self):
        self.manifest['paths']['producer'][0]['reference'] = 'riemannHypothesis'
        with self.assertRaises(ValueError):
            check(self.manifest, lambda p: (SNAPSHOT/p).read_bytes())
