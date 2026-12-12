"""Pinned DRUM original data, audit source-defined coding before model fitting."""
import argparse,csv,hashlib,io,json,re
from collections import Counter
from pathlib import Path
from probe_echinacea_longitudinal import fetch,ROOT
FILES={
"readme25":("6ff25460-486f-45ad-932f-34e725a1e553","5ea8f119bac09e74be1ddb6e01520004"),
"fitness25":("933f119e-e463-4454-a37c-9df9c33eb9c8","88cd8ced3cd4b98120bf19b72851ad9c"),
"predictors25":("36cba597-29f3-4287-a641-135354ee4dbf","11bf2ab905f8a967d8b5deec93dc6c93"),
"code25":("6d9d19ea-5e68-438b-831c-9d99805e2768","516e6f5ae4b67299cb592aa6d34fe591"),
"readme24":("5c99ac34-5611-421e-b652-95f781c3eb9b","084da56633ffebed32b9e87df9fb4403"),
"demography24":("adbdc44b-0f04-4107-a7da-1ceee11e936a","da1cc24c70792fa69ddf18cc99e4c127"),
"mating24":("05f4b4b6-7566-46c0-89c5-4e61b45619c7","0ceaf8d663fba65e6b30c7d3108126af"),
"code24":("e6d01928-3b04-4411-bfc2-17c99ec5db59","0d51cc718e56dd9769fc52d041cb6208")}
def raw(key):
    uid,digest=FILES[key]
    b,_=fetch(ROOT+"/core/bitstreams/"+uid+"/content")
    if hashlib.md5(b).hexdigest()!=digest:raise ValueError("source checksum changed "+key)
    return b
def table(key):
    b=raw(key)
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")))
def lines(key,pattern):
    a=raw(key).decode("utf-8-sig",errors="replace").splitlines()
    ix={j for i,l in enumerate(a) if re.search(pattern,l,re.I) for j in range(max(0,i-1),min(i+2,len(a)))}
    # Keep source coding and analysis statements; omit location/coordinate records.
    return [[i+1,a[i][:400]] for i in sorted(ix) if not re.search(r"latitude|longitude|GPS|UTM",a[i],re.I)][:180]
def audit():
    f=table("fitness25");p=table("predictors25");d=table("demography24");m=table("mating24")
    ids=Counter(r["cgPlaId"] for r in f);pi=Counter(r["cgPlaId"] for r in p)
    pm=[r for r in p if r["parentDist"] not in ("","NA","NaN")]
    joint=[r for r in f if r["cgPlaId"] in {v["cgPlaId"] for v in pm}]
    return {"fitness25_rows":len(f),"predictors25_rows":len(p),"unique_fitness_ids":len(ids),
        "duplicate_fitness_ids":sum(n>1 for n in ids.values()),"duplicate_predictor_ids":sum(n>1 for n in pi.values()),
        "distance_available":len(pm),"matched_fitness_rows":len(joint),
        "dam_count":len({r["cgPlaId.dam"] for r in pm}),"sire_count":len({r["cgPlaId.sire"] for r in pm}),
        "source_dam_populations":len({r["popCd.dam"] for r in pm}),
        "source_sire_populations":len({r["popCd.sire"] for r in pm}),
        "fitness_codes":{k:dict(Counter(r[k] for r in joint)) for k in f[0] if re.match(r"^(ld|fl|hdCt)\d{4}$",k)},
        "predictor_ach_pos":dict(Counter(r["ach_pos"] for r in pm)),
        "readme25":lines("readme25",r"cgPlaId|parentDist|diffStartDir|ach_pos|hdCt|ld20|fl20|missing|plant|survival|2006|2018|2022"),
        "code25":lines("code25",r"read.csv|merge\(|join\(|diffStartDir|parentDist|ld2022|fl2022|hdCt2022|ld2006|2018|ach_pos|cumul|is.na"),
        "demography24_rows":len(d),"mating24_rows":len(m),
        "demography24_codes":{k:dict(Counter(r[k] for r in d)) for k in ("ld","newLD","status","year","slingYr")},
        "readme24":lines("readme24",r"focalCd|slingCd|slingYr|newLD|matingPotential|slingCt|radius|survival|missing|hdCt"),
        "code24":lines("code24",r"read.csv|focalCd|slingCd|slingYr|newLD|matingPotential1|matingPotential2|slingCt|radius")}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    v=audit();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(v,indent=2)+"\n")
    print(json.dumps(v))
