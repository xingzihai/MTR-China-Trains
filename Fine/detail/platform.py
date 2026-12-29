"""Place a two-field passenger display on a clear section of the waist rail.

The end is selected from the actual body mesh. Route number and destination
are supplied by the native renderer, also when a user renames their route.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from copy import deepcopy
import numpy as np
from .parts import side,relief,B


def _interval(m,half,y):
    xyz=np.asarray(list(m.v))
    faces=np.array(m.groups['body'],dtype=np.int32)-1
    p=xyz[faces[:,:,0]]
    lo,hi=p.min(axis=1),p.max(axis=1)
    bounds=abs(p[:,:,0])
    # Find the straight window-rail envelope on both sides. The cab nose
    # may briefly share one station but is never used as the whole mount.
    wall=(bounds.min(axis=1)>half-.0001)&(bounds.max(axis=1)<half+.0001)&(
          lo[:,1]<y+.084)&(hi[:,1]>y-.084)&(hi[:,2]-lo[:,2]>.14)
    if not np.any(wall):return
    left,right=lo[wall,2].min()+.34,hi[wall,2].max()-.34
    reserved=[]
    occupied=(bounds.max(axis=1)>half+.0015)&(lo[:,1]<y+.132)&(hi[:,1]>y-.132)
    for i in np.flatnonzero(occupied):
        reserved.append((lo[i,2]-.043,hi[i,2]+.043))
    for name,data in m.groups.items():
        if not data:continue
        if name.startswith('door_') and name in m.doors:
            t=xyz[np.array(data,dtype=np.int32)[:,:,0]-1,2]
            travel=-m.doors[name][1]/16.
            reserved.append((t.min()+min(0.,travel)-.082,t.max()+max(0.,travel)+.082))
        elif name in ('light','glass'):
            w=xyz[np.array(data,dtype=np.int32)[:,:,0]-1]
            i=(w[:,:,1].min(axis=1)<y+.136)&(w[:,:,1].max(axis=1)>y-.136)&(abs(w[:,:,0]).max(axis=1)>half-.06)
            for f in w[i]:
                reserved.append((f[:,2].min()-.021,f[:,2].max()+.021))
    available=[]
    for a,b in sorted(reserved+[(right,right)]):
        if b<left:continue
        if min(right,a)-left>=1.263:
            available.append((left,min(right,a)))
        left=max(left,b)
        if left>=right:break
    if not available:return
    a,b=max(available,key=lambda x:x[1]-x[0])
    # For longer trains place the destination close to the first entrance.
    return float((a+b)*.5 if b-a<3.05 else a+1.187),b-a<1.602


def install(m):
    series=m.profile.get('series')
    if series in (None,'freight','coach','loco','heritage') or not m.doors or m.profile.get('role')=='L':return
    x=m.profile.get('half',1.42)
    y=2.953
    match=_interval(m,x,y)
    if match is None:return
    z,short=match
    m.platform_pos=(x+.029,y,z,short)
    half=.5625 if short else .71875
    divider=.21875 if short else .3125
    route=.40625 if short else .53125
    width=.295 if short else .364
    for s in (-1,1):
        def P(u,v,t):return (s*(x+t),y+v,z-s*u)
        relief(m,P,2*half+.108,.25,.032,.019,'262f36','65707a',B,segments=3)
        relief(m,lambda u,v,t:P(u,v,t+.018),2*half+.054,.215,.018,.009,'101719','101518',B)
        for t in (-1,1):
            m.disc(P((half+.039)*t,0,.021),(s,0,0),.007,'949ea5',B,6)
            m.face(side(s,z+route*s,y+t*.097,width,.004,(x+.028)*s),'355568',B)
        m.face(side(s,z+divider*s,y,.005,.177,(x+.028)*s),'4a5050',B)


def add(base,stem,m,rev,spec,paths):
    if not getattr(m,'platform_pos',None):return
    x,y,z,short=m.platform_pos
    name='platform_sign_s' if short else 'platform_sign'
    prefix='mtr:'+base.name+'/'
    model,props,pos=name+'.bbmodel',name+'.json',stem+'_platform_pos.json'
    if model not in paths:
        from .display import template
        bb,definition=template()
        template=bb['elements'].pop()
        parent=bb['outliner'].pop()
        surface=definition['parts'].pop()
        bb['name']='Platform destination and route'
        fields=(('ROUTE_NUMBER',5.5,11.5,'97E2F7','—'),
                ('DESTINATION',-11.5,4.5,'FFCA73','暂停服务|Not in service'))
        if short:
            fields=(('ROUTE_NUMBER',4,9,'97E2F7','—'),
                    ('DESTINATION',-9,3,'FFCA73','暂停服务|Not in service'))
        for j,(value,l,r,colour,fallback) in enumerate(fields):
            key='side_'+value.lower()
            el=deepcopy(template)
            el.update({'from':[l,-1.5,0],'to':[r,1.5,0],'rotation':[0,90,0],
                       'uuid':'cc7c0479-ed00-4952-829c-2e67744bfb6'+str(j)})
            for face in el['faces'].values():face['uv']=[0,0,r-l,3]
            bb['elements'].append(el)
            group=deepcopy(parent)
            group.update(name=key,children=[el['uuid']],
                         uuid='d311d87f-ceb1-4166-a085-ed3a651d67c'+str(j))
            bb['outliner'].append(group)
            definition['parts'].append(dict(surface,names=[key],positionDefinitions=['mount'],
                           displayType=value,displayMaxLineHeight=2.25,displayDefaultText=fallback,
                           displayColor=colour,displayColorCjk=colour))
        for file,res in ((model,bb),(props,definition)):
            (base/file).write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        paths.update((model,props))
    # The paired faces have equal offsets along their own outward axes.
    xyz=dict(x=round(x*16,6),y=round(-y*16,6),z=round((1 if rev else -1)*z*16,6))
    mount=dict(name='mount',positions=[xyz],positionsFlipped=[xyz])
    (base/pos).write_text(json.dumps(dict(positionDefinitions=[mount]),indent=2)+'\n',encoding='utf8')
    paths.add(pos)
    spec['models'].append(dict(modelResource=prefix+model,textureResource=prefix+'led.png',
                          modelPropertiesResource=prefix+props,positionDefinitionsResource=prefix+pos))
