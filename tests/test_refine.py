import unittest
from unittest.mock import patch
from src.refine import refine, load_case, geometry, torque_reserve


class RefinementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = load_case()
        cls.grid, cls.history, cls.result, cls.near, cls.trips = refine(cls.case)

    def test_nested_search(self):
        self.assertEqual([h[1] for h in self.history[:4]], [25,441,1681,6561])
        self.assertEqual(len(set(map(geometry,self.trips))),len(self.trips))
        values = [h[3]["total_Wh"] for h in self.history]
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertTrue(all(80 <= d <= 120 and .6 <= p <= 1.4 for d,p in map(geometry,self.trips)))

    def test_reference_case(self):
        self.assertEqual(geometry(self.result["route"]), (100.2,1.4))
        self.assertEqual(self.result["saved_percent"],0)
        self.assertAlmostEqual(self.result["route"]["total_Wh"],1.30397589,7)

    def test_tradeoff(self):
        cutoff = self.result["route"]["total_Wh"]*1.01
        self.assertEqual(set(map(geometry,self.near)), {geometry(t) for t in self.trips
                         if t["feasible"] and t["total_Wh"] <= cutoff})
        self.assertGreater(max(torque_reserve(t,self.case) for t in self.near),6)

    @patch("src.refine.LEVELS",(4,))
    def test_no_feasible(self):
        case = load_case()
        case["motor"]["max_torque_Nm"] = .0001
        _, history, result, near, _ = refine(case)
        self.assertIsNone(result["route"])
        self.assertFalse(near)
        self.assertEqual(len(history),1)
