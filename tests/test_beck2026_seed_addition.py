import hashlib,json
import pytest
from scripts.probe_beck2026_seed_addition import API,DOI,inventory,describe

def mock(b,expected=None):
    f={"id":1,"name":"data.csv","size":len(b),"computed_md5":expected or hashlib.md5(b).hexdigest(),"downloadUrl":"https://example.org/file"}
    meta={"doi":DOI+".v2","version":2,"title":"Seedling recruitment after fire: microsites","authors":[{"full_name":"Jared Beck"},{"full_name":"Stuart Wagenius"}],"files":[f]}
    def fetch(url):
        if url==API:return json.dumps({"version":2}).encode()
        if url==API+"/versions/2":return json.dumps(meta).encode()
        if url==f["downloadUrl"]:return b
        raise AssertionError(url)
    return fetch

def test_source_gate():
    r=inventory(mock(b"a,b\r\n1,2\r\n"))
    assert r["source_version"]==2 and r["new_strict_h1_effects"]==0
    assert r["files"][0]["data_rows"]==1 and r["files"][0]["columns"]==["a","b"]

def test_checksum_fail_closed():
    with pytest.raises(ValueError,match="checksum"):
        inventory(mock(b"x,y\n",expected="0"*32))

def test_row_width_audit():
    assert describe("x.csv",b"a,b\n1,2\n3\n")["row_widths"]=={"2":1,"1":1}
