"""Join the overlapping Richardson and Waananen natural-cohort records.
Use source maternal-distance order (no inferred unit transformation).
lwd is not certified as pre-outcome; no baseline density claim from that field.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from analyze_echinacea_recruitment_thinning import construct,AGES
from analyze_echinacea_density_boundary import within_model,features,grouped
from audit_echinacea_longitudinal_codes import table
from probe_richardson2024_density import fetch,URL,DOI
MD5="f2d7ac23dc459e0ceabbbbec4c90bb58"
def source():
    meta=json.loads(fetch(URL))
    if meta["doi"].lower()!=DOI or "juvenile survival" not in meta["title"].lower():raise ValueError("source identity")
    f=[r for r in meta["files"] if r["id"]==41774313 and r["name"]=="data.csv"]
    if len(f)!=1:raise ValueError("file identity")
    f=f[0];b=fetch(f.get("downloadUrl") or f["download_url"])
    if hashlib.md5(b).hexdigest()!=MD5 or len(b)!=547707:raise ValueError("source hash")
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")))
def group(rows,key):
    z=defaultdict(list)
    for r in rows:z[key(r)].append(r)
    return z
def states(rows,cohort):
    a={}
    for r in rows:
        if int(r["slingYr"])!=cohort:return None
        age=int(r["year"])-cohort
        v=float(r["newLD"])
        if age<0 or age in a or v not in (0,1):return None
        a[age]=int(v)
    return a
def join(m,d,c):
    # Construct exactly the #151 primary roster with per-circle identifiers
    # retained locally (none emitted). Source matching is by identifier, not geography.
    cg=group(c,lambda r:r["slingCd"])
    dg=group(d,lambda r:r["slingCd"])
    focal=group(d,lambda r:r["focalCd"])
    a=Counter(w_source_seedlings=len(dg),r_source_seedlings=len(cg),common_ids=len(set(dg)&set(cg)),
              w_only=len(set(dg)-set(cg)),r_only=len(set(cg)-set(dg)))
    for k in set(dg)&set(cg):
        w={int(r["year"]):r["newLD"] for r in dg[k]}
        r={int(t["year"]):t["newLD"] for t in cg[k]}
        years=set(w)&set(r)
        a["overlap_seedling_years"]+=len(years)
        a["overlap_state_disagreements"]+=sum(float(w[y])!=float(r[y]) for y in years)
    accepted=[]; partial=[]
    for mrow in m:
        p=mrow["focalCd"]
        # Reuse complete-case gate on this focal circle.
        rr,_,_=construct([mrow],focal.get(p,[]))
        if not rr or rr[0]["n"]==0:continue
        row=rr[0];cohort=row["cohort"]
        a["strict_occupied_circles"]+=1
        rows=[]
        for sid,g in group(focal[p],lambda t:t["slingCd"]).items():
            a["strict_seedlings"]+=1
            if sid not in cg:
                a["strict_missing_companion_id"]+=1;continue
            h=cg[sid]
            x=states(g,cohort);y=states(h,cohort)
            if x is None or y is None:
                a["held_invalid_state_or_cohort"]+=1;continue
            if any(k not in y for k in range(9)):
                a["held_incomplete_companion_ages"]+=1;continue
            if any(x[k]!=y[k] for k in range(9)):
                a["held_disagreeing_state"]+=1;continue
            dist={float(t["distMat1"]) for t in h}
            if len(dist)!=1 or not all(np.isfinite(v) and v>=0 for v in dist):
                a["held_nonconstant_or_invalid_distance"]+=1;continue
            lwd={float(t["lwd"]) for t in h}
            a["matched_lwd_constant" if len(lwd)==1 else "matched_lwd_varies"]+=1
            rows.append({**{k:row[k] for k in ("site","cohort","mp","mp2","heads","radius","n")},
                         "circle":p,"distance":next(iter(dist)),"y":[x[k] for k in range(9)]})
        partial.extend(rows)
        if len(rows)==row["n"]:
            accepted.extend(rows);a["fully_matched_circles"]+=1
        else:a["incomplete_circles_held_primary"]+=1
    a["primary_matched_seedlings"]=len(accepted);a["partial_matched_seedlings"]=len(partial)
    return accepted,partial,dict(a)

def panel(rows,draws=3000):
    # One rank-standardized distance per seedling; same scale for all ages.
    # Larger values reflect larger source distances; do not presume centimetres
    # or raw-vs-transformed scale. Rank ties are retained.
    if len(rows)<50:raise ValueError("too few verified common seedlings")
    dist=np.array([r["distance"] for r in rows])
    z=rankdata(dist,method="average")
    z=(z-z.mean())/z.std()
    x=np.column_stack([features(rows),z])
    y=np.array([r["y"] for r in rows],float)
    n=np.ones(len(rows))
    site=grouped(rows,lambda r:(r["site"],r["cohort"]))
    # Independent circle strata within a source site. Bootstrap source labels
    # rather than treating all siblings as separate clusters.
    circle=grouped(rows,lambda r:(r["site"],r["circle"]))
    f={
        "mp_density":within_model(x,y,n,site,[0,1,2,3],True,draws),
        "mp_density_distance":within_model(x,y,n,site,[0,1,2,3,4],True,draws),
        "distance_within_circle":within_model(x,y,n,circle,[4],True,draws),
        "distance_on_mp_density":within_model(x,z[:,None],n,site,[0,1,2,3],True,draws),
    }
    return {"n_seedlings":len(rows),"n_circles":len({r["circle"] for r in rows}),
            "n_source_labels":len({r["site"] for r in rows}),
            "n_within_circle_distance_informative":int(sum(len(ids)>1 and np.ptp(z[ids])>0 for ids in circle.values())),
            "distance_source_range":[float(dist.min()),float(dist.max())],
            "distance_source_quantiles":np.quantile(dist,[.1,.5,.9]).tolist(),
            "distance_scale":"standardized within-panel rank of source distMat1",
            "survivors":y.sum(0).astype(int).tolist(),"age_order":list(AGES[1:]),"models":f}
def run():
    m=table("mating24");d=table("demography24");c=source()
    if (len(m),len(d),len(c))!=(1278,11321,10950):raise ValueError("source roster changed")
    a,b,receipt=join(m,d,c)
    return {"article_doi":"10.1002/ecy.4331","source_md5":MD5,"join_audit":receipt,
            "complete_circles":panel(a),
            "all_exact_matched_seedlings":panel(b,draws=1500),
            "scope":["Overlapping natural-cohort source, not independent replication.",
              "Match exact IDs, cohort, and all age-zero-to-eight records. Primary holds any circle with an unverified member.",
              "distMat1 treated as ordered source maternal-distance value; no new coordinate recovery or inferred units.",
              "Within-circle linear probability association controls shared circle conditions, not individual microsite or causal distance effect.",
              "lwd not used as pre-outcome predictor because source publication averages density over survived years; no reconstruction of initial 12-cm density.",
              "Comparing coefficients with and without distance is conditional association, not causal mediation.",
              "No independent replication or strict H1 effect."],"new_strict_h1_effects":0}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,allow_nan=False))
