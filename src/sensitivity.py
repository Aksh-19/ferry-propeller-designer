"""Phase 4.4. Fixed B4-70 shortlist, default crossing, one change per row."""
import csv
from copy import deepcopy
from .match_route import ROOT, load_case, match_route

SIZES = (100.2, 94.5)
OUT = ROOT / "results" / "sensitivity"


def change(base, resistance=0, wake=None, deduction=None, motor=None, harbor=None):
    c = deepcopy(base)
    if motor:
        c["motor"].update(motor)
    for leg in c["legs"]:
        if leg["name"] == "cruise":
            leg["resistance_N"] *= 1 + resistance/100
            leg["required_N"] *= 1 + resistance/100
        if wake is not None:
            leg["inflow_m_s"] = leg["speed_m_s"]*(1-wake)
        if deduction is not None:
            leg["required_N"] = leg["resistance_N"]/(c["shafts"]*(1-deduction))
        if harbor is not None:
            leg["duration_s"] = harbor if leg["name"] == "harbor" else 180-harbor
    return c


def cases(base):
    yield "Default", base
    for r in (-10, 1, 5, 10):
        yield f"Cruise drag {r:+}%", change(base,resistance=r)
    for k in ("wake","deduction"):
        for value in (0, .10):
            yield f"{k.title()} {value:.2f}", change(base,**{k:value})
    for key,v,label in [("max_torque_Nm",.1425,"Torque cap -5%"),
                        ("max_rpm",1200,"RPM cap 1200"),("max_power_W",18,"Power cap 18 W")]:
        yield label, change(base,motor={key:v})
    yield "Harbor 150 s", change(base,harbor=150)
    yield "Cruise 150 s", change(base,harbor=30)


def evaluate(case):
    return [match_route(case,d/1000,1.4) for d in SIZES]


def winner(pair):
    valid = [i for i,t in enumerate(pair) if t["feasible"]]
    return min(valid,key=lambda i:pair[i]["total_Wh"],default=None)


def margin(trip):
    return next(l for l in trip["legs"] if l["name"]=="cruise")["margins"]["torque_Nm"]


def threshold(base,index):
    # First torque crossing on the default monotonically increasing demand curve.
    def f(r):
        return margin(evaluate(change(base,resistance=r))[index])
    lo,hi = 0.,20.
    if not f(lo) >= 0 > f(hi):
        raise ValueError("Torque crossing outside the 0 to 20 percent bracket")
    for _ in range(30):
        mid = (lo+hi)/2
        if f(mid)>=0:
            lo = mid
        else:
            hi = mid
    return lo


def chart(base,limits,path):
    from matplotlib.figure import Figure
    fig = Figure(figsize=(9,4.6),layout="constrained")
    ax = fig.subplots()
    x = [i/10 for i in range(-20,121)]
    pairs = [evaluate(change(base,resistance=r)) for r in x]
    ax.axhspan(-15,0,color="#fff0ec")
    ax.axhline(0,color="#843424",lw=1)
    ax.axvline(0,color="grey",ls=":")
    for i,color in enumerate(("#b43d26","#007976")):
        y = [100*margin(p[i])/base["motor"]["max_torque_Nm"] for p in pairs]
        ax.plot(x,y,color=color,lw=2.5,label=f"{SIZES[i]} mm")
        ax.scatter(limits[i],0,color=color,zorder=4)
        ax.annotate(f"+{limits[i]:.2f}%",(limits[i],0),xytext=(6,10),
                    textcoords="offset points",color=color,weight="bold")
    ax.set(xlim=(-2,12),ylim=(-12,11),xlabel="Change in cruise resistance (%)",
           ylabel="Cruise torque headroom (%)")
    ax.set_title("When does each propeller exceed the motor torque limit?",loc="left",pad=12)
    ax.text(-1.7,-10.5,"Overload",color="#843424")
    ax.legend(frameon=False)
    fig.savefig(path,dpi=165)


def main():
    from .terminal import make_console
    from rich.table import Table
    base = load_case()
    OUT.mkdir(parents=True,exist_ok=True)
    table = Table("Scenario","100.2 mm","94.5 mm","Best mm",title="Crossing shaft energy (Wh)")
    with (OUT/"scenarios.csv").open("w",newline="",encoding="utf8") as stream:
        w = csv.writer(stream)
        w.writerow(["scenario","mm","PD","best_mm","trip_Wh","leg","seconds","resistance_N",
                    "inflow_m_s","required_N","rpm","torque_Nm","power_W","rpm_left",
                    "Nm_left","W_left","leg_failures"])
        for name,case in cases(base):
            pair = evaluate(case)
            idx = winner(pair)
            best = str(SIZES[idx]) if idx is not None else "Neither"
            cells = []
            for d,t in zip(SIZES,pair):
                failures = []
                for leg in t["legs"]:
                    m = leg.get("margins",{})
                    w.writerow([name,d,1.4,best,t["total_Wh"],leg["name"],leg["duration_s"],
                                leg["resistance_N"],leg["inflow_m_s"],leg["required_N"],
                                leg.get("rpm"),leg.get("torque_Nm"),leg.get("power_W"),
                                m.get("rpm"),m.get("torque_Nm"),m.get("power_W"),",".join(leg["failures"])])
                    failures.extend(k.split("_")[0] for k in leg["failures"])
                cells.append("[red]"+"/".join(sorted(set(failures)))+"[/]" if failures
                             else f"{t['total_Wh']:.5f}")
            table.add_row(name,*cells,best)
    console = make_console()
    console.print(table)
    console.print("Red labels identify failed checks. Neither applies to this pair only.")
    limits = [threshold(base,i) for i in range(2)]
    for d,r in zip(SIZES,limits):
        console.print(f"{d} mm reaches the torque cap at {r:+.3f}% cruise resistance.")
    chart(base,limits,OUT/"torque.png")


if __name__ == "__main__":
    main()
