"""Version-pinned experimental source reconciliation, before fitting survival."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math,re
from collections import Counter,defaultdict
from pathlib import Path
from probe_beck2026_seed_addition import API,get
FILES={
 "emergenceData.csv":(66443624,"0e072bd6d34e10c306cee9c231de66b0"),
 "environmentData.csv":(66443636,"ed64123cafdc532edceadaef063b4322"),
 "Rscript.R":(66443648,"553a771240eed5f77a7c2b3a0d829a84"),
 "survivalData.csv":(66443660,"2d6ed7d4b42d8dcecf0bee466dee1d36"),
}
EXPECTED={"2023":[5464,278],"2024":[5498,696]}
def source():
    m=json.loads(get(API+"/versions/2"))
    if m["doi"].lower()!="10.6084/m9.figshare.27320373.v2":raise ValueError("version mismatch")
    out={}
    for f in m["files"]:
        if f["name"] not in FILES:raise ValueError("unknown version file")
        i,h=FILES[f["name"]]
        b=get(f.get("downloadUrl") or f["download_url"])
        if f["id"]!=i or hashlib.md5(b).hexdigest()!=h or len(b)!=int(f["size"]):raise ValueError("pinned bytes mismatch")
        out[f["name"]]=b.decode("utf-8-sig")
    if set(out)!=set(FILES):raise ValueError("incomplete version")
    return out
def table(s):return list(csv.DictReader(io.StringIO(s,newline="")))
def nonneg(x):
    v=float(x)
    if not math.isfinite(v) or v<0 or v!=int(v):raise ValueError("invalid count")
    return int(v)
def key(r):return tuple(r[k].strip() for k in ("site","year","transect","segment"))
def counts(rows,fields):
    c=Counter(tuple(r.get(f,"").strip() for f in fields) for r in rows)
    return [{"levels":list(k),"n_rows":v} for k,v in sorted(c.items())]
def audit(e,s,env,code):
    if (len(e),len(s),len(env))!=(167,965,668):raise ValueError("source row roster drift")
    ix={key(r):r for r in e}
    if len(ix)!=len(e):raise ValueError("duplicate emergence segment-year")
    totals=defaultdict(lambda:[0,0,0])
    dose=defaultdict(lambda:[0,0,0])
    for r in e:
        n=nonneg(r["nSeedsSowed"]);y=nonneg(r["nSeedlingsEmerged"]);k=nonneg(r["nEnvelopesSowed"])
        if y>n:raise ValueError("emergence exceeds viable input")
        if k not in (1,2):raise ValueError("unexpected envelope assignment")
        for d,j in ((totals,r["year"]),(dose,(r["year"],str(k))),(dose,("all",str(k)))):
            a=d[j];a[0]+=n;a[1]+=y;a[2]+=1
    observed={k:v[:2] for k,v in sorted(totals.items())}
    reconciled=observed==EXPECTED
    # Show only aggregate source counts, never individual identifiers or positions.
    ds=[]
    for (year,k),(n,y,m) in sorted(dose.items()):
        ds.append({"year":year,"envelopes":int(k),"viable_seeds":n,"emerged":y,
                   "segment_years":m,"emerged_per_segment":y/m,"emerged_per_viable_seed":y/n if n else None})
    sc=Counter(key(r) for r in s)
    ids=Counter((r["year"],r["slid"]) for r in s)
    shared=set(ix)&set(sc)
    delta=Counter(sc.get(k,0)-nonneg(r["nSeedlingsEmerged"]) for k,r in ix.items())
    envcount=Counter(key(r) for r in env)
    relevant=[]
    for i,l in enumerate(code.splitlines(),1):
        if re.search(r'(survivalData|emergenceData|priorStatus|nSeedlingsEmerged|sowDensity|\\bld\\b|\\bcd0\\b|nSeedEnvelopes)',l,re.I) and not l.lstrip().startswith("#"):
            relevant.append({"line":i,"code":l.strip()[:220]})
    return {"version":2,"published_final_roster_expected":EXPECTED,"observed_emergence_roster":observed,
       "emergence_matches_final_paper":reconciled,"envelope_treatment_by_year":counts(e,["year","nEnvelopesSowed","sowDensity"]),
       "descriptive_dose_totals":ds,"survival_audit":{"rows":len(s),"unique_year_slid":len(ids),
           "duplicate_id_rows":sum(v-1 for v in ids.values()),"survival_rows_unmatched_segment":sum(sc[k] for k in set(sc)-set(ix)),
           "segments_with_survival_records":len(shared),"record_count_minus_emergence_distribution":dict(sorted(delta.items())),
           "recorded_ld_levels":counts(s,["year","ld"]),"survey_status_levels":counts(s,["survey","status","priorStatus"])},
       "environment_audit":{"rows":len(env),"unique_segment_years":len(envcount),"matched_emergence_segments":len(set(envcount)&set(ix)),
           "measurements_per_segment_year":dict(Counter(envcount.values()))},
       "source_code_selection_audit":relevant[:100],"new_strict_h1_effects":0,
       "scope":"Unadjusted descriptive emergence by assigned envelopes only. No survival estimate until source state definitions, missingness, and roster reconciliation are certified."}
def run():
    s=source();return audit(table(s["emergenceData.csv"]),table(s["survivalData.csv"]),table(s["environmentData.csv"]),s["Rscript.R"])
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps(r,allow_nan=False))
