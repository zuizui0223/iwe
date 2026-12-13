import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_echinacea_density_boundary as m
import probe_richardson2024_density as p

def test_area_density_identity():
    rows=[{"mp":i+1,"heads":1,"n":n,"radius":50} for i,n in enumerate([1,2,4])]
    x=m.features(rows)
    assert np.diff(x[:,3]).tolist()==pytest.approx([1,1])
    assert np.allclose(x[:,3]+x[:,1],np.log2([1,2,4]))

def test_within_group_fixed_intercepts():
    x=np.array([[0],[1],[0],[1]],float)
    y=np.array([[.1],[.2],[.7],[.8]])
    b=m.within_model(x,y,np.ones(4),{("a",1):[0,1],("b",1):[2,3]},[0],False,20)
    assert b["estimate"][0][0]==pytest.approx(.1)

def test_logistic_count_denominator():
    x=np.array([[0.],[1.],[2.]])
    q=m.fit_logistic(x,np.array([0.,1.,4.]),np.array([4.,4.,4.]),x)
    assert np.all(np.diff(q)>0)
    assert np.all((q>0)&(q<1))

def test_schema_without_row_values():
    z=p.schema(b"id,distance\nabc,12.345\n","a.csv")
    assert z["rows"]==1 and "12.345" not in str(z)

def test_constant_area_absorbed_not_zero_effect():
    x=np.array([[0,1],[1,1],[0,2],[1,2]],float)
    y=np.array([[.1],[.2],[.7],[.8]])
    a=m.within_model(x,y,np.ones(4),{("a",1):[0,1],("b",1):[2,3]},[0,1],False,20)
    assert a["estimate"][0][0]==pytest.approx(.1)
    assert a["estimate"][1] is None
    assert a["absorbed_columns"]==[1]

def test_companion_join_requires_all_observed_states():
    from analyze_echinacea_distance_join import join
    p="s-07-1"
    mating=[{"focalCd":p,"year":"2006","site":"s","hdCt.n":"1","slingCt":"1","radius":"50","matingPotential1":"1","matingPotential2":"1"}]
    dem=[{"focalCd":p,"slingCd":"id","slingYr":"2007","year":str(2007+i),"newLD":"1"} for i in range(9)]
    companion=[{**r,"distMat1":"12","lwd":"0"} for r in dem]
    a,b,z=join(mating,dem,companion)
    assert len(a)==len(b)==1 and z["primary_matched_seedlings"]==1
    companion[1]["newLD"]="0"
    a,b,z=join(mating,dem,companion)
    assert not a and not b and z["held_disagreeing_state"]==1
