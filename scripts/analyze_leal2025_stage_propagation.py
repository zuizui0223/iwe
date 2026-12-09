"""Exploratory cross-study propagation diagnostic, not an H1 synchrony effect.

Replay a pinned public extraction. Do not silently repair source fields or
interpret same-key cells as matched experimental arms or causal mediators.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import statistics as st
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

COMMIT = "04663ff895b300fc957c4a32f661e5f73ca95217"
BLOB = "6e64f36d7fafd73179f42f7fc8096df13c4f7972"
URL = f"https://raw.githubusercontent.com/lacaleal/Meta-analysis_larcenists/{COMMIT}/complete_hedges.csv"
GELVEZ = "Gelvez-Zuningaetal2016"
PAIRS = (("visitation", "female"), ("nectar", "visitation"), ("nectar", "female"))
MODES = ("published", "reconstruct", "drop_sign", "drop_all", "drop_gelvez",
         "drop_gelvez_and_sign", "experimental", "median")


def read_source(raw: bytes):
    identity = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if identity != BLOB:
        raise ValueError(f"source blob changed: {identity}")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))
    if len(rows) != 267 or len({r["sample"] for r in rows}) != 267:
        raise ValueError("unexpected source row identities")
    return rows


def arithmetic(row):
    m1, m0 = (float(row[k]) for k in ("mean_larcenist", "mean_control"))
    s1, s0 = (float(row[k]) for k in ("sd_larcenist", "sd_control"))
    n1, n0 = (float(row[k]) for k in ("n_larcenist", "n_control"))
    if min(m1, m0, n1, n0) <= 0 or min(s1, s0) < 0:
        raise ValueError("invalid source arm summary")
    return math.log(m1 / m0), s1*s1/(n1*m1*m1) + s0*s0/(n0*m0*m0)


def discrepancies(rows):
    yi, vi = [], []
    for r in rows:
        y, v = arithmetic(r)
        if abs(y-float(r["yi"])) > 1e-6:
            yi.append(int(r["sample"]))
        if abs(v-float(r["vi"])) > 1e-5:
            vi.append(int(r["sample"]))
    return sorted(yi), sorted(vi)


def fit(points):
    x, y = (st.mean(p[i] for p in points) for i in (0, 1))
    xx = sum((p[0]-x)**2 for p in points)
    xy = sum((p[0]-x)*(p[1]-y) for p in points)
    yy = sum((p[1]-y)**2 for p in points)
    return x, y, xy/xx if xx else 0.0, xy/math.sqrt(xx*yy) if xx and yy else None


def predict_heldout(points):
    if len(points) < 3:
        raise ValueError("at least three distinct study labels required")
    e0, e1 = [], []
    for i, (x, y) in enumerate(points):
        mx, my, slope, _ = fit(points[:i]+points[i+1:])
        e0.append((y-my)**2)
        e1.append((y-my-slope*(x-mx))**2)
    baseline, model = (math.sqrt(st.mean(e)) for e in (e0,e1))
    return baseline, model, 100*(1-model/baseline) if baseline else None, sum(b<a for a,b in zip(e0,e1))


def cells(rows, a, b, mode, sign, variance):
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        metric, ident = r["Type_of_metric"], int(r["sample"])
        if metric not in (a,b):
            continue
        if mode in ("drop_sign","drop_gelvez_and_sign") and ident in sign:
            continue
        if mode == "drop_all" and ident in set(sign)|set(variance):
            continue
        if mode in ("drop_gelvez","drop_gelvez_and_sign") and r["study"] == GELVEZ:
            continue
        if mode == "experimental" and r["type_study"] != "Experimental":
            continue
        key = tuple(r[k] for k in ("study","sp_plant","Larcenist_type","type_study"))
        grouped[key][metric].append(arithmetic(r)[0] if mode == "reconstruct" else float(r["yi"]))
    agg = st.median if mode == "median" else st.mean
    return [(key, agg(m[a]), agg(m[b])) for key,m in grouped.items() if a in m and b in m]


def compare(rows, a, b, mode, sign, variance):
    matched = cells(rows,a,b,mode,sign,variance)
    groups = defaultdict(list)
    for key,x,y in matched:
        groups[key[0]].append((x,y))
    points = [(st.mean(p[0] for p in v),st.mean(p[1] for p in v)) for v in groups.values()]
    baseline, model, improvement, wins = predict_heldout(points)
    return {"pair": f"{a}->{b}", "mode": mode, "cells": len(matched),
            "studies": len(points), "r": fit(points)[3], "rmse0": baseline,
            "rmse1": model, "improvement": improvement, "improved": wins,
            "types": dict(Counter(k[2] for k,_,_ in matched))}


def analyze(rows):
    sign, variance = discrepancies(rows)
    grouped = defaultdict(set)
    for r in rows:
        key = tuple(r[k] for k in ("study","sp_plant","Larcenist_type","type_study"))
        grouped[key].add(r["Type_of_metric"])
    triples = [key for key,metrics in grouped.items() if {"nectar","visitation","female"} <= metrics]
    return {"source_commit": COMMIT, "source_blob": BLOB,
            "rows": len(rows), "study_labels": len({r["study"] for r in rows}),
            "plant_labels": len({r["sp_plant"] for r in rows}),
            "yi_mismatch": sign, "vi_mismatch": variance,
            "three_stage_cells": len(triples), "three_stage_study_labels": len({k[0] for k in triples}),
            "results": [compare(rows,a,b,m,sign,variance) for a,b in PAIRS for m in MODES],
            "claim": "EXPLORATORY_NOT_PROMOTED",
            "limitations": ["study labels are not verified independent programmes",
                            "same-key endpoint averages are not matched treatment/time/cohort contrasts",
                            "female label is not verified final reproduction",
                            "arithmetic reconstruction is not primary-source adjudication",
                            "no causal mediation, inverse-variance pooling, or H1 synchrony effect"]}


def verify(result):
    """Independent JS replay values captured before implementing this Python replay."""
    assert (result["rows"],result["study_labels"],result["plant_labels"]) == (267,69,60)
    assert result["yi_mismatch"] == [79,88,178]
    assert result["vi_mismatch"] == [56,79,81,83,84,88,178]
    assert result["three_stage_cells"] == 4
    expected = {
        ("visitation->female","published"): (12,16.93994370891425),
        ("visitation->female","reconstruct"): (12,-12.110964092107523),
        ("visitation->female","drop_sign"): (10,2.6869309254962115),
        ("visitation->female","drop_gelvez"): (11,3.9467983214845015),
        ("visitation->female","experimental"): (6,-8.802328213676237),
        ("nectar->visitation","published"): (11,-14.93293309346122),
        ("nectar->female","published"): (9,-2.6960239368619687),
    }
    for r in result["results"]:
        key = r["pair"],r["mode"]
        if key in expected:
            n,v=expected[key]
            assert r["studies"]==n and math.isclose(r["improvement"],v,abs_tol=1e-8), (r,expected[key])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path)
    p.add_argument("--out",type=Path,default=Path("outputs/leal2025_stage_propagation.json"))
    args=p.parse_args()
    if args.source:
        raw=args.source.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=40) as response:
            raw=response.read()
    result=analyze(read_source(raw))
    verify(result)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))


if __name__=="__main__":
    main()
