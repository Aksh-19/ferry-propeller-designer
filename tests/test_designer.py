import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.designer import run, DEFAULT_CASE, ROOT, geometry


class DesignerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = Path(cls.tmp.name)
        cls.r = run(DEFAULT_CASE,cls.out)

    def test_exports(self):
        for name in ("designs.csv","convergence.csv","energy.png","report.json"):
            self.assertGreater((self.out/name).stat().st_size,100)
        data = json.loads((self.out/"report.json").read_text())
        self.assertEqual((data["tested"],data["feasible"]),(6807,3587))
        self.assertEqual(data["saved_percent"],0)

    def test_dynamic_pair(self):
        pair = [geometry(self.r[k]) for k in ("route","alternative")]
        self.assertEqual(pair,[(100.2,1.4),(94.5,1.4)])
        self.assertEqual(len(self.r["scenarios"]),14)
        for s in self.r["scenarios"]:
            self.assertEqual(list(map(geometry,s["options"])),pair)
        self.assertIsNone(self.r["scenarios"][4]["best_mm_PD"])

    def test_weighting(self):
        for row in self.r["duty_cycles"]:
            self.assertEqual(row["route_mm_PD"],(100.2,1.4))
            self.assertLessEqual(row["route_Wh"],row["cruise_Wh"])

    def test_undersized(self):
        r = run(ROOT/"examples/undersized_motor.json",self.out/"small")
        self.assertEqual(r["feasible"],0)
        self.assertIsNone(r["route"])
        self.assertIsNone(r["saved_percent"])
        self.assertFalse(r["scenarios"])
        self.assertGreater(r["failures"]["cruise/torque_Nm"],0)
