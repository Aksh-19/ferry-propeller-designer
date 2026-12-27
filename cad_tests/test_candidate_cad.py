import unittest

from src.blade_sections import sections
from src.blade_twist import transform
from src.candidate_cad import candidate, choose, ranked_samples
from src.series import families
from src.match_route import load_case


class CandidateSelectionTests(unittest.TestCase):
    def test_two_candidates_from_only_feasible_family(self):
        case = load_case()
        case["motor"]["max_torque_Nm"] = .0986
        samples = ranked_samples(case, families())
        self.assertEqual({sample[1] for sample in samples}, {(3,.50)})
        first, second = choose(samples)
        self.assertEqual(first[1], second[1])
        self.assertNotEqual(first[2:], second[2:])
        self.assertEqual(second, choose(samples, rank=2)[0])
        self.assertEqual(choose([first]), [first])
        with self.assertRaisesRegex(ValueError, "No sampled candidate"):
            choose([])

    def test_direct_selection_and_motor_limits(self):
        case = load_case()
        weights = families()
        row = candidate(case, weights, (3,.50), 102.25, 1.4)
        self.assertEqual(row["blades"], 3)
        self.assertAlmostEqual(row["best"]["total_Wh"], 1.290544, places=6)
        case["motor"]["max_torque_Nm"] = .001
        with self.assertRaisesRegex(ValueError, "infeasible"):
            candidate(case, weights, (3,.50), 102.25, 1.4)

    def test_family_section_geometry(self):
        for z,area,chord,thickness in [(3,.5,2.168,.0171),(5,.6,2.144,.0141)]:
            row = dict(series=f"B{z}-{round(area*100)}", blades=z, area_ratio=area,
                       best=dict(diameter_mm=100., pitch_ratio=1.2))
            profile = sections(row)[5]
            self.assertAlmostEqual(profile["chord_mm"], chord*100*area/z)
            self.assertAlmostEqual(profile["tmax_mm"], thickness*100)
            self.assertTrue(all(s["pitch_mm"] == 120. for s in transform(row)))
