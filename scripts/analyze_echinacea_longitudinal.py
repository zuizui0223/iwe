"""Directional parental phenology and subsequent offspring performance.

Source Waananen et al. 2025 original deposited tables. Not a reimplementation
of Aster: zero-inclusive observed heads, flowering attainment and survival.
Parental families recur; held-family prediction and within-dam diagnostics.
"""
from __future__ import annotations
import argparse, json, math
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
from datetime import date
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from audit_echinacea_longitudinal_codes import table,FILES

YEARS=(2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2019,2020,2021,2022)
MISSING={"","NA","NaN","nan"}
def numeric(v):
    if v in MISSING:return None
    z=float(v)
    if not math.isfinite(z):raise ValueError("nonfinite source number")
    return z
def day(v):
    try:return float(v)
    except ValueError:return date.fromisoformat(v[:10]).toordinal()
def make_rows(f,p,author_fix=True):
    ix={r["cgPlaId"]:r for r in f}
    if len(ix)!=len(f) or len({r["cgPlaId"] for r in p})!=len(p):
        raise ValueError("duplicate offspring IDs")
    out=[]; flags=Counter()
    for v in p:
        if numeric(v["parentDist"]) is None:
            flags["distance_missing"]+=1;continue
        r=ix.get(v["cgPlaId"])
        if r is None:raise ValueError("missing offspring outcome")
        dt=numeric(v["diffStartDir"]);dist=numeric(v["parentDist"])/1000
        if dt is None or not math.isclose(day(v["start.dam"])-day(v["start.sire"]),dt,abs_tol=1e-8):
            raise ValueError("signed date not reconciled with parental start dates")
        if dist<0:raise ValueError("negative source distance")
        ld=[];heads=[];fl=[];reappeared=False
        for y in YEARS:
            a=numeric(r["ld"+str(y)])
            b=numeric(r["hdCt"+str(y)]) if "hdCt"+str(y) in r else 0
            c=numeric(r["fl"+str(y)]) if "fl"+str(y) in r else 0
            if None in (a,b,c):
                if y==2022 and v["cgPlaId"]=="26008" and all(z is None for z in (a,b,c)):
                    flags["source_author_2022_fix"]+=1
                    if author_fix:a=b=c=0.
                    else:break
                else:raise ValueError("unadjudicated missing state")
            if a not in (0,1) or c not in (0,1) or b<0 or b!=int(b):
                raise ValueError("invalid annual state")
            if a==0 and (b>0 or c>0):flags["dead_with_flowering_or_heads"]+=1
            if ld and ld[-1]==0 and a==1:
                flags["recorded_reappearance"]+=1
                reappeared=True
            if bool(b)!=bool(c):flags["flowering_flag_head_discrepancy"]+=1
            ld.append(int(a));heads.append(int(b));fl.append(int(c))
        if len(ld)!=len(YEARS):continue
        if v["ach_pos"] not in ("top","t2","bot","head"):raise ValueError("unknown fruit position")
        z={"dam":v["cgPlaId.dam"],"sire":v["cgPlaId.sire"],"dam_pop":v["popCd.dam"],
           "sire_pop":v["popCd.sire"],"distance":dist,"signed":dt/10,
           "abs":abs(dt)/10,"row":numeric(r["row"]),"pos":numeric(r["pos"]),
           "fruit":v["ach_pos"],"dam_start":day(v["start.dam"]),"reappeared":reappeared,
           "heads":sum(heads),"ever_heads":int(sum(heads)>0),"ever_fl":int(sum(fl)>0),
           "alive_final":ld[-1],"heads_positive":sum(heads) if sum(heads)>0 else None}
        for cutoff in (2012,2017,2022):
            j=YEARS.index(cutoff)
            z["heads_"+str(cutoff)]=sum(heads[:j+1])
            z["alive_"+str(cutoff)]=ld[j]
        if z["row"] is None or z["pos"] is None:raise ValueError("missing planting covariate")
        out.append(z)
    return out,dict(flags)

def matrix(rows,model):
    def one(r):
        d,t,a=r["distance"],r["signed"],r["abs"]
        x=[r["row"],r["pos"],*(int(r["fruit"]==k) for k in ("head","t2","top")),d]
        if model=="distance":return x
        if model=="absolute":return x+[a,d*a]
        if model=="signed":return x+[t,d*t]
        if model=="both":return x+[a,d*a,t,d*t]
        if model=="calendar":return x+[r["dam_start"],r["dam_start"]*d]
        raise ValueError("unknown model")
    return np.array([one(r) for r in rows],float)

MODELS=("distance","absolute","signed","both")
TARGETS=("heads","ever_heads","alive_final","heads_positive")
def target(rows,k):
    v=np.array([r[k] for r in rows],float)
    return v if k in ("ever_heads","alive_final") else np.log1p(v)

def train_predict(x,y,z,binary,penalty=1.):
    mu=x.mean(0);sd=x.std(0);sd[sd<1e-10]=1
    a=(x-mu)/sd;b=(z-mu)/sd
    if not binary:
        ym=y.mean()
        w=np.linalg.solve(a.T@a+penalty*np.eye(a.shape[1]),a.T@(y-ym))
        return ym+b@w
    # Fixed ridge logistic fit; no held-family outcomes used.
    def fun(w):
        eta=w[0]+a@w[1:]
        loss=np.logaddexp(0,eta).sum()-eta@y+penalty*(w[1:]@w[1:])/2
        residual=expit(eta)-y
        return loss,np.r_[residual.sum(),a.T@residual+penalty*w[1:]]
    prior=(y.sum()+.5)/(len(y)+1)
    init=np.r_[math.log(prior/(1-prior)),np.zeros(a.shape[1])]
    fit=minimize(fun,init,jac=True,method="L-BFGS-B",options={"maxiter":500,"ftol":1e-11})
    if not fit.success:raise ValueError(("logistic fit",str(fit.message)))
    return expit(fit.x[0]+b@fit.x[1:])

def crossval(rows,k,held,penalty=1.):
    rows=[r for r in rows if r[k] is not None]
    y=target(rows,k);g=np.array([r[held] for r in rows])
    groups=sorted(set(g))
    losses={}
    for name in MODELS:
        x=matrix(rows,name);p=np.zeros(len(y))
        for group in groups:
            mask=g==group
            p[mask]=train_predict(x[~mask],y[~mask],x[mask],k in ("ever_heads","alive_final"),penalty)
        e=(p-y)**2
        losses[name]={str(j):float(e[g==j].mean()) for j in groups}
    mse={k:mean(v.values()) for k,v in losses.items()}
    result={"n":len(rows),"groups":len(groups),"target":k,"held":held,
            "scale":"Brier" if k in ("ever_heads","alive_final") else "log1p-head RMSE",
            "score":mse if k in ("ever_heads","alive_final") else {a:math.sqrt(v) for a,v in mse.items()}}
    comparisons={}
    for a,b in (("absolute","signed"),("distance","signed"),("absolute","both")):
        diff=np.array([losses[a][str(j)]-losses[b][str(j)] for j in groups])
        rng=np.random.default_rng(20261213)
        boot=diff[rng.integers(len(diff),size=(10000,len(diff)))].mean(1)
        comparisons[a+"_minus_"+b]={"mean_squared_loss_difference":float(diff.mean()),
            "descriptive_group_interval":np.quantile(boot,[.025,.975]).tolist(),
            "groups_improved":int((diff>0).sum()),"groups":len(groups)}
    result["comparisons"]=comparisons
    return result

def within_matrix(rows,k,model):
    rr=[r for r in rows if r[k] is not None]
    x=matrix(rr,model);y=target(rr,k)
    dam=np.array([r["dam"] for r in rr]);sire=np.array([r["sire"] for r in rr])
    # Rescale planting coordinates for stable singular-value checks; biological
    # interaction units remain km x ten-day directional difference.
    x[:,:2]/=10
    return rr,x,y,dam,sire

def centered_fit(x,y,dam,w):
    xx=[];yy=[]
    for a in sorted(set(dam)):
        mask=(dam==a)&(w>0)
        if mask.sum()<2:continue
        a1=x[mask];b=y[mask];v=w[mask]
        z=np.sqrt(v)
        xx.append((a1-np.average(a1,axis=0,weights=v))*z[:,None])
        yy.append((b-np.average(b,weights=v))*z)
    if not xx:return None
    a=np.concatenate(xx);b=np.concatenate(yy)
    if np.linalg.matrix_rank(a)<a.shape[1]:return None
    return np.linalg.lstsq(a,b,rcond=None)[0]

def within_dam(rows,k,model,draws=1000):
    rr,x,y,dam,sire=within_matrix(rows,k,model)
    b=centered_fit(x,y,dam,np.ones(len(rr)))
    if b is None:return {"status":"rank_deficient","n":len(rr)}
    out={"status":"estimated","n":len(rr),"dam_groups":len(set(dam)),"sire_groups":len(set(sire)),
         "model":model,"interaction":float(b[-1]),"coefficient_names":["row_div10","pos_div10","fruit_head","fruit_t2","fruit_top","distance_km"]+
          (["abs_10d","distance_x_abs"] if model=="absolute" else ["signed_10d","distance_x_signed"] if model=="signed" else ["abs_10d","distance_x_abs","signed_10d","distance_x_signed"]),
         "coefficients":b.tolist()}
    for label,g in (("dam",dam),("sire",sire)):
        groups=sorted(set(g));lookup={s:i for i,s in enumerate(groups)}
        idx=np.array([lookup[s] for s in g]);rng=np.random.default_rng(20261213);boot=[]
        for c in rng.multinomial(len(groups),np.full(len(groups),1/len(groups)),size=draws):
            q=centered_fit(x,y,dam,c[idx])
            if q is not None:boot.append(float(q[-1]))
        loo=[]
        for a in groups:
            q=centered_fit(x,y,dam,(g!=a).astype(int))
            if q is not None:loo.append(float(q[-1]))
        out[label+"_bootstrap"]={"interval":np.quantile(boot,[.025,.975]).tolist() if boot else None,
              "estimable_draws":len(boot),"draws":draws,"leave_one_range":[min(loo),max(loo)] if loo else None}
    return out

def describe(rows):
    result={"n":len(rows),"dams":len({r["dam"] for r in rows}),"sires":len({r["sire"] for r in rows}),
            "dam_population_labels":len({r["dam_pop"] for r in rows}),"sire_population_labels":len({r["sire_pop"] for r in rows}),
            "head_total":sum(r["heads"] for r in rows),"head_max":max(r["heads"] for r in rows),
            "ever_heads":sum(r["ever_heads"] for r in rows),"ever_fl":sum(r["ever_fl"] for r in rows),
            "alive_final":sum(r["alive_final"] for r in rows),
            "zero_heads_and_dead_final":sum(not r["ever_heads"] and not r["alive_final"] for r in rows),
            "distance_km_range":[min(r["distance"] for r in rows),max(r["distance"] for r in rows)],
            "signed_day_range":[10*min(r["signed"] for r in rows),10*max(r["signed"] for r in rows)]}
    panels={}
    for s,filter1 in (("maternal_earlier",lambda r:r["signed"]<0),("same_day",lambda r:r["signed"]==0),("maternal_later",lambda r:r["signed"]>0)):
        for d,filter2 in (("same_source",lambda r:r["distance"]==0),("different_source",lambda r:r["distance"]>0)):
            q=[r for r in rows if filter1(r) and filter2(r)]
            panels[s+"_"+d]={"n":len(q),"dams":len({r["dam"] for r in q}),
                "mean_heads":mean(r["heads"] for r in q) if q else None,
                "ever_heads":mean(r["ever_heads"] for r in q) if q else None,
                "alive_final":mean(r["alive_final"] for r in q) if q else None}
    result["observed_groups"]=panels
    result["trajectory"]={str(y):{"alive":sum(r["alive_"+str(y)] for r in rows),
              "mean_cumulative_heads":mean(r["heads_"+str(y)] for r in rows)} for y in (2012,2017,2022)}
    return result

def run():
    f=table("fitness25");p=table("predictors25")
    rows,flags=make_rows(f,p)
    if len(rows)!=436 or len(f)!=3961 or len(p)!=438 or len({r["dam"] for r in rows})!=33:
        raise ValueError("source roster drift")
    # A recorded 0->1 is not overwritten. These are endpoint/cumulative-head
    # models, not an absorbing-state transition model. Hold the row in sensitivity.
    if flags.get("dead_with_flowering_or_heads",0):
        raise ValueError(("source same-year state inconsistency",flags))
    if max(r["heads"] for r in rows)!=32:raise ValueError("source cumulative head maximum drift")
    drop,dropflags=make_rows(f,p,author_fix=False)
    no_reappearance=[r for r in drop if not r["reappeared"]]
    cv={f"{k}_{held}":crossval(rows,k,held) for k in TARGETS for held in ("dam","sire","dam_pop")}
    fixed={f"{k}_{model}":within_dam(rows,k,model) for k in ("heads","ever_heads","alive_final","heads_positive") for model in ("absolute","signed","both")}
    sensitivity={f"{k}_dam":crossval(drop,k,"dam") for k in ("heads","ever_heads","alive_final")}
    both_held={f"{k}_dam":crossval(no_reappearance,k,"dam") for k in ("heads","ever_heads","alive_final")}
    both_held_within={f"{k}_signed":within_dam(no_reappearance,k,"signed",draws=500) for k in ("heads","ever_heads","alive_final")}
    return {"source_doi":"10.1111/nph.70240","source_md5":{k:v[1] for k,v in FILES.items()},
            "source_flags":flags,"observed":describe(rows),"exclude_author_corrected_row":describe(drop),
            "family_held_prediction":cv,"within_dam_models":fixed,"drop_corrected_row_cv":sensitivity,
            "exclude_correction_and_reappearance":describe(no_reappearance),
            "exclude_both_cv":both_held,"exclude_both_within":both_held_within,
            "new_strict_h1_effects":0,
            "scope":["Not an Aster refit; observed zero-inclusive heads and endpoint-specific diagnostics, not lifetime seed fitness.",
                     "Selected planted and paternity-assigned offspring only; common-garden parental source-population distances, not actual pollen travel.",
                     "Same parent programme as Ison 2014; no opportunity denominators, no multiplication across papers.",
                     "Within-dam residual associations not causal; shared sires and maternal effects; dam/sire bootstraps separate, not jointly calibrated multiway intervals.",
                     "Equal-held-family scoring, fixed regularization and model terms; internal validation; no new independent programme replication."]}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    v=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
    print(json.dumps(v,allow_nan=False))
