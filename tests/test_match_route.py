import math
import unittest

from src.match_route import ROOT, load_case, match_route


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.case = load_case()

    def test_hand_check(self):
        trip = match_route(self.case, .1, 1)
        self.assertTrue(trip["feasible"])
        self.assertAlmostEqual(trip["total_Wh"], 1.4034, delta=.0001)
        self.assertAlmostEqual(trip["total_kWh"], trip["total_Wh"] / 1000)
        for row, resistance, rpm in zip(trip["legs"], [3.30, 11.70], [945.6, 1498.5]):
            self.assertAlmostEqual(row["achieved_N"] * 1.9, resistance)
            self.assertAlmostEqual(row["rpm"], rpm, delta=.1)
            self.assertAlmostEqual(row["power_W"], math.tau * row["torque_Nm"] * row["rpm"] / 60)

    def test_duration(self):
        before = match_route(self.case, .1, 1)["legs"]
        self.case["legs"][0]["duration_s"] *= 2
        after = match_route(self.case, .1, 1)["legs"]
        self.assertEqual(after[0]["energy_Wh"], 2 * before[0]["energy_Wh"])
        self.assertEqual(after[1], before[1])

    def test_underpowered(self):
        trip = match_route(load_case(ROOT / "examples/undersized_motor.json"), .1, 1)
        self.assertFalse(trip["feasible"])
        self.assertFalse(trip["legs"][0]["failures"])
        self.assertEqual(trip["legs"][1]["failures"], ["torque_Nm"])
        self.assertIsNone(trip["legs"][1]["energy_Wh"])
        self.assertIsNone(trip["total_Wh"])
        self.assertIsNone(trip["total_kWh"])

    def test_all_limits_reported(self):
        self.case["motor"].update(max_rpm=1000, max_power_W=10, max_torque_Nm=.09)
        result = match_route(self.case, .1, 1)
        self.assertCountEqual(result["legs"][1]["failures"], ["rpm", "power_W", "torque_Nm"])

    def test_equal_thrust(self):
        a, b = [match_route(self.case, .1, pitch)["legs"][1] for pitch in (1, 1.2)]
        self.assertAlmostEqual(a["achieved_N"], b["achieved_N"])
        self.assertLess(b["rpm"], a["rpm"])
        self.assertGreater(b["torque_Nm"], a["torque_Nm"])
        self.assertLess(b["power_W"], a["power_W"])

    def test_envelope(self):
        for d, p in [(.07, 1), (.13, 1), (.1, 1.5)]:
            with self.assertRaises(ValueError):
                match_route(self.case, d, p)
