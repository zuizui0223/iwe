"""Source-gated independent mating-system and pollinator-contribution inventory.

Only exact target species names in original, DOI-verified sources. This first
pass exposes source rows/headers, not inferred trait categories or regression.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
from openpyxl import load_workbook

TARGET=("Helianthus grosseserratus","Heliopsis helianthoides","Helianthus pauciflorus",
        "Ratibida pinnata","Rudbeckia hirta","Symphyotrichum laeve",
        "Symphyotrichum novae-angliae","Verbena stricta")
S3="https://pmc-oa-opendata.s3.amazonaws.com"
FERRER="10.1093/aob/mcae056"
RODGER="10.6084/m9.figshare.14607882"

def fetch(url,cap=30_000_000):
    if urlparse(url).scheme!="https" or urlparse(url).hostname not in {
            "pmc-oa-opendata.s3.amazonaws.com","api.figshare.com",
            "figshare.com","ndownloader.figshare.com"}:
        raise ValueError("unapproved official source URL")
    with urlopen(Request(url,headers={"User-Agent":"IWE-source-audit/1.0"}),timeout=25) as f:
        raw=f.read(cap+1)
    if len(raw)>cap:
        raise ValueError("source exceeds byte cap")
    return raw

def normal(v):
    return " ".join(str(v).strip().replace("_"," ").casefold().split())

def scan(table):
    """Extract target-name matches and headers, retaining source row grain."""
    hits=[]
    rows=[]
    i=0
    for i,r in enumerate(table,1):
        r=[v if v is None or isinstance(v,(str,int,float,bool)) else str(v) for v in r]
        if i<=6 and any(v is not None for v in r):
            rows.append({"row":i,"values":r[:65]})
        names=[name for name in TARGET if normal(name) in {normal(v) for v in r if v is not None}
               or normal(name) in {normal(str(r[j])+" "+str(r[j+1])) for j in range(len(r)-1)
                                   if r[j] is not None and r[j+1] is not None}]
        if names:
            hits.append({"row":i,"species":names,"values":r[:65]})
    return {"headers":rows,"rows_including_header":i,"matched_rows":len(hits),"matches":hits[:80],
            "matches_truncated":len(hits)>80}

def inspect(raw,name):
    if name.lower().endswith(".xlsx"):
        wb=load_workbook(io.BytesIO(raw),data_only=True,read_only=True)
        return [{"sheet":s.title,**scan(s.values)} for s in wb.worksheets]
    if name.lower().endswith((".csv",".tsv",".txt")):
        try:
            content=raw.decode("utf-8-sig",errors="strict")
            encoding="utf-8-sig"
        except UnicodeDecodeError:
            # The official checksum was checked before decode; the 2021
            # author table contains legacy Western European text.
            content=raw.decode("cp1252",errors="strict")
            encoding="cp1252"
        if "\x00" in content:
            raise ValueError("binary file is not a text table")
        if content.lstrip().startswith("<"):
            raise ValueError("HTML instead of data")
        try:
            delim=csv.Sniffer().sniff(content[:12000],delimiters=",;\t").delimiter
        except csv.Error:
            delim="\t" if "\t" in content else ","
        return [{"sheet":name,"encoding":encoding,**scan(csv.reader(io.StringIO(content),delimiter=delim))}]
    return []

def ferrer():
    last="no verified article version"
    for v in (1,2,3):
        try:
            meta=json.loads(fetch(f"{S3}/metadata/PMC11805948.{v}.json",200000))
            if str(meta.get("pmcid","")).upper()!="PMC11805948" or str(meta.get("doi","")).lower()!=FERRER:
                continue
            if not meta.get("license_code"):
                raise ValueError("missing source license")
            root=ET.fromstring(fetch(f"{S3}/?list-type=2&prefix=PMC11805948.{v}/",500000))
            keys=[e.text for e in root.iter() if e.tag.split("}")[-1]=="Key" and e.text]
            candidates=[k for k in keys if k.lower().endswith(".xlsx") and "supplementary_data" in k.lower()]
            if len(candidates)!=1:
                raise ValueError(("unexpected supplementary list",keys))
            from urllib.parse import quote
            raw=fetch(S3+"/"+quote(candidates[0],safe="/"))
            return {"doi":FERRER,"version":v,"license":meta["license_code"],"object":candidates[0],
                    "sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),
                    "tables":inspect(raw,candidates[0]),"status":"verified_source_inventory"}
        except Exception as e:
            last=str(e)
    return {"doi":FERRER,"status":"unavailable","detail":last}

def rodger():
    meta=json.loads(fetch("https://api.figshare.com/v2/articles/14607882",1000000))
    if str(meta.get("doi","")).lower()!=RODGER+".v1":
        raise ValueError("Figshare DOI mismatch")
    files=[]
    for f in meta.get("files",[]):
        name=f["name"]
        rec={"name":name,"size":f.get("size"),"md5":f.get("computed_md5") or f.get("supplied_md5")}
        if (name.lower().endswith((".csv",".tsv",".xlsx")) or name=="S1_README.md") and int(f.get("size",0))<=20_000_000:
            try:
                raw=fetch(f["downloadUrl"] if "downloadUrl" in f else f["download_url"])
                if name=="S3_pc_publish.csv" and rec["md5"]!="2e16349bb80d7337fed63096424d6392":
                    raise ValueError("Rodger source manifest checksum changed")
                if not rec["md5"] or hashlib.md5(raw).hexdigest()!=rec["md5"]:
                    raise ValueError("MD5 mismatch or missing")
                if name=="S1_README.md":
                    rec.update({"status":"verified","readme":raw.decode("utf-8-sig",errors="replace")[:12000]})
                elif name=="S4_pc_metadata.csv":
                    rec.update({"status":"verified","metadata":raw.decode("utf-8-sig",errors="strict")})
                else:
                    rec.update({"status":"verified","tables":inspect(raw,name)})
            except Exception as e:
                rec.update({"status":"blocked","detail":str(e)[:300]})
        files.append(rec)
    return {"doi":meta["doi"],"title":meta.get("title"),"version":meta.get("version"),
            "files":files,"status":"source_inventory"}

def run():
    result={}
    for k,f in (("ferrer",ferrer),("rodger",rodger)):
        try:
            result[k]=f()
        except Exception as e:
            result[k]={"status":"unavailable","detail":str(e)[:500]}
    return {"target_species":TARGET,"sources":result,"trait_regression_run":False,
            "scope":"Exact source inventory only; no inferred mating system, auto-fertility, or missing trait imputation."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    r=run()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(r,indent=2,ensure_ascii=False,default=str)+"\n")
    print(json.dumps(r,ensure_ascii=False,default=str))
