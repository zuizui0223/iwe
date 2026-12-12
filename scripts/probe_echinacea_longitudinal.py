"""Retrieve official DRUM Echinacea records and inventory the released tables.
No private credentials, raw geographic coordinates, assumed identities, or
outcome estimates from access failure. Never execute downloaded author code.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,re,zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode,urlparse,urljoin
from urllib.request import Request,urlopen
from urllib.error import HTTPError

HOST="conservancy.umn.edu"
ROOT="https://"+HOST+"/server/api"
HANDLE="11299/271643"
DOI24="10.13020/b74k-7f48"
TITLE25="outcrossing distance depend on parental flowering phenology"
TITLE24="juvenile mortality overwhelms benefits of mating potential"
MAX_BYTES=35_000_000

def fetch(url,cap=MAX_BYTES):
    p=urlparse(url)
    if p.scheme!="https" or p.hostname not in (HOST,"hdl.handle.net","api.datacite.org","doi.org"):
        raise ValueError("not an approved official endpoint")
    with urlopen(Request(url,headers={"User-Agent":"IWE reproducibility source audit/1.0",
                                     "Accept":"application/json, application/octet-stream, */*"}),timeout=15) as f:
        if urlparse(f.geturl()).hostname not in (HOST,"hdl.handle.net","api.datacite.org","doi.org"):
            raise ValueError("unexpected redirected host")
        raw=f.read(cap+1)
        if len(raw)>cap:raise ValueError("source exceeds cap")
        return raw,f.geturl()

def get_json(url):
    raw,final=fetch(url,2_000_000)
    return json.loads(raw.decode("utf-8")),final

def record_error(e):
    return {"type":type(e).__name__,"http_status":getattr(e,"code",None),"detail":str(e)[:250]}

def objects(z):
    """Only candidate DSpace item objects, not arbitrary nested names."""
    if isinstance(z,dict):
        if z.get("type")=="item" and z.get("uuid") and isinstance(z.get("metadata"),dict):
            yield z
        for v in z.values():yield from objects(v)
    elif isinstance(z,list):
        for v in z:yield from objects(v)

def verified_item(z,title,identifier):
    found={}
    for a in objects(z):
        name=str(a.get("name",""))
        titles=[r.get("value","") for r in a["metadata"].get("dc.title",[])]
        identity=" ".join([str(a.get("handle",""))]+[str(r.get("value","")) for k,v in a["metadata"].items() if "identifier" in k for r in v])
        if title in (" ".join([name]+titles)).casefold() and identifier.casefold() in identity.casefold():
            found[a["uuid"]]=a
    if len(found)!=1:raise ValueError("no unique title+identifier-verified item in response")
    return next(iter(found.values()))

def link(z,k):
    href=z.get("_links",{}).get(k,{}).get("href")
    if not isinstance(href,str):return None
    u=urljoin(ROOT+"/",href)
    if urlparse(u).hostname!=HOST or urlparse(u).scheme!="https":raise ValueError("nonrepository link")
    return u

def find_item(identifier,title):
    # Bounded documented public APIs; no attempt to evade access controls.
    urls=[ROOT+"/pid/find?"+urlencode({"id":identifier}),
          ROOT+"/discover/search/objects?"+urlencode({"query":'"'+identifier+'"',"size":20}),
          ROOT+"/discover/search/objects?"+urlencode({"query":'"'+title+'"',"size":20})]
    errors=[]
    for u in urls:
        try:
            z,_=get_json(u)
            return verified_item(z,title,identifier),errors
        except Exception as e:
            errors.append({"url":u,**record_error(e)})
    return None,errors

def table_schema(raw,name):
    suffix=Path(name).suffix.lower()
    if suffix not in (".csv",".tsv",".txt"):return None
    try:
        s=raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        s=raw.decode("cp1252")
    if "\x00" in s or s.lstrip().startswith("<"):return None
    if suffix==".txt" and not re.search(r"[,;\t]",s.splitlines()[0] if s else ""):
        return {"kind":"text","lines":len(s.splitlines())}
    try:
        delimiter="\t" if suffix==".tsv" else csv.Sniffer().sniff(s[:10000],delimiters=",;\t").delimiter
    except csv.Error:
        return {"kind":"text","lines":len(s.splitlines())}
    rows=csv.reader(io.StringIO(s,newline=""),delimiter=delimiter)
    header=next(rows,[])
    if not header:return None
    n=0;ragged=0
    missing=[0]*len(header)
    for row in rows:
        if not row:continue
        n+=1
        if len(row)!=len(header):ragged+=1;continue
        for j,x in enumerate(row):missing[j]+=x.strip().casefold() in ("","na","nan","null")
    return {"kind":"delimited","columns":header,"rows":n,"ragged_rows":ragged,"missing_counts":missing}
    
def inspect(raw,name):
    if name.lower().endswith(".zip"):
        result=[]
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            members=z.infolist()
            if len(members)>200 or sum(m.file_size for m in members)>100_000_000:
                raise ValueError("archive exceeds inventory limits")
            for m in members:
                if m.is_dir():continue
                # Do not extract paths or execute code. No row values in logs.
                rec={"name":m.filename,"bytes":m.file_size}
                if m.file_size<=MAX_BYTES:
                    b=z.read(m)
                    rec["sha256"]=hashlib.sha256(b).hexdigest()
                    rec["schema"]=table_schema(b,m.filename)
                result.append(rec)
        return {"archive_members":result}
    return {"schema":table_schema(raw,name)}

def item_files(item):
    u=link(item,"bundles") or ROOT+"/core/items/"+item["uuid"]+"/bundles"
    z,_=get_json(u)
    bundles=z.get("_embedded",{}).get("bundles",[])
    b=[v for v in bundles if v.get("name")=="ORIGINAL"]
    if len(b)!=1:raise ValueError("no unique ORIGINAL bundle")
    u=link(b[0],"bitstreams") or ROOT+"/core/bundles/"+b[0]["uuid"]+"/bitstreams"
    z,_=get_json(u)
    if z.get("page",{}).get("totalPages",1)>1:raise ValueError("paginated manifest requires inspection")
    return z.get("_embedded",{}).get("bitstreams",[])

def file_receipt(f):
    name=f.get("name")
    out={"name":name,"uuid":f.get("uuid"),"size":f.get("sizeBytes"),"checksum":f.get("checkSum")}
    try:
        u=link(f,"content")
        if not u:raise ValueError("no public content link")
        if f.get("sizeBytes",0)>MAX_BYTES:raise ValueError("file exceeds cap")
        raw,_=fetch(u)
        c=f.get("checkSum") or {}
        alg=str(c.get("checkSumAlgorithm","")).lower().replace("-","")
        declared=c.get("value")
        if alg not in ("md5","sha1","sha256") or not declared:
            raise ValueError("no supported declared checksum")
        if hashlib.new(alg,raw).hexdigest().lower()!=declared.lower():
            raise ValueError("repository checksum mismatch")
        if f.get("sizeBytes") is not None and len(raw)!=f["sizeBytes"]:
            raise ValueError("repository size mismatch")
        out.update(status="verified_original_bytes",sha256=hashlib.sha256(raw).hexdigest(),**inspect(raw,name))
    except Exception as e:
        out.update(status="held",error=record_error(e))
    return out

def run_one(identifier,title):
    item,attempts=find_item(identifier,title)
    out={"identifier":identifier,"attempts":attempts,"status":"item_unavailable","files":[]}
    if item is None:return out
    out.update(status="verified_item",uuid=item["uuid"],title=item.get("name"),handle=item.get("handle"))
    try:
        f=item_files(item)
        if not f:raise ValueError("empty original bundle")
        out["status"]="manifest_verified"
        with ThreadPoolExecutor(max_workers=4) as ex:out["files"]=list(ex.map(file_receipt,f))
    except Exception as e:out["manifest_error"]=record_error(e)
    return out

def run():
    with ThreadPoolExecutor(max_workers=2) as ex:
        a=ex.submit(run_one,HANDLE,TITLE25)
        b=ex.submit(run_one,DOI24,TITLE24)
        result={"waan2025":a.result(),"waan2024":b.result()}
    return {"sources":result,"source_data_rows_analyzed":0,"new_strict_h1_effects":0,
            "scope":"Inventory only. No individual paternity, phenology, fitness or coordinates exposed or joined. 2024 natural cohort is a separate design, not a substitute or established independent replication."}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    v=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
    print(json.dumps(v,allow_nan=False))
