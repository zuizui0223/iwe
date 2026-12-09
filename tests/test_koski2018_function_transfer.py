import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_koski2018_function_transfer as m

def test_equal_weights_collapse_to_total():
    v=np.array([[1.,2,3],[2,1,0],[.5,4,2]])
    f=np.array([.5,.5,.5])
    d=m.design(v,f,1-f,np.ones(3)*2,np.ones(3)*10,np.ones(3))
    for key in ("female","pollen","seed","depletion_only"):
        assert np.allclose(d[key],d["total"])

def test_bombus_equivalent_units():
    v=np.array([[2.,0,0],[.2,0,0]])
    d=m.design(v,np.array([.5,.4,.3]),np.array([.5,.6,.7]),
               np.array([40.,25,22]),np.array([5000.,10000,6000]),np.array([12.,7,3]))
    for key in ("female","pollen","seed","depletion_only"):
        assert np.allclose(d[key],d["total"])

def test_train_only_ols():
    x=np.array([[0.],[1.],[2.]])
    b=m.fit(x,np.array([1.,3.,5.]))
    assert m.predict(np.array([[5.]]),b)[0]==pytest.approx(11.)

def test_spatial_bands_are_outcome_blind():
    g=m.bands(np.arange(23)[::-1])
    assert sorted(np.bincount(g))==[7,8,8]
    assert g[0]==2 and g[-1]==0

def test_bad_source_weights_fail():
    with pytest.raises(ValueError,match="population-specific"):
        m.constant_columns(np.array([[1.,2],[1.,3]]))

def test_whitespace_only_label_correction():
    raw=["AL2012"]*25+["ALBG"]*13+["IA10"]*32+["IA10 "]*2+["MO115"]*32+["PA27"]*5
    normalized=m.normalize_hand_population_labels(raw)
    assert len(normalized)==109
    assert len(set(normalized))==5
    assert sum(normalized=="IA10")==34
    raw[-1]="PA28"
    with pytest.raises(ValueError,match="labels/counts changed"):
        m.normalize_hand_population_labels(raw)
