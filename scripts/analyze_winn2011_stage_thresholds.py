"""Threshold and compensation scenarios from Winn et al. 2011, Table 2.
Reanalysis of published case summaries, not original individual observations.
No causal link from pollinator loss to selfing, or new strict IWE H1 effect.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/source_reconstructions/winn2011_table2_stage_ratios.csv"
BLOB="c932a2313246451e1344e911acfc50e815ffa524"
TOLERANCE=.003
THRESHOLDS=(.75,.8,.9,1.0)

def read_source(path=SOURCE):
    raw=path.read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=BLOB:
        raise ValueError("published transcription blob mismatch")
    rows=list(csv.DictReader(raw.decode("utf-8").splitlines()))
    out=[]
    for r in rows:
        def n(k):
            return None if r[k]=="NA" else float(r[k])
        e,g,v,f,i3,i4,s=(n(k) for k in ("early","germination","survival_to_flowering",
                                   "fecundity_proxy","published_id3","published_id4","primary_selfing"))
        if any(x is None or not math.isfinite(x) or x<=0 for x in (e,g,f)):
            raise ValueError("missing or nonpositive source ratio")
        if v is not None and (v<=0 or not math.isfinite(v)):
            raise ValueError("invalid survival ratio")
        if (v is None)!=(i4 is None) or not 0<=s<=1:
            raise ValueError("source survival/ID4 or selfing mismatch")
        d3=abs(1-e*g*f-i3)
        d4=None if v is None else abs(1-e*g*v*f-i4)
        out.append({"id":int(r["case_id"]),"taxon":r["source_taxon"],
                    "species_key":" ".join(r["source_taxon"].split()[:2]),
                    "family":r["source_family"],"group":r["source_group"],
                    "early":e,"germ":g,"surv":v,"fec":f,"selfing":s,
                    "err3":d3,"err4":d4,
                    "arithmetic_flag":d3>TOLERANCE or (d4 is not None and d4>TOLERANCE),
                    "post":None if v is None else g*v,
                    "to_flowering_proxy":None if v is None else e*g*v})
    return out

def required_seed_multiplier(post,s0,s1):
    """Equal mature-seed-to-flowering output; s0/s1 are mature-seed fractions.
    Assumes fixed outcross and selfed post-seed performance, no density effects.
    Returns a scenario, not an estimate of the observed primary selfing rate.
    """
    if not (0<=s0<=1 and 0<=s1<=1 and math.isfinite(post) and post>=0):
        raise ValueError("invalid scenario")
    numerator=(1-s0)+s0*post
    denominator=(1-s1)+s1*post
    return numerator/denominator if denominator>0 else None

def summarize(q):
    if not q or any(r["post"] is None for r in q):
        raise ValueError("complete survival cases required")
    post=[r["post"] for r in q]
    c=[r["to_flowering_proxy"] for r in q]
    mix=[required_seed_multiplier(x,.2,.8) for x in post]
    return {"n_cases":len(q),"post_below_1":sum(x<1 for x in post),
            "post_below_0p8":sum(x<.8 for x in post),
            "to_flowering_below_0p8":sum(x<.8 for x in c),
            "to_flowering_below_0p5":sum(x<.5 for x in c),
            "median_post_ratio":median(post),
            "median_pure_self_vs_cross_seed_multiplier":median(1/x for x in post),
            "median_s0p2_to_s0p8_seed_multiplier":median(mix),
            "n_mixture_multiplier_gt_1p25":sum(x>1.25 for x in mix)}

def threshold_panels(rows):
    out={}
    for t in THRESHOLDS:
        p={}
        for name,rr in (("all",rows),("angiosperms",[r for r in rows if r["group"]!="G"])):
            eligible=[r for r in rr if r["early"]>=t]
            q=[r for r in eligible if r["post"] is not None]
            p[name]={"germination_only":{"n_cases":len(eligible),
                         "germ_below_0p8":sum(r["germ"]<.8 for r in eligible),
                         "early_times_germ_below_0p8":sum(r["early"]*r["germ"]<.8 for r in eligible)},
                     "complete":summarize(q),"missing_survival":len(eligible)-len(q)}
        out[str(t)]=p
    return out

def analyze(rows):
    if (len(rows),len({r["taxon"] for r in rows}),len({r["species_key"] for r in rows}),
        sum(r["surv"] is not None for r in rows),sum(r["group"]!="G" for r in rows))!=(68,59,58,56,58):
        raise ValueError("Table 2 coverage drift")
    flags=[r for r in rows if r["arithmetic_flag"]]
    near=[r for r in rows if r["group"]!="G" and r["early"]>=.8 and r["post"] is not None]
    by_species=defaultdict(list)
    by_family=defaultdict(list)
    for r in near:
        by_species[r["species_key"]].append(r)
        by_family[r["family"]].append(r)
    sp_means=[{k:mean(r[k] for r in v) for k in ("post","to_flowering_proxy")} for v in by_species.values()]
    loo=[]
    for f in sorted(by_family):
        q=[r for r in near if r["family"]!=f]
        a=summarize(q)
        loo.append(a["to_flowering_below_0p8"]/a["n_cases"])
    groups={}
    for name,pred in (("outcrossing",lambda r:r["selfing"]<=.2),
                      ("mixed",lambda r:.2<r["selfing"]<.8),
                      ("selfing",lambda r:r["selfing"]>=.8)):
        groups[name]=summarize([r for r in near if pred(r)])
    scenarios=[]
    for s0,s1 in ((0.,1.),(.2,.8),(.2,.5),(.5,.8)):
        a=[required_seed_multiplier(r["post"],s0,s1) for r in near]
        scenarios.append({"mature_seed_self_fraction_baseline":s0,"mature_seed_self_fraction_changed":s1,
                          "median_seed_multiplier":median(a),"n_required_more_than_1p25":sum(x>1.25 for x in a)})
    return {"source_doi":"10.1111/j.1558-5646.2011.01462.x",
            "transcription_git_blob":BLOB,"coverage":{"cases":68,"source_taxon_labels":59,
                "binomial_species_keys":58,"complete_survival":56,"angiosperm_cases":58,
                "angiosperm_complete":sum(r["group"]!="G" and r["surv"] is not None for r in rows)},
            "arithmetic_flags":[{"id":r["id"],"taxon":r["taxon"],"err3":r["err3"],"err4":r["err4"]} for r in flags],
            "threshold_panels":threshold_panels(rows),
            "near_early_primary":summarize(near),
            "near_early_arithmetic_hold":summarize([r for r in near if not r["arithmetic_flag"]]),
            "near_early_species_sensitivity":{"species_keys":len(sp_means),
                   "mean_post_below_0p8":sum(r["post"]<.8 for r in sp_means),
                   "mean_to_flowering_below_0p8":sum(r["to_flowering_proxy"]<.8 for r in sp_means)},
            "near_early_family_sensitivity":{"source_families":len(by_family),
                "equal_family_fraction":mean(sum(r["to_flowering_proxy"]<.8 for r in v)/len(v) for v in by_family.values()),
                "leave_one_family_fraction_range":[min(loo),max(loo)]},
            "source_selfing_groups_descriptive_only":groups,"mature_seed_fraction_scenarios":scenarios,
            "near_early_cases":[{k:r[k] for k in ("id","taxon","early","germ","surv","post","to_flowering_proxy","arithmetic_flag")} for r in near],
            "limitations":["published case-level ratios, sometimes pooled across studies or populations; no same-individual or allocation-unit linkage",
              "early stage mixes seeds per cross, fruit set and sometimes seed weight; e*g*v is relative stage proxy, not count of flowering offspring",
              "source selfing rates corrected using ID and sometimes borrowed across populations; subgroup summaries are descriptive and cannot identify causal moderators",
              "survival missingness not imputed; cutoffs .75/.8/.9/1 are exploratory, not equivalence tests",
              "arithmetic flags are diagnostic, not adjudicated source errors; no edited source values or final fecundity inference",
              "selfing-mixture scenarios use mature-seed shares, not source primary selfing at fertilization; fixed performance and no density effects",
              "no new independent experiments, meta-analytic sampling variance, population growth rate or strict H1 effect"],
            "new_strict_h1_effects":0}

def verify(z):
    q=z["near_early_primary"]
    assert [q[k] for k in ("n_cases","post_below_1","post_below_0p8","to_flowering_below_0p8","to_flowering_below_0p5")]==[35,32,14,17,5]
    assert [r["id"] for r in z["arithmetic_flags"]]==[4,22,47,52,53,61]
    assert z["near_early_arithmetic_hold"]["n_cases"]==34
    assert z["near_early_arithmetic_hold"]["to_flowering_below_0p8"]==17
    assert z["near_early_species_sensitivity"]=={"species_keys":28,"mean_post_below_0p8":11,"mean_to_flowering_below_0p8":15}
    assert math.isclose(q["median_post_ratio"],.844237,abs_tol=1e-12)
    assert math.isclose(q["median_s0p2_to_s0p8_seed_multiplier"],1.1067613780195698,abs_tol=1e-12)
    assert q["n_mixture_multiplier_gt_1p25"]==9
    assert z["new_strict_h1_effects"]==0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=analyze(read_source(a.source))
    verify(result)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="near_early_cases"},allow_nan=False))

if __name__=="__main__":
    main()
