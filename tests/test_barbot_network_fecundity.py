import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_barbot_network_fecundity as m

def test_rarefied_network_keeps_margins_distinct():
    y=np.array([[0,5,0],[0,0,5],[0,0,0]])
    a=m.network_metrics(y,2)
    assert a["rare_edges"]==pytest.approx(14/9)
    assert a["rare_mothers"]==pytest.approx(14/9)
    assert a["rare_fathers"]==pytest.approx(14/9)
    assert m.network_metrics(y,11)["rare_edges"] is None

def test_self_edges_not_allowed():
    with pytest.raises(ValueError):
        m.network_metrics(np.eye(3),1)

def test_topology_not_volume():
    vol,deg,eff=m.opportunity([[0,6,0],[3,0,3],[0,0,0]])
    assert np.array_equal(vol,[6,6,0])
    assert np.array_equal(deg,[1,2,0])
    assert np.allclose(eff,[1,2,0])

def test_train_only_ridge_constant_predictors():
    x=np.zeros((5,2))
    assert np.allclose(m.fit_predict(x,np.arange(5),np.ones((2,2))),2)

def test_common_panel_includes_zeros_and_excludes_missing_not_zero():
    r=[{"session":str(i)+".A","dose":1,"seed":j,"a":j,"b":None if j==2 else j}
       for i in range(5) for j in range(3)]
    a=m.evaluate(r,{"quantity":("a",),"topology":("a","b")})
    assert a["n_plants"]==10 and a["n_zero_outcome"]==5

def test_leave_one_session_not_individual():
    a=[{"session":str(i),"dose":dose,"x":v}
       for i,(dose,v) in enumerate([(1,1),(1,3),(4,5),(4,7)])]
    q=m.leave_one_dose_session(a,["x"])["x"]
    assert q["full_difference"]==4
    assert q["leave_one_range"]==[3,5]
