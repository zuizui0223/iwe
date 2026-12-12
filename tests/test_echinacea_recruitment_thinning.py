import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_echinacea_recruitment_thinning as m

def circle(n=1):
    return {"focalCd":"s-07-1","year":"2006","site":"s","hdCt.n":"1","slingCt":str(n),
            "radius":"50","matingPotential1":"1","matingPotential2":"1"}
def history(states):
    return [{"focalCd":"s-07-1","slingCd":"x","slingYr":"2007","year":str(2007+i),"newLD":str(v)} for i,v in enumerate(states)]
def test_spring_count_not_fall_state():
    r,a,h=m.construct([circle()],history([0]*9))
    assert r[0]["histories"].tolist()==[[1]+[0]*9]
def test_missing_not_death_and_unmatched_zero_not_admitted():
    r,a,h=m.construct([circle()],history([1]*8))
    assert not r and a["held_missing_age_0_to_8"]==1
    r,a,h=m.construct([circle(0)],history([1]*9))
    assert not r and a["held_initial_count_vs_ID_roster"]==1
def test_confirmed_zero():
    r,a,h=m.construct([circle(0)],[])
    assert m.totals(r).tolist()==[[0]*10]
def test_nonmonotone_held():
    r,a,h=m.construct([circle()],history([0,1]+[0]*7))
    assert not r and a["held_nonmonotone_author_state"]==1
def test_covariate_residual_and_null_expectation():
    rows=[]
    for s in ("a","b"):
        for x,n in [(1,1),(2,2),(4,3)]:
            rows.append({"site":s,"cohort":2007,"mp":x,"mp2":x,"heads":1,"radius":50,
                         "n":n,"histories":np.array([[1]*10]*n)})
    w,blocks,info=m.design(rows)
    assert all(abs(w[i].sum())<1e-10 for i in blocks)
    z=m.age_statistics(rows,draws=20)
    assert z["ages"]["spring"]["beta_count_per_sd"]==pytest.approx(z["ages"]["8"]["beta_count_per_sd"])
    assert z["seedling_history_null"]["8"]["expected_beta"]==pytest.approx(z["ages"]["8"]["beta_count_per_sd"])
    assert z["seedling_history_null"]["8"]["two_sided_randomization_p"] is None
    assert z["circle_history_null"]["8"]["max_age_adjusted_p"] is None

def test_original_site_rule_and_recorded_state_sensitivity():
    r=circle();r["site"]="other"
    a,flags,_=m.construct([r],history([0,1]+[0]*7),hold_reappearance=False)
    assert a[0]["site"]=="s"
    assert flags["site_label_differs_from_prefix"]==1
    assert flags["reappearing_seedlings_0_to_8"]==1
    assert a[0]["histories"][0,1:3].tolist()==[0,1]
    a,_,_=m.construct([r],history([1]*9),site_rule="source_label")
    assert a[0]["site"]=="other"
