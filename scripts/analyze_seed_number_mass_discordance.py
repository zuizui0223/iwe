"""Paired seed-quantity/mean-seed-mass point contrasts; never infer viability.

Abbate 2025: reported marginal means from Results 3.1, one programme.
Kendall & Nicholson 2025: exact pinned treatment extraction; endpoint-specific
source checks and explicit holds. No new H1 effect, confidence interval,
causal allocation mechanism, or inverse-variance synthesis.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict, Counter
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ABBATE = ROOT / "data/source_reconstructions/abbate2025_number_mass_reported_means.csv"
AUTHOR_COMMIT = "1945b7c114ad87000608ce6018d0280001c04ef1"
AUTHOR_BLOB = "39a82d966afcdde670603add1c881ace8791ffe9"
URL = f"https://raw.githubusercontent.com/liamkendall/bumble-bat/{AUTHOR_COMMIT}/data/DvN_LiteratureDataClean_2024-09-13.csv"
KEY = ("study_ID","plant_species","plant_cultivar","locality","Site_period",
       "coordinates_lat","coordinates_lon","year_start","year_end",
       "month_start","month_end","additional_treatment")
ARMS = (
    ("night_vs_day","night pollination","day pollination"),
    ("day_only_vs_open","day pollination","open pollination"),
    ("night_only_vs_open","night pollination","open pollination"),
    ("closed_vs_open","complete exclusion","open pollination"),
)
STATUS = {
    "Vanderplank_2020":"endpoint_supported",
    "Young_2002":"endpoint_supported",
    "Jaca_2020":"endpoint_supported",
    "Fleming_1996":"primary_table_hold",
    "Gimenez_2007":"mass_scale_and_error_hold",
    "Walter_2010":"total_mass_per_fruit_hold",
    "Wonderlin_2023":"mass_per_plant_hold",
}
PER_SEED_LITERAL = {"mg","mg/10 seeds"}


def lr(a,b):
    a,b=float(a),float(b)
    if not (math.isfinite(a) and math.isfinite(b) and a>0 and b>0):
        raise ValueError("log ratio needs positive finite source arm means")
    return math.log(a/b)


def pct(x):
    return 100*math.expm1(x)


def p_num(p):
    # source inequality upper bounds suffice for the reported p<.05 flag.
    return float(p.lstrip("<"))


def abbate(path=ABBATE):
    with path.open(newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=8 or len({r["species"] for r in rows})!=8:
        raise ValueError("Abbate source count drift")
    results=[]
    for r in rows:
        q=lr(r["bag_seed_count"],r["open_seed_count"])
        m=lr(r["bag_mean_mass"],r["open_mean_mass"])
        lo,hi=1/float(r["open_over_bag_count_ci_high"]),1/float(r["open_over_bag_count_ci_low"])
        results.append({"plant":r["species"],"quantity_lr":q,"mass_lr":m,
                        "quantity_pct":pct(q),"mass_pct":pct(m),
                        "mass_minus_quantity_lr":m-q,
                        "source_count_ratio_interval":[lo,hi],
                        "count_interval_wholly_in_illustrative_0p8_to_1p25":lo>=.8 and hi<=1.25,
                        "source_count_p":r["count_p"],"source_mass_p":r["mass_p"],
                        "mass_loss_detected_but_count_loss_not_detected":
                          m<0 and p_num(r["mass_p"])<.05 and p_num(r["count_p"])>=.05})
    return {"source_doi":"10.1002/ece3.72127",
            "data_doi":"10.5281/zenodo.15360963",
            "source_grain":"published model marginal means; conditional mass among seed-bearing inflorescences",
            "study_labels":1,"species":8,"both_negative":sum(r["quantity_lr"]<0 and r["mass_lr"]<0 for r in results),
            "quantity_negative_mass_positive":sum(r["quantity_lr"]<0<r["mass_lr"] for r in results),
            "mass_more_negative":sum(r["mass_minus_quantity_lr"]<0 for r in results),
            "mass_detected_count_not_detected":sum(r["mass_loss_detected_but_count_loss_not_detected"] for r in results),
            "count_interval_in_illustrative_equivalence_band":sum(r["count_interval_wholly_in_illustrative_0p8_to_1p25"] for r in results),
            "equal_species_geometric_bag_open_count_ratio":math.exp(mean(r["quantity_lr"] for r in results)),
            "equal_species_geometric_bag_open_mass_ratio":math.exp(mean(r["mass_lr"] for r in results)),
            "rows":results}


def read_author(raw):
    actual=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if actual!=AUTHOR_BLOB:
        raise ValueError("original source blob mismatch")
    rows=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    if len(rows)!=1652 or len({r["study_ID"] for r in rows})!=140 or any(r["exclude"]!="n" for r in rows):
        raise ValueError("author source roster changed")
    return rows


def pair(g,metric,t,c):
    rows=[r for r in g if r["treatment_effectiveness_metric"]==metric
          and r["treatment_condition"] in (t,c)]
    if len(rows)!=2 or {r["treatment_condition"] for r in rows}!={t,c}:
        return None
    if len({r["effectiveness_units"] for r in rows})!=1:
        return None
    x=next(r for r in rows if r["treatment_condition"]==t)
    y=next(r for r in rows if r["treatment_condition"]==c)
    try:
        value=lr(x["effectiveness_value"],y["effectiveness_value"])
    except ValueError:
        return None
    return {"units":x["effectiveness_units"],"lr":value,
            "means":[float(x["effectiveness_value"]),float(y["effectiveness_value"])],
            "row_ids":[x[""],y[""]],
            "arm_comments":[x["treatment_comments"],y["treatment_comments"]]}


def extract_pairs(rows):
    groups=defaultdict(list)
    for r in rows:
        if r["treatment_effectiveness_metric"] in ("seed mass","seed set"):
            groups[tuple(r[k] for k in KEY)].append(r)
    out=[]
    for key,g in groups.items():
        for name,t,c in ARMS:
            q=pair(g,"seed set",t,c)
            m=pair(g,"seed mass",t,c)
            if q is None or m is None:
                continue
            status=STATUS.get(key[0])
            if status is None:
                raise ValueError(f"unadjudicated matching study: {key[0]}")
            # Explicit arm-site labels must not be erased by the other key fields.
            site_conflict=any(x.lower().startswith("site ") for x in q["arm_comments"]+m["arm_comments"]) and len(set(q["arm_comments"]+m["arm_comments"]))>1
            out.append({"study":key[0],"plant":key[1],"contrast":name,"status":status,
                        "explicit_site_conflict":site_conflict,
                        "quantity":q,"mass":m,"quantity_pct":pct(q["lr"]),
                        "mass_pct":pct(m["lr"]),"opposite_point_signs":q["lr"]*m["lr"]<0,
                        "mass_minus_quantity_lr":m["lr"]-q["lr"]})
    return out


def summarize(rows):
    return {"cells":len(rows),"study_labels":len({r["study"] for r in rows}),
            "opposite_point_signs":sum(r["opposite_point_signs"] for r in rows),
            "mean_quantity_lr_equal_cell":mean(r["quantity"]["lr"] for r in rows) if rows else None,
            "mean_mass_lr_equal_cell":mean(r["mass"]["lr"] for r in rows) if rows else None}


def diel(rows):
    matched=extract_pairs(rows)
    panels={}
    for contrast,_,_ in ARMS:
        z=[r for r in matched if r["contrast"]==contrast]
        consistent=[r for r in z if not r["explicit_site_conflict"]]
        panels[contrast]={"source_key_candidates":summarize(z),
                          "site_comment_consistent_candidates":summarize(consistent),
                          "literal_mg_or_fixed_seed_count":summarize([r for r in consistent if r["mass"]["units"] in PER_SEED_LITERAL]),
                          "endpoint_supported":summarize([r for r in consistent if r["status"]=="endpoint_supported"])}
    mass=[r for r in rows if r["treatment_effectiveness_metric"]=="seed mass"]
    return {"source_doi":"10.1111/ele.70036","author_blob":AUTHOR_BLOB,
            "author_rows":len(rows),"author_study_labels":len({r["study_ID"] for r in rows}),
            "seed_mass_rows":len(mass),"seed_mass_study_labels":len({r["study_ID"] for r in mass}),
            "matched_night_day_plant_study_cells":panels["night_vs_day"]["source_key_candidates"]["cells"],
            "panels":panels,"status_by_study":STATUS,"rows":matched,
            "source_endpoint_supported_only":"Primary text supports meaning and treatment direction; digitized means are retained from authors' extraction, not freshly primary-table validated."}


def verify(a,d):
    assert (a["species"],a["both_negative"],a["quantity_negative_mass_positive"],a["mass_more_negative"])==(8,6,2,6)
    assert a["mass_detected_count_not_detected"]==3 and a["count_interval_in_illustrative_equivalence_band"]==0
    assert math.isclose(a["equal_species_geometric_bag_open_count_ratio"],.45786518049874747,abs_tol=1e-10)
    assert math.isclose(a["equal_species_geometric_bag_open_mass_ratio"],.5778802675333736,abs_tol=1e-10)
    assert (d["author_rows"],d["author_study_labels"],d["seed_mass_rows"],d["seed_mass_study_labels"])==(1652,140,34,8)
    n=d["panels"]["night_vs_day"]
    for panel,expected in [("source_key_candidates",(9,7,8)),
                           ("literal_mg_or_fixed_seed_count",(7,5,7)),
                           ("endpoint_supported",(3,3,3))]:
        x=n[panel]
        assert (x["cells"],x["study_labels"],x["opposite_point_signs"])==expected
    assert any(r["study"]=="Walter_2010" and r["explicit_site_conflict"] for r in d["rows"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--author",type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    if args.author:
        raw=args.author.read_bytes()
    else:
        with urlopen(Request(URL,headers={"User-Agent":"IWE source replay"}),timeout=45) as resp:
            raw=resp.read(3_000_001)
    a,d=abbate(),diel(read_author(raw))
    verify(a,d)
    result={"wildflower_exclusion":a,"diel_source":d,
            "claim_boundary":"Two separate estimands; all point contrasts exploratory. No seed mass equals germination, no product of arm means as total biomass, no causal trade-off, no independent pooled effect or H1 promotion."}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"wildflower_summary":{k:v for k,v in a.items() if k!="rows"},
                      "diel_panels":d["panels"]},allow_nan=False))


if __name__=="__main__":
    main()
