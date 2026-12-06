# Terminal output

Install once in the project environment with python -m pip install -r requirements-terminal.txt.
Run python -m src.match_route or add --pitch-ratio 1.2. The deliberately undersized example uses --case examples/undersized_motor.json and exits with code 1.

Harbor and cruise appear side by side. Energy covers all shafts. Torque and power are per shaft. Positive headroom is spare capacity. A yellow warning flags less than 10% left, a display preference that does not affect acceptance. Red means a failed constraint. Status and diagnostics also appear in text.

The --json output uses plain JSON. The calculator and JSON mode work without Rich.

Checked on Linux with Rich 13.9.4 at 52 and 80 columns. Windows console appearance depends on the user's terminal theme.
