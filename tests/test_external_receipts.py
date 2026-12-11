import tempfile
import unittest
from external_receipts import verify_target

class ReceiptTests(unittest.TestCase):
    def test_missing_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            t=dict(id="t",repository="o/r",commit="a",project="p",roots=["a","b"],permitted_axioms=[])
            r=verify_target(t,d)
            self.assertEqual(r["registered_roots"],2)
            self.assertEqual(r["structurally_reviewable"],0)
            self.assertTrue(all(x["status"]=="unknown" for x in r["rows"]))
            t["roots"]=[]
            with self.assertRaises(ValueError): verify_target(t,d)
