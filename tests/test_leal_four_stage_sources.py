import sys
from pathlib import Path
import math
import copy
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import audit_leal_four_stage_sources as m


def test_hazlehurst_temporary_orientation_and_no_variance_admission():
    rows=[{"study":m.HAZ,"sample":str(i),"Type_of_metric":metric,
           "mean_larcenist":str(a),"mean_control":str(b),"yi":str(math.log(a/b)),
           "vi":".1","Larcenist_type":"Thieves"}
          for i,metric,a,b in [(94,"female",12.98,13.70),
                               (95,"female",.023,.021),(96,"visitation",1.07,.53)]]
    old=copy.deepcopy(rows)
    out=m.hazlehurst_view(rows)
    assert rows==old
    assert [r["sample"] for r in out]==["94","96"]
    assert float(out[0]["yi"])==pytest.approx(math.log(13.70/12.98))
    assert float(out[1]["yi"])==pytest.approx(math.log(.53/1.07))
    assert all("vi" not in r and r["Larcenist_type"]=="Robbers" for r in out)
    rows[0]["mean_control"]="13.8"
    with pytest.raises(ValueError,match="unexpected Hazlehurst"):
        m.hazlehurst_view(rows)


def test_source_contrasts_do_not_conflate_behavior_and_fitness():
    a=m.original_caption_contrasts()
    h=a["hazlehurst_2016"]
    assert h["reported_visit_number_pct"]==pytest.approx(-50.4672897196)
    assert h["seeds_per_pod_pct"]==pytest.approx(5.5469953775)
    assert a["maloof_2001"]["interinflorescence_flight_distance_pct"]==pytest.approx(52.380952381)
    assert a["maloof_2001"]["source_seed_set_p"]==.847


def test_empty_source_does_not_admit_chain():
    with pytest.raises(ValueError,match="source triple cells changed"):
        m.check_four_gate([])
