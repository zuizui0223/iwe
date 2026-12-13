"""Inventory the original Beck & Wagenius seed-addition experiment.
No raw data are published by this probe and no effect is admitted.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,json,re,zipfile
from pathlib import Path
from urllib.request import Request,urlopen

ARTICLE=27320373
DOI="10.6084/m9.figshare.27320373"
API=f"https://api.figshare.com/v2/articles/{ARTICLE}"
MAX_BYTES=100_000_000

def get(url):
    with urlopen(Request(url,headers={"User-Agent":"IWE research source audit"}),timeout=45) as r:
        b=r.read(MAX_BYTES+1)
    if len(b)>MAX_BYTES:raise ValueError("file exceeds bounded probe")
    return b

def describe(name,b):
    suffix=Path(name).suffix.lower()
    info={"name":name,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
    if suffix in (".csv",".tsv",".txt"):
        try: s=b.decode("utf-8-sig")
        except UnicodeDecodeError:
            info["text_decoding"]="not utf8; held";return info
        if suffix in (".csv",".tsv"):
            try:
                reader=csv.reader(io.StringIO(s,newline=""),delimiter="\t" if suffix==".tsv" else ",")
                header=next(reader,[])
                widths={}
                for row in reader:
                    if not row:continue
                    k=str(len(row));widths[k]=widths.get(k,0)+1
                info.update({"columns":header,"data_rows":sum(widths.values()),"row_widths":widths})
            except csv.Error as e:info["parse_hold"]=str(e)
        else:info["lines"]=len(s.splitlines())
    if suffix==".zip":
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            members=z.infolist()
            if sum(f.file_size for f in members)>MAX_BYTES:raise ValueError("archive exceeds bounded probe")
            info["members"]=[describe(f.filename,z.read(f)) if Path(f.filename).suffix.lower() in (".csv",".tsv",".txt",".r",".rmd") else {"name":f.filename,"bytes":f.file_size} for f in members if not f.is_dir()]
    if suffix in (".r",".rmd"):
        try: s=b.decode("utf-8-sig")
        except UnicodeDecodeError:info["text_decoding"]="not utf8; held";return info
        info["lines"]=len(s.splitlines())
        info["literal_data_paths"]=sorted(set(re.findall(r'["\']([^"\'\n]+\.(?:csv|tsv|rds|xlsx|RData))["\']',s,re.I)))
    return info

def inventory(fetch=get):
    latest=json.loads(fetch(API))
    v=int(latest["version"])
    if v<1:raise ValueError("missing source version")
    meta=json.loads(fetch(API+"/versions/"+str(v)))
    title=meta["title"].lower()
    doi=meta["doi"].lower()
    if doi not in (DOI,DOI+".v"+str(v)) or not ("recruitment" in title and ("microsite" in title or "fire" in title)):
        raise ValueError("source identity mismatch")
    authors=[x.get("full_name","") for x in meta["authors"]]
    if not all(any(n in a.lower() for a in authors) for n in ("beck","wagenius")):raise ValueError("source authors mismatch")
    if int(meta["version"])!=v:raise ValueError("source version mismatch")
    files=[]
    seen=set()
    for f in meta["files"]:
        if f["id"] in seen:raise ValueError("duplicate source file id")
        seen.add(f["id"])
        url=f.get("downloadUrl") or f.get("download_url")
        if not url or not url.startswith("https://"):raise ValueError("no secure source download URL")
        b=fetch(url)
        md5=hashlib.md5(b).hexdigest()
        expected=f.get("computed_md5") or f.get("supplied_md5")
        if not expected or md5!=expected.lower() or len(b)!=int(f["size"]):
            raise ValueError("source size/checksum mismatch")
        if any(f.get(k) and f[k].lower()!=md5 for k in ("computed_md5","supplied_md5")):raise ValueError("inconsistent source checksum")
        files.append({"id":f["id"],"md5":md5,**describe(f["name"],b)})
    if not files:raise ValueError("empty source")
    return {"source_doi":doi,"source_version":v,"title":meta["title"],"authors":authors,"files":files,"status":"inventory_only","new_strict_h1_effects":0}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    result=inventory()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,allow_nan=False))
