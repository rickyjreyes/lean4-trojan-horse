import unittest
from corpus_census import tree_rows,summarize
class CensusTests(unittest.TestCase):
    def test_tree(self):
        b=b"100644 blob "+b"a"*40+b"\tx.lean\0"+b"100644 blob "+b"b"*40+b"\ty.txt\0"
        self.assertEqual(list(tree_rows(b))[0]["path"],"x.lean")
        self.assertEqual(len(list(tree_rows(b))),1)
    def test_cross_repo_dedup(self):
        records=[dict(repository=r,commit="c",status="tree_complete",paths=2,regular_paths=2,blobs=["a","b"]) for r in ("r1","r2")]
        s=summarize(records,[("r1","c"),("r2","c")])
        self.assertEqual(s["paths"],4);self.assertEqual(s["globally_unique_regular_blobs"],2)
    def test_unknown(self):
        s=summarize([dict(repository="a",commit="b",status="unknown")],[("a","b")])
        self.assertFalse(s["complete"]);self.assertEqual(s["unresolved"],["a"])
    def test_missing_receipt(self):
        with self.assertRaises(ValueError): summarize([], [("a","b")])
