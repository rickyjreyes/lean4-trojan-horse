import unittest

from rh_value_chains import verify_edges


class ValueChainTests(unittest.TestCase):
    def test_direct_value_chain(self):
        result = verify_edges([["RH", "A", "B"]], [
            {"src": "RH", "dst": "A", "via": "value"},
            {"src": "A", "dst": "B", "via": "value"},
        ])
        self.assertEqual(result["distinct_value_edges"], 2)

    def test_type_edge_does_not_count(self):
        with self.assertRaisesRegex(ValueError, "Missing direct value edges"):
            verify_edges([["RH", "A"]], [{"src": "RH", "dst": "A", "via": "type"}])

    def test_reverse_edge_does_not_count(self):
        with self.assertRaises(ValueError):
            verify_edges([["RH", "A"]], [{"src": "A", "dst": "RH", "via": "value"}])
