"""Network opportunity versus realized network and maternal seed production.

Original Barbot data, same programme as #145/146. No use of genetic mate
counts or target paternity to predict maternal fecundity. Do not infer a
causal density effect or use count-derived genetic links as independent evidence.
"""
from __future__ import annotations
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import numpy as np
from analyze_barbot2026_mating_transfer import load, join, group, number
from analyze_barbot_paternity_network import diversity, paths_matrices
from probe_barbot2026_sources import FILES

K=10
RARE=10

def network_metrics(y,k=RARE):
    """Rarefaction over all assigned outcross offspring in a session.
    Retains each observed maternal/paternal sampling distribution, not equal
    mother sampling; diagonal must already be removed.
    """
    y=np.asarray(y)
    if y.ndim!=2 or y.shape[0]!=y.shape[1] or (y<0).any() or np.any(np.diag(y)):
        raise ValueError("expected nonnegative off-diagonal network")
    if not np.equal(y,np.round(y)).all():
        raise ValueError("noninteger counts")
    return {"n_outcross":int(y.sum()),
            "observed_edges":int((y>0).sum()),
            "observed_mothers":int((y.sum(1)>0).sum()),
            "observed_fathers":int((y.sum(0)>0).sum()),
            "rare_edges":diversity(y.astype(int).ravel().tolist(),k),
            "rare_mothers":diversity(y.astype(int).sum(1).tolist(),k),
            "rare_fathers":diversity(y.astype(int).sum(0).tolist(),k)}

def opportunity(x):
    """Raw pair volume and topology of count matrix, without target outcomes."""
    a=np.array(x,float,copy=True)
    np.fill_diagonal(a,0)
    n=a.sum(1)
    p=np.divide(a,n[:,None],out=np.zeros_like(a),where=n[:,None]>0)
    # Inverse Simpson of *contact opportunities*, not effective genetic mates.
    inv=np.divide(1.,(p*p).sum(1),out=np.zeros(len(n)),where=n>0)
    return n,(a>0).sum(1),inv

def build(ind,pat,obs):
    rows,audit=join(ind,pat,obs)
    if audit["source_count_discrepancies"]:
        raise ValueError("source count discrepancy")
    src={r["ID_full"]:r for r in ind}
    groups=group(rows,lambda r:r["session"])
    pg=group(pat,lambda r:r["known_id"])
    og=group(obs,lambda r:r["session"])
    net=[]
    out=[]
    flags=Counter()
    for s,rr in sorted(groups.items()):
        rr=sorted(rr,key=lambda r:r["id"])
        ids=[r["id"] for r in rr];ix={k:i for i,k in enumerate(ids)}
        y=np.zeros((10,10),int)
        for a in ids:
            for r in pg.get(a,[]):
                if a!=r["candidate_id"]:
                    y[ix[a],ix[r["candidate_id"]]]+=1
        eligible=audit["sessions"][s]["eligible"]
        d={"session":s,"dose":rr[0]["dose"],"geometry_eligible":eligible,**network_metrics(y)}
        if eligible:
            paths=[[ix[r["ID_full"]] for r in sorted(v,key=lambda r:float(r["time"]))]
                   for v in group(og[s],lambda r:r["people"]).values()]
            actual,expected=paths_matrices(paths,10,K)
            vol,deg,eff=opportunity(actual)
            rv,rd,re=opportunity(expected)
            d["directed_contact_edges"]=int((actual>0).sum())
            d["mean_in_degree"]=float(np.mean(deg))
        for i,r in enumerate(rr):
            z=src[r["id"]]
            seed=number(z["nbGr_SR_sum"])
            fruit=number(z["nb_frt"])
            if fruit is None: flags["fruit_missing"]+=1
            if seed is None:
                flags["seed_missing"]+=1
                if fruit==0:
                    # Only a recorded zero fruit count certifies no seed output.
                    seed=0.
                    flags["seed_missing_with_recorded_zero_fruit"]+=1
            if seed is not None and seed<0:raise ValueError("negative seed output")
            if fruit is not None and fruit<0:raise ValueError("negative fruit output")
            if fruit==0 and seed not in (None,0):raise ValueError("seed output despite zero fruits")
            # Original authors' observational mate number fields. For an
            # unvisited plant zero observed potential mates by construction.
            # For visited plants the original R code explicitly recodes NA
            # in these two columns as zero nonself observational partners.
            v={}
            for name,k in (("author_in_degree","import_nb_part_ID_out_co10"),("author_out_degree","export_nb_part_ID_out_co10")):
                a=number(z[k])
                if a is None:
                    flags[name+"_source_missing"]+=1
                    a=0.
                if r["visits"]==0 and a!=0:raise ValueError("unvisited plant has source mates")
                if not 0<=a<=9 or a!=int(a):raise ValueError("invalid source partner count")
                v[name]=a
            r2={**r,"seed":seed,"fruit":fruit,"outcross_paternity_count":int(y[:,i].sum()),
                "outcross_maternity_count":int(y[i,:].sum()),**v}
            if eligible:
                r2.update(in_volume=float(vol[i]),in_degree=float(deg[i]),in_effective=float(eff[i]),
                          shuffled_volume=float(rv[i]),shuffled_degree=float(rd[i]),shuffled_effective=float(re[i]))
            else:
                r2.update({k:None for k in ("in_volume","in_degree","in_effective","shuffled_volume","shuffled_degree","shuffled_effective")})
            out.append(r2)
        sr=out[-len(rr):]
        for k in ("visits","flowers","distinct","author_in_degree","author_out_degree","seed","fruit"):
            a=[r[k] for r in sr if r[k] is not None]
            d[k+"_mean"]=mean(a) if a else None
            d[k+"_n"]=len(a)
        net.append(d)
    if len(out)!=160 or sum(r["n_outcross"] for r in net)!=741:
        raise ValueError("source network totals drift")
    if any(r["rare_edges"] is None for r in net):
        raise ValueError("rarefaction sample target not supported by every session")
    return out,net,dict(flags)

def leave_one_dose_session(net,metrics):
    g=[r for r in net if r["dose"] in (1,4)]
    def diff(rows,k):
        return mean(r[k] for r in rows if r["dose"]==4)-mean(r[k] for r in rows if r["dose"]==1)
    result={}
    for k in metrics:
        omitted={r["session"]:diff([q for q in g if q is not r],k) for r in g}
        result[k]={"full_difference":diff(g,k),"leave_one_range":[min(omitted.values()),max(omitted.values())],
                   "leave_one":omitted}
    return result

def dose_summary(net,draws=20000):
    metrics=("visits_mean","author_in_degree_mean","author_out_degree_mean",
             "seed_mean","fruit_mean","rare_edges","rare_mothers","rare_fathers","observed_edges","n_outcross")
    means={}
    for dose in (1,2,4):
        g=[r for r in net if r["dose"]==dose]
        means[str(dose)]={k:mean(r[k] for r in g) for k in metrics}
        means[str(dose)]["sessions"]=len(g)
    rng=np.random.default_rng(20261211)
    contrasts={}
    for k in metrics:
        lo=[r for r in net if r["dose"]==1];hi=[r for r in net if r["dose"]==4]
        a=np.array([r[k] for r in lo]);b=np.array([r[k] for r in hi])
        boot=b[rng.integers(len(b),size=(draws,len(b)))].mean(1)-a[rng.integers(len(a),size=(draws,len(a)))].mean(1)
        blocks={}
        for prefix in ("1","3","4"):
            x=[r[k] for r in lo if r["session"].split(".")[0]==prefix]
            y=[r[k] for r in hi if r["session"].split(".")[0]==prefix]
            if x and y:blocks[prefix]=mean(y)-mean(x)
        contrasts[k]={"high_minus_low":float(b.mean()-a.mean()),
                      "descriptive_interval":np.quantile(boot,[.025,.975]).tolist(),
                      "shared_prefix_differences":blocks}
    return {"by_dose":means,"contrasts":contrasts,
            "leave_one_session":leave_one_dose_session(net,metrics),
            "scope":"session means; rarefaction standardizes total sampled outcross offspring, not distribution across mothers; bootstrap descriptive and two shared prefix blocks not independent confirmation"}

BASE=("dose","flowers","visits","distinct")
AUTHOR=BASE+("author_in_degree",)
AUTHOR_BOTH=BASE+("author_in_degree","author_out_degree")
DIRECTED_VOLUME=BASE+("in_volume",)
DIRECTED_TOPOLOGY=DIRECTED_VOLUME+("in_degree","in_effective")
SHUFFLED=BASE+("shuffled_volume","shuffled_degree","shuffled_effective")

def matrix(rows,keys):
    return np.array([[math.log1p(r[k]) for k in keys] for r in rows],float)

def fit_predict(x,y,z,penalty=1.):
    """Fixed ridge penalty on training-standardized log1p predictors.
    Intercept is unpenalized; no target group outcome used."""
    mu=x.mean(0);scale=x.std(0);scale[scale<1e-12]=1.
    a=(x-mu)/scale;b=(z-mu)/scale
    ym=y.mean()
    w=np.linalg.solve(a.T@a+penalty*np.eye(a.shape[1]),a.T@(y-ym))
    return ym+b@w

def evaluate(rows,models,target="seed",held="session",penalty=1.):
    required=set(k for features in models.values() for k in features)
    # One common complete-case panel across every candidate model, zeros kept.
    selected=[r for r in rows if r[target] is not None and all(r[k] is not None for k in required)]
    sessions=sorted({r["session"] for r in selected})
    if len(sessions)<4: return {"status":"insufficient_sessions"}
    y=np.log1p([r[target] for r in selected])
    ids=np.array([r["session"] for r in selected]);grp=np.array([s.split(".")[0] if held=="prefix" else s for s in ids])
    losses={};means={}
    for name,keys in models.items():
        x=matrix(selected,keys);pred=np.zeros(len(y))
        for s in np.unique(grp):
            mask=grp==s
            pred[mask]=fit_predict(x[~mask],y[~mask],x[mask],penalty)
        loss=(pred-y)**2
        losses[name]={s:float(loss[ids==s].mean()) for s in sessions}
        # Ranking within the target session without using held-session mean
        # for actual prediction; centered errors are a separate diagnostic.
        means[name]={"equal_session_rmse":math.sqrt(mean(losses[name].values())),
                     "equal_plant_rmse":float(np.sqrt(loss.mean())),
                     "centered_equal_session_rmse":math.sqrt(mean(float(np.var((pred-y)[ids==s])) for s in sessions))}
    comparisons={}
    for name in models:
        if name=="quantity":continue
        b=means["quantity"]["equal_session_rmse"];v=means[name]["equal_session_rmse"]
        differences=np.array([losses["quantity"][s]-losses[name][s] for s in sessions])
        comparisons[name]={"rmse_reduction_pct":100*(1-v/b),
                           "sessions_lower_mse":int((differences>0).sum()),"n_sessions":len(sessions)}
    # Direct comparison on the same rows: does topology add to contact volume?
    if "plus_directed_volume" in means and "plus_directed_topology" in means:
        a,b="plus_directed_volume","plus_directed_topology"
        comparisons["topology_over_volume"]={"rmse_reduction_pct":100*(1-means[b]["equal_session_rmse"]/means[a]["equal_session_rmse"]),
            "sessions_lower_mse":sum(losses[b][p]<losses[a][p] for p in sessions),"n_sessions":len(sessions)}
    return {"status":"estimated","target":target,"held":held,"n_plants":len(selected),
            "n_sessions":len(sessions),"n_zero_outcome":sum(r[target]==0 for r in selected),
            "sessions_by_dose":dict(Counter(str(next(r["dose"] for r in selected if r["session"]==s)) for s in sessions)),
            "scores":means,"comparisons_to_quantity":comparisons,
            "scope":"log1p outcome, train-only standardized fixed ridge, no target reproductive outcomes or paternal counts as predictors"}

def run(root=None):
    rows,net,flags=build(*load(root))
    author={"quantity":BASE,"plus_in_degree":AUTHOR,"plus_both_degrees":AUTHOR_BOTH}
    geo={"quantity":BASE,"plus_author_in_degree":AUTHOR,"plus_directed_volume":DIRECTED_VOLUME,
         "plus_directed_topology":DIRECTED_TOPOLOGY,"plus_shuffled_topology":SHUFFLED}
    # All panels are retained; no choosing best favorable outcome.
    cv={}
    for label,panel,models in (("author_all16",rows,author),
             ("geometry13",rows,geo),
             ("geometry_low_medium", [r for r in rows if r["dose"]!=4],geo)):
        for target in ("seed","fruit"):
            cv[label+"_"+target]={h:evaluate(panel,models,target,h) for h in ("session","prefix")}
    return {"source_doi":"10.1371/journal.pbio.3003579","data_md5":FILES,"n_plants":len(rows),"n_sessions":len(net),
            "rare_outcross_sample_per_session":RARE,"movement_lag":K,"source_audit":flags,
            "dose_network_and_fecundity":dose_summary(net),"held_fecundity_prediction":cv,
            "sessions":net,"new_strict_h1_effects":0,
            "limits":["same Barbot programme as #145/146, not independent replication",
                      "genetic network conditional on sampled germinated assigned progeny; rarefaction does not remove maternal selection",
                      "author partner fields pre-pollination and taken as published; their full high-dose paths not independently reconstructed",
                      "source seed output estimate, not directly tracked viable recruits",
                      "models use no paternity-derived feature; opportunity count and topology correlated, not identified causal mediators",
                      "only one high-dose direct-movement session; low/medium sensitivity; no robust density-by-geometry inference"]}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();z=run(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n")
    print(json.dumps(z,allow_nan=False))
