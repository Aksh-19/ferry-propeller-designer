import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import guide


class GuidedRouteTests(unittest.TestCase):
    def test_new_route_uses_original_model_and_reopens(self):
        with TemporaryDirectory(dir=guide.ROOT) as tmp, patch.object(guide, "SAVED", Path(tmp)):
            responses = ["My ferry", "2.97", "2.5", "4.41", ".5", "2", "1800", ".2", "25"]
            with patch("builtins.input", side_effect=responses):
                path = guide.create_route()
            with patch("builtins.input", side_effect=["Open a saved", "My ferry"]):
                self.assertEqual(guide.pick_route(), path)
            case = guide.load_case(path)
            self.assertEqual([leg["duration_s"] for leg in case["legs"]], [150, 30])
            self.assertEqual(case["motor"]["max_torque_Nm"], .2)
            self.assertAlmostEqual(case["legs"][0]["resistance_N"], 3.3)

    def test_back_during_entry_does_not_save_partial_route(self):
        with TemporaryDirectory(dir=guide.ROOT) as tmp, patch.object(guide, "SAVED", Path(tmp)):
            with patch("builtins.input", side_effect=["Trial", "back"]), self.assertRaises(guide.Back):
                guide.create_route()
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_invalid_numbers_reprompt(self):
        with patch("builtins.input", side_effect=["nan", "-1", "abc", "3.5"]):
            self.assertEqual(guide.number("Minutes", 1), 3.5)
