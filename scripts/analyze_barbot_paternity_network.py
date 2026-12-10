"""Conditional paternity-network diversity and held-session donor prediction.

Source: Barbot et al. 2026, original checksum-pinned tables from #145.
Prediction targets assigned *outcrossed, germinated* offspring, not all
fertilizations. Temporal opportunity counts are not pollen measurements.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import json
import math
from pathlib import Path
from statistics import mean
import numpy as np
from analyze_barbot2026_mating_transfer import load,join,group
from probe_barbot2026_sources import FILES

KS=(1,3,10,30)
ALPHAS=(.25,.5,.75,.9)
FLOOR=.5

def diversity(counts,k):
    """Expected distinct fathers in k draws WITHOUT replacement."""
    n=sum(counts)
    if k<1 or n<k:return None
    den=math.comb(n,k)
    return sum(1-(math.comb(n-c,k)/den if n-c>=k else 0) for c in counts if c>0)

def distinct_pair(counts):
    n=sum(counts)
    return 1-sum(c*(c-1) for c in counts)/(n*(n-1)) if n>=2 else None

def paths_matrices(paths,n,k):
    """Actual directed lag contacts and exact expected contacts under random
    order of the same visits within each observer stream. Count all lag-pairs
    <=k, including repeated contact events, not unique flower deposition.
    """
    real=np.zeros((n,n));expected=np.zeros((n,n))
    for a in paths:
        a=np.asarray(a,int);m=len(a)
        if m<2:continue
        f=np.bincount(a,minlength=n).astype(float)
        for lag in range(1,min(k,m-1)+1):
            np.add.at(real,(a[lag:],a[:-lag]),1)
        pairs=sum(m-l for l in range(1,min(k,m-1)+1))
        expected+=pairs*(np.outer(f,f)-np.diag(f))/(m*(m-1))
    np.fill_diagonal(real,0)
    np.fill_diagonal(expected,0)
    return real,expected

def normalize_outcross(weights,base):
    """Normalize over nine candidate nonself fathers; fallback to base for
    an empty observed pathway. Each row is a mother; columns are donors."""
    x=np.asarray(weights,float).copy();np.fill_diagonal(x,0)
    totals=x.sum(1)
    return np.divide(x,totals[:,None],out=base.copy(),where=totals[:,None]>0)

def predictors(paths,visits,flowers):
    n=len(visits)
    base=normalize_outcross(np.tile(np.asarray(visits)+FLOOR,(n,1)),np.ones((n,n))/(n-1))
    uniform=normalize_outcross(np.ones((n,n)),base)
    floral=normalize_outcross(np.tile(np.asarray(flowers)+FLOOR,(n,1)),base)
    models={"uniform":uniform,"donor_visits":base,"donor_flowers":floral}
    matrices={}
    for k in KS:
        real,expected=paths_matrices(paths,n,k)
        matrices[k]=(real,expected)
        for kind,x in (("ordered",real),("random_order_expected",expected),
                       ("reversed",real.T),("undirected",(real+real.T)/2)):
            p=normalize_outcross(x,base)
            for alpha in ALPHAS:
                models[f"{kind}:{k}:{alpha}"]=(1-alpha)*base+alpha*p
    return models,matrices

def loss(y,p):
    """Mean negative log probability per assigned outcrossed offspring.
    Mothers with zero outcross progeny do not enter the scoring set."""
    mask=y>0
    if np.any(p[mask]<=0):raise ValueError("unsupported assigned father")
    per_mother=np.divide(-np.sum(np.where(mask,y,0)*np.log(np.maximum(p,1e-300)),axis=1),
                         y.sum(1),out=np.zeros(len(y)),where=y.sum(1)>0)
    return {"equal_mother":float(per_mother[y.sum(1)>0].mean()),
            "offspring_weighted":float(np.sum(per_mother*y.sum(1))/y.sum())}

def session_networks(ind,pat,obs):
    rows,audit=join(ind,pat,obs)
    sessions=group(rows,lambda r:r["session"])
    ps=group(pat,lambda r:r["known_id"])
    events=group(obs,lambda r:r["session"])
    result={}
    for s,r in sorted(sessions.items()):
        r=sorted(r,key=lambda a:a["id"]);ids=[a["id"] for a in r];ix={a:i for i,a in enumerate(ids)}
        y=np.zeros((10,10),int)
        for a in ids:
            for b in ps.get(a,[]):y[ix[a],ix[b["candidate_id"]]]+=1
        if y.sum()!=sum(a["n"] for a in r) or np.trace(y)!=sum(a["self"] for a in r):raise ValueError("paternity mismatch")
        out=y.copy();np.fill_diagonal(out,0)
        d={"session":s,"dose":r[0]["dose"],"assigned":int(y.sum()),"outcross":int(out.sum()),
           "assigned_mothers":int(np.sum(y.sum(1)>0)),"outcross_mothers":int(np.sum(out.sum(1)>0)),
           "visits":mean(a["visits"] for a in r),"geometry_eligible":audit["sessions"][s]["eligible"]}
        for label,m in (("all_fathers",y),("outcross_fathers",out)):
            for k in (2,4,6):
                v=[diversity(row.tolist(),k) for row in m]
                v=[x for x in v if x is not None]
                d[f"{label}_rare{k}"]=mean(v) if v else None
                d[f"{label}_rare{k}_mothers"]=len(v)
            a=[distinct_pair(row.tolist()) for row in m if row.sum()>=2]
            d[f"{label}_distinct_pair"]=mean(a) if a else None
            d[f"{label}_distinct_pair_mothers"]=len(a)
        # A paired comparison on exactly the same mothers, not a change in the
        # sampled maternal composition between all vs outcross diversity.
        elig=[i for i in range(10) if out[i].sum()>=4]
        for label,m in (("all_fathers",y),("outcross_fathers",out)):
            a=[diversity(m[i].tolist(),4) for i in elig]
            d[f"common_rare4_{label}"]=mean(a) if a else None
        d["common_rare4_mothers"]=len(elig)
        if d["geometry_eligible"] and out.sum()>0:
            paths=[[ix[a["ID_full"]] for a in sorted(v,key=lambda a:float(a["time"]))]
                   for v in group(events[s],lambda a:a["people"]).values()]
            models,mats=predictors(paths,[a["visits"] for a in r],[a["flowers"] for a in r])
            d["scores"]={key:loss(out,p) for key,p in models.items()}
            d["coverage"]={}
            for k,(real,expected) in mats.items():
                d["coverage"][str(k)]={"observed_outcross_event_fraction_on_contacts":float(out[real>0].sum()/out.sum()),
                   "observed_outcross_edges_on_contacts":int(np.sum((out>0)&(real>0))),
                   "observed_outcross_edges":int(np.sum(out>0)),
                   "potential_directed_edges":int(np.sum(real>0)),
                   "expected_random_order_nonzero_edges":int(np.sum(expected>0))}
        result[s]=d
    return result,audit

def score_summary(sessions,weight="equal_mother",held="session"):
    """Hold out an entire session, or all sessions of its printed prefix.
    Select each model family on training sessions only; alpha=0 is permitted.
    Prefix holdout is an exploratory grouped sensitivity, not proof of distinct
    experimental sites or independent external validation.
    """
    keys=sorted(sessions)
    def select(train,kind):
        candidates=["donor_visits"]+[f"{kind}:{k}:{a}" for k in KS for a in ALPHAS]
        return min(candidates,key=lambda c:mean(sessions[s]["scores"][c][weight] for s in train))
    if held not in ("session","prefix"):
        raise ValueError("unknown holdout")
    out=[]
    for s in keys:
        train=[k for k in keys if (k!=s if held=="session" else k.split(".")[0]!=s.split(".")[0])]
        if not train:
            raise ValueError("empty training panel")
        sc=sessions[s]["scores"]
        o=select(train,"ordered");e=select(train,"random_order_expected")
        rev=select(train,"reversed");u=select(train,"undirected")
        row={"session":s,"dose":sessions[s]["dose"],"outcross":sessions[s]["outcross"],
             "selected_ordered":o,"selected_expected":e,"selected_reversed":rev,"selected_undirected":u,
             "uniform":sc["uniform"][weight],"donor_visits":sc["donor_visits"][weight],
             "donor_flowers":sc["donor_flowers"][weight],
             "ordered_cv":sc[o][weight],"expected_cv":sc[e][weight],
             "reversed_cv":sc[rev][weight],"undirected_cv":sc[u][weight],
             "ordered_fixed10_half":sc["ordered:10:0.5"][weight],
             "expected_fixed10_half":sc["random_order_expected:10:0.5"][weight],
             "reversed_fixed10_half":sc["reversed:10:0.5"][weight],
             "undirected_fixed10_half":sc["undirected:10:0.5"][weight]}
        out.append(row)
    metrics=("uniform","donor_visits","donor_flowers","ordered_cv","expected_cv","reversed_cv","undirected_cv",
             "ordered_fixed10_half","expected_fixed10_half","reversed_fixed10_half","undirected_fixed10_half")
    avg={k:mean(r[k] for r in out) for k in metrics}
    contrasts={}
    rng=np.random.default_rng(20261211)
    for a,b in (("donor_visits","ordered_cv"),("expected_cv","ordered_cv"),
                ("donor_visits","expected_cv"),("expected_fixed10_half","ordered_fixed10_half"),
                ("donor_visits","ordered_fixed10_half"),("reversed_cv","ordered_cv"),("undirected_cv","ordered_cv"),
                ("reversed_fixed10_half","ordered_fixed10_half"),("undirected_fixed10_half","ordered_fixed10_half")):
        x=np.array([r[a]-r[b] for r in out])
        boot=x[rng.integers(0,len(x),(20000,len(x)))].mean(1)
        contrasts[f"{a}_minus_{b}"]={"mean_nats":float(x.mean()),
            "sessions_improved":int((x>0).sum()),"n_sessions":len(x),
            "descriptive_session_bootstrap":np.quantile(boot,[.025,.975]).tolist(),
            "scope":"conditional on fitted CV choices; overlapping training folds; not an external-test confidence interval"}
    return {"weight":weight,"holdout":held,"means":avg,"contrasts":contrasts,
            "selected_model_counts":{"ordered":dict(Counter(r["selected_ordered"] for r in out)),
                                     "expected":dict(Counter(r["selected_expected"] for r in out)),
                                     "reversed":dict(Counter(r["selected_reversed"] for r in out)),
                                     "undirected":dict(Counter(r["selected_undirected"] for r in out))},"folds":out}

def dose_diversity(sessions):
    metrics=("all_fathers_distinct_pair","outcross_fathers_distinct_pair","all_fathers_rare4",
             "outcross_fathers_rare4","outcross_fathers_rare6",
             "common_rare4_all_fathers","common_rare4_outcross_fathers")
    dose={}
    for d in (1,2,4):
        g=[s for s in sessions.values() if s["dose"]==d]
        dose[str(d)]={"sessions":len(g),"outcross":sum(s["outcross"] for s in g)}
        for k in metrics:
            v=[s[k] for s in g if s[k] is not None]
            dose[str(d)][k]={"mean":mean(v) if v else None,"sessions":len(v)}
    contrasts={}
    rng=np.random.default_rng(20261211)
    for k in metrics:
        a=[s for s in sessions.values() if s["dose"]==1 and s[k] is not None]
        b=[s for s in sessions.values() if s["dose"]==4 and s[k] is not None]
        if min(len(a),len(b))<2:continue
        x=np.array([s[k] for s in a]);y=np.array([s[k] for s in b])
        boot=y[rng.integers(0,len(y),(20000,len(y)))].mean(1)-x[rng.integers(0,len(x),(20000,len(x)))].mean(1)
        blocks={}
        for prefix in ("1","3","4"):
            lo=[s[k] for s in a if s["session"].split(".")[0]==prefix]
            hi=[s[k] for s in b if s["session"].split(".")[0]==prefix]
            if lo and hi:blocks[prefix]=mean(hi)-mean(lo)
        contrasts[k]={"high_minus_low":float(y.mean()-x.mean()),
                      "descriptive_bootstrap":np.quantile(boot,[.025,.975]).tolist(),
                      "n_low":len(x),"n_high":len(y),"shared_prefix_block_differences":blocks}
    return {"by_dose":dose,"contrasts":contrasts}

def run(root=None):
    sessions,audit=session_networks(*load(root))
    if sum(r["assigned"] for r in sessions.values())!=1099 or sum(r["outcross"] for r in sessions.values())!=741:
        raise ValueError("source paternity totals drift")
    eligible={k:v for k,v in sessions.items() if "scores" in v}
    if len(eligible)!=13 or sum(v["dose"]==4 for v in eligible.values())!=1:
        raise ValueError("movement gate drift")
    coverage={}
    for k in KS:
        a=[r["coverage"][str(k)] for r in eligible.values()]
        coverage[str(k)]={"outcross_events":sum(r["outcross"] for r in eligible.values()),
            "equal_session_event_fraction":mean(v["observed_outcross_event_fraction_on_contacts"] for v in a),
            "edge_fraction":sum(v["observed_outcross_edges_on_contacts"] for v in a)/sum(v["observed_outcross_edges"] for v in a),
            "mean_potential_edges":mean(v["potential_directed_edges"] for v in a)}
    return {"source_doi":"10.1371/journal.pbio.3003579","data_md5":FILES,"assigned":1099,"outcross_assigned":741,
            "n_sessions":len(sessions),"movement_eligible_sessions":len(eligible),
            "network_coverage":coverage,"paternity_diversity":dose_diversity(sessions),
            "prediction_equal_mother":score_summary(eligible,"equal_mother"),
            "prediction_offspring_weighted":score_summary(eligible,"offspring_weighted"),
            "prediction_prefix_holdout":score_summary(eligible,"equal_mother",held="prefix"),
            "sessions":sessions,"new_strict_h1_effects":0,
            "limits":["conditional on assigned germinated outcrossed offspring, not true fertilization or all seeds",
               "rarefaction compares eligible mothers only, sample-size correction does not cure selection into enough assigned offspring",
               "lag contact is an opportunity proxy, not tracked pollen or paternity mechanism",
               "expected random order preserves observer-stream counts, not actual temporal bouts; compare predictions, not a randomized causal test",
               "only one high-dose movement session eligible; no dose-by-geometry conclusion",
               "same programme as #145, no independent replication or H1 promotion"]}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();z=run(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(z,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in z.items() if k!="sessions"},allow_nan=False))
