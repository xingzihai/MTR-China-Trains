#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Apply only final CQP deviations once. Subsequent manual retunes are preserved.
from pathlib import Path
import csv, os, subprocess, sys
root = Path(__file__).resolve().parent
os.chdir(os.environ['UHD'])
sys.path.insert(0, os.getcwd())
from layout import qps
stamp=Path('work/.reference-qps.applied')
if not stamp.is_file():
    with (root/'reference-qps.tsv').open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert len(rows) == len(qps) == 194
    for i, row in enumerate(rows):
        n = int(row['start'])
        assert n == 24*i
        if int(row['qp']) != qps[i]:
            subprocess.run([sys.executable,'master.py','--qp',row['qp'],f'{n}:{n+24}'],check=True)
    stamp.touch()
