"""Independent Oenothera source: access windows, paternal concentration,
isolation and observed foraging bouts. No invented joint movement-to-seed join.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math
from collections import defaultdict,Counter
from pathlib import Path
from statistics import mean,median
from urllib.parse import quote
from urllib.request import Request,urlopen
import numpy as np

ROOT="https://zenodo.org/records/4942351/files/"
FILES={"multiplePaternity.csv":"600f6f370ffa8ad205d0ccb6bc92ab65",
       "pollinatorBouts.csv":"d57f7bcbbaf486b01d99bf13e343d3a4",
       "overallPollinators.csv":"ef5e680d0130bde3bfb05b9ad7ef1e11",
       "amPollinators.csv":"0e33c768c95d4c6b994f66a69f4353d6",
       "pmPollinators.csv":"2bd9d9753342c8f5bc223d010eee3c98",
       "pollenDispersal.csv":"11d75d055360b0d1d4a908019581faa3",
       "obs.csv":"065d16ec936144b3b854abe1db45a6ed",
       "Rhodes et al. 2017.R":"a17ce0fb33e9f7f60e94b295b7d539ed"}
ARMS=("c","de","ne")
CONTRASTS=(("ne","de"),("c","de"),("c","ne"))
def source(name,root=None):
    if root is not None:
        raw=(root/name).read_bytes()
    else:
        with urlopen(Request(ROOT+quote(name,safe="")+"?download=1",headers={"User-Agent":"IWE source replay"}),timeout=40) as r:
            raw=r.read(1_000_001)
    if hashlib.md5(raw).hexdigest()!=FILES[name]:
        raise ValueError("checksum mismatch "+name)
    return raw

def read(raw):
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    rows=[{k.strip():v.strip() for k,v in r.items()} for r in reader]
    if not rows:raise ValueError("empty table")
    return rows

def num(v):
    if v.strip().lower() in ("","na","nan","null"):return None
    x=float(v)
    if not math.isfinite(x):raise ValueError("nonfinite source field")
    return x

def group(rows,key):
    g=defaultdict(list)
    for r in rows:g[key(r)].append(r)
    return g

def paternity(rows):
    valid=[];missing=[];outside=[]
    for r in rows:
        a=r["treatment"].lower()
        if a not in ARMS:raise ValueError(("unknown treatment",a))
        p=r["plantID"]
        i=num(r["isolation20"]);cp=num(r["correlatedPaternity"])
        if i is None or cp is None:
            missing.append({"plant":p,"treatment":a,"isolation":i,"cp":cp});continue
        if i<0:raise ValueError("negative isolation")
        # Correlated-paternity probability bounds: retain invalid estimates
        # in audit, never clip or turn them into a positive reciprocal.
        if not 0<=cp<=1:
            outside.append({"plant":p,"treatment":a,"isolation":i,"cp":cp});continue
        valid.append({"plant":p,"arm":a,"iso":i,"cp":cp})
    groups=group(valid,lambda r:(r["plant"],r["arm"]))
    # Multiple fruits, if present, averaged within maternal plant and access.
    cells={}
    for k,g in groups.items():
        if max(r["iso"] for r in g)-min(r["iso"] for r in g)>1e-6:
            raise ValueError("inconsistent within-mother isolation")
        cells[k]={"cp":mean(r["cp"] for r in g),"iso":g[0]["iso"],"fruits":len(g)}
    for p in {k[0] for k in cells}:
        a=[v["iso"] for k,v in cells.items() if k[0]==p]
        if max(a)-min(a)>1e-6:raise ValueError("isolation changes within mother")
    return cells,{"source_rows":len(rows),"valid_fruit_rows":len(valid),"maternal_plants":len({k[0] for k in cells}),
                  "mother_arm_cells":len(cells),"repeated_cells":[{"plant":p,"arm":a,"fruits":r["fruits"]} for (p,a),r in cells.items() if r["fruits"]>1],
                  "missing":missing,"outside_probability_bounds":outside}

def slope(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);dx=x-x.mean()
    return float(dx@(y-y.mean())/(dx@dx)) if dx@dx>0 else None

def interval(x):
    x=[v for v in x if v is not None and np.isfinite(v)]
    return np.quantile(x,[.025,.975]).tolist() if x else None

def pair_summary(cells,a,b,ids,draws=20000):
    p=sorted(q for q in ids if (q,a) in cells and (q,b) in cells)
    if len(p)<2:return {"n_mothers":len(p),"status":"insufficient_pairs"}
    x=np.array([cells[q,a]["cp"] for q in p]);y=np.array([cells[q,b]["cp"] for q in p]);d=x-y
    i=np.array([cells[q,a]["iso"] for q in p]); rng=np.random.default_rng(20261211)
    boot=rng.integers(len(p),size=(draws,len(p)))
    iso_sd=float(i.std())
    zz=(i-i.mean())/iso_sd if iso_sd>0 else np.zeros(len(p))
    # Difference slope per observed isolation SD; avoids inventing a causal
    # isolation effect or treating paired fruits as independent sites.
    bm=[]
    for q in boot:bm.append(slope(zz[q],d[q]))
    n_eff=[q for q in range(len(p)) if min(x[q],y[q])>0]
    geo=math.exp(mean(math.log(y[q]/x[q]) for q in n_eff)) if n_eff else None
    loo=[float(np.delete(d,j).mean()) for j in range(len(p))]
    med=float(np.median(i)); low=i<=med;high=i>med
    return {"status":"estimated","n_mothers":len(p),"mean_cp_a":float(x.mean()),"mean_cp_b":float(y.mean()),
            "mean_difference_a_minus_b":float(d.mean()),"paired_bootstrap_interval":interval(d[boot].mean(1)),
            "n_a_higher":int((d>0).sum()),"n_a_lower":int((d<0).sum()),"n_tied":int((d==0).sum()),
            "leave_one_mother_range":[min(loo),max(loo)],
            "geometric_effective_paternity_ratio_a_over_b_positive_cp_only":geo,
            "positive_cp_pairs":len(n_eff),"isolation_sd":iso_sd,"isolation_median":med,
            "difference_slope_per_isolation_sd":slope(zz,d),"slope_bootstrap_interval":interval(bm),
            "low_isolation":{"n":int(low.sum()),"difference":float(d[low].mean()) if low.any() else None},
            "high_isolation":{"n":int(high.sum()),"difference":float(d[high].mean()) if high.any() else None},
            "pairs":[{"plant":q,"isolation":float(i[j]),"cp_a":float(x[j]),"cp_b":float(y[j])} for j,q in enumerate(p)]}

def source_cutoff_sensitivity(cells,draws=20000):
    """Complete triplets only. Source R script splits isolation20 at 1000.
    Common isolation association vs differences between access windows.
    Outcome-aware added diagnostic, not a preregistered interaction test.
    """
    ids=sorted(p for p in {k[0] for k in cells} if all((p,a) in cells for a in ARMS))
    if len(ids)<2:return {"status":"insufficient_triplets"}
    iso=np.array([cells[p,"c"]["iso"] for p in ids])
    cp=np.array([[cells[p,a]["cp"] for a in ARMS] for p in ids])
    x=(iso-iso.mean())/iso.std() if iso.std()>0 else np.zeros(len(iso))
    variables={a:cp[:,j] for j,a in enumerate(ARMS)}
    variables["mean_cp_three_access"]=cp.mean(1)
    for a,b in CONTRASTS:
        variables[f"{a}_minus_{b}"]=variables[a]-variables[b]
    rng=np.random.default_rng(20261211)
    boot=rng.integers(len(ids),size=(draws,len(ids)))
    high=iso>1000
    result={}
    for k,y in variables.items():
        b=[slope(x[j],y[j]) for j in boot]
        result[k]={"slope_per_common_isolation_sd":slope(x,y),
                   "mother_bootstrap_interval":interval(b),
                   "mean_low":float(y[~high].mean()) if (~high).any() else None,
                   "mean_high":float(y[high].mean()) if high.any() else None,
                   "high_minus_low":float(y[high].mean()-y[~high].mean()) if high.any() and (~high).any() else None}
    return {"status":"estimated","n_mothers":len(ids),"source_cutoff_isolation20_m":1000,
            "n_low":int((~high).sum()),"n_high":int(high.sum()),
            "common_isolation_sd":float(iso.std()),"results":result,
            "scope":"same 3-access mothers; author cutoff from source R; isolation observed, not randomized; subgroup sizes small"}

def arm_summary(cells):
    out={}
    for a in ARMS:
        rr=[r for (p,t),r in cells.items() if t==a]
        if not rr:raise ValueError("empty arm")
        i=np.array([r["iso"] for r in rr]);y=np.array([r["cp"] for r in rr]);sd=i.std()
        out[a]={"mothers":len(rr),"fruit_rows":sum(r["fruits"] for r in rr),"mean_cp":float(y.mean()),
                "median_cp":float(np.median(y)),"mean_isolation":float(i.mean()),
                "cp_slope_per_isolation_sd":slope((i-i.mean())/sd,y) if sd>0 else None}
    return out

def descriptive(rows,by,metric):
    g=group(rows,lambda r:tuple(r[k].lower() for k in by))
    result={}
    for k,v in sorted(g.items()):
        z=[num(r[metric]) for r in v]
        a=[x for x in z if x is not None]
        if not a:continue
        if min(a)<0:raise ValueError("negative observed count/distance")
        result["|".join(k)]={"rows":len(v),"observed":len(a),"mean":mean(a),"median":median(a),
                             "q10_q90":np.quantile(a,[.1,.9]).tolist(),"maximum":max(a)}
    return result

def run(root=None):
    raw={k:source(k,root) for k in FILES}
    tables={k:read(v) for k,v in raw.items() if k.endswith(".csv")}
    print("SOURCE_SCHEMAS "+json.dumps({k:{"columns":list(v[0]),"rows":len(v),"first_rows":v[:2]} for k,v in tables.items()}))
    cells,audit=paternity(tables["multiplePaternity.csv"])
    ids={k[0] for k in cells}
    triplets={p for p in ids if all((p,a) in cells for a in ARMS)}
    pairs={f"{a}_minus_{b}":pair_summary(cells,a,b,ids) for a,b in CONTRASTS}
    common={f"{a}_minus_{b}":pair_summary(cells,a,b,triplets) for a,b in CONTRASTS}
    bouts=tables["pollinatorBouts.csv"]
    abundance={k:descriptive(tables[k],("pollinator",),"abundance") for k in ("overallPollinators.csv","amPollinators.csv","pmPollinators.csv")}
    script=raw["Rhodes et al. 2017.R"].decode("utf-8-sig",errors="replace").splitlines()
    return {"article_doi":"10.1111/mec.14115","data_doi":"10.5061/dryad.p24q3","files":FILES,
            "source_schema":{k:{"columns":list(v[0]),"n_rows":len(v),"first_rows":v[:2]} for k,v in tables.items()},
            "source_analysis_lines":[[i+1,l[:300]] for i,l in enumerate(script) if any(x in l for x in ("correlatedPaternity","isolation20","flowersVisited","abundance"))][:35],
            "paternity_audit":audit,"arm_descriptive":arm_summary(cells),
            "same_mother_pairs":pairs,"complete_three_access_mothers":len(triplets),"same_mother_triplets":common,
            "source_cutoff_complete_triplets":source_cutoff_sensitivity(cells),
            "bouts_by_visitor":descriptive(bouts,("visitor",),"flowersVisited"),
            "bouts_by_period_visitor":descriptive(bouts,("time","visitor"),"flowersVisited"),
            "visitation_by_period_source":abundance,
            "assigned_pollen_distance":descriptive(tables["pollenDispersal.csv"],("treatment",),"distance"),
            "scope":["Independent programme from Barbot. Access treatments are C=open, DE=day excluded (night access), NE=night excluded (day access); not certified exclusive pollinator identities.",
              "One fruit per source row; paired maternal bootstrap, descriptive under sampled fruit/plant selection and MLTR point estimates; no sampling errors for MLTR propagated.",
              "Pair and complete triplet panels share mothers and are not independent replications.",
              "Bouts, abundance and assigned distances have different grains and no validated maternal join. No bootstrap across seeds or bouts as independent treatments.",
              "No total seed output, individually tracked visit routes, reproductive stage conversion, or causal behavior mediation in these tables.",
              "No strict H1 promotion or common-effect meta-analysis. Effective paternal number only for strictly positive CP, not distinct observed sires."],
            "new_strict_h1_effects":0}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();z=run(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n")
    for k in ("same_mother_pairs","same_mother_triplets"):
        for v in z[k].values():v.pop("pairs",None)
    print(json.dumps(z,allow_nan=False))
