"""Retrieve and inventory a published workbook; never infer missing data or labels."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
from openpyxl import load_workbook

URL = "https://zenodo.org/records/4969330/files/Koski%20et%20al.%202018_Data_ProcRoySoc.xlsx?download=1"
MD5 = "2d26307743e8a22384781854b8f2f33b"

def read_workbook():
    with urlopen(Request(URL, headers={"User-Agent": "IWE-source-replay/1.0"}), timeout=45) as r:
        raw = r.read(2_000_001)
    if len(raw) > 2_000_000 or hashlib.md5(raw).hexdigest() != MD5:
        raise ValueError("STOP: publisher workbook bytes do not match pinned Zenodo checksum")
    return load_workbook(io.BytesIO(raw), read_only=True, data_only=True)

def inventory(wb):
    result = {"md5": MD5, "source": URL, "sheets": []}
    for ws in wb.worksheets:
        first = list(ws.iter_rows(min_row=1, max_row=min(1, ws.max_row), values_only=True))
        # Source metadata and column structure are sufficient for adjudicating a join.
        entry = {"name": ws.title, "rows": ws.max_row, "columns": ws.max_column,
                 "header": list(first[0]) if first else []}
        if "meta" in ws.title.lower():
            entry["metadata"] = [list(row) for row in ws.iter_rows(values_only=True) if any(x is not None for x in row)]
        result["sheets"].append(entry)
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    result = inventory(read_workbook())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, default=str, indent=2) + "\n")
    for s in result["sheets"]:
        print(json.dumps(s, default=str, ensure_ascii=False))
