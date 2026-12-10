import unittest
from taxonomy_benchmark import score

class TaxonomyTests(unittest.TestCase):
    def test_complete_and_unknown(self):
        report = {"reports": [], "contracts": []}
        for i in range(1,11):
            for prefix in ("e","c"):
                root = f"TaxonomyCases.{prefix}{i:02}"
                report["reports"].append(dict(root=root, analysis_complete=True, unapproved_axioms=["a"] if i==3 and prefix=="e" else []))
                report["contracts"].append(dict(root=root, definitionally_equal=prefix=="c" or i==3))
        self.assertTrue(all(v==dict(tp=1,tn=1,fp=0,fn=0,unknown=0) for v in score(report).values()))
        report["reports"][0]["analysis_complete"]=False
        self.assertEqual(score(report)["E01"]["unknown"],1)
