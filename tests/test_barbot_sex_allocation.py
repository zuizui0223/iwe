import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_barbot_sex_allocation as m

def test_equal_totals_different_concentration():
    y=np.array([[0,2,0],[0,0,0],[0,2,0]])
    f=m.role_margin(y,"female");p=m.role_margin(y,"male")
    assert f.sum()==p.sum()==4
    assert m.hhi(f)==.5 and m.hhi(p)==1
    assert m.distinct_same_parent(f)==pytest.approx(1/3)
    assert m.distinct_same_parent(p)==1

def test_budget_missing_assignment_not_zero_budget():
    y=np.array([[1,1],[0,0]])
    w,u=m.weighted_network(y,[8,12])
    assert w.sum()==8 and u==12
    assert np.array_equal(w,[[4,4],[0,0]])

def test_conditional_allocation_outcome_not_absolute_count():
    assert m.ce([1,3],[.25,.75])==pytest.approx(m.ce([10,30],[.25,.75]))

def test_train_only_model_probabilities():
    def session(v):
        return {"rows":[{"flowers":1,"visits":1,"distinct":1},
                        {"flowers":v,"visits":v,"distinct":v}],
                "views":{"assigned":np.array([[0,1],[3,0]])}}
    train=[session(2),session(3)]
    model=m.fit_softmax(train,"female","assigned",m.BASE)
    p=model(session(4))
    assert p.sum()==pytest.approx(1)
    assert p[1]>p[0]

def test_numpy_scalar_output():
    import json
    assert json.loads(json.dumps({"n":np.int64(2),"x":np.float64(.3),"b":np.bool_(True)},default=m.json_scalar,allow_nan=False))=={"n":2,"x":.3,"b":True}
    with pytest.raises(TypeError):
        m.json_scalar(np.array([1,2]))
