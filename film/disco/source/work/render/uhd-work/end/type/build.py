# SPDX-License-Identifier: AGPL-3.0-only
"""Extract the approved 170-vehicle outro graphics. Run in MTR-China-Trains."""
from pathlib import Path
root=Path.cwd()/'Promo'
dst=Path(__file__).resolve().parent
def section(asset,first,after):
    source=(root/asset).read_text(encoding='utf8')
    i=source.index(first)
    return source[i:source.index(after,i)]
credit=section('Prism/source/prism.py','def finale(','paths={')
assert credit.count('154 款编组')==1
credit=credit.replace('154 款编组','170 款编组')
prologue='''# SPDX-License-Identifier: AGPL-3.0-only
"""Prism end card, rendered as vectors at twice the original working scale.
The scene input is full-resolution RGB, with the top scanline first.
"""
import functools
import numpy as np
import skia as sk
from PIL import Image
W,H=1920,1080
'''
assembly=(dst/'assembly.inc').read_text()
parts=[
    prologue,
    section('Velocity/source/cut.py',"F='#F8FAFF'",'def mark('),
    section('Shift/source/travel.py','def gradient(','def glow2('),
    section('Shift/source/finish.py',"ICE='#56F6FF'",'narrow='),
    section('Shift/source/finish.py','def tag(','def stroke('),
    section('Shift/source/finish.py','def wordmark(','def open_title('),
    credit,
    assembly
]
(dst/'endtype.py').write_text('\n'.join(parts),encoding='utf8')
