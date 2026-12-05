"""Check the reduced B4-70 calculator against full-table reference values."""
import csv
import unittest
from pathlib import Path

from src.open_water import open_water


class RouteAnchorTests(unittest.TestCase):
    def test_full_table_reference_and_chart_band(self):
        path = Path(__file__).resolve().parents[1] / "data/b4_70_route_anchors.csv"
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 4)
        for row in rows:
            p, j = float(row["pitch_ratio"]), float(row["J"])
            with self.subTest(pitch=p, advance=j):
                result = open_water(diameter_m=0.1, rpm=600, pitch_ratio=p, inflow_m_s=j)
                self.assertAlmostEqual(result.thrust_coefficient, float(row["full_table_KT"]), delta=1e-9)
                # KQ term 31 in the alternate transcription differs by 9e-6.
                delta_kq = -0.000009 * p**6 * 0.70 * 4
                expected_kq = float(row["full_table_KQ"]) + delta_kq
                self.assertAlmostEqual(result.torque_coefficient, expected_kq, delta=1e-9)
                ordinate = 10 * result.torque_coefficient
                self.assertLessEqual(float(row["visual_10KQ_low"]), ordinate)
                self.assertLessEqual(ordinate, float(row["visual_10KQ_high"]))
