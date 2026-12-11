import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_rhodes2017_paternity as m

def row(p,t,c,i="2"):
    return {"plantID":p,"treatment":t,"isolation20":i,"correlatedPaternity":c}

def test_pairs_not_pooled_arms_and_zero_cp_no_inverse():
    cells,a=m.paternity([row("a","DE",".2"),row("a","NE",".4"),row("b","de","0"),row("b","ne",".1"),row("c","ne",".9")])
    r=m.pair_summary(cells,"ne","de",{"a","b","c"},draws=50)
    assert r["n_mothers"]==2
    assert r["mean_difference_a_minus_b"]==pytest.approx(.15)
    assert r["positive_cp_pairs"]==1
    assert r["geometric_effective_paternity_ratio_a_over_b_positive_cp_only"]==pytest.approx(.5)

def test_out_of_range_and_missing_retained_in_audit():
    c,a=m.paternity([row("a","c","-.1"),row("b","c","NA"),row("c","c",".2")])
    assert len(c)==1 and len(a["outside_probability_bounds"])==1 and len(a["missing"])==1

def test_repeat_fruit_maternal_mean():
    c,a=m.paternity([row("a","c",".1"),row("a","c",".3")])
    assert c["a","c"]["cp"]==pytest.approx(.2)
    assert a["repeated_cells"][0]["fruits"]==2

def test_maternal_isolation_must_be_constant():
    with pytest.raises(ValueError,match="isolation changes"):
        m.paternity([row("a","c",".1","2"),row("a","ne",".3","3")])

def test_descriptive_missing_not_zero():
    d=m.descriptive([{"visitor":"Moth","x":"NA"},{"visitor":"moth","x":"4"}],("visitor",),"x")
    assert d["moth"]["rows"]==2 and d["moth"]["mean"]==4

def test_legacy_cr_csv():
    assert m.read(b"plantID,treatment,correlatedPaternity\r1,de,0.2\r")[0]["correlatedPaternity"]=="0.2"

def test_complete_triplets_and_author_threshold():
    r=[row("a",a,v,"1000") for a,v in zip(m.ARMS,(".1",".2",".3"))]
    r += [row("b",a,v,"1001") for a,v in zip(m.ARMS,(".2",".3",".4"))]
    r += [row("c","ne",".9","1500")]
    cells,_=m.paternity(r)
    z=m.source_cutoff_sensitivity(cells,draws=30)
    assert z["n_mothers"]==2 and z["n_low"]==1 and z["n_high"]==1
    assert z["results"]["mean_cp_three_access"]["high_minus_low"]==pytest.approx(.1)
    assert z["results"]["ne_minus_de"]["high_minus_low"]==pytest.approx(0)
