"""Recommended consists shared between the Precision MTR 4 guide and the NTE builder."""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from pathlib import Path

# Keep old IDs valid. Stock packages built before these cars existed still
# use the old formation table. The seven locomotive/coach pairs previously
# shared literal copies of the same example. Preserve the locomotive example;
# offer a different working on the coach/wagon page, to the same or shorter
# platform limit. These are game combinations, not claimed timetabled services.
def update(key,sequence,ids):
    out=list(sequence)
    if 'cn_cr400af_access' not in ids:
        return out
    if key in ('cr400af','cr400bf'):
        out[3]='cn_'+key+'_access'
    elif key in ('tw700t','emu3000'):
        if __package__:
            from .express_seats import FORMATIONS
        else:
            from express_seats import FORMATIONS
        out=list(FORMATIONS[key])
    elif key in ('25g','25k','25t'):
        # Parcels and sleepers together, separated from the seated carriages by the diner.
        stem='cn_'
        out=out[:-8]+[stem+family+key+suffix for family,suffix in
                      (('yz','_front'),('xl',''),('rw',''),('yw',''),('ca',''),('rz',''),('yz',''),('yz','_tail'))]
    elif key=='25b':
        out=out[:2]+['cn_25b_mid']*3+out[-1:]
    elif key=='c70':
        out=out[:2]+['cn_c70']*(len(out)-2)
    elif key=='nx70':
        out=out[:2]+['cn_nx70_empty']*(len(out)-2)
    elif key=='p70':
        out=out[:-1]
    missing=set(out)-set(ids)
    if missing:raise ValueError((key,missing))
    return out


def catalogue(vehicles):
    ids={v['id']:v for v in vehicles}
    root=Path(__file__).resolve().parents[2]
    forms={}
    for group in ('Rail','Metro','Urban'):
        path=root/group/'gallery/catalog.js'
        cards=json.loads(path.read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
        for c in cards:
            key=c['key']
            seq=update(key,[v['id'] for v in c['formation']],ids)
            if key in forms:raise ValueError(key)
            forms[key]=(group,c.get('label') or c['name'],seq)
    assert len(forms)==170
    assert len(set(tuple(c[2]) for c in forms.values()))==170
    assert set(ids)=={x for _,_,seq in forms.values() for x in seq}
    return forms
