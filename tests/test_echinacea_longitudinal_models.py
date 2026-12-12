import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_echinacea_longitudinal as a

def test_signed_and_absolute_distinct():
    r={"row":1,"pos":2,"fruit":"bot","distance":3,"signed":-1,"abs":1,"dam_start":10}
    x=a.matrix([r],"signed");y=a.matrix([r],"absolute")
    assert x.shape==y.shape and x[0,-1]==-3 and y[0,-1]==3

def test_within_dam_removes_family_level_intercept():
    x=np.array([[0.],[1.],[2.],[3.]])
    y=np.array([5.,7.,100.,102.])
    assert a.centered_fit(x,y,np.array(["a","a","b","b"]),np.ones(4))[0]==pytest.approx(2)

def test_binary_predictions_bounded():
    x=np.array([[0.],[1.],[2.],[3.]])
    p=a.train_predict(x,np.array([0.,0.,1.,1.]),np.array([[-10.],[10.]]),True)
    assert 0<p[0]<p[1]<1

def test_dates_direction():
    assert a.day("2005-07-04")-a.day("2005-07-01")==3
