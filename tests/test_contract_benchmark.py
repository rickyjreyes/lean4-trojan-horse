import unittest
from contract_benchmark import score,EXPECTED
class ContractTests(unittest.TestCase):
    def test_counts(self):
        r={"reports":[dict(root=k,analysis_complete=True) for k in EXPECTED],
           "contracts":[dict(root=k,definitionally_equal=v) for k,v in EXPECTED.items()]}
        self.assertEqual(score(r)["counts"],dict(tp=2,tn=2,fp=0,fn=0,unknown=0))
        r["contracts"][0]["definitionally_equal"]=True
        self.assertEqual(score(r)["counts"]["fn"],1)
        r["reports"][0]["analysis_complete"]=False
        self.assertEqual(score(r)["counts"]["unknown"],1)
