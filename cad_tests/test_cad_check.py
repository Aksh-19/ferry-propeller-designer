import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.cad_check import inspect, run, sleeve


class StepTests(unittest.TestCase):
    def test_round_trip(self):
        with TemporaryDirectory() as tmp:
            result = run(Path(tmp))
            self.assertEqual(result["valid_solids"],1)
            self.assertEqual(result["reopened"]["bore_mm"],10)
            self.assertTrue((Path(tmp)/result["step"]).is_file())

    def test_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            sleeve(10,10)

    def test_wrong_scale(self):
        with self.assertRaises(ValueError):
            inspect(sleeve(3,1,2))

    def test_wrong_bore(self):
        with self.assertRaises(ValueError):
            inspect(sleeve(bore=12))
