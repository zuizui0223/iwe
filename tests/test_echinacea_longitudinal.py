import sys,io,zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import probe_echinacea_longitudinal as m

def item(id="11299/271643",title="Supporting data: outcrossing distance depend on parental flowering phenology"):
    return {"type":"item","uuid":"abc","name":title,"handle":id,"metadata":{"dc.title":[{"value":title}]}}

def test_identity_gate_rejects_neighbor_record():
    assert m.verified_item({"_embedded":{"indexableObject":item()}},m.TITLE25,m.HANDLE)["uuid"]=="abc"
    with pytest.raises(ValueError):m.verified_item(item("11299/271644"),m.TITLE25,m.HANDLE)

def test_no_coordinates_or_row_values_in_receipt():
    z=m.table_schema(b"id,latitude,heads\r\nabc,45.123,4\r\ndef,NA,0\r\n","obs.csv")
    assert z["rows"]==2 and z["missing_counts"]==[0,1,0]
    assert "45.123" not in str(z) and "abc" not in str(z)

def test_zip_inventory_not_extract():
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:z.writestr("../x.csv","a,b\n1,2\n")
    v=m.inspect(b.getvalue(),"data.zip")
    assert v["archive_members"][0]["schema"]["rows"]==1
