"""Mount MTR read-outs on profiled cab fascias, including double-ended trams.

Only electronic destination panels are candidates. Fleet numbers, printed
rollers, route emblems, service classes and commemorative boards stay intact.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from math import asin,atan2,cos,sin,degrees
import json
import re
import numpy as np
from .parts import B,relief


def _labels(m,d):
    end=m.profile['endpos']
    p=np.asarray(list(m.v))
    uv=np.asarray(list(m.vt))
    tri=np.asarray(m.groups['light'],dtype=np.int32)-1
    v=p[tri[:,:,0]]
    # Keep side, ceiling and intermediate-station signs out of the search.
    indices=np.flatnonzero((v[:,:,1].min(1)>2.45)&
                           ((d*v[:,:,2]).min(1)>end-3.65)&
                           (abs(v[:,:,0]).max(1)<1.305))
    f=uv[tri[indices,:,1]]
    epsilon=1.e-6
    for k,corners in m.atlas.tiles.items():
        if not (isinstance(k,tuple) and len(k)==4 and k[3] in ('bold','regular','serif','din')):continue
        text,colour,bg,_=k
        a,_,b,_=corners
        hit=indices[((f[:,:,0]>=a[0]-epsilon)&(f[:,:,0]<=b[0]+epsilon)&
                    (f[:,:,1]<=a[1]+epsilon)&(f[:,:,1]>=b[1]-epsilon)).all(1)]
        if not len(hit):continue
        yield ''.join(text.split()),colour,bg,hit


def _panel(m,d,items,caption,mode,combined=''):
    # Fit in coordinates looking at this end of the train. Build an orthonormal
    # frame so the Blockbench plane contacts the top and bottom of the bezel
    # even on a cab with both windscreen rake and wraparound.
    group=m.groups['light']
    ids=np.concatenate([entry[3] for entry in items])
    raw=np.array([group[i] for i in ids])
    turn=np.array([d,1,d])
    verts=np.asarray(list(m.v))[np.unique(raw[:,:,0])-1]*turn
    mid=verts.mean(0)
    v=verts-mid
    a,b=np.linalg.lstsq(v[:,:2],v[:,2],rcond=None)[0]
    normal=np.array([-a,-b,1.])
    normal/=np.linalg.norm(normal)
    alpha,beta=asin(normal[1]),atan2(normal[0],normal[2])
    right=np.array([cos(beta),0.,-sin(beta)])
    up=np.cross(normal,right)
    proj=v@np.array([right,up,normal]).T
    lo,hi=proj.min(0),proj.max(0)
    w,h,t=hi-lo
    if w<.09 or w>1.87 or h<.075 or h>.52 or t>.18:return
    # Single electronic strip, with or without an integral route number.
    W=max(2,round(w*16))
    H=max(2,round(h*16))
    total=W/16
    centre=mid+right*((hi[0]+lo[0])*.5)+up*((hi[1]+lo[1])*.5)+normal*(hi[2]+.006)
    if d*(centre*turn)[2]+.5*abs(up[2])*H/16+.5*abs(right[2])*total>m.profile['endpos']-.002:
        return
    face=m.atlas.sample('111820')
    plain=m._id(m.vt,face)
    for i in ids:
        group[i]=tuple((x,plain,z) for x,_,z in group[i])
    def place(u,v,z):
        return tuple((centre+right*u+up*v+normal*(z-.006))*turn)
    relief(m,place,total+.022,H/16+.016,.012,.006,'10171c','27333c',B,segments=3)
    # The edge is recessed; the 1/320-block MTR text offset clears the panel.
    def field(value,word,unit,offset=0.,colour=items[0][1]):
        point=(centre+right*offset)*turn
        m.front_fields.append((d,*map(float,point),round(degrees(alpha),5),round(degrees(beta),5),
                               unit,H,value,word,colour.upper().lstrip('#')))
    if combined and W>=8:
        left=min(6,max(3,round(W*.238)))
        gap=.03125
        units=W-left-1
        field('ROUTE_NUMBER',combined,left,-total*.5+left/32)
        field('DESTINATION',caption,units,total*.5-units/32)
        u=-total*.5+left/16+gap
        m.face([place(u+i*.002,j*(H/32-.009),.007) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))],
               '424852',B,tuple(normal*turn))
    else:field(mode,caption,W)


def install(m):
    key=m.profile.get('key')
    dest=m.profile.get('dest')
    if not dest or not m.terminals or not m.groups.get('light') or key=='sh1':return
    m.front_fields=[]
    for d in dict.fromkeys(-k for x,y,z,k in m.terminals):
        labels=list(_labels(m,d))
        words=[t for t in labels if t[0].endswith(dest)]
        if key in ('cdt','lj','ws'):
            # Individual characters on a curved board.
            words=[t for t in labels if len(t[0])==1 and t[0] in dest]
        if not words:continue
        text=words[0][0]
        prefix=text[:-len(dest)]
        if prefix=='开往':prefix=''
        translation={'gz1':'XILANG','gz3':'AIRPORTNORTH','hkm':'Central',
                     'hkq':'TiuKengLeng','cq1':'TOCHAOTIANMEN','jh1':'QINTANG',
                     'lr1':'YUENLONG','lr5':'TINYAT'}.get(key)
        words.extend(t for t in labels if t[0]==translation)
        default=dest+('|'+{'TiuKengLeng':'Tiu Keng Leng','AIRPORTNORTH':'Airport North',
                           'TOCHAOTIANMEN':'Chaotianmen','YUENLONG':'Yuen Long',
                           'TINYAT':'Tin Yat'}.get(translation,translation) if translation else '')
        _panel(m,d,words,default,'DESTINATION',prefix)
        number=re.search(r'([1-9][0-9]*)$',key)
        if not prefix and number:
            for word in labels:
                if word[0] in (number[1],number[1]+'号线'):
                    _panel(m,d,[word],word[0],'ROUTE_NUMBER')


def add(base,stem,m,rev,spec,paths):
    if not getattr(m,'front_fields',None):return
    prefix='mtr:'+base.name+'/'
    for i,(d,x,y,z,alpha,beta,w,h,value,initial,shade) in enumerate(m.front_fields):
        if rev:d,x,z=-d,-x,-z
        key=stem+'_front_'+str(i)
        name,props,pos=key+'.bbmodel',key+'.json',key+'_pos.json'
        from .display import template
        bb,data=template()
        bb['name']='Cab front '+value.lower()
        el=bb['elements'][0]
        el.update({'from':[-w/2,-h/2,0],'to':[w/2,h/2,0],'rotation':[alpha,beta,0]})
        for f in el['faces'].values():f['uv']=[0,0,w,h]
        bb['outliner'][0]['name']='fascia'
        data['parts'][0].update(names=['fascia'],positionDefinitions=['mount'],displayType=value,
                 displayMaxLineHeight=round(h*.899,4),displayColor=shade,displayColorCjk=shade,
                 displayDefaultText=initial)
        mount=dict(name='mount',positions=[],positionsFlipped=[])
        mount['positionsFlipped' if d<0 else 'positions'].append(dict(
                    x=round(16*x*d,6),y=round(-16*y,6),z=round(-16*z,6)))
        for file,res in ((name,bb),(props,data),(pos,dict(positionDefinitions=[mount]))):
            (base/file).write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
            paths.add(file)
        spec['models'].append(dict(modelResource=prefix+name,textureResource=prefix+'led.png',
                              modelPropertiesResource=prefix+props,positionDefinitionsResource=prefix+pos))
