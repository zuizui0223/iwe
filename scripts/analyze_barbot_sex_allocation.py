"""Matched sex-specific reproductive allocation, not independent totals.
Barbot 2026: same assigned offspring generate maternal and paternal margins.
Test whether observation-only network features add to activity in held
sessions, and whether directional pair information reaches paternal margins.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from statistics import mean
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from analyze_barbot2026_mating_transfer import load,join,group,number
from analyze_barbot_paternity_network import predictors
from analyze_barbot_network_fecundity import opportunity
from probe_barbot2026_sources import FILES

K=10
ALPHA=.5
BASE=("flowers","visits","distinct")
VIEWS=("assigned","seed_weighted","germ_weighted")
ROLES=("female","male")

def shares(y):
    y=np.asarray(y,float)
    if np.any(y<0) or not np.isfinite(y).all() or y.sum()<=0:
        raise ValueError("invalid allocation")
    return y/y.sum()

def weighted_network(y,budget):
    """Only mothers with assigned progeny can allocate their seed budget.
    A zero assigned mother is unknown, NOT a certified zero reproductive output.
    """
    n=y.sum(1)
    b=np.asarray(budget,float)
    if b.shape!=n.shape or not np.isfinite(b).all() or (b<0).any():
        raise ValueError("invalid maternal budget")
    w=np.divide(b,n,out=np.zeros_like(b),where=n>0)
    return y*w[:,None],float(b[n==0].sum())

def role_margin(y,role):
    return y.sum(1 if role=="female" else 0)

def distinct_same_parent(x):
    n=int(sum(x))
    return float(np.sum(x*(x-1))/(n*(n-1))) if n>=2 else None

def hhi(x):
    p=shares(x)
    return float(p@p)

def softmax(z):
    z=np.asarray(z,float)
    return np.exp(z-logsumexp(z))

def ce(y,p):
    return float(-shares(y)@np.log(np.maximum(p,1e-300)))

def matrix(rows,keys):
    return np.log1p(np.array([[r[k] for k in keys] for r in rows],float))

def make_data(ind,pat,obs):
    rows,audit=join(ind,pat,obs)
    if audit["source_count_discrepancies"]:
        raise ValueError("source count mismatch")
    src={r["ID_full"]:r for r in ind}
    ps=group(pat,lambda r:r["known_id"])
    os=group(obs,lambda r:r["session"])
    sessions={}
    for s,rr in sorted(group(rows,lambda r:r["session"]).items()):
        rr=sorted(rr,key=lambda r:r["id"])
        ix={r["id"]:i for i,r in enumerate(rr)}
        y=np.zeros((10,10),int)
        for a in ix:
            for p in ps.get(a,[]):
                y[ix[a],ix[p["candidate_id"]]]+=1
        if int(y.sum())!=sum(r["n"] for r in rr):raise ValueError("assignment mismatch")
        budgets={}
        for key,col in (("seed_weighted","nbGr_SR_sum"),("germ_weighted","nbGr_viab_sum")):
            vals=[number(src[r["id"]][col]) for r in rr]
            if any(v is None for v in vals):
                # No imputation of a positive or unknown reproductive budget.
                # Entire view/session held unless missing is demonstrably zero.
                bad=[i for i,v in enumerate(vals) if v is None]
                if any(number(src[rr[i]["id"]]["nbGr_SR_sum"])!=0 for i in bad):
                    budgets[key]=None
                    continue
                vals=[0. if v is None else v for v in vals]
            budgets[key]=np.array(vals,float)
        views={"assigned":y.astype(float)}
        unknown={}
        reproduction_audit={}
        for key,b in budgets.items():
            if b is None:
                unknown[key]=None
                continue
            w,missing=weighted_network(y,b)
            views[key]=w
            unknown[key]={"total_budget":float(b.sum()),"unallocated_budget":missing,
                          "unassigned_mothers":int((y.sum(1)==0).sum()),
                          "positive_budget_unassigned_mothers":int(((y.sum(1)==0)&(b>0)).sum())}
            # Check source author estimates on the raw assigned network. Do not
            # change any values to force agreement; output deviations.
            for role,col in (("female","SR_fem_out_share"),("male","SR_mal_out_share")):
                col+= "_viab" if key=="germ_weighted" else ""
                z=w.copy();np.fill_diagonal(z,0)
                margin=role_margin(z,role)
                errors=[abs(margin[i]-v) for i,r in enumerate(rr)
                        if (v:=number(src[r["id"]][col])) is not None]
                reproduction_audit[key+"_"+role]={"n_source_values":len(errors),
                        "max_abs_diff":max(errors,default=None),
                        "n_abs_diff_gt_1e-6":int(sum(e>1e-6 for e in errors))}
        for name in list(views):
            np.fill_diagonal(views[name],0)
        if any(v.sum()<=0 for v in views.values()):
            raise ValueError("empty outcross allocation")
        for r in rr:
            z=src[r["id"]]
            for k,col in (("female_degree","import_nb_part_ID_out_co10"),("male_degree","export_nb_part_ID_out_co10")):
                value=number(z[col])
                if value is None or value<0 or value>9:raise ValueError("author opportunity field missing/invalid")
                r[k]=value
        geometry=audit["sessions"][s]["eligible"]
        pair_models=None
        if geometry:
            paths=[[ix[r["ID_full"]] for r in sorted(v,key=lambda a:float(a["time"]))]
                   for v in group(os[s],lambda a:a["people"]).values()]
            pm,mats=predictors(paths,[r["visits"] for r in rr],[r["flowers"] for r in rr])
            actual,expected=mats[K]
            for role in ROLES:
                v,d,e=opportunity(actual if role=="female" else actual.T)
                sv,sd,se=opportunity(expected if role=="female" else expected.T)
                for i,r in enumerate(rr):
                    for k,a in (("volume",v),("degree_direct",d),("effective",e),
                                ("shuffled_volume",sv),("shuffled_degree",sd),("shuffled_effective",se)):
                        r[role+"_"+k]=float(a[i])
            pair_models={"uniform":pm["uniform"],"donor_visits":pm["donor_visits"],
                **{kind:pm[f"{kind}:{K}:{ALPHA}"] for kind in ("ordered","random_order_expected","undirected","reversed")}}
        sessions[s]={"dose":rr[0]["dose"],"rows":rr,"views":views,"unknown":unknown,"author_replay":reproduction_audit,
                     "geometry":geometry,"pair_models":pair_models}
    if sum(v["views"]["assigned"].sum() for v in sessions.values())!=741:
        raise ValueError("outcross count changed")
    return sessions

def describe(sessions):
    out={}
    for s,r in sessions.items():
        d={"dose":r["dose"],"unknown":r["unknown"],"author_replay":r["author_replay"],"views":{}}
        for view,y in r["views"].items():
            a,b=role_margin(y,"female"),role_margin(y,"male")
            z={"outcross_total":float(y.sum()),"female_hhi":hhi(a),"male_hhi":hhi(b),
               "male_minus_female_hhi":hhi(b)-hhi(a),
               "female_effective_contributors":1/hhi(a),"male_effective_contributors":1/hhi(b)}
            if view=="assigned":
                z.update(female_same_parent=distinct_same_parent(a),male_same_parent=distinct_same_parent(b))
                z["male_minus_female_same_parent"]=z["male_same_parent"]-z["female_same_parent"]
            d["views"][view]=z
        out[s]=d
    summary={}
    for view in VIEWS:
        keys=("female_same_parent","male_same_parent","male_minus_female_same_parent") if view=="assigned" else ("female_hhi","male_hhi","male_minus_female_hhi")
        m={}
        for dose in (1,2,4):
            g=[r["views"][view] for r in out.values() if r["dose"]==dose and view in r["views"]]
            m[str(dose)]={"sessions":len(g),**{k:mean(r[k] for r in g) if g else None for k in keys}}
        delta=keys[-1]
        lo=[r["views"][view][delta] for r in out.values() if r["dose"]==1 and view in r["views"]]
        hi=[r["views"][view][delta] for r in out.values() if r["dose"]==4 and view in r["views"]]
        blocks={}
        for pref in ("1","3","4"):
            a=[r["views"][view][delta] for s,r in out.items() if s.split(".")[0]==pref and r["dose"]==1 and view in r["views"]]
            b=[r["views"][view][delta] for s,r in out.items() if s.split(".")[0]==pref and r["dose"]==4 and view in r["views"]]
            if a and b:blocks[pref]=mean(b)-mean(a)
        if min(len(lo),len(hi))>=2:
            rng=np.random.default_rng(20261211)
            a=np.array(lo);b=np.array(hi)
            z=b[rng.integers(len(b),size=(20000,len(b)))].mean(1)-a[rng.integers(len(a),size=(20000,len(a)))].mean(1)
            contrast={"high_minus_low_sex_difference":float(b.mean()-a.mean()),
                       "descriptive_interval":np.quantile(z,[.025,.975]).tolist(),"shared_prefix_differences":blocks}
        else:contrast=None
        summary[view]={"by_dose":m,"contrast":contrast}
    return out,summary

def fit_softmax(train,role,view,features,penalty=.05):
    """Equal-session cross-entropy with fixed regularization.
    Scale estimated only from training data. Session-constant features such
    as density do not explain relative within-session allocation.
    """
    x=[matrix(r["rows"],features) for r in train]
    p=[shares(role_margin(r["views"][view],role)) for r in train]
    mu=np.concatenate(x).mean(0);sd=np.concatenate(x).std(0);sd[sd<1e-12]=1
    a=np.stack([(r-mu)/sd for r in x]);p=np.stack(p)
    def objective(b):
        logits=a@b
        logp=logits-logsumexp(logits,axis=1,keepdims=True)
        error=float(-np.sum(p*logp)/len(a)+penalty*(b@b)/2)
        grad=np.einsum("ij,ijk->k",np.exp(logp)-p,a)/len(a)+penalty*b
        return error,grad
    fit=minimize(objective,np.zeros(len(features)),jac=True,method="L-BFGS-B",options={"ftol":1e-12,"gtol":1e-8})
    if not fit.success:raise ValueError(("allocation fit failed",fit.message))
    def predict(r):
        return softmax(((matrix(r["rows"],features)-mu)/sd)@fit.x)
    return predict

def feature_models(role,geo):
    models={"activity":BASE,"author_degree":BASE+(role+"_degree",)}
    if geo:
        models.update(volume=BASE+(role+"_volume",),
              topology=BASE+tuple(role+"_"+k for k in ("volume","degree_direct","effective")),
              expected_topology=BASE+tuple(role+"_"+k for k in ("shuffled_volume","shuffled_degree","shuffled_effective")))
    return models

def contrast_summary(folds,models):
    means={role:{k:mean(r[role][k] for r in folds) for k in models} for role in ROLES}
    result={}
    for k in models:
        if k=="activity":continue
        a=np.array([r["female"]["activity"]-r["female"][k] for r in folds])
        b=np.array([r["male"]["activity"]-r["male"][k] for r in folds])
        rng=np.random.default_rng(20261211)
        delta=b-a
        boot=delta[rng.integers(len(delta),size=(20000,len(delta)))].mean(1)
        result[k]={"female_gain_nats":float(a.mean()),"male_gain_nats":float(b.mean()),
                   "male_minus_female_gain":float(delta.mean()),"paired_session_descriptive_interval":np.quantile(boot,[.025,.975]).tolist(),
                   "female_sessions_improved":int((a>0).sum()),"male_sessions_improved":int((b>0).sum()),
                   "male_gain_gt_female_sessions":int((delta>0).sum())}
    return {"means":means,"contrasts":result}

def evaluate(sessions,view,held,geo,penalty=.05):
    keys=sorted(sessions)
    folds=[]
    for s in keys:
        train=[sessions[t] for t in keys if (t!=s if held=="session" else t.split(".")[0]!=s.split(".")[0])]
        r=sessions[s];fold={"session":s,"dose":r["dose"]}
        for role in ROLES:
            model=feature_models(role,geo)
            target=role_margin(r["views"][view],role)
            fold[role]={k:ce(target,fit_softmax(train,role,view,f,penalty)(r)) for k,f in model.items()}
        folds.append(fold)
    return {"n_sessions":len(keys),"view":view,"held":held,
            **contrast_summary(folds,feature_models("female",geo)),"folds":folds,
            "scope":"matched marginal allocation cross entropy; session bootstrap conditional on overlapping training folds, not causal effect"}

def pair_to_male(sessions,view,held):
    """Propagate a conditional father distribution to male margins.
    Three maternal-budget modes: observed margin (diagnostic), equal mothers
    (scenario), and an outcome-free held-session activity model (prospective).
    """
    folds=[]
    for s in sorted(sessions):
        train=[r for t,r in sessions.items() if (t!=s if held=="session" else t.split(".")[0]!=s.split(".")[0])]
        r=sessions[s];y=r["views"][view];f=shares(y.sum(1));m=y.sum(0)
        predicted=fit_softmax(train,"female",view,BASE)(r)
        modes={"observed_maternal_margin":f,"predicted_maternal_margin":predicted,"equal_mothers":np.ones(10)/10}
        folds.append({"session":s,"dose":r["dose"],
            "scores":{label:{name:ce(m,w@p) for name,p in r["pair_models"].items()} for label,w in modes.items()}})
    out={}
    for label in folds[0]["scores"]:
        names=folds[0]["scores"][label]
        avg={k:mean(r["scores"][label][k] for r in folds) for k in names}
        diffs={}
        for k in ("donor_visits","random_order_expected","undirected","reversed"):
            d=np.array([r["scores"][label][k]-r["scores"][label]["ordered"] for r in folds])
            rng=np.random.default_rng(20261211)
            boot=d[rng.integers(len(d),size=(20000,len(d)))].mean(1)
            diffs[k+"_minus_ordered"]={"mean_nats":float(d.mean()),"sessions_improved":int((d>0).sum()),
                "descriptive_interval":np.quantile(boot,[.025,.975]).tolist()}
        out[label]={"means":avg,"contrasts":diffs}
    return {"n_sessions":len(sessions),"held":held,"view":view,"modes":out,"folds":folds,
            "scope":"observed maternal margin is an outcome-informed diagnostic, not prediction; other modes use no target paternity; fixed lag and mixture from prior analysis, not independent preregistration"}

def run(root=None):
    sessions=make_data(*load(root))
    details,concentration=describe(sessions)
    cv={};pair={}
    for view in VIEWS:
        pool={s:r for s,r in sessions.items() if view in r["views"]}
        geo={s:r for s,r in pool.items() if r["geometry"]}
        low={s:r for s,r in geo.items() if r["dose"]!=4}
        for label,panel,use_geo in (("all",pool,False),("direct",geo,True),("low_medium",low,True)):
            if len(panel)<4:continue
            for held in ("session","prefix"):
                cv[view+"_"+label+"_"+held]=evaluate(panel,view,held,use_geo)
        for held in ("session","prefix"):
            if len(geo)>=4:pair[view+"_"+held]=pair_to_male(geo,view,held)
    return {"source_doi":"10.1371/journal.pbio.3003579","data_md5":FILES,"n_sessions":len(sessions),
          "n_plants":160,"assigned_outcross":741,"concentration":concentration,"session_details":details,
          "sex_matched_cv":cv,"pair_to_male_margin":pair,"new_strict_h1_effects":0,
          "limits":["same study #145–147; no independent replication",
            "male and female totals are algebraically identical within each matched outcross network",
            "assigned view conditions on germination/assignment and unequal maternal sampling; weighted views estimate allocations only for assigned mothers",
            "seed and germination weights do not identify primary selfing, missing paternities, or lifetime recruitment",
            "sex-specific concentration contrasts compare distributions, not total reproductive losses",
            "fixed modeling choices and same target rows; held-session or prefix internal validation, not causal mechanism",
            "only one eligible high-dose geometry session; no density by geometry inference"]}

def json_scalar(x):
    if isinstance(x,np.generic):
        return x.item()
    raise TypeError(f"unsupported output type {type(x).__name__}")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();z=run(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(z,indent=2,allow_nan=False,default=json_scalar)+"\n")
    # Emit compact summaries; full fold details are in the artifact.
    print(json.dumps({**{k:v for k,v in z.items() if k not in ("sex_matched_cv","pair_to_male_margin","session_details")},
        "session_audit":{s:{k:r[k] for k in ("unknown","author_replay")} for s,r in z["session_details"].items()},
        "sex_matched_cv":{k:{a:b for a,b in v.items() if a!="folds"} for k,v in z["sex_matched_cv"].items()},
        "pair_to_male_margin":{k:{a:b for a,b in v.items() if a!="folds"} for k,v in z["pair_to_male_margin"].items()}},allow_nan=False,default=json_scalar))
