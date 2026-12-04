# Route-specific electric ferry propeller designer

Given a reference hull, a motor envelope and a two-leg crossing, this project
aims to select one fixed-pitch propeller and an RPM for each leg. The design
objective is minimum shaft energy per crossing, subject to both legs being
feasible. A cruise-optimized design will provide the comparison.

## First engineering milestone

Reproduce published Wageningen B-series open-water thrust and torque
coefficients, then verify dimensional thrust, torque and shaft power against
an independently worked case. The route optimizer follows this calculator.
CAD and Fluent follow the numerical MVP.

## Windows setup

Phase 0 uses Python 3.11.9 and the standard library. From the repository root
in PowerShell, run:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -c "import sys; assert sys.version_info[:3] == (3, 11, 9), sys.version; assert sys.prefix != sys.base_prefix, sys.executable; print('PASS: Python 3.11.9 in a virtual environment')"
```

The initial check verifies the environment. Engineering verification begins
with the open-water calculator.

See [the roadmap](docs/roadmap.md) and [current status](docs/status.md).
The MIT license covers original project code. Third-party data will have
source and redistribution terms recorded separately.
