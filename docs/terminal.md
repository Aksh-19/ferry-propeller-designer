# Terminal output

Install once in the project environment with python -m pip install -r requirements-terminal.txt.
Run python -m src.match_route or add --pitch-ratio 1.2. The deliberately undersized example uses --case examples/undersized_motor.json and exits with code 1.

Harbor and cruise appear side by side. Energy covers all shafts. Torque and power are per shaft. Positive headroom is spare capacity. A yellow warning flags less than 10% left, a display preference that does not affect acceptance. Red means a failed constraint. Status and diagnostics also appear in text.

The --json output uses plain JSON. The calculator and JSON mode work without Rich.

Checked on Linux with Rich 13.9.4 at 52 and 80 columns. Windows console appearance depends on the user's terminal theme.

## Guided terminal

Double-click **Start-Ferry-Designer.cmd** in the Windows project folder. Python 3.11 is required. On first use the launcher offers to install the numerical dependencies. The CAD menu uses the separate project CAD environment and offers setup when needed.

Start with **Use the Delft example** for a demonstration, or **Create a crossing** to choose measured harbor and cruise speeds, enter minutes at each speed and set the motor limits per shaft. A custom crossing is saved under results/guided_routes and can be reopened from the route picker. Enter a number or the beginning of a displayed option, press Enter for a displayed default, type back to cancel an action, or quit to exit.

**Find the best propeller** screens all six families for the active route. Review the recommended geometry, trip shaft energy, shaft speed and torque margin. **Generate CAD** can build the winner, winner and runner-up, family winners, a ranked design or a specified geometry. **Browse latest results** opens the output browser, where you can inspect files or open the folder in Explorer.

**Explore calculations and studies** includes the B4-70 route versus cruise comparison, individual motor checks, an open-water calculator, and the original reference sensitivity and operating-profile studies. The latter two use their predefined cases. **How the project works** explains the route-to-CAD workflow. Ansys import and Fluent analysis are separate from this terminal.
