"""Synchronous 60p A/B frame viewer. Requires the two locally rendered original and revised films."""
from linebook import *
import json
guide=read(home/'沿线图录.tsv')[1:]
items=[(row[3],row[4],row[5],row[10]) for row in guide]
assert [it[3] for it in items]==keys['all']
doc=(src/'compare.htm').read_text()
(home/'背景对照.html').write_text(doc.replace('/*SHOTS*/',json.dumps(items,ensure_ascii=False).replace('<',r'\u003c')))
