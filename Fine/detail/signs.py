"""Offline display geometry from the same Blockbench primitives as CheckMTR.

The optional demonstration text only exists in diagnostic renders and the
separate WebGL catalogue. The actual vehicle receives data from the MTR map.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from math import sin,cos,radians
import numpy as np
from PIL import Image, ImageDraw
from .parts import end, side, label


SLOTS=12


def panels(car,read):
    """Station, destination and route panels, in vehicle coordinates."""
    for model in car['models'][1:]:
        if not model['modelResource'].endswith('.bbmodel'):continue
        bb=json.loads(read(model['modelResource']))
        ids={el['uuid']:el for el in bb['elements']}
        boxes={g['name']:ids[g['children'][0]] for g in bb['outliner']}
        properties=json.loads(read(model['modelPropertiesResource']))
        positions=json.loads(read(model['positionDefinitionsResource']))
        poses={p['name']:p for p in positions['positionDefinitions']}
        for part in properties['parts']:
            if part.get('type')!='DISPLAY':continue
            el=boxes[part['names'][0]]
            mount=poses[part['positionDefinitions'][0]]
            l,b,d=el['from']
            r,t,D=el['to']
            assert d==D and r>l and t>b
            w,h=(r-l)/16,(t-b)/16
            rot=el.get('rotation',[0,0,0])
            fascia=part['names']==['fascia']
            assert fascia or rot in ([0,90,0],[0,0,0])
            for s,key in ((1,'positions'),(-1,'positionsFlipped')):
                for pos in mount.get(key,[]):
                    x=s*pos.get('x',0)/16
                    y=(t+b)/32-pos.get('y',0)/16
                    z=-pos.get('z',0)/16
                    if fascia:
                        a,beta,_=map(radians,rot)
                        right=np.array([s*cos(beta),0.,-s*sin(beta)])
                        n=np.array([s*sin(beta)*cos(a),sin(a),s*cos(beta)*cos(a)])
                        up=np.cross(n,right)
                        centre=np.array([x,y,z])+.003125*n
                        corners=[centre+right*(iw*w/2)+up*(ih*h/2)
                                 for iw,ih in ((-1,1),(-1,-1),(1,-1),(1,1))]
                        slot=6 if part['displayType']=='ROUTE_NUMBER' else 7
                    elif rot[1]:
                        corners=side(s,z+s*(l+r)/32,y,w,h,x+s*(.003125-d/16))
                        n=(s,0,0)
                        slot=0 if part['displayType']=='ROUTE_NUMBER' else 1
                        if model['modelResource'].endswith('_s.bbmodel'):slot+=4
                    else:
                        corners=end(s,z+s*(.003125-d/16),y,w,h,x-s*(l+r)/32)
                        n=(0,0,s)
                        if part['names']==['line_colour']:slot=11
                        elif model['modelResource'].endswith('/cab_compact.bbmodel'):
                            slot=10 if part['names']==['cab_station'] else 9
                        else:
                            slot=8 if part['names']==['cab_station'] else 2 if part['displayType']=='NEXT_STATION' else 3
                    yield slot,np.asarray(corners),n


def geometry(car,read):
    faces=[]
    for k,corners,n in panels(car,read):
        uv=((0,1),(0,0),(1,0),(1,1))
        for j in (0,1,2,0,2,3):
            u,v=uv[j]
            faces.append((*corners[j],*n,.005+u*.99,1-(k+.96-v*.92)/SLOTS))
    return np.array(faces,dtype='<f4').reshape(-1,8)


def examples(route,destination,station,car=None,read=None,accent='229fbc'):
    im=Image.new('RGBA',(512,SLOTS*96),(0,0,0,0))
    entries=[(route,'97E2F7',6,3),(destination,'FFCA73',16,3),
             (station,'FFC657',14,3),(destination,'A9F2E0',8,2),
             (route,'97E2F7',5,3),(destination,'FFCA73',12,3),
             (route,'FFBF55',4,3),(destination,'FFBF55',9,3),(station,'FFD481',8,2),
             (destination,'A9F2E0',6,1),(station,'FFD481',6,1)]
    if car:
        for ref in car['models'][1:]:
            if '_front_' not in ref['modelResource']:continue
            p=json.loads(read(ref['modelPropertiesResource']))['parts'][0]
            el=json.loads(read(ref['modelResource']))['elements'][0]
            w,h,_=np.subtract(el['to'],el['from'])
            slot=6 if p['displayType']=='ROUTE_NUMBER' else 7
            word=entries[slot][0] or p['displayDefaultText'].split('|')[0]
            entries[slot]=(word,p['displayColorCjk'],w,h)
    for i,(text,col,w,h) in enumerate(entries):
        if not text:continue
        line=Image.new('RGBA',(round(96*w/h),96),(0,0,0,0))
        label(ImageDraw.Draw(line),line.width/2,44,text,65,'#'+col,line.width-16)
        im.paste(line.resize((512,96),Image.Resampling.LANCZOS),(0,i*96))
    if route and route!='—':
        chip=Image.new('RGBA',(96,96))
        ImageDraw.Draw(chip).ellipse((1,1,94,94),'#'+accent.strip('#')[:6])
        im.paste(chip.resize((512,96),Image.Resampling.LANCZOS),(0,11*96))
    return im


def attach(car,index,offset,read,meshes,items,instances):
    """Place display surfaces in the offline view, already rotated per car."""
    if len(car['models'])<2:return
    key='displays:'+car['id']
    if key not in meshes:
        geo=geometry(car,read)
        if not len(geo):return
        meshes[key]=len(items)
        part=dict(stage='led',start=0,count=len(geo),dx=0,dz=0)
        items.append(dict(parts=[part],geo=geo))
    instances.append(dict(mesh=meshes[key],turn=0,z=round(offset,6),car=index,rail=False))


def board(card,lead,read,state='forward'):
    """Illustrative text from the card, or MTR's out-of-service messages."""
    import re
    line=str(card.get('line') or '—')
    if len(line)>4:
        short=re.search(r'([A-Z]*\d+)(号线|线)?',line)
        line=short[1] if short else '—'
    for ref in lead['models'][1:]:
        if '_front_' in ref['modelResource']:
            p=json.loads(read(ref['modelPropertiesResource']))['parts'][0]
            if p['displayType']=='ROUTE_NUMBER':
                line=p['displayDefaultText'].split('|')[0]
    stops=card.get('stations',[])
    if len(stops)>=2:
        start,dest=stops[0],stops[-1]
        line=card['key'].upper().removeprefix('TW') if not card.get('line') else card['line'].split(' · ')[0]
    elif card.get('dest'):
        start,dest=card['start'],card['dest']
    else:
        # Same fictional stops as the 420 m rail practice route.
        key=card['key']
        high=card['category'] in ('复兴号','和谐号') and key!='cr200j'
        goods=card['category']=='货车' or key in ('hxd1','hxd2','hxd1c','hxd3','ss4g','df8b','df4b')
        cold=key in ('qz25t','cr400bfc','crh5a','crh2g','crh380b','hxd3','ss4g','df8b')
        water=key in ('cr400af','cr400bf','cr400afz','cr400afb','cr400bfb','crh380a','crh380cl',
                      'crh2a','crh2eng','crh6a','crh1a','cr300bf','hxd3d','25g','25k','ss8','25t')
        start='动车所' if high else '货场' if goods else '高原站' if key=='qz25t' else '机务段'
        dest=(('滨江东站' if water else '雪岭北站' if cold else '南湖西站') if high else
              '北编组场' if goods else '雪山站' if key=='qz25t' else '临江站' if water else '青山站')
        line='试运行'
    via=card.get('via') or stops[1:-1]
    if state=='reverse':
        stop=via[-1] if via else start
        dest=start
    elif state=='depot':
        line,dest,stop='—','待命','—'
    else:
        stop=via[0] if via and state!='practice' else dest
    return examples(line,dest,stop,lead,read,card.get('accent') or '229fbc')


def catalogue(card,lead,read,state='forward'):
    import base64
    from io import BytesIO
    im=board(card,lead,read,state)
    out=BytesIO()
    im.save(out,format='PNG',compress_level=6)
    return 'data:image/png;base64,'+base64.b64encode(out.getvalue()).decode('ascii')
