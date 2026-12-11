import math
import unittest

from src.blade_twist import transform
from src.propeller_assembly import assemble


class PropellerAssemblyTests(unittest.TestCase):
    def test_join_and_scale(self):
        volumes = []
        for diameter in (90, 108):
            row = dict(series="B4-55", blades=4, area_ratio=.55,
                       best=dict(diameter_mm=diameter, pitch_ratio=1.2))
            solid, report = assemble(dict(design=row["best"], stations=transform(row)))
            self.assertEqual(len(solid.Solids()), 1)
            self.assertTrue(solid.isValid())
            self.assertTrue(all(v > 0 for v in report["blade_hub_overlap_mm3"]))
            self.assertAlmostEqual(report["diameter_x_mm"], diameter, places=3)
            volumes.append(solid.Volume())
        self.assertTrue(math.isclose(volumes[1]/volumes[0], 1.2**3, rel_tol=1e-4))
