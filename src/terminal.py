"""Shared terminal styling and the single-design crossing report."""
from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

THEME = Theme({"heading": "bold cyan", "pass": "bold green",
               "fail": "bold red", "low": "bold yellow"})


def make_console():
    return Console(theme=THEME, highlight=False)


def display_route(result, console=None):
    console = console or make_console()
    legs = result["legs"]
    title = f"B4-70   |   {result['diameter_m'] * 1000:g} mm   |   P/D {result['pitch_ratio']:g}"
    console.print(title, style="heading")
    feasible = result["feasible"]
    if feasible:
        console.print(f"PASS   Crossing energy: {result['total_Wh']:.4f} Wh "
                      f"({result['total_kWh']:.7f} kWh)", style="pass")
    else:
        console.print("FAIL   Infeasible crossing. No energy score.", style="fail")

    table = Table(box=box.SIMPLE, header_style="heading", padding=(0, 1),
                  width=min(console.width, 72))
    table.add_column("Operating point", ratio=2)
    for leg in legs:
        table.add_column(leg["name"].title(), justify="right", ratio=1)

    def metric(label, field, precision):
        table.add_row(label, *(
            "-" if leg.get(field) is None else f"{leg[field]:.{precision}f}"
            for leg in legs
        ))

    table.add_row("Motor status", *(Text("FAIL", "fail") if leg["failures"]
                                   else Text("PASS", "pass") for leg in legs))
    metric("Duration (s)", "duration_s", 1)
    metric("Distance (m)", "distance_m", 1)
    metric("Vessel energy (Wh)", "energy_Wh", 4)
    table.add_section()
    table.add_row(Text("Per propeller", "heading"))
    metric("Target thrust (N)", "required_N", 4)
    metric("Actual thrust (N)", "achieved_N", 4)
    metric("Speed (RPM)", "rpm", 1)
    metric("Torque (N m)", "torque_Nm", 5)
    metric("Shaft power (W)", "power_W", 2)
    table.add_section()
    table.add_row(Text("Motor headroom", "heading"))
    limits = [("rpm", "Speed", "RPM", 1), ("torque_Nm", "Torque", "N m", 5),
              ("power_W", "Power", "W", 2)]
    warnings = []
    for field, label, unit, digits in limits:
        cells = []
        for leg in legs:
            if "margins" not in leg:
                cells.append("-")
                continue
            remaining = leg["margins"][field]
            limit = leg[field] + remaining
            style = "pass"
            if field in leg["failures"]:
                style = "fail"
                warnings.append(("fail", f"{leg['name'].title()}: {label.lower()} exceeds "
                                 f"{limit:g} {unit} by {abs(remaining):.{digits}f} {unit}."))
            elif remaining < 0.1 * limit:
                style = "low"
                warnings.append(("low", f"{leg['name'].title()}: under 10% {label.lower()} headroom."))
            cells.append(Text(f"{remaining:+.{digits}f}", style))
        table.add_row(f"{label} ({unit})", *cells)
    console.print(table)
    for leg in legs:
        if "margins" not in leg:
            console.print(f"{leg['name'].title()}: {leg['failures'][0]}", style="fail")
    for style, message in warnings:
        console.print(message, style=style)
    console.print("Headroom = motor limit minus demand. Negative means overload.")
