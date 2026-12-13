"""Age-specific mating opportunity signal versus conditional demographic thinning.

Waananen 2024 natural focal-circle cohort. Pinned original tables from #150.
Circles are candidate maternal neighborhoods, not genetically assigned families.
No Aster refit, no causal mediation, no unrecorded survival assumed dead.
"""
from __future__ import annotations
import argparse,csv,json,math,re
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import numpy as np
from audit_echinacea_longitudinal_codes import table,FILES

AGES=("spring","fall",1,2,3,4,5,6,7,8)
EXCLUDED={"ness-08-32","randt-10-31","sgc-13-31"} # author's missing-mating-potential exclusions
def groups(rows,key):
    g=defaultdict(list)
    for r in rows:g[key(r)].append(r)
    return g
def num(x):
    if x in ("","NA","NaN","nan"):return None
    x=float(x)
    if not math.isfinite(x):raise ValueError("nonfinite source")
    return x
def integer(x):
    v=num(x)
    if v is None or v<0 or v!=int(v):raise ValueError(("nonnegative integer required",x))
    return int(v)

def construct(mating,demography,site_rule="prefix",hold_reappearance=True):
    if site_rule not in ("prefix","source_label"):raise ValueError("unknown site rule")
    ix={r["focalCd"]:r for r in mating}
    if len(ix)!=len(mating):raise ValueError("duplicate focal-circle predictors")
    dg=groups(demography,lambda r:r["focalCd"])
    flags=Counter()
    flags["mating_rows"]=len(mating);flags["demography_rows"]=len(demography)
    flags["demography_only_circles"]=len(set(dg)-set(ix))
    flags["demography_only_seedlings"]=len({r["slingCd"] for p in set(dg)-set(ix) for r in dg[p]})
    flags["source_author_exclusions_in_predictors"]=len(set(ix)&EXCLUDED)
    flags["source_author_exclusions_in_demography"]=len(set(dg)&EXCLUDED)
    # Check that each observed seedling belongs to only one focal circle and cohort.
    sg=groups(demography,lambda r:r["slingCd"])
    for k,v in sg.items():
        if k in ("","NA") or len({(r["focalCd"],r["slingYr"]) for r in v})!=1:
            raise ValueError("ambiguous seedling identity")
    flags["unique_seedlings_all_source"]=len(sg)
    out=[]
    held=[]
    for p,r in sorted(ix.items()):
        if p in EXCLUDED:continue
        year=int(r["year"])
        prefix=r["site"]
        n=integer(r["slingCt"]);h=integer(r["hdCt.n"])
        mp=num(r["matingPotential1"]);mp2=num(r["matingPotential2"]);rad=num(r["radius"])
        if any(v is None or v<0 for v in (mp,mp2,rad)) or rad<=0:
            raise ValueError("invalid mating potential/area")
        # Search-year label and source mating year may differ by one year.
        # Determine the cohort using the source ID rule from the author code,
        # and audit the relationship to the predictor year, rather than guess.
        parts=p.split("-")
        if len(parts)!=3 or len(parts[1])!=2 or not parts[1].isdigit():
            raise ValueError("invalid source focal identifier")
        cohort=2000+int(parts[1])
        flags["cohort_minus_predictor_year_"+str(cohort-year)]+=1
        if prefix!=parts[0]:flags["site_label_differs_from_prefix"]+=1
        # Author R code extracts site from focalCd, not from the predictor field.
        if site_rule=="prefix":prefix=parts[0]
        observed=groups(dg.get(p,[]),lambda x:x["slingCd"])
        reason=[]
        if len(observed)!=n:reason.append("initial_count_vs_ID_roster")
        trajectories=[]
        for k,v in observed.items():
            if any(int(x["slingYr"])!=cohort for x in v):raise ValueError("cohort mismatch")
            a={}
            for q in v:
                age=int(q["year"])-cohort
                if age<0:raise ValueError("record precedes initial detection")
                state=integer(q["newLD"])
                if state not in (0,1):raise ValueError("invalid adjudicated state")
                if age in a:reason.append("duplicate_seedling_age")
                a[age]=state
            if not all(age in a for age in range(9)):
                reason.append("missing_age_0_to_8");continue
            path=[1]+[a[age] for age in range(9)]
            if any(b>aa for aa,b in zip(path,path[1:])):
                flags["reappearing_seedlings_0_to_8"]+=1
                if hold_reappearance:reason.append("nonmonotone_author_state")
            trajectories.append(path)
        if reason:
            for k in set(reason):flags["held_"+k]+=1
            held.append({"n_initial_declared":n,"n_IDs":len(observed),"reasons":sorted(set(reason))})
            continue
        # Zero initial circles are true zero only if the source roster agrees.
        y=np.array(trajectories,int).reshape((-1,len(AGES)))
        if len(y)!=n:raise ValueError("complete circle roster inconsistency")
        out.append({"site":prefix,"cohort":cohort,"mp":mp,"mp2":mp2,"heads":h,
                    "radius":rad,"n":n,"histories":y})
    flags["held_circles"]=len(held)
    flags["held_initial_declared"]=sum(r["n_initial_declared"] for r in held)
    flags["complete_circles"]=len(out)
    flags["complete_seedlings"]=sum(r["n"] for r in out)
    flags["complete_zero_circles"]=sum(r["n"]==0 for r in out)
    flags["sites"]=len({r["site"] for r in out})
    flags["cohorts"]=len({r["cohort"] for r in out})
    return out,dict(flags),held

def design(rows,feature="mp",transform="log",within_site_cohort=True):
    v=np.array([r[feature] for r in rows])
    if transform=="log":
        positive=v[v>0]
        if not len(positive):raise ValueError("no positive exposure")
        v=np.log1p(v/np.median(positive))
    elif transform!="raw":raise ValueError("unknown transform")
    v=(v-v.mean())/v.std()
    stratum=[(r["site"],r["cohort"]) for r in rows]
    if not within_site_cohort:raise ValueError("primary block definition fixed")
    # Frisch-Waugh-Lovell residual: site×cohort fixed intercepts, normal
    # maternal head count and search area. Treat those as covariates, not
    # offsets with assumed linear density or known seed input.
    cov=np.array([[math.log1p(r["heads"]),2*math.log(r["radius"])] for r in rows])
    strata=groups(list(range(len(rows))),lambda i:stratum[i])
    z=v.copy()
    for ids in strata.values():
        z[ids]-=z[ids].mean()
        cov[ids]-=cov[ids].mean(0)
    z-=cov@np.linalg.lstsq(cov,z,rcond=None)[0]
    den=z@z
    if den<=1e-12:raise ValueError("no within-block exposure variation")
    return z/den, list(strata.values()),{"exposure":feature,"transform":transform,
        "blocks":len(strata),"within_covariate_adjusted_exposure_ss":float(den)}

def totals(rows):
    return np.stack([r["histories"].sum(0) for r in rows])
def beta(weights,y):
    return weights@y

def age_statistics(rows,feature="mp",transform="log",draws=10000,seed=20261213):
    w,blocks,info=design(rows,feature,transform)
    y=totals(rows)
    obs=beta(w,y)
    n=len(rows);means=y.mean(0)
    if np.any(means<=0):raise ValueError("empty age panel")
    rng=np.random.default_rng(seed)
    # Null 1: within site×cohort, randomly reassign whole observed trajectories
    # among initial seedlings. Keep each circle's initial seedling number and
    # each block's full age totals. Breaks shared-circle survival clustering.
    sim=np.zeros((draws,len(AGES)))
    analytic=np.zeros(len(AGES))
    for ids in blocks:
        h=np.concatenate([rows[i]["histories"] for i in ids],axis=0)
        a=np.repeat(w[ids],[rows[i]["n"] for i in ids])
        if not len(a):continue
        analytic+=a.sum()*h.mean(0)
        # Preserve temporal histories; batch permutation to bound memory.
        for b in range(0,draws,250):
            q=min(250,draws-b)
            p=np.argsort(rng.random((q,len(h))),axis=1)
            sim[b:b+q]+=np.einsum("j,bjk->bk",a,h[p])
    # Null 2: exchange entire focal-circle count trajectories only among
    # equal initial n in the same site×cohort. Keeps within-circle covariance,
    # restricts inference to exchangeable circles with different histories.
    sim2=np.zeros_like(sim);analytic2=np.zeros(len(AGES))
    g2=defaultdict(list)
    for ids in blocks:
        for i in ids:g2[(rows[i]["site"],rows[i]["cohort"],rows[i]["n"])].append(i)
    movable=0;informative=0
    for ids in g2.values():
        a=w[ids];h=y[ids]
        analytic2+=a.sum()*h.mean(0)
        if len(ids)>1 and np.any(np.ptp(h,axis=0)>0):
            movable+=len(ids);informative+=1
        if len(ids)==1 or not np.any(np.ptp(h,axis=0)>0):
            sim2+=a@h
            continue
        for b in range(0,draws,250):
            q=min(250,draws-b)
            p=np.argsort(rng.random((q,len(ids))),axis=1)
            sim2[b:b+q]+=np.einsum("j,bjk->bk",a,h[p])
    def null_summary(z,expected):
        sd=z.std(0)
        live=sd>1e-10
        zz=np.zeros_like(z);actual=np.zeros(len(obs))
        zz[:,live]=(z[:,live]-expected[live])/sd[live]
        actual[live]=(obs[live]-expected[live])/sd[live]
        maxz=np.max(abs(zz[:,live]),axis=1) if live.any() else np.zeros(draws)
        out={}
        for j,age in enumerate(AGES):
            out[str(age)]={"expected_beta":float(expected[j]),
               "central_95":np.quantile(z[:,j],[.025,.975]).tolist(),
               "relative_expected_beta":float(expected[j]/means[j]),
               "two_sided_randomization_p":float((1+np.sum(abs(z[:,j]-expected[j])>=abs(obs[j]-expected[j])-1e-12))/(draws+1)) if live[j] else None,
               "max_age_adjusted_p":float((1+np.sum(maxz>=abs(actual[j])-1e-12))/(draws+1)) if live[j] else None}
        return out
    # Resample complete sites, preserving cohort/circle dependence. Refit
    # exposure standardization and nuisance residualization every draw.
    # This is descriptive cluster bootstrap with only 14 sites.
    sitegroups=list(groups(list(range(n)),lambda i:rows[i]["site"]).values())
    boot=[]
    for _ in range(2000):
        chosen=rng.integers(len(sitegroups),size=len(sitegroups))
        rr=[rows[i] for j in chosen for i in sitegroups[j]]
        try:
            a,_,_=design(rr,feature,transform)
            q=totals(rr)
            if np.all(q.mean(0)>0):boot.append((a@q)/q.mean(0))
        except (ValueError,np.linalg.LinAlgError):continue
    boot=np.array(boot)
    table={}
    for j,age in enumerate(AGES):
        table[str(age)]={"survivors":int(y[:,j].sum()),"fraction_of_initial":float(y[:,j].sum()/y[:,0].sum()),
           "circles_with_any":int((y[:,j]>0).sum()),"mean_count":float(means[j]),
           "beta_count_per_sd":float(obs[j]),"relative_beta":float(obs[j]/means[j]),
           "relative_beta_site_bootstrap":np.quantile(boot[:,j],[.025,.975]).tolist() if len(boot) else None}
    return {"design":info,"ages":table,"seedling_history_null":null_summary(sim,analytic),
            "circle_history_null":null_summary(sim2,analytic2),
            "circle_null_informative_groups":informative,"circle_null_movable_circles":movable,
            "draws":draws,"site_bootstrap_estimable":len(boot),
            "scope":"descriptive adjusted linear count slope, not a rate ratio; randomization conditional on observed age trajectories, not randomized exposure or causal test"}

def run():
    m=table("mating24");d=table("demography24")
    if len(m)!=1278 or len(d)!=11321:raise ValueError("source roster drift")
    rows,audit,held=construct(m,d,site_rule="prefix")
    label_rows,label_audit,_=construct(m,d,site_rule="source_label")
    full_rows,full_audit,_=construct(m,d,site_rule="prefix",hold_reappearance=False)
    if len(rows)<1000 or len({r["site"] for r in rows})<10:raise ValueError(("insufficient complete roster",audit))
    primary=age_statistics(rows)
    alt=age_statistics(rows,"mp2","log",draws=5000,seed=20261214)
    raw=age_statistics(rows,"mp","raw",draws=5000,seed=20261215)
    label=age_statistics(label_rows,draws=5000,seed=20261216)
    full=age_statistics(full_rows,draws=5000,seed=20261217)
    return {"article_doi":"10.1086/730112","data_doi":"10.13020/b74k-7f48",
         "source_md5":{k:FILES[k][1] for k in ("mating24","demography24","code24","readme24")},
         "audit":audit,"held_circle_details_without_identifiers":held,
         "primary":primary,"normally_flowering_mates_sensitivity":alt,"raw_mating_potential_sensitivity":raw,
         "source_site_label_sensitivity":{"audit":label_audit,"analysis":label},
         "all_observed_states_sensitivity":{"audit":full_audit,"analysis":full},
         "new_strict_h1_effects":0,
         "limits":["initial spring detections near focal plants, not genetically verified progeny; no seed-production denominator",
                   "primary complete-circle analysis holds missing or nonmonotone histories rather than assuming death; source author adjudicated newLD; alternate panel retains two reappearing recorded histories without correcting them or interpreting them as absorbing-state survival",
                   "primary site ID derived from focalCd as in author R code; literal predictor site labels differ on 55 rows and are a sensitivity",
                   "site/cohort fixed effects and search radius/head covariates do not identify a causal effect",
                   "permutation of complete trajectories tests conditional exchangeability, not a measured mortality mechanism; seedling null breaks within-circle dependence, circle null has restricted support",
                   "relative count slope is not a log risk ratio; absolute slope naturally shrinks when counts fall",
                   "this is a natural-cohort programme distinct from 2005 common garden, not a new independent reproduction of the published result",
                   "no strict seasonal H1 admission or Aster refit"]}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,allow_nan=False))
