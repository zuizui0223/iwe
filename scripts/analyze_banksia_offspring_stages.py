"""Banksia seed-to-field-survival source replay, without joining individual IDs
that are absent from the emergence table or treating missing records as death.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen

from openpyxl import load_workbook

COMMIT="0081ac7fc957211c563865e595ab2c3500e2250e"
SOURCE="https://raw.githubusercontent.com/stanwawrzyczek/Banksia_genetic_component/"+COMMIT+"/"
FILES={"B_catoglypta_cotyledon_emergence.csv":"c39df514d7d5138b58e694150bb787cf24532754",
       "Banksia_catoglypta_genotypes_seedlings_xy.xlsx":"c106359bda706b5ee3e20d16f8f90c59d4a4be67"}
ARMS=("Open","Mammals only","Birds & insects","Insects only","Pollen suppl.")
PAPER_N={"Open":104,"Mammals only":93,"Birds & insects":76,"Insects only":85,"Pollen suppl.":69}
PAIRS=(("Mammals only","Open"),("Pollen suppl.","Open"),("Birds & insects","Insects only"))
MISSING=(None,"","NA","NaN","na","N/A","#N/A")


def pinned(name, root=None):
    if root:
        raw=(root/name).read_bytes()
    else:
        with urlopen(Request(SOURCE+name,headers={"User-Agent":"IWE-reproducibility/1.0"}),timeout=40) as r:
            raw=r.read(2_000_001)
    got=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if got!=FILES[name]:
        raise ValueError(("original Git blob mismatch",name,got))
    return raw


def mother(x):
    m=re.fullmatch(r"CATO_+(\d+)",str(x))
    if not m:
        raise ValueError(("invalid mother ID",x))
    return int(m.group(1))


def read_emergence(raw):
    r=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    if len(r)!=427 or len({x[""] for x in r})!=len(r):
        raise ValueError("emergence roster mismatch")
    groups=defaultdict(lambda:{"n":0,"yes":0})
    for x in r:
        t=x["treatment"]
        v=int(x["emergence at 7 weeks "])
        if t not in ARMS or v not in (0,1):
            raise ValueError(("unknown treatment or emergence",x))
        g=groups[(mother(x["Plant.ID"]),t)]
        g["n"]+=1
        g["yes"]+=v
    if len({m for m,_ in groups})!=23:
        raise ValueError("maternal count drift")
    return groups


def read_later(raw, normalize_duplicate_label=False):
    ws=load_workbook(io.BytesIO(raw),data_only=True,read_only=True)["Data used in analyses"]
    it=iter(ws.values)
    header=list(next(it))
    required=("sample","treatment","Plant_ID","Hi","#het_loci","alive_15")
    if not set(required)<=set(header):
        raise ValueError(("unexpected workbook header",header))
    selected=[]
    skipped=Counter()
    ids=set()
    for v in it:
        r=dict(zip(header,v))
        if r["sample"] in MISSING:
            continue
        t=r["treatment"]
        if t == "Mammals only only" and normalize_duplicate_label:
            skipped["normalized_exact_duplicate_word_label"]+=1
            t="Mammals only"
        if t not in ARMS:
            skipped[str(t)]+=1
            continue
        if r["sample"] in ids:
            raise ValueError("duplicate sample ID")
        ids.add(r["sample"])
        p=mother(r["Plant_ID"])
        alive=r["alive_15"]
        if alive in MISSING:
            alive=None
        elif alive in (0,1):
            alive=int(alive)
        else:
            raise ValueError(("invalid survival status",alive))
        hi=r["Hi"]
        if hi in MISSING:
            hi=None
        elif isinstance(hi,(float,int)) and 0<=hi<=1:
            hi=float(hi)
        else:
            raise ValueError(("invalid heterozygosity",hi))
        selected.append({"mother":p,"treatment":t,"alive":alive,"Hi":hi,"source_label":r["treatment"]})
    return selected,dict(skipped)


def aggregate(emergence,later):
    lg=defaultdict(lambda:{"rows":0,"observed":0,"alive":0})
    for r in later:
        g=lg[(r["mother"],r["treatment"])]
        g["rows"]+=1
        if r["alive"] is not None:
            g["observed"]+=1
            g["alive"]+=r["alive"]
    # Counts alone never prove an individual-level crosswalk. Exact group keys
    # and noncontradictory n merely permit a group-level partial-identification
    # scenario. Unknown states include omitted seedlings and late germination.
    extra=sorted(set(lg)-set(emergence))
    excess=sorted(k for k,v in lg.items() if k in emergence and v["rows"]>emergence[k]["n"])
    group_results={}
    for k,e in emergence.items():
        l=lg.get(k,{"rows":0,"observed":0,"alive":0})
        valid=k not in excess
        group_results[k]={**e,**l,"count_compatible":valid,
                          "emergence_rate":e["yes"]/e["n"],
                          "known_survival_rate":l["alive"]/l["observed"] if l["observed"] else None,
                          "sown_alive_bounds":[l["alive"]/e["n"],(l["alive"]+e["n"]-l["observed"])/e["n"]] if valid else None}
    arm={}
    for t in ARMS:
        es=[v for (p,u),v in group_results.items() if u==t]
        ls=[v for (p,u),v in lg.items() if u==t]
        n=sum(v["n"] for v in es)
        y=sum(v["yes"] for v in es)
        obs=sum(v["observed"] for v in ls)
        alive=sum(v["alive"] for v in ls)
        bounds_ok=not any(k[1]==t for k in extra+excess)
        known_rates=[v["known_survival_rate"] for v in es if v["known_survival_rate"] is not None and v["count_compatible"]]
        arm[t]={"n_sown":n,"paper_table1_n_sown":PAPER_N[t],"n_7week_emerged":y,"n_mothers":len(es),
                "emergence_seed_weighted":y/n,
                "emergence_equal_mother":mean(v["emergence_rate"] for v in es),
                "later_workbook_rows":sum(v["rows"] for v in ls),"known_field_status":obs,
                "known_alive_15":alive,
                "conditional_known_status_survival":alive/obs if obs else None,
                "conditional_known_status_equal_mother":mean(known_rates) if known_rates else None,
                "all_sown_alive_partial_id_bounds": [alive/n,(alive+n-obs)/n] if bounds_ok else None,
                "all_sown_bound_scope":"conditional on compatible mother-treatment membership, not seed-level identity"}
    return group_results,arm,extra,excess


def paired(groups):
    result={}
    for a,b in PAIRS:
        keys=sorted({p for p,t in groups if t==a}&{p for p,t in groups if t==b})
        d=[groups[p,a]["emergence_rate"]-groups[p,b]["emergence_rate"] for p in keys]
        if len(d)<2:
            raise ValueError("paired mothers missing")
        loo=[mean(d[:i]+d[i+1:]) for i in range(len(d))]
        # Preserve unknown outcome bounds, not a paired survival estimate.
        valid=[p for p in keys if groups[p,a]["sown_alive_bounds"] is not None
               and groups[p,b]["sown_alive_bounds"] is not None]
        bl=[groups[p,a]["sown_alive_bounds"][0]-groups[p,b]["sown_alive_bounds"][1] for p in valid]
        bu=[groups[p,a]["sown_alive_bounds"][1]-groups[p,b]["sown_alive_bounds"][0] for p in valid]
        result[a+" minus "+b]={"paired_mothers":len(keys),"emergence_mean_difference":mean(d),
             "positive":sum(x>0 for x in d),"negative":sum(x<0 for x in d),
             "ties":sum(x==0 for x in d),"emergence_leave_one_mother_range":[min(loo),max(loo)],
             "count_compatible_paired_mothers":len(valid),
             "conditional_sown_alive_difference_bounds":[mean(bl),mean(bu)] if valid else None}
    return result


def menziesii():
    # Ashton 2025 Table 3, rounded group summaries, not newly recovered
    # individual records. Field survival among tested seedlings.
    data={"OP":(4.6,1.2,5.5,.302,1.65),"IP":(7.6,.8,6.1,.275,1.67),"HP":(1.1,.6,.7,.079,.06)}
    op=data["OP"]
    out={}
    for t,a in data.items():
        fruit=a[0]/op[0]
        viable=a[1]/op[1]
        seed=a[2]/op[2]
        surv=a[3]/op[3]
        out[t]={"fruit_ratio":fruit,"viable_seed_per_fruit_ratio":viable,
                "viable_seed_per_cone_ratio":seed,"conditional_field_survival_ratio":surv,
                "product_of_rounded_seed_and_survival_ratios":seed*surv,
                "published_surviving_seedling_per_cone_ratio":a[4]/op[4],
                "arithmetic_seedling_per_1000_flowers":a[4]/1000}
    return {"source_doi":"10.1093/aob/mcaf168","table3":out,
            "scope":"rounded source composite, not measured same-cohort total; small number of maternal trees; no bird-only arm. HP conversion rate printed 0.00001 conflicts with .06/1000=.00006."}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source-dir",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    em=read_emergence(pinned(list(FILES)[0],a.source_dir))
    workbook=pinned(list(FILES)[1],a.source_dir)
    later,skip=read_later(workbook)
    normalized,nskip=read_later(workbook,normalize_duplicate_label=True)
    ng,na,nextra,nexcess=aggregate(em,normalized)
    npairs=paired(ng)
    typo=[r for r in normalized if r["source_label"]=="Mammals only only"]
    assert skip.get("Mammals only only")==7 and len(typo)==7
    assert all(r["treatment"]=="Mammals only" for r in typo)
    normalization={"scope":"exact duplicate-word label normalized in sensitivity only; raw CSV and all other labels unchanged",
                   "normalized_label_count":len(typo),
                   "normalized_label_known_status":sum(r["alive"] is not None for r in typo),
                   "normalized_label_alive":sum(r["alive"]==1 for r in typo),
                   "later_rows":len(normalized),"known_field_status":sum(r["alive"] is not None for r in normalized),
                   "extra_mother_treatment_groups":len(nextra),"excess_group_counts":len(nexcess),
                   "arm":na,"paired_mothers":npairs}

    g,arm,extra,excess=aggregate(em,later)
    # Independent CSV calculation was performed before this replay.
    assert sum(v["n_sown"] for v in arm.values())==427
    assert sum(v["n_7week_emerged"] for v in arm.values())==273
    assert arm["Mammals only"]["n_sown"]==86 and arm["Insects only"]["n_sown"]==92
    ps=paired(g)
    assert math.isclose(ps["Mammals only minus Open"]["emergence_mean_difference"],-.06770833333333331)
    result={"catoglypta":{"source_doi":"10.1007/s00442-025-05736-x","git_blobs":FILES,
             "raw_sown":427,"paper_sown":427,"raw_7week_emerged":273,"paper_7week_emerged":276,
             "source_count_discrepancies":{t:arm[t]["n_sown"]-PAPER_N[t] for t in ARMS},
             "excluded_workbook_treatments":skip,
             "later_rows":len(later),"known_field_status":sum(r["alive"] is not None for r in later),
             "later_groups_not_in_emergence":[list(k) for k in extra],
             "later_rows_exceed_sown_groups":[list(k) for k in excess],
             "arm":arm,"paired_mothers":ps,"duplicate_label_sensitivity":normalization},
             "menziesii":menziesii(),
             "claim":"One source programme with count discrepancies and missing survival outcomes; no same-seed join, causal mediation, lifetime fitness, independent cross-study meta, or H1 promotion."}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
