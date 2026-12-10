import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import analyze_banksia_offspring_stages as m

def test_missing_not_death():
    e={(i+1,t):{"n":10,"yes":6} for i,t in enumerate(m.ARMS)}
    l=[{"mother":1,"treatment":"Open","alive":1},
       {"mother":1,"treatment":"Open","alive":0},
       {"mother":1,"treatment":"Open","alive":None}]
    g,a,x,y=m.aggregate(e,l)
    assert g[1,"Open"]["sown_alive_bounds"]==[.1,.9]

def test_maternal_identity():
    assert m.mother("CATO__01")==m.mother("CATO_1")==1
    with pytest.raises(ValueError):
        m.mother("CATO_1_other")

def test_composite_not_exact_count():
    a=m.menziesii()
    assert a["table3"]["HP"]["published_surviving_seedling_per_cone_ratio"]==pytest.approx(.06/1.65)
    assert a["table3"]["HP"]["arithmetic_seedling_per_1000_flowers"]==pytest.approx(.00006)
