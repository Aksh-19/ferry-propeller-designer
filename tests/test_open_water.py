import math
import unittest
from src.open_water import open_water


def at(j=0.6, **changes):
    args = dict(diameter_m=0.1, pitch_ratio=1.0, rpm=1200, inflow_m_s=2*j)
    args.update(changes)
    return open_water(**args)


class OpenWaterTests(unittest.TestCase):
    def test_dimensional_example_from_chart(self):
        point = at()
        self.assertAlmostEqual(point.advance_ratio, 0.6)
        # Rounded chart interval +/-0.01 on KT and 10KQ, carried into SI units.
        self.assertAlmostEqual(point.thrust_N, 9.2, delta=0.4)
        self.assertAlmostEqual(point.torque_Nm, 0.148, delta=0.004)
        self.assertAlmostEqual(point.shaft_power_W, 18.598, delta=0.503)
        self.assertAlmostEqual(point.open_water_efficiency,
                               point.thrust_N * 1.2 / point.shaft_power_W)

    def test_static_and_pitch(self):
        self.assertEqual(at(0).open_water_efficiency, 0)
        self.assertGreater(at(pitch_ratio=1.2).thrust_N, at().thrust_N)

    def test_geometry_scaling_at_fixed_advance_ratio(self):
        base = at()
        larger = at(diameter_m=0.2, inflow_m_s=2.4)
        self.assertAlmostEqual(larger.thrust_N / base.thrust_N, 16)
        self.assertAlmostEqual(larger.torque_Nm / base.torque_Nm, 32)

    def test_invalid_inputs(self):
        for args in [dict(rpm=0), dict(pitch_ratio=.5), dict(inflow_m_s=-1),
                     dict(diameter_m=0), dict(density_kg_m3=math.nan),
                     dict(inflow_m_s=4), dict(pitch_ratio=.6, inflow_m_s=2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                at(**args)

    def test_phase_one_thrust_targets(self):
        for va, rpm, thrust in [(1.451505,945.6,1.7368),(2.155265,1498.5,6.1579)]:
            self.assertAlmostEqual(at(inflow_m_s=va, rpm=rpm).thrust_N, thrust, delta=.002)
