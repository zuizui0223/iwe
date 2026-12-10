import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from probe_soley_breeding_traits import scan,TARGET
def test_exact_binomial_or_separate_genus_species():
    x=scan([["Species","trait"],[TARGET[0],"SI"],["Helianthus","pauciflorus","PSC"],["Helianthus sp.","SI"],["Rudbeckia hirta var. x","SC"]])
    assert x["matched_rows"]==2
    assert [v["species"] for v in x["matches"]]==[[TARGET[0]],[TARGET[2]]]

import pytest
import analyze_soley_breeding_traits as a

def test_common_plots_use_both_species_and_exclude_bad_cells():
    p=[{"plot":1,"sp":"RudHir","bad":False},{"plot":2,"sp":"RudHir","bad":False},
       {"plot":1,"sp":"HelHel","bad":True},{"plot":3,"sp":"HelHel","bad":False}]
    assert a.matched(p,"RudHir","HelHel",False)[0]==[1]
    assert a.matched(p,"RudHir","HelHel",True)[0]==[]

def test_zero_germinants_are_not_zero_log_ratio():
    x=[{"plot":1,"sp":"A","cs":10,"es":5,"cg":3,"eg":0}]
    y=[{"plot":1,"sp":"B","cs":10,"es":5,"cg":3,"eg":3}]
    q=a.difference(x,y)
    assert q["ratio_difference"]==-2
    assert q["log_ratio_contrast"] is None

def test_traits_are_not_imputed():
    assert a.TRAITS["RatPin"]["status"]=="unresolved"
    assert a.TRAITS["RudHir"]["status"]!="reported_self_incompatible"
