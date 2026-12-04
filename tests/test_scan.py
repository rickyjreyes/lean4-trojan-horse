import unittest
from scan import scan_text, scan
from dashboard import render
from pathlib import Path
from tempfile import TemporaryDirectory

class ScannerTest(unittest.TestCase):
    def test_comments_and_strings(self):
        src = '-- sorry\n/- axiom nope /- sorry -/ -/\ndef msg := "sorry"\naxiom realA : False\ndef accepts := fun _ => True\n'
        hits = list(scan_text(src, 'T.lean'))
        self.assertEqual({(x['category'], x['line']) for x in hits},
                         {('axiom_declaration', 4), ('constant_true_lambda', 5)})

    def test_placeholder(self):
        hits = list(scan_text('theorem t : True := by\n  sorry', 'T.lean'))
        self.assertEqual(hits[0]['line'], 2)
        self.assertEqual(hits[0]['column'], 3)

    def test_boolean(self):
        hits = list(scan_text('def accepts := fun _ => true', 'T.lean'))
        self.assertEqual(hits[0]['category'], 'constant_boolean_lambda')

    def test_inventory(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / 'T.lean').write_text('def accepts := fun _ => True\n')
            (root / '.lake').mkdir()
            (root / '.lake' / 'dep.lean').write_text('sorry')
            report = scan(root, 'C001')
            self.assertEqual(report['files_scanned'], 1)
            self.assertEqual(report['lines_scanned'], 1)
            self.assertIsNone(report['confirmed_headline_defects'])
            self.assertEqual(report['skipped'], ['.lake/dep.lean'])

    def test_unknown_not_zero(self):
        self.assertIn('| — | — | — | — | — | Not audited |',
                      render([{'id':'C001','topic':'RH'}], []))

if __name__ == '__main__':
    unittest.main()
