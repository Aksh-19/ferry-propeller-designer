import unittest

from src.optimize import compare, load_case, power, screen
from src.match_route import ROOT


class ObjectiveTests(unittest.TestCase):
    def test_default_pair(self):
        result = compare(screen(load_case()))
        self.assertEqual(len(result["ranked"]), 10)
        best = result["route"]
        self.assertEqual((best["diameter_m"], best["pitch_ratio"]), (.1, 1.4))
        self.assertEqual(result["boundaries"], ["pitch_ratio"])
        self.assertAlmostEqual(best["total_Wh"], 1.30436, places=5)
        self.assertEqual(result["saved_Wh"], 0)
        for leg in ("harbor", "cruise"):
            self.assertEqual(power(best, leg), min(power(t, leg) for t in result["ranked"]))

    def test_different_objectives_on_restricted_grid(self):
        case = load_case()
        case["diameters"] = [.09, .1]
        case["legs"].reverse()
        case["legs"][1]["duration_s"] = 1800
        result = compare(screen(case, [1.2]))
        self.assertEqual(result["route"]["diameter_m"], .09)
        self.assertEqual(result["cruise"]["diameter_m"], .1)
        self.assertGreater(result["saved_Wh"], 0)

    def test_no_feasible_design(self):
        result = compare(screen(load_case(ROOT / "examples/undersized_motor.json")))
        self.assertFalse(result["ranked"])
        for key in ("route", "cruise", "saved_percent"):
            self.assertIsNone(result[key])
