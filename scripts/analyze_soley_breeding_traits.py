"""External breeding-trait coverage and same-year/whole-plot contrast.

The observed count-ratio contrast is not a binomial germination probability,
a mediator, or an identified coefficient of the mating system.
"""
import argparse
import json
import math
from pathlib import Path
from analyze_soley2026_stage_propagation import source,pair_heads,stats,RNG,interval,FILES

# All four were sampled in 2021, not inferred from plot numbers.
# Soley & Wilsey, Methods, DOI 10.1002/ecy.70369.
COMPARISONS=(("RudHir","HelHel"),("RatPin","HelHel"),("RudHir","HelPau"),
             ("RatPin","HelPau"),("RudHir","RatPin"),("HelHel","HelPau"))
TRAITS={
    "HelGros":{"status":"reported_self_incompatible","source":"Gudžinskas & Petrulaitis 2014, citing Heiser et al. 1969","url":"https://www.researchgate.net/publication/270810958_Helianthus_Grosseserratus_A_New_Alien_Plant_Species_in_Lithuania","scope":"secondary species-level statement, not Iowa population"},
    "HelHel":{"status":"reported_self_incompatible","source":"Echinacea Project, 2010–2011 compatibility experiments","url":"https://echinaceaproject.org/background/other-species-of-interest/heliopsis-helianthoides/","scope":"research group report, not primary peer-reviewed dataset or Iowa population"},
    "HelPau":{"status":"reported_self_incompatible","source":"McKone et al. 2001, Conservation Biology 15:1315–1324, Methods, citing Heiser et al. 1969","url":"https://carleton-wp-production.s3.amazonaws.com/uploads/sites/594/2020/12/McKone_et_al__01__Con_Bio.pdf","scope":"literature statement for perennial Helianthus; different site"},
    "RatPin":{"status":"unresolved","source":None,"scope":"do not assign from family or congeners"},
    "RudHir":{"status":"reported_low_self_fertility","source":"Palmer et al. 2009, HortScience 44:44–48, Table 2 and Results","url":"https://doi.org/10.21273/HORTSCI.44.1.44","scope":"cultivars; three had zero viable selfed seedlings, one 1.2 seedlings/inflorescence; self-fertilization vs apomixis unresolved"},
    "SymLae":{"status":"mixed_external_classification","source":"Pladias, Generative reproduction type","url":"https://pladias.cz/en/taxon/data/Symphyotrichum%20laeve","scope":"both SI allogamy and facultative allogamy reported"},
    "SymNov":{"status":"reported_obligate_outcrosser","source":"Soley & Wilsey 2026 cite Wetmore & Delisle 1939; original 1939 part located, not re-extracted","url":"https://www.biodiversitylibrary.org/part/123459","scope":"reported literature status, possible apomixis/other explanations; no Iowa-specific assay"},
    "VerStr":{"status":"reported_self_compatible_facultative_outcrossing","source":"Cruden et al. 1990, JIAS 97:178–183","url":"https://scholarworks.uni.edu/jias/vol97/iss4/15/","scope":"self-compatible is not autonomous selfing; source reports limited spontaneous self-pollination and thrips"},
}

def difference(x,y):
    a,b=stats(x),stats(y)
    v,w=a["germ_over_seed_rr"],b["germ_over_seed_rr"]
    return {"a":a,"b":b,"ratio_difference":v-w if v is not None and w is not None else None,
            "log_ratio_contrast":math.log(v/w) if v is not None and w is not None and min(v,w)>0 else None}

def matched(pairs,a,b,clean):
    if a==b:
        raise ValueError("compare distinct species")
    x={r["plot"]:r for r in pairs if r["sp"]==a and (not clean or not r["bad"])}
    y={r["plot"]:r for r in pairs if r["sp"]==b and (not clean or not r["bad"])}
    p=sorted(x.keys()&y.keys())
    return p,[x[k] for k in p],[y[k] for k in p]

def compare(pairs,a,b,clean,rng,n=20000):
    p,x,y=matched(pairs,a,b,clean)
    if len(p)<2:
        return {"species":[a,b],"clean":clean,"n_plots":len(p),"status":"too_few_common_plots"}
    point=difference(x,y)
    loo=[difference(x[:i]+x[i+1:],y[:i]+y[i+1:])["log_ratio_contrast"] for i in range(len(p))]
    logvals=[r for r in loo if r is not None]
    logs,diffs=[],[]
    for _ in range(n):
        ids=[rng.index(len(p)) for _ in p]
        r=difference([x[i] for i in ids],[y[i] for i in ids])
        logs.append(r["log_ratio_contrast"])
        diffs.append(r["ratio_difference"])
    return {"species":[a,b],"clean":clean,"n_plots":len(p),"plots":p,
            "point":point,"log_bootstrap":interval(logs,n),"difference_bootstrap":interval(diffs,n),
            "leave_one_log_range":[min(logvals),max(logvals)] if logvals else None,
            "leave_one_estimable":len(logvals)}

def run(inventory):
    raw=source(next(iter(FILES)))
    pairs,bad=pair_heads(raw)
    if (len(raw),len(pairs),bad)!=(226,107,10):
        raise ValueError("Soley roster changed")
    # Preserve original data identity; do not use outcome-informed trait labels.
    f=next((v for v in inventory["sources"]["rodger"].get("files",[]) if v["name"]=="S3_pc_publish.csv"),{})
    if f.get("md5")!="2e16349bb80d7337fed63096424d6392" or f.get("status")!="verified":
        raise ValueError("expected exact verified Rodger source")
    r=f["tables"][0]
    overlap=sorted({s for v in r["matches"] for s in v["species"]})
    if overlap:
        raise ValueError("trait source matches changed: adjudicate row meanings before fitting")
    rng=RNG()
    res=[compare(pairs,a,b,c,rng) for a,b in COMPARISONS for c in (False,True)]
    first=res[0]
    assert first["n_plots"]==9 and first["plots"]==[10,22,23,24,42,45,46,47,50]
    assert math.isclose(first["point"]["log_ratio_contrast"],-1.7385072832618784,abs_tol=1e-10)
    assert first["leave_one_estimable"]==9
    assert all(math.isclose(x,y,abs_tol=1e-10) for x,y in zip(first["leave_one_log_range"],[-2.2649259743928463,-1.432291625102176]))
    assert all(math.isclose(x,y,abs_tol=1e-10) for x,y in zip(first["log_bootstrap"]["q025_q975"],[-3.2856607637068103,-.85837539265222]))
    return {"source_doi":"10.1002/ecy.70369","external_literature_trait_labels":TRAITS,
            "rodger_exact_overlap":overlap,"ferrer_status":inventory["sources"]["ferrer"]["status"],
            "trait_regression_run":False,"reason":"Rodger exact species overlap zero; Ferrer workbook inaccessible; literature labels not population-level and lack comparable groups",
            "matched_year":2021,"within_year_comparisons":res,"new_strict_h1_effects":0,
            "scope":"exploratory same-year same-whole-plot contrasts of two reported count response ratios; descriptive bootstrap conditional on estimable draws; not direct germination probability or causal trait effect; no independent study replication"}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--inventory",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    result=run(json.loads(a.inventory.read_text()))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))
