"""Retrieve pinned Barbot 2026 author files and expose their actual schema."""
from __future__ import annotations
import argparse, csv, hashlib, io, json, shlex, re
from pathlib import Path
from urllib.request import Request,urlopen
ROOT="https://zenodo.org/records/21628183/files/"
FILES={
    "data_ABPOLL_ID_resume.txt":"bbaede05f2d1b04116e101d836ccbc55",
    "data_ABPOLL_fix10_paternities.txt":"5bfd3470762f40daa7f87268cb580bcf",
    "data_ABPOLL_observations.txt":"ab3885bc686d4d81c5ea3e8551ed593a",
    "script_ABPOLL_main_analyses.R":"52b2bdf6cc591f10b0a145826179370c",
    "README.txt":"fe32260ef18b1eeef653c2d4c41e8835",
}
def source(name,root=None):
    if root:
        raw=(root/name).read_bytes()
    else:
        with urlopen(Request(ROOT+name+"?download=1",headers={"User-Agent":"IWE-source-replay/1.0"}),timeout=45) as r:
            raw=r.read(2_000_001)
    if hashlib.md5(raw).hexdigest()!=FILES[name]:
        raise ValueError("original Zenodo file checksum mismatch: "+name)
    return raw

def table(raw):
    lines=raw.decode("utf-8-sig").splitlines()
    hdr=shlex.split(lines[0])
    rows=[shlex.split(s) for s in lines[1:] if s.strip()]
    if len(set(hdr))!=len(hdr) or any(len(row)!=len(hdr) for row in rows):
        raise ValueError(("ambiguous or ragged table",len(hdr),sorted({len(row) for row in rows})))
    return hdr, [dict(zip(hdr,r)) for r in rows]

def inventory(root=None):
    out={}
    for name,digest in FILES.items():
        raw=source(name,root)
        if name.startswith("data_"):
            h,r=table(raw)
            focus=[k for k in h if not re.search(r"co(?:[0-9]+|inf)",k,re.I)]
            # All source headers and a limited number of non-carryover example fields.
            o={"md5":digest,"n_rows":len(r),"n_columns":len(h),"columns":h,
               "first_rows":[{k:x[k] for k in focus[:65]} for x in r[:4]]}
            for k in h:
                if k.lower() in ("session","poll_treat_factor","poll_treat","poll_treat_num","treatment","type"):
                    o.setdefault("levels",{})[k]=sorted({x[k] for x in r})
        else:
            lines=raw.decode("utf-8-sig").splitlines()
            matches=[i for i,l in enumerate(lines) if re.search(r"prop_seed|fix10_paternities|nb_visit|nb_dist_vis|read.table|selfing|nb_seed",l,re.I)]
            idx=sorted({j for i in matches[:70] for j in range(max(0,i-1),min(len(lines),i+2))})
            o={"md5":digest,"n_lines":len(lines),"selected_lines":[[i+1,lines[i][:500]] for i in idx]}
        out[name]=o
    return {"doi":"10.5281/zenodo.21628183","files":out,"scope":"original source inventory, no inferred variable meanings or model results"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source-dir",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();v=inventory(a.source_dir);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(v,ensure_ascii=False))
