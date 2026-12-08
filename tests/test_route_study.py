import unittest
import numpy as np
from src.route_study import inputs, durations, score, study


class RouteStudyTests(unittest.TestCase):
    def test_distance(self):
        base,legs = inputs()
        t = durations(base,legs[4.41],legs[5.87])["fixed-distance"]
        self.assertAlmostEqual(t[0]*legs[4.41]["speed_m_s"],91.674)
        self.assertAlmostEqual(t[1]*legs[5.87]["speed_m_s"],272.244)

    def test_common_candidates(self):
        s = score(np.array([3,6,1]),np.array([19,18,1]),np.array([True,True,False]),(60,120),2)
        self.assertEqual(s[:2],(0,1))
        self.assertAlmostEqual(s[3],1.4)
        self.assertAlmostEqual(s[4],100/42)

    def test_grid(self):
        rows = study(9)
        self.assertEqual(len(rows),450)
        self.assertTrue(any(not r["feasible"] for r in rows))
        for r in rows:
            if r["feasible"]:
                self.assertGreaterEqual(r["saving_pct"],0)
            else:
                self.assertNotIn("saving_pct",r)
