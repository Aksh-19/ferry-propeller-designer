"""Interactive terminal for route design, studies and candidate CAD."""
import csv
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import mkdtemp

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .match_route import DEFAULT_CASE, ROOT, load_case, match_route
from .terminal import display_route, make_console

console = make_console()
SAVED = ROOT / "results/guided_routes"
FAMILIES = ["B3-50", "B3-65", "B4-55", "B4-70", "B5-60", "B5-75"]


class Back(Exception):
    pass


def ask(prompt, default=None):
    hint = f" [{default}]" if default is not None else ""
    answer = input(prompt + hint + ": ").strip()
    if answer.casefold() in ("quit", "exit"):
        raise SystemExit
    if answer.casefold() == "back":
        raise Back
    return answer or (str(default) if default is not None else "")


def menu(title, options, default=None):
    console.print(Text(title, style="bold cyan"))
    for index, option in enumerate(options, 1):
        console.print(Text(f"  {index:>2}   {option}"))
    while True:
        value = ask("Choose a number or type an option", default).casefold()
        if value.isascii() and value.isdigit() and len(value) <= 6:
            index = int(value)-1
            if 0 <= index < len(options):
                return index
        if value:
            matches = [i for i,item in enumerate(options) if item.casefold().startswith(value)]
            if len(matches) == 1:
                return matches[0]
        console.print("Please choose one of the options shown.")


def number(label, default, low=0, high=math.inf, integer=False, include_low=False):
    while True:
        try:
            value = float(ask(label, default))
        except ValueError:
            value = math.nan
        if math.isfinite(value) and (value >= low if include_low else value > low) and value <= high:
            if not integer or value.is_integer():
                return int(value) if integer else value
        console.print(f"Enter a {'whole ' if integer else ''}number "
                      f"{'at least' if include_low else 'above'} {low:g}"
                      + (f" and at most {high:g}." if math.isfinite(high) else "."))


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf8")


def route_name(path):
    data = read(path)
    return data.get("display_name") or path.stem.replace("_", " ").title()


def create_route():
    crossing = read(DEFAULT_CASE)
    hull = read(ROOT/crossing["propulsion_case"])
    with (ROOT/hull["resistance_csv"]).open(encoding="utf8", newline="") as stream:
        speeds = [float(row["speed_kn"]) for row in csv.DictReader(stream)]
    name = ask("What would you like to call this crossing?", "My crossing")
    console.print("Delft 372 model hull. Choose a measured speed for each leg.")
    for leg in hull["legs"]:
        labels = [f"{v:g} knots" for v in speeds]
        index = menu(f"{leg['name'].title()} speed", labels, speeds.index(leg["speed_kn"])+1)
        leg["speed_kn"] = speeds[index]
        timing = next(item for item in crossing["legs"] if item["name"] == leg["name"])
        timing["duration_s"] = number(f"Minutes at {leg['name']} speed", timing["duration_s"]/60)*60
    motor = crossing["motor_per_shaft"]
    console.print(f"Each shaft has limits of {motor['max_rpm']} RPM, "
                  f"{motor['max_torque_Nm']} N m and {motor['max_power_W']} W.")
    if menu("Motor for this trip", ["Keep these limits", "Enter my own limits"], 1):
        for field,label in (("max_rpm","Maximum shaft RPM"), ("max_torque_Nm","Maximum torque (N m)"),
                            ("max_power_W","Maximum mechanical power (W)")):
            motor[field] = number(label, motor[field])
        motor["basis"] = "User-entered continuous mechanical limits"
    crossing["display_name"] = name
    slug = re.sub("[^a-z0-9]+", "-", name.casefold()).strip("-")[:40] or "crossing"
    SAVED.mkdir(parents=True, exist_ok=True)
    folder = Path(mkdtemp(prefix="route-"+slug+"-", dir=SAVED))
    crossing["propulsion_case"] = (folder/"hull.json").relative_to(ROOT).as_posix()
    save(folder/"hull.json", hull)
    path = folder/(folder.name+".json")
    save(path, crossing)
    return path


def pick_route():
    action = menu("Choose your crossing", ["Use the Delft example", "Create a crossing",
                  "Open a saved crossing", "Try the harbor-heavy example", "Try a smaller motor"], 1)
    if action == 1:
        return create_route()
    if action == 2:
        saved = sorted(SAVED.glob("route-*/route-*.json"), key=lambda p:p.stat().st_mtime, reverse=True)
        # Include existing user cases from the original examples directory.
        for path in sorted((ROOT/"examples").glob("*.json")):
            if "propulsion_case" in read(path) and path not in saved:
                saved.append(path)
        if not saved:
            console.print("Create a crossing first.")
            raise Back
        return saved[menu("Available crossings", [route_name(p) for p in saved])]
    return {0:DEFAULT_CASE, 3:ROOT/"examples/harbor_study.json",
            4:ROOT/"examples/undersized_motor.json"}[action]


def summary(path, case):
    table = Table("Leg", "Speed (kn)", "Time (min)", "Distance (m)", "Thrust / shaft (N)")
    hull = read(ROOT/read(path)["propulsion_case"])
    speeds = {leg["name"]:leg["speed_kn"] for leg in hull["legs"]}
    for leg in case["legs"]:
        seconds = leg["duration_s"]
        table.add_row(leg["name"].title(), f"{speeds[leg['name']]:g}", f"{seconds/60:g}",
                      f"{seconds*leg['speed_m_s']:.1f}", f"{leg['required_N']:.3f}")
    console.print(table)
    motor = case["motor"]
    console.print(f"{case['shafts']} shafts  |  Per shaft: {motor['max_rpm']:g} RPM, "
                  f"{motor['max_torque_Nm']:g} N m, {motor['max_power_W']:g} W")


def recommend(path, case):
    from .series import run
    rows = run(case)
    out = ROOT/"results/series"/path.stem
    out.mkdir(parents=True, exist_ok=True)
    save(out/"ranking.json", dict(inputs=case, ranking=rows))
    table = Table("Family", "Diameter (mm)", "P/D", "Trip energy (Wh)", "Feasible / tested")
    for row in rows:
        best = row["best"]
        values = [f"{best['diameter_mm']:g}", f"{best['pitch_ratio']:g}", f"{best['total_Wh']:.6f}"] if best else ["–"]*3
        table.add_row(row["series"], *values, f"{row['feasible']} / {row['tested']}")
    console.print(table)
    best = rows[0]["best"]
    if best:
        console.print(f"Recommended: {rows[0]['series']}, {best['diameter_mm']:g} mm, P/D {best['pitch_ratio']:g}. "
                      f"It has the lowest estimated shaft energy for this crossing.")
        points = Table("Leg", "RPM", "Torque (N m)", "Shaft power (W)", "Torque left (N m)")
        for leg in best["legs"]:
            points.add_row(leg["name"], f"{leg['rpm']:.1f}", f"{leg['torque_Nm']:.5f}",
                           f"{leg['power_W']:.3f}", f"{leg['Nm_left']:.5f}")
        console.print(points)
        if best["boundary"]:
            console.print("Search limit reached: " + ", ".join(best["boundary"]))
    else:
        console.print("No sampled propeller met the motor limits on both legs. "
                      "Choose another crossing or use the single-propeller check to inspect the limits.")
    return out


def cad(path, case):
    index = menu("Which geometry would you like?", ["Winner only", "Winner and runner-up",
                 "Best from each feasible family", "Choose a global rank", "Enter family, diameter and pitch"], 1)
    options = []
    if index == 0:
        options = ["--rank", "1"]
    elif index == 2:
        options = ["--family-bests"]
    elif index == 3:
        options = ["--rank", str(number("Rank (1 is the lowest trip energy)", 2, integer=True))]
    elif index == 4:
        family = FAMILIES[menu("Propeller family", FAMILIES)]
        low, high = min(case["diameters"])*1000, max(case["diameters"])*1000
        diameter = number("Diameter (mm)", (low+high)/2, low, high, include_low=True)
        pitch = number("Pitch / diameter", 1.4, .6, 1.4, include_low=True)
        options = ["--design", family, str(diameter), str(pitch)]
    python = ROOT/".venv-cad"/("Scripts/python.exe" if os.name == "nt" else "bin/python")
    available = python.is_file() and subprocess.run(
        [str(python), "-c", "import cadquery,rich,numpy,matplotlib"], cwd=ROOT,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if not available:
        if menu("CAD needs a separate Python environment. Install the project CAD packages?",
                ["Install CAD packages", "Return to main menu"], 2):
            return
        if not python.is_file():
            subprocess.run([sys.executable, "-m", "venv", str(ROOT/".venv-cad")], check=True)
        subprocess.run([str(python), "-m", "pip", "install", "-r", "requirements-cad.txt"],
                       cwd=ROOT, check=True)
    console.print("Building and checking your selected geometry. This can take a few minutes.")
    destination = ROOT/"results/cad/candidates"/path.stem
    command = [str(python), "-u", "-m", "src.candidate_cad", "--case", str(path), *options]
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, text=True) as process:
        for line in process.stdout:
            print(line, end="", flush=True)
            if line.startswith("Verified ") and "design(s): " in line:
                destination = Path(line.split("design(s): ", 1)[1].strip())
        status = process.wait()
    if status:
        console.print("CAD export did not complete. See the reason above and choose another design or crossing.")
        return
    return destination


def studies(path, case):
    index = menu("Explore calculations and studies", ["Compare route and cruise choices (B4-70, this crossing)",
                 "Check one propeller against the motor (B4-70, this crossing)", "Open-water calculator (B4-70)",
                 "Sensitivity to inputs (reference study)", "Compare operating profiles (reference study)"])
    if index == 0:
        from .designer import run, display
        out = ROOT/"results/designer"/path.stem
        display(run(path, out))
        return out
    if index == 1:
        low, high = min(case["diameters"])*1000, max(case["diameters"])*1000
        d = number("Diameter in mm", (low+high)/2, low, high, include_low=True)
        p = number("Pitch / diameter", 1, .6, 1.4, include_low=True)
        display_route(match_route(case, d/1000, p))
    elif index == 2:
        from .open_water import open_water
        d = number("Diameter in mm", 100)
        p = number("Pitch / diameter", 1, .6, 1.4, include_low=True)
        rpm = number("Shaft speed in RPM", 1200)
        inflow = number("Water inflow speed in m/s", 1.2, include_low=True)
        r = open_water(diameter_m=d/1000, pitch_ratio=p, rpm=rpm, inflow_m_s=inflow)
        console.print(f"Thrust {r.thrust_N:.3f} N   |   Torque {r.torque_Nm:.5f} N m   |   "
                      f"Shaft power {r.shaft_power_W:.3f} W   |   Efficiency {r.open_water_efficiency:.1%}")
    else:
        from . import route_study, sensitivity
        module = sensitivity if index == 3 else route_study
        console.print("Running the predefined reference study...")
        module.main()
        return module.OUT


def browse(folder):
    start = folder
    while folder.is_dir():
        entries = sorted((p for p in folder.iterdir() if not p.name.startswith(".")),
                         key=lambda p:(not p.is_dir(),p.name.lower()))
        labels = [p.name + ("/" if p.is_dir() else "") for p in entries]
        actions = ["Return to main menu"]
        if folder != start:
            actions.append("Up one folder")
        if os.name == "nt":
            actions.append("Open this folder in Explorer")
        idx = menu(str(folder.relative_to(ROOT)), [*actions, *labels])
        if idx == 0:
            return
        if idx < len(actions):
            if actions[idx] == "Up one folder":
                folder = folder.parent
            else:
                os.startfile(folder)
            continue
        chosen = entries[idx-len(actions)]
        if chosen.is_dir():
            folder = chosen
        elif os.name == "nt" and chosen.suffix.lower() in {".png",".step",".csv",".json",".md",".pdf"}:
            os.startfile(chosen)
        else:
            console.print(Text(str(chosen)))


def main():
    console.print(Panel("Choose a crossing, find a feasible propeller and generate its CAD.\n"
                        "Press Enter for a displayed default. Type back to return or quit to leave.",
                        title="Ferry Propeller Designer", border_style="cyan"))
    path = DEFAULT_CASE
    latest = ROOT/"results"
    try:
        path = pick_route()
        load_case(path)
    except Back:
        path = DEFAULT_CASE
    except (ValueError, KeyError, OSError) as error:
        console.print(Text(f"Could not load that route: {error}. Opening the Delft example."))
        path = DEFAULT_CASE
    while True:
        try:
            case = load_case(path)
            console.print(Text(f"\nCrossing  /  {route_name(path)}",style="bold cyan"))
            summary(path, case)
            index = menu("What would you like to do?", ["Find the best propeller", "Generate CAD",
                         "Explore calculations and studies", "Change crossing", "Browse latest results",
                         "Browse all project results", "How the project works", "Exit"])
            if index == 0:
                latest = recommend(path, case)
            elif index == 1:
                latest = cad(path, case) or latest
            elif index == 2:
                latest = studies(path, case) or latest
            elif index == 3:
                new = pick_route()
                load_case(new)
                path = new
                latest = ROOT/"results"
            elif index in (4,5):
                browse(latest if index == 4 else ROOT/"results")
            elif index == 6:
                console.print(Panel("1. A crossing gives harbor and cruise speeds and times for a model ferry.\n"
                    "2. Measured hull resistance gives required thrust. Motor limits screen shaft RPM, torque and power.\n"
                    "3. Find the best propeller ranks six families by vessel shaft energy over both legs.\n"
                    "4. Explore compares the B4-70 route and cruise designs or runs the reference studies.\n"
                    "5. Generate CAD builds sections, blades, an assembled STEP and a dimensioned audit.\n"
                    "6. Fluent comparison is pending Ansys access.",title="From route to propeller"))
            else:
                return
        except Back:
            continue
        except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
            console.print(Text(str(error),style="bold yellow"))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nClosed Ferry Propeller Designer.")
