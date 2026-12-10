import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.blade_twist import build, position, transform


def design(name,diameter):
    return dict(series=name,blades=4,area_ratio=int(name[-2:])/100,
                best=dict(diameter_mm=diameter,pitch_ratio=1.4))


class TwistTests(unittest.TestCase):
    def test_pitch_and_radius(self):
        stations = transform(design("B4-55",100.6))
        self.assertAlmostEqual(stations[0]["pitch_mm"],115.77048)
        self.assertAlmostEqual(stations[5]["pitch_mm"],140.84)
        for g in stations:
            for side in ("face","back"):
                for x,y,z in g[side]:
                    self.assertAlmostEqual(math.hypot(x,y),g["radius_mm"],places=8)

    def test_unwrapped_pitch_and_rake(self):
        radius = 20
        beta = math.atan2(100,2*math.pi*radius)
        x,y,z = position(3,0,radius,10,beta)
        anchor = position(10,0,radius,10,beta)
        self.assertAlmostEqual(anchor[2],-radius*math.tan(math.radians(15)))
        turn = math.atan2(y,x)
        self.assertGreater(turn,0)
        self.assertAlmostEqual(2*math.pi*(z-anchor[2])/turn,100)

    def test_step_roundtrip(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            path = out/"ranking.json"
            path.write_text(json.dumps(dict(ranking=[design("B4-55",100.6),design("B4-70",100.2)])))
            data = build(path,out)
            self.assertEqual(len(data["B4-55"]["stations"]),8)
            self.assertTrue((out/"B4-70_framework.step").is_file())
