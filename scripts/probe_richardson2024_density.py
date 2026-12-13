"""Inspect the official companion Figshare v1 files without emitting coordinates.
The Richardson 2024 programme overlaps the Waananen natural cohort.
No unverified join or independent study credit.
"""
import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
from collections import Counter
DOI="10.6084/m9.figshare.23808870.v1"
URL="https://api.figshare.com/v2/articles/23808870/versions/1"
CAP=25_000_000
HOSTS={"api.figshare.com","figshare.com","ndownloader.figshare.com","s3-eu-west-1.amazonaws.com","s3.amazonaws.com"}
def fetch(url):
    if urlparse(url).scheme!="https" or urlparse(url).hostname not in HOSTS:raise ValueError("unexpected source host")
    with urlopen(Request(url,headers={"User-Agent":"IWE-source-inventory/1.0"}),timeout=30) as f:
        b=f.read(CAP+1)
        if len(b)>CAP:raise ValueError("file cap exceeded")
        return b
def schema(b,name):
    if Path(name).suffix.lower() not in (".csv",".tsv",".txt"):return None
    s=b.decode("utf-8-sig",errors="strict")
    if "\x00" in s or s.lstrip().startswith("<"):return None
    try:d=csv.Sniffer().sniff(s[:12000],delimiters=",;\t").delimiter
    except csv.Error:return {"kind":"text","lines":len(s.splitlines())}
    reader=csv.reader(io.StringIO(s,newline=""),delimiter=d)
    h=next(reader,[]);n=0;ragged=0;missing=[0]*len(h)
    for r in reader:
        if not r:continue
        n+=1
        if len(r)!=len(h):ragged+=1;continue
        for i,x in enumerate(r):missing[i]+=x.strip().lower() in ("","na","nan","null")
    return {"kind":"table","columns":h,"rows":n,"ragged":ragged,"missing":missing}
def inspect(b,name):
    if name.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            if len(z.infolist())>200 or sum(x.file_size for x in z.infolist())>100_000_000:raise ValueError("archive cap exceeded")
            return {"members":[{"name":x.filename,"size":x.file_size,"sha256":hashlib.sha256(z.read(x)).hexdigest(),"schema":schema(z.read(x),x.filename)} for x in z.infolist() if not x.is_dir() and x.file_size<=CAP]}
    return {"schema":schema(b,name)}
def run():
    try:
        meta=json.loads(fetch(URL))
        if str(meta.get("doi","")).lower()!=DOI:raise ValueError("source DOI mismatch")
        if "juvenile survival" not in meta.get("title","").lower():raise ValueError("source title mismatch")
    except Exception as e:return {"status":"manifest_held","doi":DOI,"error":str(e)[:300]}
    out={"status":"manifest_verified","doi":DOI,"title":meta["title"],"files":[]}
    for f in meta.get("files",[]):
        r={"name":f["name"],"id":f["id"],"size":f["size"],"md5":f.get("computed_md5") or f.get("supplied_md5")}
        try:
            b=fetch(f.get("downloadUrl") or f["download_url"])
            if len(b)!=r["size"] or not r["md5"] or hashlib.md5(b).hexdigest()!=r["md5"]:raise ValueError("source hash/size mismatch")
            r.update(status="verified_bytes",sha256=hashlib.sha256(b).hexdigest(),**inspect(b,r["name"]))
        except Exception as e:r.update(status="held",error=str(e)[:300])
        out["files"].append(r)
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    z=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(z,indent=2)+"\n");print(json.dumps(z))
