import io
import unittest
from importlib.util import find_spec

from src.match_route import load_case, match_route


@unittest.skipUnless(find_spec("rich"), "Install requirements-terminal.txt to test terminal output")
class TerminalTests(unittest.TestCase):
    def test_narrow_report(self):
        from rich.console import Console
        from src.terminal import THEME, display_route

        case = load_case()
        for limit, expected in [(0.15, "under 10% torque headroom"), (0.10, "torque exceeds")]:
            case["motor"]["max_torque_Nm"] = limit
            output = io.StringIO()
            console = Console(file=output, width=52, theme=THEME, highlight=False)
            display_route(match_route(case, .1, 1.2), console)
            report = output.getvalue()
            self.assertIn(expected, report)
            self.assertIn("0.13533", report)
            self.assertIn("PASS" if limit == .15 else "FAIL", report)
            self.assertNotIn("…", report)
