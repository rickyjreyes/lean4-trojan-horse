import unittest
from heldout_metrics import evaluate

class MetricsTests(unittest.TestCase):
    def test_missing_positive_not_counted_as_negative(self):
        labels=[dict(id=str(i),mechanism="E01",defect=v) for i,v in enumerate([True,True,False,False,None])]
        observations=[dict(id="0",defect=True),dict(id="2",defect=True),dict(id="3",defect=False)]
        row=evaluate(labels,observations)["E01"]
        self.assertEqual((row["tp"],row["fp"],row["tn"],row["fn"]),(1,1,1,0))
        self.assertEqual(row["unknown_positive"],1)
        self.assertEqual(row["unknown_label"],1)
        self.assertEqual(row["recall_lower_bound"],.5)
        self.assertEqual(row["recall_upper_bound"],1)
        self.assertEqual(row["coverage"],.6)
    def test_unregistered_case_and_duplicate_rejected(self):
        with self.assertRaises(ValueError): evaluate([], [dict(id="x")])
        with self.assertRaises(ValueError): evaluate([dict(id="x"),dict(id="x")],[])
