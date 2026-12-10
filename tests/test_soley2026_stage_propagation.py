import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_soley2026_stage_propagation as m


def test_zero_germinants_retained_not_nonestimable():
    assert m.ratios([10,5,3,0])=={"seed_rr":.5,"germ_rr":0.0,"germ_over_seed_rr":0.0}
    assert m.ratios([10,0,3,0])["germ_over_seed_rr"] is None


def row(t,n,g,sp="VerStr"):
    return {"Plot":"1","Treat":t,"Sp":sp,"Seed_count":str(n),"Germinants_total":str(g)}


def test_repeated_years_equal_plot_species_and_bad_denominator():
    p,b=m.pair_heads([row("Control",4,5),row("Excluded",2,1),
                      row("Control",8,2),row("Excluded",4,0)])
    assert b==1 and p[0]["bad"] and p[0]["heads"]==2
    assert [p[0][k] for k in m.METRICS]==[6,3,3.5,.5]
    assert m.stats(p)["germ_rr"]==pytest.approx(.5/3.5)


def test_unmatched_head_fails():
    with pytest.raises(ValueError,match="unmatched"):
        m.pair_heads([row("Control",2,1)])


def test_species_weighting_not_pooled_count_weight():
    q={"A":m.ratios([10,5,5,1]),"B":m.ratios([20,10,1,2])}
    assert m.geometric_species(q)["seed_rr"]==pytest.approx(.5)
    assert m.geometric_species(q)["germ_over_seed_rr"]==pytest.approx((.4*4)**.5)


def test_rng_and_interval_deterministic():
    a,b=m.RNG(),m.RNG()
    assert [a.index(9) for _ in range(100)]==[b.index(9) for _ in range(100)]
    assert m.interval([0,None,1],3)["estimable_draws"]==2
