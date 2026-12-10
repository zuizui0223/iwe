import sys
from pathlib import Path
import pytest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_banksia_genetic_survival as m

def r(p,t,h,y,nm=1,area=10):
    return {"mother":p,"arm":t,"h":h,"nm":nm,"alive":y,"area":area}

def test_within_family_removes_between_family_differences():
    z=[r(1,"Open",0,0),r(1,"Open",1,0),
       r(2,"Open",5,1),r(2,"Open",6,1)]
    a=m.regression(z,("h",),draws=100)
    assert a["coefficients"]==[0.]
    assert a["strata_joint_variation"]==0 if "strata_joint_variation" in a else True

def test_perfect_within_stratum_and_missing_not_death():
    z=[r(1,"Open",0,0),r(1,"Open",1,1),r(2,"Open",3,0),
       r(2,"Open",4,1),r(2,"Open",5,None)]
    a=m.regression(z,("h",),draws=100)
    assert a["n"]==4
    assert a["coefficients"][0]==pytest.approx(1.)
    assert a["mothers"]==2

def test_arm_is_stratified():
    z=[r(1,"Open",0,0),r(1,"Open",1,0),r(1,"Mammals only",5,1),
       r(1,"Mammals only",6,1),r(2,"Open",0,0),r(2,"Open",1,0)]
    assert m.regression(z,("h",),draws=100)["coefficients"]==[0.]
    assert m.regression(z,("h",),stratify="mother",draws=100)["coefficients"][0]>0

def test_no_reconstruction_of_inconsistent_menziesii_counts():
    a=m.menziesii_summary()
    assert a["implied_alive_by_treatment"]==73
    assert a["implied_alive_by_genetic_class"]==70
    assert a["arm"]["open"]["zero_nonmaternal_fraction"]==pytest.approx(4/96)
