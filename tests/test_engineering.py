import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import guide
from src.engineering import Limits, study
from src.match_route import load_case, DEFAULT_CASE


class EngineeringTests(unittest.TestCase):
    def test_report_only(self):
        case = load_case()
        report = study(case, Limits(static_kpa=103, vapor_kpa=3))
        design = report["screened"]
        self.assertEqual(design, report["original"])
        self.assertAlmostEqual(design["total_Wh"], 1.288747, 6)
        self.assertNotIn("gap_mm", design)
        for leg in design["legs"]:
            nd = .1006 * leg["rpm"]/60
            self.assertAlmostEqual(leg["tip_m_s"], math.pi*nd)
            self.assertAlmostEqual(leg["sigma_n"], 200000/(case["density"]*nd**2))
            self.assertAlmostEqual(leg["expanded_loading_pa"], leg["disc_loading_pa"]/.55)

    def test_menu_and_saved_results(self):
        with TemporaryDirectory() as tmp, patch("src.engineering.ROOT", Path(tmp)):
            with patch("builtins.input", side_effect=["6","5","2","6.1","2","55","6","1"]):
                guide.studies(DEFAULT_CASE, load_case())
            report = json.loads(next(Path(tmp).rglob("report.json")).read_text())
        self.assertEqual(len(report["families"]), 6)
        self.assertIn("cruise torque reserve", report["original"]["failed_limits"])
        design = report["screened"]
        self.assertAlmostEqual(design["diameter_mm"], 96.5)
        self.assertAlmostEqual(design["gap_mm"], 6.75)
        self.assertFalse(design["failed_limits"])
        for leg in design["legs"]:
            self.assertNotIn("sigma_n", leg)
            self.assertLessEqual(leg["tip_m_s"], 6.1)
            for field in ("rpm", "torque", "power"):
                self.assertGreaterEqual(leg[field+"_reserve_pct"], 5)

    def test_impossible_limits(self):
        for limits in (Limits(tip_m_s=1), Limits(axis_to_hull_mm=39, minimum_gap_mm=1)):
            report = study(load_case(), limits)
            self.assertIsNotNone(report["original"])
            self.assertIsNone(report["screened"])

    def test_invalid_limits(self):
        for kwargs in (dict(reserve_pct=100), dict(tip_m_s=-1), dict(minimum_gap_mm=1),
                       dict(static_kpa=1, vapor_kpa=2), dict(tip_m_s=math.nan)):
            with self.assertRaises(ValueError):
                Limits(**kwargs)

    def test_no_motor_match(self):
        case = load_case()
        case["motor"]["max_torque_Nm"] = .001
        report = study(case, Limits())
        self.assertIsNone(report["original"])
        self.assertIsNone(report["screened"])
