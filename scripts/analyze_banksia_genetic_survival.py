"""Original Banksia individual genetic/survival data, conditional on observation.

Within maternal plant x treatment contrasts distinguish an individual genetic
association from between-family and between-treatment composition. Neither
eight-marker heterozygosity nor zero non-maternal markers identifies selfing.
"""
from __future__ import annotations
import argparse
import io
import json
import math
from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean
import numpy as np
from openpyxl import load_workbook
from analyze_banksia_offspring_stages import pinned, FILES, ARMS, MISSING, mother

def read(raw, normalize=False):
    ws=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)["Data used in analyses"]
    it=iter(ws.values)
    hdr=list(next(it))
    required={"sample","treatment","Plant_ID","Hi","#het_loci","#non-mat_alleles","leaf_area_12","alive_15"}
    if not required<=set(hdr):
        raise ValueError("missing original columns")
    out=[]; labels=Counter(); seen=set()
    for vals in it:
        row=dict(zip(hdr,vals))
        if row["sample"] in MISSING: continue
        label=row["treatment"]; labels[str(label)]+=1
        arm="Mammals only" if normalize and label=="Mammals only only" else label
        if arm not in ARMS: continue
        if row["sample"] in seen: raise ValueError("duplicate offspring")
        seen.add(row["sample"])
        def integer(k,maxval):
            v=row[k]
            if v in MISSING: return None
            if not isinstance(v,(int,float)) or not math.isfinite(v) or int(v)!=v or not 0<=v<=maxval:
                raise ValueError(("invalid integer source field",k,v))
            return int(v)
        h=integer("#het_loci",8); nm=integer("#non-mat_alleles",8); y=integer("alive_15",1)
        hi=row["Hi"]
        if hi not in MISSING and h is not None and not math.isclose(float(hi),h/8,abs_tol=1e-10):
            raise ValueError("Hi versus heterozygous-locus count mismatch")
        area=row["leaf_area_12"]
        if area in MISSING: area=None
        else:
            area=float(area)
            if not math.isfinite(area) or area<=0: area=None
        out.append({"mother":mother(row["Plant_ID"]),"arm":arm,"h":h,"nm":nm,
                    "alive":y,"area":area,"original_label":label})
    return out,dict(labels)

def grouped(rows,key):
    g=defaultdict(list)
    for r in rows: g[key(r)].append(r)
    return g

def summaries(rows):
    out={}
    for t in ARMS:
        g=[r for r in rows if r["arm"]==t]
        h=[r["h"] for r in g if r["h"] is not None]
        nm=[r["nm"] for r in g if r["nm"] is not None]
        observed=[r for r in g if r["alive"] is not None]
        alive=[r["h"] for r in observed if r["alive"]==1 and r["h"] is not None]
        dead=[r["h"] for r in observed if r["alive"]==0 and r["h"] is not None]
        out[t]={"rows":len(g),"mothers":len({r["mother"] for r in g}),
                "n_h":len(h),"mean_h":mean(h),"n_nm":len(nm),
                "detectable_nonmaternal_fraction":sum(x>0 for x in nm)/len(nm) if nm else None,
                "n_known_status":len(observed),"n_alive":sum(r["alive"] for r in observed),
                "n_alive_h":len(alive),"n_dead_h":len(dead),
                "mean_h_alive":mean(alive) if alive else None,"mean_h_dead":mean(dead) if dead else None}
    return out

def complete(rows,features):
    return [r for r in rows if r["alive"] is not None and
            all(r[k] is not None for k in features)]

def feature(r,k):
    return math.log(r[k]) if k=="area" else r[k]

def cross_products(rows,features,stratify):
    """Return one within-cell cross-product per mother for mother bootstrap."""
    g=grouped(rows,lambda r:(r["mother"],r["arm"]) if stratify=="mother_arm" else (r["mother"],))
    by=defaultdict(lambda:[np.zeros((len(features),len(features))),np.zeros(len(features))])
    info=Counter()
    for key,v in g.items():
        a=np.array([[feature(r,k) for k in features] for r in v],float)
        y=np.array([r["alive"] for r in v],float)
        x=a-a.mean(axis=0); yy=y-y.mean()
        by[key[0]][0]+=x.T@x
        by[key[0]][1]+=x.T@yy
        info["strata"]+=1
        if len(v)>1 and np.any(np.ptp(a,axis=0)>0): info["strata_feature_variation"]+=1
        if len(set(y))>1: info["strata_outcome_variation"]+=1
        if len(set(y))>1 and np.any(np.ptp(a,axis=0)>0): info["strata_joint_variation"]+=1
    return by,dict(info)

def solve(xx,xy):
    if np.linalg.matrix_rank(xx)<len(xy): return None
    return np.linalg.solve(xx,xy)

def regression(rows,features,stratify="mother_arm",draws=20000,seed=20261211):
    selected=complete(rows,features)
    by,info=cross_products(selected,features,stratify)
    ids=sorted(by)
    if len(ids)<2:return {"status":"insufficient_mothers"}
    xx=np.stack([by[p][0] for p in ids]);xy=np.stack([by[p][1] for p in ids])
    b=solve(xx.sum(axis=0),xy.sum(axis=0))
    if b is None:return {"status":"rank_deficient","n":len(selected),"mothers":len(ids),**info}
    rng=np.random.default_rng(seed)
    boot=[]
    for counts in rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=draws):
        v=solve(np.einsum("i,ijk->jk",counts,xx),np.einsum("i,ij->j",counts,xy))
        if v is not None:boot.append(v)
    loo=[solve(xx.sum(axis=0)-xx[i],xy.sum(axis=0)-xy[i]) for i in range(len(ids))]
    loo=[v for v in loo if v is not None]
    return {"status":"estimated","n":len(selected),"n_alive":sum(r["alive"] for r in selected),
            "mothers":len(ids),**info,"stratification":stratify,
            "features":list(features),"coefficients":b.tolist(),
            "mother_bootstrap_percentile_interval":np.quantile(boot,[.025,.975],axis=0).T.tolist(),
            "estimable_draws":len(boot),"draws":draws,
            "leave_one_mother_range":np.stack([np.min(loo,axis=0),np.max(loo,axis=0)],axis=1).tolist() if loo else None,
            "scope":"conditional linear probability slope; equal seedling weights, maternal-cluster percentile bootstrap; not causal or lifetime fitness"}

def paired_genetics(rows,a,b):
    g=grouped(rows,lambda r:(r["mother"],r["arm"]))
    ids=sorted({p for p,t in g if t==a}&{p for p,t in g if t==b})
    out={}
    for k in ("h","nm"):
        diff=[]
        for p in ids:
            x=[r[k] for r in g[p,a] if r[k] is not None]
            y=[r[k] for r in g[p,b] if r[k] is not None]
            if x and y:diff.append(mean(x)-mean(y))
        out[k]={"n_mothers":len(diff),"mean_difference":mean(diff) if diff else None,
                "negative":sum(x<0 for x in diff),"positive":sum(x>0 for x in diff),"ties":sum(x==0 for x in diff)}
    return out

def menziesii_summary():
    # Primary published Results, Table 1, Table 3 and Fig. 5 prose.
    # No joint outcome reconstruction: rounded totals do not reconcile.
    n=[96,149,38]; zero=[4,43,14]; survival=[.302,.275,.079]
    arm={}
    for name,a,z,s in zip(("open","insects","honey_possum"),n,zero,survival):
        arm[name]={"genotyped_seedlings":a,"zero_nonmaternal":z,
                   "zero_nonmaternal_fraction":z/a,"published_field_survival":s,
                   "implied_alive_from_rounded_rate":round(a*s)}
    return {"doi":"10.1093/aob/mcaf168","arm":arm,
            "reported_family_mean_tm_birds_permitted":.95,"reported_family_mean_tm_birds_excluded":.66,
            "reported_family_n_per_comparison_group":4,
            "reported_survival_zero_nonmaternal":.065,"reported_survival_detectable_outcross":.297,
            "reported_genetic_class_survival_ratio":.065/.297,
            "implied_alive_by_treatment":sum(round(a*s) for a,s in zip(n,survival)),
            "implied_alive_by_genetic_class":round(sum(zero)*.065)+round((sum(n)-sum(zero))*.297),
            "scope":"primary-paper reported margins only; zero nonmaternal interpreted as likely selfing by original authors after marker-power audit; inconsistent rounded totals block joint cell reconstruction; no new raw-data causal estimate"}

def run(raw,draws=20000):
    strict,labels=read(raw,False)
    normalized,nlabels=read(raw,True)
    if len(strict)!=265 or len(normalized)!=272 or labels.get("Mammals only only")!=7:
        raise ValueError("source roster changed")
    views={}
    for name,rows in (("strict_label",strict),("normalized_duplicate_label",normalized)):
        both=complete(rows,("h","nm"))
        full=complete(rows,("h","nm","area"))
        obs=[r for r in rows if r["alive"] is not None]
        views[name]={"arm":summaries(rows),"rows":len(rows),"known_status":len(obs),
            "h_missing":sum(r["h"] is None for r in rows),"nm_missing":sum(r["nm"] is None for r in rows),
            "same_mother_treatment_h":regression(rows,("h",),draws=draws),
            "same_mother_treatment_nm":regression(rows,("nm",),draws=draws),
            "both_markers_same_rows_h":regression(both,("h",),draws=draws),
            "both_markers_same_rows_nm":regression(both,("nm",),draws=draws),
            "both_markers_joint":regression(both,("h","nm"),draws=draws),
            "both_markers_plus_pre_field_area":regression(full,("h","nm","area"),draws=draws),
            "full_rows_h_only":regression(full,("h",),draws=draws),
            "mother_only_h":regression(rows,("h",),stratify="mother",draws=draws),
            "paired_genetics":{a+" minus "+b:paired_genetics(rows,a,b) for a,b in
                 (("Mammals only","Open"),("Pollen suppl.","Open"),("Birds & insects","Insects only"))}}
    assert views["strict_label"]["known_status"]==220
    assert views["normalized_duplicate_label"]["known_status"]==227
    return {"source_doi":"10.1007/s00442-025-05736-x","source_blob":FILES["Banksia_catoglypta_genotypes_seedlings_xy.xlsx"],
            "source_labels":labels,"views":views,"menziesii_source_margins":menziesii_summary(),
            "limits":["B. catoglypta obligately outcrossing; marker-based related mating/heterozygosity, not true selfing",
              "individual survival linkage valid only within workbook, not sowing/seed output; selection into genotyped and known-status offspring",
              "heterozygous loci and nonmaternal counts share marker information; no independent instruments",
              "conditional slopes do not identify mediation; leaf area may itself be on pathway",
              "same maternal treatment group controls fixed group differences, not individual environmental confounding",
              "B. menziesii margins from previously considered separate study, not independent new raw replay; no joint table from conflicting totals",
              "no new strict H1 effect"],"new_strict_h1_effects":0}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--source-dir",type=Path)
    a=p.parse_args();raw=pinned("Banksia_catoglypta_genotypes_seedlings_xy.xlsx",a.source_dir)
    result=run(raw);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,allow_nan=False))
