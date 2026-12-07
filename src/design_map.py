"""Render the global grid and the local energy versus torque trade-off."""
import numpy as np
from matplotlib.figure import Figure


def plot(grid, result, near, case, path):
    from .refine import torque_reserve
    fig = Figure(figsize=(12, 5.4), layout="constrained")
    a, b = fig.subplots(1, 2)
    x = [t["diameter_m"]*1000 for t in grid[0]]
    y = [row[0]["pitch_ratio"] for row in grid]
    def field(fn):
        return np.array([[fn(t) for t in row] for row in grid], dtype=float)
    a.set_facecolor("#e4e9ef")
    a.set(title="Crossing energy  /  grey = infeasible", xlabel="Diameter (mm)",
          ylabel="Pitch ratio P/D", xlim=(min(x),max(x)), ylim=(min(y),max(y)))
    if near:
        mesh = a.pcolormesh(x,y,field(lambda t:t["total_Wh"]), shading="nearest",cmap="viridis_r")
        fig.colorbar(mesh,ax=a,label="Shaft energy (Wh)",shrink=.81)
    for key, label, color in zip(("rpm","torque_Nm","power_W"),("RPM","Torque","Power"),
                                 ("#1475ce","#d24121","#9037aa")):
        z = field(lambda t:min(l.get("margins",{}).get(key,np.nan) for l in t["legs"])
                  if all("margins" in l for l in t["legs"]) else np.nan)
        if np.any(z<0) and np.any(z>=0):
            a.contour(x,y,z,levels=[0],colors=[color],linewidths=2)
            a.plot([],[],color=color,label=label+" limit")
    if a.lines:
        a.legend(loc="lower left")
    if near:
        best = result["route"]
        reserve = lambda t: torque_reserve(t,case)
        gap = lambda t: 100*(t["total_Wh"]/best["total_Wh"]-1)
        alt = max(near,key=reserve)
        b.set(title="Designs within 1% of the minimum",xlabel="Torque headroom (%)",
              ylabel="Extra crossing energy (%)")
        b.grid(alpha=.2)
        b.scatter(list(map(reserve,near)),list(map(gap,near)),s=14,color="#087e83",alpha=.55)
        for t,m,c,label in [(best,"*","#fcbd33","Minimum energy"),(alt,"o","white","Most headroom within 1%")]:
            style = dict(marker=m,s=165,color=c,edgecolors="#142941",zorder=5,clip_on=False)
            a.scatter(t["diameter_m"]*1000,t["pitch_ratio"],**style)
            b.scatter(reserve(t),gap(t),label=label,**style)
        b.legend(loc="lower right")
    else:
        b.text(.5,.5,"No feasible samples",ha="center")
    a.set_title(a.get_title(), pad=18)
    fig.suptitle("B4-70   |   Route search and motor limits",fontsize=16,weight="bold")
    fig.savefig(path,dpi=160)
