"""Oreocallis 2016: bounded public Dryad receipt and conditional substitution.
No figure digitization, no circumvention of authenticated download gates,
no same-plot join or inferred per-visit effectiveness.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse, quote
from urllib.request import Request, urlopen

DOI="10.5061/dryad.78250"
API="https://datadryad.org"
EXPECTED={"brix_robbingplots.csv","ov_glmm_nozero.csv","visitation_robbedplots.csv","maternal reproduction.csv"}
R=(20.9,9.3,32.6,8.1,5.8,14.0)
U=(63.4,13.4,13.4,2.4,1.0,2.4)
# The paper's Fig 3B caption and Methods distinguish positive observations.
Q_ILLUSTRATION=.53/1.07


def threshold(q,p_r,p_u):
    """x is alternative/dominant efficacy in a two-guild linear service model.
    None means no finite nonnegative x restores control at these inputs
    when q*p_r < p_u and the other visitor count has not increased."""
    if not 0<q or not 0<=p_r<1 or not 0<=p_u<1:
        raise ValueError("invalid scenario")
    d=p_u-q*p_r
    a=q*(1-p_r)-(1-p_u)
    if d<=0:
        return {"dominant_alone_sufficient":True,"min_alternative_relative_efficacy":0.0}
    return {"dominant_alone_sufficient":False,
            "min_alternative_relative_efficacy":d/a if a>0 else None,
            "alternative_count_ratio":q*(1-p_r)/(1-p_u)}


def scenarios():
    identified_r=R[0]/sum(R)
    identified_u=U[0]/sum(U)
    # Table 1 displayed percentages do not sum to 100. Figure 4 includes
    # unidentified visitors. These are alternative denominator assumptions,
    # not reconstructed event counts or a measured total visitation ratio.
    versions={"listed_taxa_only":(identified_r,identified_u),
              "unlisted_share_all_alternative":(R[0]/100,U[0]/100),
              "unlisted_share_all_dominant":((100-sum(R)+R[0])/100,(100-sum(U)+U[0])/100),
              "worst_case_unlisted_assignment":((100-sum(R)+R[0])/100,U[0]/100),
              "best_case_unlisted_assignment":(R[0]/100,(100-sum(U)+U[0])/100)}
    panels={}
    for name,(pr,pu) in versions.items():
        panels[name]={"p_robbed":pr,"p_unrobbed":pu,"q_min_for_alternative_count_increase":(1-pu)/(1-pr),
                      "conditional_caption_ratio_scenario":threshold(Q_ILLUSTRATION,pr,pu),
                      "grid":[{"q":q,**threshold(q,pr,pu)} for q in (.35,.45,.5,.6,.75,1.0)]}
    return {"table_1_percentages":{"robbed":R,"unrobbed":U},
            "caption_positive_observation_ratio_illustration":Q_ILLUSTRATION,
            "scenarios":panels,
            "scope":"Hypothetical total-effort-standardized q, equal within-guild efficacy and linear service; caption ratio is NOT verified as q. No realized compensation, threshold estimate, causal mediation or H1 promotion."}


def official_fetch(url,max_bytes=4_000_000):
    host=urlparse(url).hostname
    if urlparse(url).scheme!="https" or host!="datadryad.org":
        raise ValueError("not an official Dryad API entry URL")
    req=Request(url,headers={"User-Agent":"IWE public scientific data audit/1.0","Accept":"application/json, text/csv, application/octet-stream, */*"})
    with urlopen(req,timeout=16) as resp:
        raw=resp.read(max_bytes+1)
        if len(raw)>max_bytes:
            raise ValueError("response too large")
        return raw,resp.headers.get("Content-Type","")


def api_link(obj,key):
    value=obj.get("_links",{}).get(key)
    if isinstance(value,dict):
        href=value.get("href")
        if isinstance(href,str) and href.startswith("/api/v2/"):
            return API+href
        if isinstance(href,str) and href.startswith(API+"/api/v2/"):
            return href
    return None


def csv_summary(raw):
    decoded=raw.decode("utf-8-sig")
    if decoded.lstrip().startswith("<"):
        raise ValueError("received HTML rather than source CSV")
    table=list(csv.reader(io.StringIO(decoded)))
    if len(table)<2 or len(table[0])<2:
        raise ValueError("unexpected CSV structure")
    if any(len(row)!=len(table[0]) for row in table[1:] if row):
        raise ValueError("ragged CSV")
    return {"columns":table[0],"n_rows":sum(bool(row) for row in table[1:]),
            "first_rows":table[1:4]}


def probe():
    receipt={"doi":DOI,"metadata_status":"unavailable","files":[],"verified_csv_count":0}
    def get_json(url):
        raw,_=official_fetch(url)
        return json.loads(raw.decode("utf-8"))
    entry=API+"/api/v2/datasets/"+quote("doi:"+DOI,safe="")
    try:
        m=get_json(entry)
        if str(m.get("identifier","")).removeprefix("doi:").lower()!=DOI:
            raise ValueError("source DOI mismatch")
        receipt["metadata_status"]="verified_doi"
        receipt["dataset_title"]=m.get("title")
        receipt["version_number"]=m.get("versionNumber")
        version=api_link(m,"stash:version")
        if version:
            v=get_json(version)
        else:
            v=m
        files_url=api_link(v,"stash:files") or api_link(m,"stash:files")
        if not files_url:
            raise ValueError("no official files link")
        listing=get_json(files_url)
        files=listing.get("_embedded",{}).get("stash:files",[])
        if not isinstance(files,list):
            raise ValueError("unexpected file listing")
        receipt["manifest"]=[{"path":f.get("path"),"size":f.get("size"),"digest":f.get("digest"),"digestType":f.get("digestType")} for f in files]
        for f in files:
            name=f.get("path","").split("/")[-1]
            if name.lower() not in EXPECTED:
                continue
            record={"name":name}
            url=api_link(f,"stash:download")
            if not url:
                record["status"]="no_public_download_link"
            else:
                try:
                    raw,typ=official_fetch(url)
                    digest=f.get("digest")
                    digest_type=str(f.get("digestType","")).lower().replace("-","")
                    if not digest or digest_type not in {"md5","sha1","sha256"}:
                        raise ValueError("no supported official content digest")
                    if hashlib.new(digest_type,raw).hexdigest().lower()!=str(digest).lower():
                        raise ValueError("official digest mismatch")
                    record.update(csv_summary(raw))
                    record.update({"status":"verified_original_csv","sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
                    receipt["verified_csv_count"]+=1
                except (HTTPError,URLError,TimeoutError,ValueError) as exc:
                    record.update({"status":"blocked_or_invalid","error":type(exc).__name__,"http_status":getattr(exc,"code",None),"detail":str(exc)[:240]})
            receipt["files"].append(record)
    except (HTTPError,URLError,TimeoutError,ValueError,KeyError,TypeError) as exc:
        receipt["error"]={"type":type(exc).__name__,"http_status":getattr(exc,"code",None),"detail":str(exc)[:240]}
    receipt["same_unit_chain_verified"]=False
    return receipt


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--skip-network",action="store_true")
    args=p.parse_args()
    result={"conditional_substitution":scenarios(),"dryad":None if args.skip_network else probe()}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,allow_nan=False))
