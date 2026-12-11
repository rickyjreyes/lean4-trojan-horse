import unittest
from ablation import classify

class AblationTests(unittest.TestCase):
    def test_outcomes(self):
        base = dict(baseline_commit="a"*40, baseline_build="pass",
                    patch_sha256="b"*64, environment_match=True,
                    post_build="pass", contract="pass",
                    dependency_audit="pass", trust_audit="pass")
        for changes, expected in [
            ({}, "removal_verified"),
            ({"post_build": "fail"}, "build_sensitive"),
            ({"contract": "fail"}, "semantic_regression"),
            ({"contract": "unknown"}, "unknown"),
            ({"environment_match": False}, "unknown"),
            ({"trust_audit": "fail"}, "unknown"),
            ({"baseline_build": "unknown"}, "unknown"),
        ]:
            with self.subTest(changes=changes):
                self.assertEqual(classify(dict(base, **changes)), expected)

if __name__ == "__main__":
    unittest.main()
