import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_seed_number_mass_discordance as m


def test_abbate_all_eight_and_non_equivalence():
    a=m.abbate()
    assert a["species"]==8
    assert a["both_negative"]==6 and a["quantity_negative_mass_positive"]==2
    assert a["mass_detected_count_not_detected"]==3
    assert a["count_interval_in_illustrative_equivalence_band"]==0
    assert a["study_labels"]==1


def test_ratio_preserves_sign_and_zero_rejected():
    assert m.pct(m.lr(7,10))==pytest.approx(-30)
    with pytest.raises(ValueError):
        m.lr(0,1)


def row(metric,arm,unit,v,site="NA",ident="1"):
    x={k:"NA" for k in m.KEY}
    x.update(study_ID="Walter_2010",plant_species="Echinopsis chiloensis",
             treatment_effectiveness_metric=metric,treatment_condition=arm,
             effectiveness_units=unit,effectiveness_value=str(v),
             treatment_comments=site)
    x[""]=ident
    return x


def test_site_conflict_and_aggregate_mass_hold():
    a=[row("seed set","day pollination","seeds per fruit",3,"site 1"),
       row("seed set","open pollination","seeds per fruit",2,"site 2"),
       row("seed mass","day pollination","g per fruit",4,"site 1"),
       row("seed mass","open pollination","g per fruit",2,"site 2")]
    pairs=m.extract_pairs(a)
    assert len(pairs)==1 and pairs[0]["explicit_site_conflict"]
    assert pairs[0]["status"]=="total_mass_per_fruit_hold"


def test_duplicate_and_mismatched_units_fail_pair():
    r=row("seed mass","day pollination","mg",2)
    s=row("seed mass","night pollination","g",3)
    assert m.pair([r,s],"seed mass","day pollination","night pollination") is None
    s["effectiveness_units"]="mg"
    assert m.pair([r,s,s],"seed mass","day pollination","night pollination") is None


def test_pinned_author_source():
    with pytest.raises(ValueError,match="blob mismatch"):
        m.read_author(b"synthetic")
