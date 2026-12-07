import unittest
from src.sensitivity import cases, change, evaluate, load_case, threshold, winner


class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.base = load_case()

    def test_change_isolated(self):
        c = change(self.base,resistance=5)
        self.assertEqual(self.base,load_case())
        for a,b in zip(c["legs"],self.base["legs"]):
            if a["name"]=="harbor":
                self.assertEqual(a,b)
            else:
                self.assertAlmostEqual(a["required_N"],1.05*b["required_N"])
                self.assertEqual(a["inflow_m_s"],b["inflow_m_s"])

    def test_interaction(self):
        for l in change(self.base,wake=.1,deduction=.1)["legs"]:
            self.assertAlmostEqual(l["inflow_m_s"],.9*l["speed_m_s"])
            self.assertAlmostEqual(l["required_N"],l["resistance_N"]/1.8)

    def test_crossings(self):
        for i,expected in enumerate((.064,8.280)):
            r = threshold(self.base,i)
            self.assertAlmostEqual(r,expected,3)
            for dx,ok in ((-.01,True),(.01,False)):
                t = evaluate(change(self.base,resistance=r+dx))[i]
                self.assertEqual(t["feasible"],ok)
                self.assertEqual(t["total_Wh"] is None,not ok)

    def test_reversals(self):
        rows = {n:winner(evaluate(c)) for n,c in cases(self.base)}
        self.assertEqual(len(rows),14)
        self.assertEqual(rows["Cruise drag +5%"],1)
        self.assertIsNone(rows["Cruise drag +10%"])
        self.assertEqual(rows["RPM cap 1200"],0)
        self.assertEqual(rows["Power cap 18 W"],0)

    def test_duration_only(self):
        for seconds in (30,150):
            pair = evaluate(change(self.base,harbor=seconds))
            self.assertEqual(winner(pair),0)
            for t,orig in zip(pair,evaluate(self.base)):
                self.assertEqual([l["rpm"] for l in t["legs"]],[l["rpm"] for l in orig["legs"]])
                self.assertEqual(sum(l["duration_s"] for l in t["legs"]),180)
