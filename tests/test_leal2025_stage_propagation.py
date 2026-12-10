"""Offline contracts; source replay is separately pinned and checked."""
import importlib.util
from pathlib import Path
import math
import pytest

spec=importlib.util.spec_from_file_location("leal_stage",Path(__file__).resolve().parents[1]/"scripts/analyze_leal2025_stage_propagation.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def row(study,metric,ident,yi,plant="P",kind="Robbers",design="Experimental"):
    return {"study":study,"Type_of_metric":metric,"sample":str(ident),"yi":str(yi),
            "vi":"0.2","sp_plant":plant,"Larcenist_type":kind,"type_study":design,
            "mean_larcenist":"1","mean_control":"2","sd_larcenist":"1","sd_control":"2",
            "n_larcenist":"10","n_control":"10"}


def test_arithmetic_and_flagging():
    r=row("a","female",1,math.log(2))
    y,v=m.arithmetic(r)
    assert y==pytest.approx(-math.log(2))
    assert v==pytest.approx(.2)
    assert m.discrepancies([r])==([1],[])


def test_no_cross_design_species_or_type_matching():
    rows=[row("a","nectar",1,1),row("a","female",2,2,plant="Q"),
          row("a","female",3,2,kind="Thieves"),row("a","female",4,2,design="Observational")]
    assert m.cells(rows,"nectar","female","published",[],[])==[]


def test_same_cell_average_and_sign_exclusion():
    rows=[row("a","nectar",1,1),row("a","nectar",2,3),row("a","female",3,4)]
    assert m.cells(rows,"nectar","female","published",[],[])[0][1:]==(2,4)
    assert m.cells(rows,"nectar","female","drop_sign",[3],[])==[]


def test_heldout_fit_uses_only_training():
    baseline, model, improvement, wins=m.predict_heldout([(1,2),(2,4),(3,6),(4,8)])
    assert baseline>0
    assert model==pytest.approx(0,abs=1e-12)
    assert improvement==pytest.approx(100)
    assert wins==4


def test_refuse_unpinned_source():
    with pytest.raises(ValueError,match="source blob changed"):
        m.read_source(b"unverified")
