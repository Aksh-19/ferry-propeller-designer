import unittest
import numpy as np
from src.series import ROOT, load_case, families, evaluate, run
from src.match_route import match_route
from src.open_water import _terms


class SeriesTests(unittest.TestCase):
    def test_weights(self):
        data = families()
        self.assertEqual(len(data),6)
        self.assertEqual(len(data[4,.7]),len(_terms()))
        for a,b in zip(data[4,.7],_terms()):
            self.assertEqual(a[:3],b[:3])
            self.assertAlmostEqual(a[3],b[3],12)

    def test_scalar_agreement(self):
        case = load_case()
        d,p = np.meshgrid(np.linspace(.08,.12,9),np.linspace(.6,1.4,9))
        d,p = d.ravel(),p.ravel()
        e,_ = evaluate(case,families()[4,.7],d,p)
        for x,y,z in zip(d,p,e):
            t = match_route(case,float(x),float(y))
            self.assertEqual(t["feasible"],np.isfinite(z))
            if t["feasible"]:
                self.assertAlmostEqual(t["total_Wh"],z,8)

    def test_crossing(self):
        rows = run(load_case())
        self.assertEqual(rows[0]["series"],"B4-55")
        self.assertAlmostEqual(rows[0]["best"]["total_Wh"],1.288747,6)
        for r in rows:
            for l in r["best"]["legs"]:
                self.assertAlmostEqual(l["achieved_N"],l["required_N"],7)
                self.assertGreaterEqual(min(l["rpm_left"],l["Nm_left"],l["W_left"]),0)
        self.assertAlmostEqual(next(r for r in rows if r["series"]=="B4-70")["best"]["total_Wh"],1.30397589,7)

    def test_low_torque(self):
        case = load_case(ROOT/"examples/undersized_motor.json")
        rows = run(case)
        self.assertEqual({r["series"] for r in rows if r["best"]},{"B3-50","B4-55","B5-60"})
        case["motor"]["max_torque_Nm"] = .001
        self.assertTrue(all(r["best"] is None for r in run(case)))
