"""Is the age-specific attenuation explained by initial detected seedling density?

Same natural cohort as #151. Initial density is count/search area, not local
neighbor density or experimentally assigned density. Conditional on emergence.
"""
from __future__ import annotations
import argparse,json,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from analyze_echinacea_recruitment_thinning import construct,totals,design,AGES
from audit_echinacea_longitudinal_codes import table,FILES
from scipy.special import expit
from scipy.optimize import minimize

def grouped(rows,fn):
    z=defaultdict(list)
    for i,r in enumerate(rows):z[fn(r)].append(i)
    return z

def features(rows,mp_key="mp"):
    mp=np.array([r[mp_key] for r in rows],float)
    if not (mp>0).any():raise ValueError("no exposure variation")
    mp=np.log1p(mp/np.median(mp[mp>0]))
    mp=(mp-mp.mean())/mp.std()
    n=np.array([r["n"] for r in rows],float)
    area=np.pi*(np.array([r["radius"] for r in rows])/100)**2
    if (n<=0).any() or (area<=0).any():raise ValueError("condition on nonzero spring only")
    density=np.log2(n/area)
    return np.column_stack([np.log1p([r["heads"] for r in rows]),np.log2(area),mp,density])

def fit_stats(x,y,n,groups,cols,weighted):
    """Within source site x cohort weighted linear probability model.
    One block of crossproducts per site for site-cluster resampling.
    Equal-circle or per-initial-seedling weighting; outcomes are proportions.
    """
    out=defaultdict(lambda:[np.zeros((len(cols),len(cols))),np.zeros((len(cols),y.shape[1]))])
    for (site,cohort),ids in groups.items():
        w=n[ids] if weighted else np.ones(len(ids))
        a=x[ids][:,cols];b=y[ids]
        a=a-np.average(a,axis=0,weights=w);b=b-np.average(b,axis=0,weights=w)
        out[site][0]+=a.T@(w[:,None]*a)
        out[site][1]+=a.T@(w[:,None]*b)
    return out

def solve(xx,xy):
    if np.linalg.matrix_rank(xx)<len(xx):return None
    return np.linalg.solve(xx,xy)

def within_model(x,y,n,groups,cols,weighted,draws=4000):
    b=fit_stats(x,y,n,groups,cols,weighted)
    sites=sorted(b)
    xx=np.stack([b[k][0] for k in sites]);xy=np.stack([b[k][1] for k in sites])
    full=xx.sum(0)
    # Covariates constant within every stratum are absorbed by fixed effects.
    # Preserve requested coefficients explicitly as null for those columns.
    active=np.flatnonzero(np.diag(full)>1e-10)
    dropped=[cols[i] for i in range(len(cols)) if i not in active]
    if not len(active):raise ValueError(("no within-stratum predictor variation",cols))
    xx=xx[:,active][:,:,active];xy=xy[:,active]
    est=solve(xx.sum(0),xy.sum(0))
    if est is None:raise ValueError(("rank-deficient nonconstant predictors",[cols[i] for i in active],full.tolist()))
    rng=np.random.default_rng(20261213);boot=[]
    for c in rng.multinomial(len(sites),np.full(len(sites),1/len(sites)),size=draws):
        z=solve(np.einsum("i,ijk->jk",c,xx),np.einsum("i,ijk->jk",c,xy))
        if z is not None:boot.append(z)
    loo=[solve(xx.sum(0)-xx[i],xy.sum(0)-xy[i]) for i in range(len(sites))]
    loo=[z for z in loo if z is not None]
    def pad(v):
        out=[None]*len(cols)
        for j,k in enumerate(active):out[int(k)]=v[j].tolist()
        return out
    return {"estimate":pad(est),"interval":pad(np.quantile(boot,[.025,.975],axis=0).transpose(1,2,0)) if boot else None,
            "leave_site_range":pad(np.stack([np.min(loo,axis=0),np.max(loo,axis=0)],axis=-1)) if loo else None,
            "requested_columns":cols,"absorbed_columns":dropped,
            "estimable_draws":len(boot),"draws":draws}

def conditional(rows,mp_key="mp",draws=4000):
    pos=[r for r in rows if r["n"]>0]
    n=np.array([r["n"] for r in pos],float)
    y=totals(pos)[:,1:]/n[:,None]
    x=features(pos,mp_key)
    groups=grouped(pos,lambda r:(r["site"],r["cohort"]))
    result={}
    for weight in (True,False):
        key="initial_seedling_weight" if weight else "equal_circle"
        result[key]={}
        for name,cols in (("mp_only",[0,1,2]),("density_only",[0,1,3]),("joint",[0,1,2,3])):
            result[key][name]=within_model(x,y,n,groups,cols,weight,draws)
    # Descriptive association of density with MP in the same occupied circles;
    # a necessary (not sufficient) condition of a simple mediation explanation.
    assoc=within_model(x,x[:,3,None],n,groups,[0,1,2],False,draws)
    return {"n_circles":len(pos),"n_seedlings":int(n.sum()),"sites":len({r["site"] for r in pos}),
            "blocks":len(groups),"feature_order":["log1p_heads","log2_search_area","standardized_log_mp","log2_detected_seedlings_per_m2"],
            "age_order":list(AGES[1:]),"density_range_per_m2":[float(2**x[:,3].min()),float(2**x[:,3].max())],
            "density_quantiles":(2**np.quantile(x[:,3],[.1,.5,.9])).tolist(),
            "density_on_mp_conditional":assoc,"models":result}

def fit_logistic(x,y,n,z,penalty=1.):
    mu=x.mean(0);sd=x.std(0);sd[sd<1e-10]=1
    a=(x-mu)/sd;b=(z-mu)/sd
    def f(w):
        eta=w[0]+a@w[1:];r=n*expit(eta)-y
        return float((n*np.logaddexp(0,eta)-y*eta).sum()+penalty*(w[1:]@w[1:])/2),np.r_[r.sum(),a.T@r+penalty*w[1:]]
    p=(y.sum()+.5)/(n.sum()+1)
    fit=minimize(f,np.r_[math.log(p/(1-p)),np.zeros(a.shape[1])],jac=True,method="L-BFGS-B",options={"maxiter":300,"ftol":1e-11})
    if not fit.success:raise ValueError(("logistic failed",str(fit.message)))
    return expit(fit.x[0]+b@fit.x[1:])

def held_site_accounting(rows,mp_key="mp"):
    """Outcome-free held-site probability model, multiply by observed spring
    emergence for a conditional survival forecast. Does not predict emergence.
    Compare absolute count slope on the original zero-inclusive panel.
    """
    pos=[i for i,r in enumerate(rows) if r["n"]>0]
    rr=[rows[i] for i in pos];n=np.array([r["n"] for r in rr],float)
    y=totals(rr)[:,1:]
    # Cohort indicator, measured heads and area, optional MP and density.
    # Standardization of MP uses exposure only; no outcome leakage.
    x=features(rr,mp_key)
    cohort=np.array([r["cohort"] for r in rr])
    cx=np.column_stack([cohort==v for v in sorted(set(cohort))[1:]])
    sites=np.array([r["site"] for r in rr]);ss=sorted(set(sites))
    w,_,_=design(rows,mp_key,"log")
    actual=totals(rows);mean_age=actual[:,1:].mean(0)
    modelcols={"baseline":[0,1],"density":[0,1,3],"mp":[0,1,2],"joint":[0,1,2,3]}
    result={}
    for name,cols in modelcols.items():
        a=np.column_stack([cx,x[:,cols]])
        p=np.zeros_like(y,dtype=float)
        for s in ss:
            m=sites==s
            for j in range(y.shape[1]):
                p[m,j]=fit_logistic(a[~m],y[~m,j],n[~m],a[m])
        forecast=np.zeros((len(rows),y.shape[1]))
        forecast[pos]=n[:,None]*p
        # Per-seedling Brier loss: aggregated binomial success/failure.
        loss=(y*(1-p)**2+(n[:,None]-y)*p**2)
        se=[loss[sites==s].sum(0)/n[sites==s].sum() for s in ss]
        result[name]={"equal_site_brier":np.mean(se,axis=0).tolist(),
                      "predicted_relative_count_slope":((w@forecast)/mean_age).tolist(),
                      "observed_minus_predicted_relative_slope":((w@(actual[:,1:]-forecast))/mean_age).tolist()}
    return {"age_order":list(AGES[1:]),"observed_relative_count_slope":((w@actual[:,1:])/mean_age).tolist(),
            "models":result,"scope":"held-source-site survival forecast conditional on known initial detections; not full recruitment prediction or causal mediation; no true site intercept for unseen site"}

def run():
    m=table("mating24");d=table("demography24")
    rows,a,_=construct(m,d)
    if (len(rows),sum(r["n"] for r in rows))!=(1276,891):raise ValueError("source panel drift")
    alt,_,_=construct(m,d,site_rule="source_label")
    return {"article_doi":"10.1086/730112","data_doi":"10.13020/b74k-7f48",
            "source_md5":{k:FILES[k][1] for k in ("mating24","demography24")},
            "audit":a,"primary":conditional(rows),
            "normal_flowering_mates":conditional(rows,"mp2",draws=2000),
            "literal_site_label":conditional(alt,draws=2000),
            "held_site_accounting":held_site_accounting(rows),
            "new_strict_h1_effects":0,
            "limits":["same Waananen 2024 natural cohort as #151; not independent replication",
                      "detected seedlings per searched area, not true conspecific density, resource availability or competition",
                      "conditioning on emergence can select/collide on maternal and microsite factors; no causal mediation",
                      "log density and log initial count are equivalent predictors with log area included; do not treat them as independent evidence",
                      "site-label bootstrap is descriptive, 15 labels vs 14 published biological sites unresolved",
                      "no local distance, soil, light, moisture or neighboring vegetation measurement in the two source tables",
                      "no new H1 effect; counts are not reproductive adult recruitment"]}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    # compact log, all model estimates and sensitivities remain in artifact
    compact={}
    for key in ("primary","normal_flowering_mates","literal_site_label"):
        z=r[key]
        compact[key]={**{k:v for k,v in z.items() if k!="models"},"models":{w:{m:{k:v[k] for k in ("estimate","interval","leave_site_range","estimable_draws","requested_columns","absorbed_columns")} for m,v in g.items()} for w,g in z["models"].items()}}
    print(json.dumps({"article_doi":r["article_doi"],"audit":r["audit"],**compact,"held_site_accounting":r["held_site_accounting"]},allow_nan=False))
