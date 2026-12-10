import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_oreocallis_substitution as m

def test_same_efficacy_recovers_total_ratio():
    for q in (.4,.8,1.0):
        r=m.threshold(q,.25,.65)
        x=r["min_alternative_relative_efficacy"]
        if x is not None and x>0:
            assert q*(.25+.75*x)==pytest.approx(.65+.35*x)
            assert x>=1 if q<1 else x==pytest.approx(1)

def test_no_finite_substitution_if_both_groups_decrease():
    assert m.threshold(.3,.25,.65)["min_alternative_relative_efficacy"] is None

def test_figure_ratio_scenario_not_observed_q():
    z=m.scenarios()
    assert z["caption_positive_observation_ratio_illustration"]==pytest.approx(.53/1.07)
    assert "NOT verified" in z["scope"]
    assert len(z["scenarios"])==5

def test_html_rejected():
    with pytest.raises(ValueError,match="HTML"):
        m.csv_summary(b"<html>Sign in</html>")
