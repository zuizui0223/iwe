"""Barbot et al. 2026: visit quantity, within-plant movement, assigned selfing.

The independently manipulated unit is a ten-plant session. All paternities
are conditional on germination and successful assignment. Observer sequences
are used only if the published one-observer-per-bee mapping is compatible
with the data; they are not direct pollen deposition measurements.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from statistics import mean
import numpy as np
from probe_barbot2026_sources import source, table, FILES

MISSING={"NA","NaN","nan","","None"}
def number(x):
    if x in MISSING: return None
    v=float(x)
    if not math.isfinite(v): return None
    return v

def ratio(a,b):
    return a/b if b else None

def group(rows,key):
    out=defaultdict(list)
    for r in rows:out[key(r)].append(r)
    return out

def load(root=None):
    return [table(source(k,root))[1] for k in list(FILES)[:3]]

def join(ind,pat,obs):
    ix={r["ID_full"]:r for r in ind}
    if len(ind)!=160 or len(ix)!=160:raise ValueError("individual roster changed")
    sess=group(ind,lambda r:r["session"])
    if len(sess)!=16 or any(len(v)!=10 or len({r["poll_treat"] for r in v})!=1 for v in sess.values()):
        raise ValueError("session assignment mismatch")
    dose={s:int(v[0]["poll_treat"]) for s,v in sess.items()}
    if Counter(dose.values())!=Counter({1:6,2:6,4:4}):raise ValueError("unexpected abundance treatment roster")
    if len(pat)!=1099 or len({r["offspring_id"] for r in pat})!=len(pat):
        raise ValueError("assigned offspring roster changed")
    p=defaultdict(lambda:[0,0])
    for r in pat:
        a,b=r["known_id"],r["candidate_id"]
        if a not in ix or b not in ix or ix[a]["session"]!=ix[b]["session"]:
            raise ValueError("unresolved mother/father identity")
        p[a][0]+=1
        p[a][1]+=a==b
    selected=[r for r in obs if r["session"] in sess]
    if any(r["ID_full"] not in ix or ix[r["ID_full"]]["session"]!=r["session"] for r in selected):
        raise ValueError("observed plant not in assigned session")
    event=group(selected,lambda r:r["session"])
    incoming=defaultdict(lambda:[0,0])
    audit={}
    for s in sorted(sess):
        g=group(event[s],lambda r:r["people"])
        bad=[]
        if len(g)!=dose[s] or any(k in MISSING for k in g):
            bad.append("observer_count_not_equal_to_bee_dose")
        ties=0;overlap=0;times_missing=0;local=defaultdict(lambda:[0,0])
        for person,v in g.items():
            ts=[number(r["time"]) for r in v]
            if any(t is None for t in ts):
                times_missing+=1;continue
            vv=sorted(v,key=lambda r:float(r["time"]))
            ties+=len(vv)-len({float(r["time"]) for r in vv})
            for a,b in zip(vv,vv[1:]):
                if number(a["duration"]) is not None and float(a["time"])+float(a["duration"])>float(b["time"])+1e-6:
                    overlap+=1
                local[b["ID_full"]][0]+=1
                local[b["ID_full"]][1]+=a["ID_full"]==b["ID_full"]
        if ties:bad.append("tied_visit_starts")
        if times_missing:bad.append("missing_start_time")
        # Overlap is reported, not automatically reconciled. If overlap
        # occurs, chronological ordering is not a certified single-bee path.
        if overlap:bad.append("overlapping_observer_visits")
        if not bad:
            incoming.update(local)
        audit[s]={"dose":dose[s],"observers":len(g),"events":len(event[s]),
                  "ties":ties,"overlaps":overlap,"eligible":not bad,"holds":bad,
                  "all_successive_events":sum(a[0] for a in local.values()),
                  "same_plant_successive_events":sum(a[1] for a in local.values())}
    rows=[];count=Counter(r["ID_full"] for r in selected)
    mismatch=Counter()
    for k,r in ix.items():
        n,selfed=p[k]
        v=number(r["nb_visit"])
        d=number(r["nb_dist_vis"])
        h=number(r["nb_flo"])
        # author script explicitly sets NA counts to 0 when no visit.
        v=0. if v is None else v
        d=0. if d is None else d
        if v<0 or d<0 or d>v or h is None or h<=0:raise ValueError(("invalid source exposure",k))
        if n!=number(r["nGenot"]):mismatch["paternity_n_vs_ID_nGenot"]+=1
        if n and selfed!=number(r["SR_self"]):mismatch["self_count_vs_ID_SR_self"]+=1
        if count[k]!=v:mismatch["raw_event_count_vs_ID_nb_visit"]+=1
        a,b=incoming[k]
        s=r["session"]
        rows.append({"id":k,"session":s,"dose":dose[s],"n":n,"self":selfed,
            "self_fraction":ratio(selfed,n),"visits":v,"distinct":d,"flowers":h,
            "raw_events":count[k],"n_incoming":a,"n_same_incoming":b,
            "same_share":ratio(b,a) if audit[s]["eligible"] else None,
            "repeat_share":1-d/v if v>0 else None,
            "seeds_est":number(r["nbGr_SR_sum"]),"sown":number(r["seed_semis_sum"]),
            "germinated":number(r["seed_germ_sum"])})
    return rows,{"n_raw_observations":len(obs),"n_observations_matched_sessions":len(selected),
                 "excluded_sessions":sorted({r["session"] for r in obs}-set(sess)),
                 "sessions":audit,"source_count_discrepancies":dict(mismatch)}

def summarise(rows):
    out=[]
    for s,r in sorted(group(rows,lambda x:x["session"]).items()):
        n=sum(x["n"] for x in r); y=sum(x["self"] for x in r)
        n_in=sum(x["n_incoming"] for x in r);same=sum(x["n_same_incoming"] for x in r)
        obs=[x for x in r if x["n"]]
        # Ratio of assigned germinated offspring, not mature seed selfing.
        d={"session":s,"dose":r[0]["dose"],"plants":len(r),"paternity_mothers":len(obs),
           "n_assigned":n,"n_self_assigned":y,"assigned_self_fraction":ratio(y,n),
           "equal_mother_self_fraction":mean(x["self_fraction"] for x in obs) if obs else None,
           "mean_visits":mean(x["visits"] for x in r),"mean_distinct":mean(x["distinct"] for x in r),
           "same_plant_transition_share":ratio(same,n_in),
           "n_incoming":n_in,"same_incoming":same}
        for k in ("seeds_est","sown","germinated"):
            values=[x[k] for x in r if x[k] is not None]
            d["sum_"+k]=sum(values);d["n_observed_"+k]=len(values)
        d["germination_subsample_ratio"]=ratio(d["sum_germinated"],d["sum_sown"])
        out.append(d)
    return out

def dose_summary(sessions):
    out={}
    for dose,r in sorted(group(sessions,lambda x:x["dose"]).items()):
        out[str(dose)]={"n_sessions":len(r),"assigned_total":sum(x["n_assigned"] for x in r),
            "assigned_self_total":sum(x["n_self_assigned"] for x in r)}
        for k in ("assigned_self_fraction","equal_mother_self_fraction","mean_visits","mean_distinct",
                  "same_plant_transition_share","sum_seeds_est","germination_subsample_ratio"):
            a=[x[k] for x in r if x[k] is not None]
            out[str(dose)][k]=mean(a) if a else None
            out[str(dose)][k+"_n"]=len(a)
    return out

def dose_boot(sessions,draws=20000):
    """Independent-session percentile intervals, not design-exact randomization."""
    a=[x for x in sessions if x["dose"]==1];b=[x for x in sessions if x["dose"]==4]
    rng=np.random.default_rng(20261211)
    out={}
    for k in ("assigned_self_fraction","equal_mother_self_fraction","mean_visits","same_plant_transition_share",
              "sum_seeds_est","germination_subsample_ratio"):
        x=np.array([r[k] for r in a if r[k] is not None]);y=np.array([r[k] for r in b if r[k] is not None])
        if min(len(x),len(y))<2:
            out[k]={"status":"insufficient_sessions","low_n":len(x),"high_n":len(y)};continue
        z=x[rng.integers(0,len(x),(draws,len(x)))].mean(1)-y[rng.integers(0,len(y),(draws,len(y)))].mean(1)
        out[k]={"low_minus_high":float(x.mean()-y.mean()),"interval":np.quantile(z,[.025,.975]).tolist(),
                "low_n":len(x),"high_n":len(y)}
    return out

def feat(r,k):
    return math.log1p(r[k]) if k in ("visits","flowers") else r[k]

def within(rows,features,draws=20000):
    """Equal-mother within-session associations, resample whole sessions."""
    r=[x for x in rows if x["n"]>0 and all(x[k] is not None for k in features)]
    g=group(r,lambda x:x["session"]); ids=sorted(g)
    if len(ids)<4:return {"status":"too_few_sessions","n":len(r),"sessions":len(ids)}
    xx=[];xy=[]
    for s in ids:
        v=g[s]
        a=np.array([[feat(x,k) for k in features] for x in v]);y=np.array([x["self_fraction"] for x in v])
        a=a-a.mean(axis=0);y=y-y.mean()
        xx.append(a.T@a);xy.append(a.T@y)
    xx=np.array(xx);xy=np.array(xy)
    def solve(x,y):
        return np.linalg.solve(x,y) if np.linalg.matrix_rank(x)==len(y) else None
    b=solve(xx.sum(0),xy.sum(0))
    if b is None:return {"status":"rank_deficient","n":len(r),"sessions":len(ids)}
    rng=np.random.default_rng(20261211)
    boot=[]
    for c in rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=draws):
        z=solve(np.einsum("i,ijk->jk",c,xx),np.einsum("i,ij->j",c,xy))
        if z is not None:boot.append(z)
    loo=[solve(xx.sum(0)-xx[i],xy.sum(0)-xy[i]) for i in range(len(ids))]
    loo=[z for z in loo if z is not None]
    return {"status":"estimated","n":len(r),"assigned":sum(x["n"] for x in r),
            "sessions":len(ids),"features":features,"coefficients":b.tolist(),
            "interval":np.quantile(boot,[.025,.975],axis=0).T.tolist(),
            "estimable_draws":len(boot),"leave_one_session_range":np.stack([np.min(loo,0),np.max(loo,0)],axis=1).tolist() if loo else None}


def block_sensitivity(sessions):
    """Outcome-aware restriction using the printed session-prefix blocks.
    No randomization test or population-level block CI with only two blocks.
    """
    blocks=group(sessions,lambda r:r["session"].split(".")[0])
    def contrast(a,b,key):
        return mean(r[key] for r in a)-mean(r[key] for r in b)
    paired=[]
    for block,r in sorted(blocks.items()):
        a=[x for x in r if x["dose"]==1];b=[x for x in r if x["dose"]==4]
        if a and b:
            paired.append({"block_prefix":block,"n_low":len(a),"n_high":len(b),
                "assigned_fraction_difference":contrast(a,b,"assigned_self_fraction"),
                "equal_mother_fraction_difference":contrast(a,b,"equal_mother_self_fraction")})
    a=[x for x in sessions if x["dose"]==1];b=[x for x in sessions if x["dose"]==4]
    loo=[contrast([x for x in a if x is not v],[x for x in b if x is not v],"assigned_self_fraction") for v in a+b]
    return {"paired_prefix_blocks":paired,
            "equal_block_assigned_fraction_difference":mean(r["assigned_fraction_difference"] for r in paired) if paired else None,
            "leave_one_session_range":[min(loo),max(loo)],
            "scope":"Two shared session-prefix blocks; sensitivity to treatment imbalance, not an independently replicated abundance effect or a block-level interval."}

def mimic_summary():
    # Karron et al. 2009, primary published means, not individual raw data.
    s=[.21,.42,.57,.78]
    return {"doi":"10.1093/aob/mcp030","mean_selfing_by_probe":s,
            "mean_last_minus_first":s[-1]-s[0],
            "equal_flower_seed_weighting_examples":{"one":s[0],"two":mean(s[:2]),"three":mean(s[:3]),"four":mean(s)},
            "scope":"30 displays in six bee bouts, 25 assigned offspring per fruit; arithmetic equal-weight probe scenarios, not realized whole-plant seed shares, independent of Barbot"}

def run(root=None,draws=20000):
    rows,audit=join(*load(root));sess=summarise(rows)
    common=[r for r in rows if r["n"] and r["same_share"] is not None and r["repeat_share"] is not None]
    base=[r for r in rows if r["n"] and r["repeat_share"] is not None]
    return {"doi":"10.1371/journal.pbio.3003579","source_doi":"10.5281/zenodo.21628183","md5":FILES,
            "n_plants":len(rows),"n_sessions":len(sess),"n_paternity_mothers":sum(x["n"]>0 for x in rows),
            "n_assigned":sum(x["n"] for x in rows),"n_self_assigned":sum(x["self"] for x in rows),
            "audit":audit,"session_summaries":sess,"dose_equal_session_means":dose_summary(sess),
            "dose_low_minus_high":dose_boot(sess,draws),
            "block_sensitivity":block_sensitivity(sess),
            "within_session":{"all_quantity":within(rows,["flowers","visits"],draws),
                              "repeat_common_quantity":within(base,["flowers","visits"],draws),
                              "repeat_common_plus_repeat":within(base,["flowers","visits","repeat_share"],draws),
                              "geometry_common_quantity":within(common,["flowers","visits"],draws),
                              "geometry_common_plus_same":within(common,["flowers","visits","same_share"],draws),
                              "geometry_common_both":within(common,["flowers","visits","same_share","repeat_share"],draws)},
            "independent_mimulus_probe_summary":mimic_summary(),
            "limits":["one bee species, not a test of pollinator taxonomic composition",
                "paternity conditional on germination and successful assignment; not primary or mature-seed selfing",
                "observer identity per bee based on experimental protocol and data gate, not direct pollen transfer",
                "session-level assignment, observational within-session behavior; no causal mediator inference",
                "repeat share from total visits minus distinct flowers is not geitonogamy",
                "no strict H1 effect or new independent replication within each source programme"],
            "new_strict_h1_effects":0}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();v=run(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
    print(json.dumps(v,allow_nan=False))
