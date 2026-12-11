import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq

from src.blade_twist import transform
from src.cad_audit import inspect_shape, run
from src.propeller_assembly import assemble


class CadAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row = dict(series="B4-55", blades=4, area_ratio=.55,
                       best=dict(diameter_mm=90., pitch_ratio=1.2))
        cls.framework = dict(design=cls.row["best"], stations=transform(cls.row))
        solid, details = assemble(cls.framework)
        cls.assembly = dict(design=cls.row["best"], volume_mm3=solid.Volume(), **details)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"propeller.step"
            cq.exporters.export(solid, str(path))
            cls.shape = cq.importers.importStep(str(path)).val()

    def test_step_surface_measurements(self):
        result = inspect_shape(self.shape, self.row, self.framework, self.assembly)
        self.assertEqual(result["blade_tip_count"], 4)
        self.assertEqual(len(result["sections"]), 16)
        self.assertLess(result["max_surface_distance_mm"], result["coordinate_tolerance_mm"])
        for section in result["sections"]:
            self.assertAlmostEqual(section["pitch_measured_mm"], section["pitch_expected_mm"], places=3)

    def test_mirrored_handedness_rejected(self):
        with self.assertRaisesRegex(ValueError, "Section surface distance"):
            inspect_shape(self.shape.mirror("XZ"), self.row, self.framework, self.assembly)

    def test_wrong_scale_rejected(self):
        with self.assertRaisesRegex(ValueError, "X diameter"):
            inspect_shape(self.shape.scale(.001), self.row, self.framework, self.assembly)

    def test_stale_design_rejected(self):
        stale = dict(self.framework, design=dict(diameter_mm=90., pitch_ratio=1.3))
        with self.assertRaisesRegex(ValueError, "Input design pitch_ratio"):
            inspect_shape(self.shape, self.row, stale, self.assembly)

    def test_failed_run_replaces_passed_status(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"ranking.json").write_text(json.dumps(dict(ranking=[self.row])))
            (root/"framework.json").write_text(json.dumps({"B4-55": self.framework}))
            (root/"assembly.json").write_text(json.dumps({"B4-55": self.assembly}))
            (root/"audit.json").write_text(json.dumps(dict(status="passed")))
            with self.assertRaises(Exception):
                run(root/"ranking.json", root/"framework.json", root, root)
            self.assertEqual(json.loads((root/"audit.json").read_text())["status"], "failed")
