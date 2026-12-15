import json
from pathlib import Path
import tempfile
import unittest

from rh_closure import HERE, controls, inspect, read_inputs


class ClosureTests(unittest.TestCase):
    def test_controls(self):
        receipt = json.loads((HERE / "result.json").read_text())
        self.assertEqual(controls(), receipt["bounded_controls"])

    def test_evidence_boundaries(self):
        receipt = json.loads((HERE / "result.json").read_text())
        pins = json.loads((HERE / "pins.json").read_text())
        self.assertEqual(len(pins["inputs"]), receipt["blob_count"])
        self.assertEqual(len(pins["sites"]), len(pins["route"])-1)
        self.assertEqual(sum(receipt["proofnet_strength"].values()), 205)
        self.assertEqual(receipt["complete_region_certificates"], 0)
        self.assertIn("Detect", receipt["historical_display_clips"]["def"])
        self.assertNotIn("zero_density_box", receipt["historical_display_clips"]["theorem"])

    def test_missing_and_changed_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            with self.assertRaises(FileNotFoundError):
                read_inputs(folder)
            first = next(iter(json.loads((HERE / "pins.json").read_text())["inputs"]))
            (folder / first).write_text("changed")
            with self.assertRaises(ValueError):
                read_inputs(folder)

    def test_truncated_route(self):
        with self.assertRaises(ValueError):
            inspect({"route": ["rh"], "sites": []}, {})
