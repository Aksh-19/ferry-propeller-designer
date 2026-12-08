"""Compare two objectives on nested, uniform B4-70 grids."""
import csv
import json
from itertools import combinations
import numpy as np
from .match_route import ROOT, DEFAULT_CASE, load_case, match_route

OUT = ROOT/"results"/"route_study"
# Illustrative caps per shaft, not motor specifications.
MOTORS = {"reference":(1800,.15,25), "torque-only":(1800,.20,25),
          "quad":(7200,.60,100), "eightfold":(14400,1.20,200),
          "rpm-limited":(1800,.60,100)}


def inputs():
    base = load_case()
    crossing = json.loads(DEFAULT_CASE.read_text(encoding="utf-8-sig"))
    hull = json.loads((ROOT/crossing["propulsion_case"]).read_text(encoding="utf-8-sig"))
    with (ROOT/hull["resistance_csv"]).open(encoding="utf-8-sig") as f:
        rows = sorted((float(r["speed_kn"]),float(r["speed_m_s"]),float(r["total_resistance_N"]))
                      for r in csv.DictReader(f))
    legs = {}
    for k,v,r in rows:
        legs[k] = dict(name="point",duration_s=1,speed_m_s=v,resistance_N=r,
                       inflow_m_s=v*(1-hull["wake_fraction"]),
                       required_N=r/(base["shafts"]*(1-hull["thrust_deduction_fraction"])))
    return base,legs


def durations(base,h,c):
    distance = {l["name"]:l["duration_s"]*l["speed_m_s"] for l in base["legs"]}
    return {"fixed-distance":(distance["harbor"]/h["speed_m_s"],distance["cruise"]/c["speed_m_s"]),
            "harbor-heavy":(150,30),"cruise-heavy":(30,150)}


def score(h,c,mask,times,shafts):
    ids = np.flatnonzero(mask)
    if not len(ids):
        return None
    wh = shafts*(h*times[0]+c*times[1])/3600
    cruise = ids[np.lexsort((wh[ids],c[ids]))[0]]
    route = ids[np.argmin(wh[ids])]
    return route,cruise,wh[route],wh[cruise],100*(wh[cruise]-wh[route])/wh[cruise]


def study(n=81):
    base,legs = inputs()
    designs = [(round(float(d),10),round(float(p),10))
               for d in np.linspace(min(base["diameters"]),max(base["diameters"]),n)
               for p in np.linspace(.6,1.4,n)]
    def demands(leg):
        case = dict(base,legs=[leg])
        for d,p in designs:
            a = match_route(case,d,p)["legs"][0]
            yield [a.get(k,np.inf) for k in ("rpm","torque_Nm","power_W")]
    data = {k:np.array(list(demands(l))) for k,l in legs.items()}
    rows = []
    for stride in (2,1):
        grid = np.zeros((n,n),bool)
        grid[::stride,::stride] = True
        for motor,caps in MOTORS.items():
            valid = {k:grid.ravel() & (a<=np.array(caps)+1e-8).all(axis=1) for k,a in data.items()}
            for h,c in combinations(legs,2):
                mask = valid[h] & valid[c]
                for profile,t in durations(base,legs[h],legs[c]).items():
                    row = dict(grid=(n-1)//stride+1,motor=motor,harbor_kn=h,cruise_kn=c,
                               profile=profile,harbor_s=t[0],cruise_s=t[1],feasible=int(mask.sum()))
                    s = score(data[h][:,2],data[c][:,2],mask,t,base["shafts"])
                    if s:
                        i,j,a,b,g = s
                        row.update(route_mm=designs[i][0]*1000,route_PD=designs[i][1],
                                   cruise_mm=designs[j][0]*1000,cruise_PD=designs[j][1],
                                   route_Wh=a,baseline_Wh=b,saving_pct=g,different=bool(i!=j))
                    rows.append(row)
    return rows


def main():
    rows = study()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"study.csv").open("w",newline="",encoding="utf8") as f:
        w = csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
    from rich.console import Console
    from rich.table import Table
    table = Table("Grid","Motor","Feasible / 45","Different","Max saving")
    for n in (41,81):
        for motor in MOTORS:
            valid = [r for r in rows if r["grid"]==n and r["motor"]==motor and r["feasible"]]
            peak = max((r["saving_pct"] for r in valid),default=None)
            table.add_row(str(n),motor,str(len(valid)),str(sum(r["different"] for r in valid)),
                          "-" if peak is None else f"{peak:.6f}%")
    Console().print(table)
    print(OUT/"study.csv")


if __name__ == "__main__":
    main()
