"""Build audited CAD directly from the route optimizer or a specified design."""
import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

import cadquery as cq
import numpy as np

from .blade_sections import ROOT, sections
from .blade_twist import transform, wire
from .blade_loft import loft
from .propeller_assembly import assemble
from .cad_audit import dimensioned_view, inspect_shape
from .match_route import DEFAULT_CASE, load_case
from .series import evaluate, families, search


def name_of(key):
    blades, area = key
    return f"B{blades}-{round(100*area)}"


def ranked_samples(case, weights):
    samples = []
    for key, terms in weights.items():
        search(case, key, terms, samples.append)
    return sorted(samples)


def choose(samples, rank=None, family_bests=False):
    if not samples:
        raise ValueError("No sampled candidate is feasible on every leg.")
    if family_bests:
        bests = {}
        for sample in samples:
            bests.setdefault(sample[1], sample)
        return list(bests.values())
    if rank is not None:
        if not 1 <= rank <= len(samples):
            raise ValueError(f"Rank must be between 1 and {len(samples)}.")
        return [samples[rank-1]]
    return samples[:2]


def candidate(case, weights, key, diameter, pitch):
    if not min(case["diameters"])*1000 <= diameter <= max(case["diameters"])*1000:
        raise ValueError("Diameter is outside this case's search envelope (mm).")
    if not .6 <= pitch <= 1.4:
        raise ValueError("P/D must be in the search interval 0.6 to 1.4.")
    energy, records = evaluate(case, weights[key], np.array([diameter/1000]), np.array([pitch]))
    if not math.isfinite(energy[0]):
        raise ValueError("Requested geometry is infeasible on this route.")
    legs = [dict(leg, **{k:float(v[0]) for k,v in record.items()})
            for leg,record in zip(case["legs"], records)]
    return dict(series=name_of(key), blades=key[0], area_ratio=key[1],
                best=dict(diameter_mm=diameter, pitch_ratio=pitch, total_Wh=float(energy[0]), legs=legs))


def export(row, folder):
    folder.mkdir()
    name = row["series"]
    blade = dict(design=row["best"], blades=row["blades"], stations=transform(row))
    (folder/"sections.json").write_text(json.dumps(sections(row), indent=2), encoding="utf8")
    (folder/"framework.json").write_text(json.dumps(blade, indent=2), encoding="utf8")
    wires = cq.Compound.makeCompound([wire(station) for station in blade["stations"]])
    cq.exporters.export(wires, str(folder/"framework.step"))
    single = loft(blade)
    cq.exporters.export(single, str(folder/"blade.step"))
    shape, details = assemble(blade, single)
    path = folder/f"{name}_propeller.step"
    cq.exporters.export(shape, str(path))
    reopened = cq.importers.importStep(str(path)).val()
    record = dict(design=row["best"], volume_mm3=shape.Volume(), **details)
    audit = inspect_shape(reopened, row, blade, record)
    dimensioned_view(reopened, name, audit, folder/"dimensions.png")
    (folder/"audit.json").write_text(json.dumps(dict(series=name, assembly=record, audit=audit),
                                               indent=2, allow_nan=False), encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=DEFAULT_CASE)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rank", type=int, help="Global rank among all feasible sampled geometries")
    mode.add_argument("--family-bests", action="store_true", help="Best feasible entry per family")
    mode.add_argument("--design", nargs=3, metavar=("SERIES","D_MM","P_D"))
    args = parser.parse_args()
    try:
        case = load_case(args.case)
        weights = families()
        if args.design:
            name, diameter, pitch = args.design
            lookup = {name_of(key):key for key in weights}
            if name not in lookup:
                raise ValueError("Supported families: "+", ".join(sorted(lookup)))
            rows = [candidate(case, weights, lookup[name], float(diameter), float(pitch))]
        else:
            samples = ranked_samples(case, weights)
            selected = choose(samples, args.rank, args.family_bests)
            rows = [candidate(case, weights, key, diameter, pitch) for _,key,diameter,pitch in selected]
        out = ROOT/"results/cad/candidates"/args.case.stem
        out.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=out) as tmp:
            stage = Path(tmp)/"designs"
            stage.mkdir()
            for index,row in enumerate(rows,1):
                design = row["best"]
                label = f"{index:02d}_{row['series']}_D{design['diameter_mm']:.6g}_PD{design['pitch_ratio']:.6g}"
                print(f"Building {label} ({design['total_Wh']:.9f} Wh)...",flush=True)
                export(row, stage/label)
            manifest = dict(case=args.case.name, inputs=case, rank=args.rank, family_bests=args.family_bests,
                            requested_design=args.design, selected=rows)
            (stage/"selection.json").write_text(json.dumps(manifest,indent=2), encoding="utf8")
            destination = Path(mkdtemp(prefix="run-", dir=out))
            stage.rename(destination/"designs")
        print(f"Verified {len(rows)} design(s): {destination/'designs'}")
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
