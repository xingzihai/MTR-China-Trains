"""Load shared edit tables for the motion graphics renderer."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import csv
import sys
home = Path(__file__).resolve().parents[1]
edit = home.parents[2] / "film/edit"
sys.path.insert(0,str(edit))
from cut import timeline

def records(name):
    with (home/name).open(encoding="utf-8-sig") as f:
        return {r[-1]:r for r in list(csv.reader(f,delimiter="\t"))[1:]}

ledger = records("逐拍表.tsv")
travel = records("沿线图录.tsv")
numbers = {"all":170,"short":64}
names = {k:(v[3],v[4]) for k,v in ledger.items()}
fleet = {}
rows = {}
for key,n in numbers.items():
    clips = timeline(n)[1:-2]
    fleet[key] = [c.key for c in clips]
    with (edit/f"{n}.tsv").open(encoding="utf-8-sig") as f:
        rows[key]=list(csv.DictReader(f,delimiter="\t"))
    for i,c in enumerate(clips):
        row = ledger[c.key]
        assert c.speed==int(row[5]) and c.start==round(float(row[1 if n==170 else 2])*60)
        assert travel[c.key][0:3]==row[0:3]
if __name__ == "__main__":
    print("Validated the 170-car and 64-car speed tables against the source and shot records.")
