import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_barbot_paternity_network as m

def test_rarefaction_without_replacement():
    assert m.diversity([4,0,0],4)==1
    assert m.diversity([1,1,1,1],4)==4
    assert m.diversity([2,2],2)==pytest.approx(5/3)
    assert m.distinct_pair([2,2])==pytest.approx(2/3)
    assert m.diversity([1,1],4) is None

def test_contact_direction_and_expected_order():
    a,b=m.paths_matrices([[0,1,2]],3,1)
    assert a[1,0]==a[2,1]==1
    assert a[0,1]==0
    assert b[0,1]==pytest.approx(1/3)
    assert b.sum()==pytest.approx(2)
    assert np.all(np.diag(b)==0)

def test_expected_order_preserves_counts():
    a,b=m.paths_matrices([[0,1,0,2]],3,3)
    assert a.sum()==pytest.approx(b.sum())
    assert b[0,1]==pytest.approx(1)
    assert b[1,0]==pytest.approx(1)

def test_all_predictors_normalized_exclude_self_and_smooth():
    models,_=m.predictors([[0,1,2]],np.array([1,1,1]),[2,3,4])
    for x in models.values():
        assert np.allclose(x.sum(1),1)
        assert np.all(np.diag(x)==0)
        assert np.all(x[~np.eye(3,dtype=bool)]>0)

def test_score_conditional_outcross_and_mother_weights():
    y=np.array([[0,3,0],[1,0,0],[0,0,0]])
    p=np.array([[0,.8,.2],[.2,0,.8],[.5,.5,0]])
    z=m.loss(y,p)
    assert z["equal_mother"]==pytest.approx(-np.log(.8*.2)/2)
    assert z["offspring_weighted"]==pytest.approx(-(3*np.log(.8)+np.log(.2))/4)

def test_reversing_path_transposes_contacts_and_preserves_undirected():
    paths=[[0,1,1,2,0],[1,0,2]]
    forward,expected=m.paths_matrices(paths,3,2)
    reverse,reverse_expected=m.paths_matrices([list(reversed(p)) for p in paths],3,2)
    assert np.array_equal(forward.T,reverse)
    assert np.allclose(expected,reverse_expected)
    assert np.array_equal(forward+forward.T,reverse+reverse.T)

def test_direction_models_smooth_and_use_same_rows():
    models,_=m.predictors([[0,1,2]],[1,1,1],[1,1,1])
    assert not np.allclose(models["ordered:1:0.5"],models["reversed:1:0.5"])
    assert np.allclose(models["undirected:1:0.5"].sum(1),1)
