import json
import unittest

from rh_root_graph import PREFIX, analyze


def node(name, kind="theorem", value=(), types=(), meta=(), has_value=True, **kwargs):
    return dict(event="node", name=name, kind=kind, has_value=has_value,
                unsafe=False, partial=False, value=list(value), type=list(types),
                metadata=list(meta)) | kwargs


def receipt(*nodes, count=None):
    n = len(nodes) if count is None else count
    rows = [dict(event="start", root="r", statement="P"), *nodes,
            dict(event="end", root="r", visited=n, discovered=n)]
    return [PREFIX + json.dumps(x) for x in rows]


class RootGraphTest(unittest.TestCase):
    def analyze(self, rows):
        return analyze(rows, root="r", targets=("target", "absent", "type_only"))

    def test_proof_vs_type_paths(self):
        r = self.analyze(receipt(node("r", value=["helper"], types=["type_only"]),
                                 node("helper", value=["target"]), node("target"),
                                 node("type_only", "inductive", has_value=False)))
        self.assertTrue(r["graph_complete"])
        self.assertEqual(len(r["targets"][0]["value_only_path"]), 2)
        self.assertEqual(r["targets"][1]["status"], "not_reachable")
        self.assertIsNone(r["targets"][2]["value_only_path"])

    def test_hidden_body_not_complete(self):
        r = self.analyze(receipt(node("r", value=["helper"]), node("helper", has_value=False)))
        self.assertFalse(r["graph_complete"])
        self.assertEqual(r["bodyless"], ["helper"])
        self.assertEqual(r["targets"][1]["status"], "unknown")

    def test_missing_dependency_not_complete(self):
        r = self.analyze(receipt(node("r", value=["target"])))
        self.assertFalse(r["graph_complete"])
        self.assertEqual(r["missing"], ["target"])

    def test_extra_node_not_complete(self):
        r = self.analyze(receipt(node("r"), node("target")))
        self.assertFalse(r["graph_complete"])
        self.assertEqual(r["targets"][0]["status"], "unknown")

    def test_axiom_dependency(self):
        r = self.analyze(receipt(node("r", value=["fake"]),
                                 node("fake", "axiom", has_value=False)))
        self.assertTrue(r["graph_complete"])
        self.assertEqual(r["unapproved_axioms"], ["fake"])
        self.assertEqual(r["axiom_paths"]["fake"][0]["edge"], "value")

    def test_truncated_receipt_rejected(self):
        with self.assertRaises(ValueError):
            self.analyze(receipt(node("r"))[:-1])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            self.analyze(receipt(node("r"), node("r")))

    def test_count_not_complete(self):
        r = self.analyze(receipt(node("r"), count=2))
        self.assertFalse(r["graph_complete"])


if __name__ == "__main__":
    unittest.main()
