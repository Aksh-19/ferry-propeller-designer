import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.blade_sections import sections,build


def entry(area,d):
    return dict(series=f"B4-{round(area*100)}",blades=4,area_ratio=area,best=dict(diameter_mm=d))


class SectionTests(unittest.TestCase):
    def test_station(self):
        a = sections(entry(.55,100.6))[5]
        self.assertAlmostEqual(a["r_R"],.7)
        self.assertAlmostEqual(a["chord_mm"],2.144*100.6*.55/4)
        self.assertAlmostEqual(a["tmax_mm"],.0156*100.6)

    def test_shapes(self):
        for g in sections(entry(.70,100.2)):
            self.assertEqual(len(g["face"]),20)
            xs = [x for x,y in g["face"]]
            self.assertTrue(all(a<b for a,b in zip(xs,xs[1:])))
            thick = [b[1]-a[1] for a,b in zip(g["face"],g["back"])]
            self.assertEqual(thick[0],0)
            self.assertEqual(thick[-1],0)
            self.assertGreater(min(thick[1:-1]),0)
            self.assertAlmostEqual(max(thick),g["tmax_mm"])

    def test_no_winner(self):
        with self.assertRaises(ValueError):
            sections(dict(entry(.55,100),best=None))

    def test_export(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"ranking.json"
            path.write_text(json.dumps(dict(ranking=[entry(.55,100.6),entry(.7,100.2)])))
            self.assertEqual(len(build(path,Path(tmp))),2)
