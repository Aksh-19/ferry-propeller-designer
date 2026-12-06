import unittest

from src.feasibility import cell, screen
from src.match_route import ROOT, load_case


class FeasibilityTests(unittest.TestCase):
    def test_reference_grid(self):
        trips = screen(load_case())
        self.assertEqual(len(trips), 25)
        self.assertEqual(len({(t["diameter_m"], t["pitch_ratio"]) for t in trips}), 25)
        self.assertEqual(sum(t["feasible"] for t in trips), 10)
        for trip in trips:
            passed = all(not leg["failures"] for leg in trip["legs"])
            self.assertEqual(trip["feasible"], passed)
            self.assertEqual(trip["total_Wh"] is not None, passed)

    def test_one_pitch_and_combined_limits(self):
        case = load_case()
        self.assertEqual([cell(t) for t in screen(case, [1.0])], ["R","OK","OK","OK","T"])
        self.assertEqual(cell(screen(case, [0.6])[-1]), "RTP")

    def test_empty_feasible_set(self):
        trips = screen(load_case(ROOT / "examples/undersized_motor.json"))
        self.assertTrue(all(t["total_Wh"] is None for t in trips))
