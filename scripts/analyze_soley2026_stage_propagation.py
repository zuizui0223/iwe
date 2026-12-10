"""Paired plot/species responses of seed counts and observed germinants.

The source seed-count denominator is not certified: 10 heads have G>S.
Use outcome count contrasts, not binomial germination rates or mediation.
No new H1 effect and no claim of independently tracked field recruitment.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen

COMMIT="e345e3b10eda7dfd0556d77dd71e805a128d3d62"
ROOT="https://raw.githubusercontent.com/NathanSoley/Pollinators-maintain-diversity/"+COMMIT+"/"
FILES={"SoleyWilsey_pollinatorsMaintain1.csv":"698d1a482ace61acaeec0c982267113b82b57e79",
       "SoleyWilsey_pollinatorsMaintain2.csv":"5e17cf08e50dcfe8e673c78ad531c0f09abe7b85"}
SPECIES=("HelGros","HelHel","HelPau","RatPin","RudHir","SymLae","SymNov","VerStr")
ARMS=("Control","Excluded")
METRICS=("cs","es","cg","eg")
# The source HelPau and community Helirig nomenclature has not been checked
# against a taxonomy crosswalk. Hold it rather than guess a species identity.
HIT_COLUMNS={"HelGros":"Heligross","HelHel":"Heliophel","RatPin":"Ratpinn",
             "RudHir":"Rudbhirt","SymLae":"Symphlae","SymNov":"Symphnov","VerStr":"Verbstrict"}


def source(name, root=None):
    if root:
        raw=(root/name).read_bytes()
    else:
        with urlopen(Request(ROOT+name,headers={"User-Agent":"IWE source replay"}),timeout=45) as r:
            raw=r.read(2_000_001)
    blob=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if blob!=FILES[name]:
        raise ValueError(("source blob mismatch",name,blob))
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def pair_heads(rows):
    groups=defaultdict(lambda:defaultdict(list))
    bad_rows=0
    for r in rows:
        p,s,t=int(r["Plot"]),r["Sp"],r["Treat"]
        if s not in SPECIES or t not in ARMS:
            raise ValueError("unexpected source species/treatment")
        n,g=int(r["Seed_count"]),int(r["Germinants_total"])
        if min(n,g)<0:
            raise ValueError("negative count")
        bad_rows+=g>n
        groups[p,s][t].append((n,g))
    pairs=[]
    for (p,s),v in groups.items():
        c,e=v.get("Control",[]),v.get("Excluded",[])
        if len(c)!=len(e) or not c:
            raise ValueError("unmatched plot/species source heads")
        if len(c)>1 and s!="VerStr":
            raise ValueError("unexpected repeated plot/species")
        pairs.append({"plot":p,"sp":s,"heads":len(c),
                      "cs":mean(x[0] for x in c),"es":mean(x[0] for x in e),
                      "cg":mean(x[1] for x in c),"eg":mean(x[1] for x in e),
                      "bad":any(g>n for n,g in c+e)})
    return pairs,bad_rows


def ratios(totals):
    cs,es,cg,eg=totals
    sr=es/cs if cs>0 else None
    gr=eg/cg if cg>0 else None
    # A zero numerator (no germinants in the exclusion arm) is legitimate.
    # A zero denominator or undefined seed contrast cannot be ratio-normalized.
    rr=gr/sr if sr is not None and sr>0 and gr is not None else None
    return {"seed_rr":sr,"germ_rr":gr,"germ_over_seed_rr":rr}


def stats(pairs,head_weighted=False):
    totals=[sum(r[k]*(r["heads"] if head_weighted else 1) for r in pairs) for k in METRICS]
    return {"n_plot_species":len(pairs),"n_plots":len({r["plot"] for r in pairs}),
            "totals":totals,**ratios(totals)}


class RNG:
    """Explicit deterministic LCG matching the independently computed JS receipt."""
    def __init__(self,seed=20261211):
        self.state=seed
    def index(self,n):
        self.state=(1664525*self.state+1013904223)&0xffffffff
        return self.state*n//4294967296


def interval(values,n):
    v=sorted(x for x in values if x is not None and math.isfinite(x))
    return {"q025_q975":[v[int((len(v)-1)*.025)],v[int((len(v)-1)*.975)]] if v else None,
            "estimable_draws":len(v),"draws":n}


def bootstrap(pairs,plot_ids,rng,n=20000):
    # Sum one complete plot's species cell means for every sampled block.
    blocks=[[sum(r[k] for r in pairs if r["plot"]==p) for k in METRICS] for p in plot_ids]
    out=defaultdict(list)
    for _ in range(n):
        t=[0.,0.,0.,0.]
        for _ in blocks:
            b=blocks[rng.index(len(blocks))]
            for j in range(4):
                t[j]+=b[j]
        for k,v in ratios(t).items():
            out[k].append(v)
    return {k:interval(v,n) for k,v in out.items()}


def geometric_species(summaries):
    return {k:math.exp(mean(math.log(r[k]) for r in summaries.values()))
            if all(r[k] is not None and r[k]>0 for r in summaries.values()) else None
            for k in ("seed_rr","germ_rr","germ_over_seed_rr")}


def community(rows,pairs,rng,n=20000):
    groups=defaultdict(dict)
    for r in rows:
        p=int(r["Plot"])
        if r["Treat"] in groups[p]:
            raise ValueError("duplicate community plot/treatment")
        groups[p][r["Treat"]]=r
    if len(groups)!=54 or any(set(v)!={"Control","Excluded","Augmented"} for v in groups.values()):
        raise ValueError("community roster drift")
    for v in groups.values():
        if len({(r["pGrass"],r["Rep"]) for r in v.values()})!=1:
            raise ValueError("inconsistent whole-plot design")
    subset=[v for v in groups.values() if float(v["Control"]["pGrass"])<100]
    richness={}
    for metric in ("Spoint25","SAforbs","S_sub","SAforbs_sub","Tforbs"):
        c=[float(v["Control"][metric]) for v in subset]
        e=[float(v["Excluded"][metric]) for v in subset]
        d=[y-x for x,y in zip(c,e)]
        boot=[sum(d[rng.index(len(d))] for _ in d)/len(d) for _ in range(n)]
        richness[metric]={"n_plots":len(d),"control_mean":mean(c),"excluded_mean":mean(e),
                         "difference":mean(d),"ratio":mean(e)/mean(c),"bootstrap_difference":interval(boot,n)}
    # Distinct endpoint: quadrat point-intercept presence, not tracked descendants.
    matched=[]
    for r in pairs:
        if r["sp"] not in HIT_COLUMNS:
            continue
        v=groups[r["plot"]];col=HIT_COLUMNS[r["sp"]]
        matched.append((r["sp"],float(v["Control"][col])>0,float(v["Excluded"][col])>0))
    return {"n_original_plots":len(groups),"n_non_all_grass_plots":len(subset),"richness":richness,
            "later_quadrat_presence_same_plot_species":{"n":len(matched),
                 "control_present":sum(c for _,c,e in matched),"excluded_present":sum(e for _,c,e in matched),
                 "by_species":{s:{"n":sum(x==s for x,c,e in matched),
                                  "control":sum(x==s and c for x,c,e in matched),
                                  "excluded":sum(x==s and e for x,c,e in matched)} for s in HIT_COLUMNS},
                 "scope":"post-treatment selected samples; HelPau held for taxonomy; no parent-offspring linkage, survival or persistence estimate"}}


def analyze(seed,comm,n=20000):
    pairs,bad=pair_heads(seed)
    if (len(seed),len(pairs),len({r["plot"] for r in pairs}),bad)!=(226,107,36,10):
        raise ValueError("pinned seed source roster drift")
    rng=RNG()
    summaries={}
    for s in SPECIES:
        r=[v for v in pairs if v["sp"]==s]
        a=stats(r)
        ids=[v["plot"] for v in r]
        a["bootstrap"]=bootstrap(r,ids,rng,n)
        a["bad_pair_excluded"]=stats([v for v in r if not v["bad"]])
        loo=[stats([v for v in r if v["plot"]!=p])["germ_rr"] for p in ids]
        a["leave_one_plot_germ_rr_range"]=[min(x for x in loo if x is not None),
                                         max(x for x in loo if x is not None)]
        a["plots_seed_count_up_germinants_down"]=sum(v["es"]>v["cs"] and v["eg"]<v["cg"] for v in r)
        a["plots_germinants_down"]=sum(v["eg"]<v["cg"] for v in r)
        summaries[s]=a
    primary=stats(pairs)
    primary["bootstrap"]=bootstrap(pairs,sorted({r["plot"] for r in pairs}),rng,n)
    primary["head_weighted"]=stats(pairs,head_weighted=True)
    primary["bad_pair_excluded"]=stats([r for r in pairs if not r["bad"]])
    primary["leave_one_species_out"]={s:stats([r for r in pairs if r["sp"]!=s]) for s in SPECIES}
    primary["remove_RudHir_RatPin_exploratory"]=stats([r for r in pairs if r["sp"] not in {"RudHir","RatPin"}])
    primary["equal_species_geometric"]=geometric_species(summaries)
    # Frozen data-independent plot pooling; avoid averaging a germination
    # fraction with a known invalid seed-count denominator.
    result={"source_doi":"10.5061/dryad.905qftv0v","article_doi":"10.1002/ecy.70369",
            "source_git_blobs":FILES,"source_rows":len(seed),"sampled_plot_species_pairs":len(pairs),
            "source_heads_per_arm":len(seed)//2,"source_bad_greater_than_seed_rows":bad,
            "bad_plot_species_pairs":sum(r["bad"] for r in pairs),
            "repeated_VerStr_pairs":sum(r["heads"]==2 for r in pairs),
            "primary_paired_plot_species_count_ratios":primary,"species":summaries,
            "community":community(comm,pairs,rng,n),
            "limitations":["seed count denominator not certified; ratio of count response ratios is not germination probability or mediation",
                           "species were sampled after treatment only when both subplots contained them; descriptive conditional panel",
                           "whole-plot bootstrap describes sampled-plot heterogeneity, not a design-exact causal test",
                           "equal-cell pooled count ratio weights high-output species more strongly; species weighting sensitivity required",
                           "one restoration programme; no pooling as independent species or with Banksia",
                           "later community occurrence is not same-cohort survival, recruitment or causal pathway"],
            "new_strict_h1_effects":0}
    verify(result)
    return result


def verify(z):
    a=z["primary_paired_plot_species_count_ratios"]
    expected={"seed_rr":.7957514742775226,"germ_rr":.44659003831417626,"germ_over_seed_rr":.5612179841949317}
    for k,v in expected.items():
        assert math.isclose(a[k],v,abs_tol=1e-10),(k,a[k],v)
    assert z["bad_plot_species_pairs"]==10 and z["repeated_VerStr_pairs"]==6
    assert math.isclose(a["equal_species_geometric"]["germ_over_seed_rr"],1.0075958817905117,abs_tol=1e-10)
    assert math.isclose(a["remove_RudHir_RatPin_exploratory"]["germ_over_seed_rr"],1.0481895006402049,abs_tol=1e-10)
    assert z["species"]["RudHir"]["plots_germinants_down"]==9
    assert z["species"]["RudHir"]["plots_seed_count_up_germinants_down"]==6
    assert z["community"]["n_non_all_grass_plots"]==49
    q=z["community"]["later_quadrat_presence_same_plot_species"]
    assert (q["n"],q["control_present"],q["excluded_present"])==(95,41,42)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir",type=Path)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    result=analyze(*(source(k,args.source_dir) for k in FILES))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
