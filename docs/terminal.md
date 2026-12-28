# Guided terminal

Run **Start-Ferry-Designer.cmd** from the repository root on Windows with Python 3.11 installed. The launcher offers to set up the numerical environment. The CAD menu separately offers **Install CAD packages**. First-time package installation requires internet access.

## Start a crossing

Press **Enter** for the Delft example. **Create a crossing** asks for a name, one measured Delft 372 speed and a duration in minutes for each leg, and optional motor limits per shaft. Both legs use the same geometry. The program saves the crossing and hull files together under `results/guided_routes/`. Use **Open a saved crossing** to revisit it.

The harbour-heavy and smaller-motor examples illustrate changes in the operating profile and motor limits. An undersized motor can eliminate all B4-70 candidates while some other families still pass.

Type a number or the unambiguous start of an option. Press **Enter** for a displayed default. Type `back` to cancel or `quit` to exit. Cancelling the initial route choice loads the Delft example.

## Main menu

| Choice | What it does |
|:---|:---|
| 1 · Find the best propeller | Ranks the best feasible design in each of six families. Saves `results/series/<case>/ranking.json`. |
| 2 · Generate CAD | Exports the winner, the top two individual designs, family winners, a rank or an entered geometry. Opens a fresh run under `results/cad/candidates/<case>/`. |
| 3 · Explore calculations and studies | Opens the six tools below. |
| 4 · Change crossing | Returns to the route picker. |
| 5 · Browse results | Navigates result folders and offers Windows Explorer access. |
| 6 · How the project works | Summarises the calculation and geometry stages. |
| 7 · Exit | Ends the session. |

## Explore calculations and studies

| Choice | Inputs and scope |
|:---|:---|
| 1 · Compare route and cruise choices | Active crossing, B4-70. Writes `results/designer/<case>/`. |
| 2 · Check one propeller against the motor | Active crossing, B4-70. Enter diameter and pitch ratio. |
| 3 · Open-water calculator | Independent B4-70 point. Enter diameter, pitch ratio, RPM and inflow. |
| 4 · Sensitivity to inputs | Fixed reference cases. See [sensitivity](phase4_4_sensitivity.md). |
| 5 · Compare operating profiles | Predefined combinations of speeds, durations and motor limits. See [route study](phase4_6_route_study.md). |
| 6 · Engineering feasibility | Active crossing, all six families. Writes a fresh [engineering report](phase4_9_engineering.md) under `results/engineering/<case>/`. |

**Reading results.** RPM, torque and power are per shaft. Energy includes both shafts in the example. Positive headroom means spare capacity. In the individual motor check, a yellow margin below 10% is a display warning. Only the engineering study enforces a user-selected reserve.

## Manual setup

Use these commands from the project root if you prefer to create the environments yourself. Skip the last two commands for numerical work alone.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-refine.txt
py -3.11 -m venv .venv-cad
.\.venv-cad\Scripts\python.exe -m pip install -r requirements-cad.txt
```

Launch the guided interface with `.\Start-Ferry-Designer.cmd`. For the individual B4-70 motor check, run `.\.venv\Scripts\python.exe -m src.match_route`. Append `--json` for machine-readable output.

[README](../README.md) · [Documentation index](status.md) · [CAD guide](phase5_cad.md)
