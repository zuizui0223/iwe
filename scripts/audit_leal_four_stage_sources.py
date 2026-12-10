"""Original-paper endpoint and arm audit of four apparent Leal stage chains.

No original source records are changed. Only exploratory sensitivity views are
created. No within-cohort mediation, corrected meta estimate or strict H1 effect.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from urllib.request import urlopen

from analyze_leal2025_stage_propagation import (
    URL, BLOB, read_source, discrepancies, compare
)

HAZ = "Hazlehurst&Karubian_2016"
MAL = "Mallof_2001"
FUM = "Fumero-Caban&Melendez-Ackerman_2013"
ZHA = "Zhangetal_2010a"
GATES = {
    FUM: {
        "doi": "10.1111/j.1442-1984.2012.00388.x",
        "source_access": "publisher_abstract_only",
        "source_rows": [77,78,79,80,82],
        "status": "hold_arm_endpoint_join",
        "reason": "Abstract distinguishes field census and artificial robbery experiments; sample 79 stored yi opposes recorded means. Table-level outcome and matched treatment/cohort not certified."
    },
    HAZ: {
        "doi": "10.1111/oik.03195",
        "source_access": "methods_figures_captions_inspected",
        "source_rows": [94,95,96,263,264],
        "status": "parallel_experiments_only",
        "reason": "Simulated corolla incision and extraction are robbery, not theft. Visitation plots are explicitly separate from nectar plots. Maternal outcome is per-pod seed set and mass; no verified matched plot-level chain across all stages. Rows 94, 95, 96 have reversed arm means."
    },
    MAL: {
        "doi": "10.2307/3558423",
        "source_access": "full_publisher_html",
        "source_rows": [126,255,256,257,258],
        "status": "wrong_visitation_endpoint_and_design",
        "reason": "Row 258 is inter-inflorescence flight distance (32 vs 21 cm), not visitation count. Nectar removal uses protected flowers; natural reproductive fate and manipulated plot behavior are distinct designs. Rows 126 and 255 repeat arm means/sample sizes with different SDs."
    },
    ZHA: {
        "doi": None,
        "source_access": "candidate_primary_abstracts_only",
        "source_rows": [209,210,211,212,213,214,215,216,217,218],
        "status": "hold_bibliographic_and_arm_identity",
        "reason": "Candidate related Zhang publications include DOI 10.1111/j.1438-8677.2009.00279.x (online 2010, issue 2011) and earlier Glechoma studies. The exact extraction label, sex morph, robber sex, treatments, shared controls and endpoint denominators are not reconciled. Do not substitute a related article."
    },
}


def percent(a,b):
    return 100*(a/b-1)


def check_four_gate(rows):
    found = defaultdict(list)
    for r in rows:
        if r["Type_of_metric"] in {"nectar","visitation","female"}:
            key = (r["study"],r["sp_plant"],r["Larcenist_type"],r["type_study"])
            found[key].append(r)
    triple = {k[0]:sorted(int(r["sample"]) for r in v) for k,v in found.items()
              if {r["Type_of_metric"] for r in v} == {"nectar","visitation","female"}}
    expected = {k:sorted(g["source_rows"]) for k,g in GATES.items()}
    if triple != expected:
        raise ValueError(("source triple cells changed",triple,expected))
    return {"registered_three_stage_study_labels":len(triple),
            "verified_common_unit_three_stage_chains":0,
            "status":"not_admissible_for_matched_chain",
            "gates":GATES}


def hazlehurst_view(rows):
    """Temporary, unweighted original-caption arm orientation check.

    Use only seed count (not seed mass) for the female-labelled endpoint.
    The original vi is not used or made available in this view. Other
    studies remain as in the exploratory source panel, not fully validated.
    """
    expected = {94:("female",12.98,13.70),
                95:("female",.023,.021),
                96:("visitation",1.07,.53)}
    actual = {}
    out=[]
    for r in rows:
        if r["study"]!=HAZ:
            out.append(dict(r))
            continue
        ident=int(r["sample"])
        if ident in expected:
            actual[ident]=(r["Type_of_metric"],float(r["mean_larcenist"]),
                           float(r["mean_control"]))
        if ident==95:
            continue
        v=dict(r)
        v["Larcenist_type"]="Robbers"
        if ident in (94,96):
            _,a,b=expected[ident]
            v["mean_larcenist"],v["mean_control"]=str(b),str(a)
            v["yi"]=str(math.log(b/a))
            # Published variance is not an allocation-level variance for a
            # reconstructed contrast, and is deliberately unusable here.
            v.pop("vi",None)
            v["source_view"]="caption_orientation_only"
        out.append(v)
    if actual!=expected:
        raise ValueError(("unexpected Hazlehurst source values",actual))
    return out


def original_caption_contrasts():
    # These are ratios of rounded reported descriptive arm means,
    # NOT fitted coefficients, replicated paired effects, or CIs.
    return {
        "hazlehurst_2016": {
            "doi": GATES[HAZ]["doi"],
            "source_locators": ["Fig 2 caption","Fig 3 caption","Fig 4 caption","Fig 5 caption"],
            "open_nectar_volume_uL_pct":percent(4.88,4.82),
            "reported_visit_number_pct":percent(.53,1.07),
            "dominant_visitor_number_pct":percent(.51,2.3),
            "shannon_pct":percent(1.26,.91),
            "seeds_per_pod_pct":percent(13.70,12.98),
            "mean_seed_mass_pct":percent(.021,.023),
            "source_seed_set_p":.43,"source_seed_mass_p":.77,
            "source_reproduction_unit":"seeds per pod and mean seed mass; not total seeds per tree",
            "scope":"same treatment definition, separate visitation experiment; no demonstrated compensation"
        },
        "maloof_2001":{
            "doi":GATES[MAL]["doi"],
            "source_locators":["Results: Nectar removal","Results: Effect on fruit and seed set",
                              "Results: Effect on pollinator behavior"],
            "protected_flower_nectar_volume_pct":percent(1.,4.8),
            "interinflorescence_flight_distance_pct":percent(32.,21.),
            "fruit_set_ratio_pct":percent(.62,.54),
            "seeds_per_fruit_pct":percent(3.6,3.3),
            "source_fruit_set_p":.536,"source_seed_set_p":.847,"source_distance_p":.021,
            "scope":"separate protected-flower nectar, manipulated plots and natural reproduction; no common cohort"
        }
    }


def analyze(rows):
    gate=check_four_gate(rows)
    sign,variance=discrepancies(rows)
    if sign!=[79,88,178] or variance!=[56,79,81,83,84,88,178]:
        raise ValueError("arithmetic receipt changed")
    blocked=set(sign)|set(variance)
    arithmetic=[r for r in rows if int(r["sample"]) not in blocked]
    semantic=[r for r in arithmetic if r["study"] not in {HAZ,MAL}]
    reconstructed=hazlehurst_view([r for r in arithmetic if r["study"]!=MAL])
    held=[r for r in semantic if r["study"] not in GATES]
    panels={"published":rows,"arithmetic_hold":arithmetic,
            "verified_semantic_hold":semantic,"H_source_arm_seed_only":reconstructed,
            "all_four_hold":held}
    results={}
    for name,panel in panels.items():
        # compare(..., published) only reads yi; never use reconstructed vi.
        results[name]=compare(panel,"visitation","female","published",[],[])
    return {"source_blob":BLOB,"four_stage_gate":gate,
            "source_arithmetic_mismatch":{"yi":sign,"vi":variance},
            "original_descriptive_contrasts":original_caption_contrasts(),
            "sensitivity":results,"new_strict_h1_effects":0,
            "claim":"NO_VERIFIED_MATCHED_THREE_STAGE_CHAIN; EXPLORATORY_SENSITIVITY_NOT_META_CORRECTION"}


def verify(result):
    expected={"published":(12,16.93994370891425),
              "arithmetic_hold":(10,2.6869309254962115),
              "verified_semantic_hold":(8,-11.581179701507228),
              "H_source_arm_seed_only":(9,-11.850519848628217),
              "all_four_hold":(7,-14.137936653171135)}
    for k,(n,v) in expected.items():
        r=result["sensitivity"][k]
        assert r["studies"]==n and math.isclose(r["improvement"],v,abs_tol=1e-8),(k,r)
    assert result["four_stage_gate"]["verified_common_unit_three_stage_chains"]==0
    assert result["new_strict_h1_effects"]==0


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path)
    p.add_argument("--out",type=Path,default=Path("outputs/leal_four_stage_source_audit.json"))
    args=p.parse_args()
    if args.source:
        raw=args.source.read_bytes()
    else:
        with urlopen(URL,timeout=40) as response:
            raw=response.read()
    result=analyze(read_source(raw))
    verify(result)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))
