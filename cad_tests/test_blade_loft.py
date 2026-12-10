import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.blade_twist import transform
from src.blade_loft import build, loft


class BladeLoftTests(unittest.TestCase):
    def test_roundtrip_and_scaling(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"framework.json"
            volumes = []
            for diameter in (90,108):
                data = {}
                for name in ("B4-55","B4-70"):
                    row = dict(series=name,blades=4,area_ratio=int(name[-2:])/100,
                               best=dict(diameter_mm=diameter,pitch_ratio=1.2))
                    data[name] = dict(design=row["best"],stations=transform(row))
                path.write_text(json.dumps(data))
                report = build(path,Path(tmp))
                volumes.append(report["B4-55"]["volume_mm3"])
                self.assertGreater(report["B4-70"]["volume_mm3"],volumes[-1])
            self.assertTrue(math.isclose(volumes[1]/volumes[0],1.2**3,rel_tol=1e-4))

    def test_missing_stations(self):
        with self.assertRaises(ValueError):
            loft(dict(design=dict(diameter_mm=100),stations=[]))
