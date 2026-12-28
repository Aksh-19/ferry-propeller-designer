"""Phase 4.7. Route energy comparison across six Wageningen B-series geometries."""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from .match_route import ROOT, DEFAULT_CASE, load_case


def families():
    data = {}
    with (ROOT/"data/series_weights.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            key = int(r["blades"]),float(r["area_ratio"])
            data.setdefault(key,[]).append((r["quantity"],int(r["J_exponent"]),
                                          int(r["pitch_ratio_exponent"]),float(r["weight"])))
    return data


def evaluate(case,terms,d,p):
    # Collect powers of J so each iteration only evaluates two cubics.
    a = {k:np.zeros((4,len(p))) for k in ("KT","KQ")}
    for k,s,t,w in terms:
        a[k][s] += w*p**t

    def cubic(c,j):
        return ((c[3]*j+c[2])*j+c[1])*j+c[0]

    energy = np.zeros_like(d,dtype=float)
    records = []
    for leg in case["legs"]:
        v = leg["inflow_m_s"]
        rho = case["density"]
        lo,hi = np.zeros_like(d),np.full_like(d,1.6,dtype=float)
        for _ in range(48):
            j = (lo+hi)/2
            kt,kq = cubic(a["KT"],j),cubic(a["KQ"],j)
            n = v/(j*d)
            thrust = rho*n**2*d**4*kt
            move = (thrust>leg["required_N"]) & (kq>0) & (j*kt<=math.tau*kq)
            lo,hi = np.where(move,j,lo),np.where(move,hi,j)
        q = rho*n**2*d**5*kq/case["eta_r"]
        power = math.tau*n*q
        motor = case["motor"]
        margins = [motor["max_rpm"]-60*n,motor["max_torque_Nm"]-q,motor["max_power_W"]-power]
        valid = ((abs(thrust-leg["required_N"])<1e-7) & (kt>0) & (kq>0)
                 & (j*kt<=math.tau*kq) & (np.minimum.reduce(margins)>=-1e-8))
        wh = case["shafts"]*power*leg["duration_s"]/3600
        energy += np.where(valid,wh,np.inf)
        records.append(dict(rpm=60*n,torque_Nm=q,power_W=power,achieved_N=thrust,
                            J=j,leg_Wh=wh,rpm_left=margins[0],Nm_left=margins[1],W_left=margins[2]))
    return energy,records


def search(case,key,terms,collect=None,screen=None,reference_grid=None):
    # Lattice indices preserve both endpoints and eliminate duplicate samples.
    low,high = min(case["diameters"]),max(case["diameters"])
    if low>=high:
        raise ValueError("Diameter range must have positive width")
    samples = set()
    best = None
    passed = 0
    x = y = 0
    for radius,step in ((800,10),(20,5),(10,1)):
        points = {(i,j) for i in range(max(0,x-radius),min(800,x+radius)+1,step)
                         for j in range(max(0,y-radius),min(800,y+radius)+1,step)}
        # The engineering run also considers every point of the original run.
        if reference_grid is not None:
            if screen is None:
                reference_grid[step] = points
            else:
                if best is None and step != 10:
                    points = set()
                points = points | reference_grid.get(step, set())
        points = sorted(points - samples)
        if not points:
            continue
        samples.update(points)
        u,v = np.array(points).T
        d = low+(high-low)*u/800
        p = (600+v)/1000
        energy,legs = evaluate(case,terms,d,p)
        if screen is not None:
            energy = np.where(screen(d, legs), energy, np.inf)
        if collect is not None:
            for j in np.flatnonzero(np.isfinite(energy)):
                collect((float(energy[j]), key, float(d[j]*1000), float(p[j])))
        passed += int(np.isfinite(energy).sum())
        i = int(energy.argmin())
        if not np.isfinite(energy[i]):
            if best is None and not (screen is not None and reference_grid):
                break
            continue
        if best is None or energy[i]<best["total_Wh"]:
            x,y = points[i]
            best = dict(diameter_mm=float(d[i]*1000),pitch_ratio=float(p[i]),
                        total_Wh=float(energy[i]),boundary=[label for label,k in
                        (("diameter",x),("pitch",y)) if k in (0,800)],
                        legs=[dict(l,**{k:float(val[i]) for k,val in r.items()})
                              for l,r in zip(case["legs"],legs)])
    z,area = key
    return dict(series=f"B{z}-{round(100*area)}",blades=z,area_ratio=area,
                tested=len(samples),feasible=passed,best=best)


def run(case):
    rows = [search(case,k,v) for k,v in families().items()]
    return sorted(rows,key=lambda r:r["best"]["total_Wh"] if r["best"] else math.inf)


def main():
    from .terminal import make_console
    from rich.table import Table
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",type=Path,default=DEFAULT_CASE)
    args = parser.parse_args()
    try:
        case = load_case(args.case)
        rows = run(case)
    except (ValueError,KeyError,TypeError,OSError) as e:
        parser.error(str(e))
    out = ROOT/"results"/"series"/args.case.stem
    out.mkdir(parents=True,exist_ok=True)
    (out/"ranking.json").write_text(json.dumps(dict(inputs=case,ranking=rows),
                                              indent=2,allow_nan=False),encoding="utf8")
    c = make_console()
    table = Table("Series","Pass/tried","mm","P/D","Trip Wh","Torque left","Edge")
    for r in rows:
        b = r["best"]
        cells = ["-"]*5
        if b:
            reserve = 100*min(l["Nm_left"] for l in b["legs"])/case["motor"]["max_torque_Nm"]
            cells = [f"{b['diameter_mm']:g}",f"{b['pitch_ratio']:g}",f"{b['total_Wh']:.6f}",
                     f"{reserve:.3f}%",",".join(b["boundary"])]
        table.add_row(r["series"],f"{r['feasible']}/{r['tested']}",*cells)
    c.print(table)
    c.print(str(out/"ranking.json"))
    if not rows[0]["best"]:
        c.print("No feasible sample.",style="fail")
        return 1
    c.print("Lowest estimated shaft energy: "+rows[0]["series"],style="heading")
    c.print("Screening only. Battery losses, clearance, cavitation and strength unchecked.",style="low")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
