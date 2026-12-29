"""Regenerate the offline old/new slider from two original MTR ZIPs.

Camera triples are eye, target and horizontal field of view. Both editions use
the same virtual lens, sky map, light rig and rasterisation. No image from the
reference film enters these comparisons.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
import numpy as np
from PIL import Image

from inspect_car import Inspector,parse
from web_stock import track_segment

FINE=Path(__file__).resolve().parents[2]
RELEASE=FINE.parent/'ChinaTrains-All-MTR4-1.21.4.zip'
VIEWS={
 'Rail':{
    'af':('cn_cr400af_head', (6.15,2.71,20.55),(.1,1.872,10.94),45),
    'hx':('cn_hxd3d', (2.839,2.047,15.474),(.093,2.083,10.117),67),
    'driver':('cn_cr400af_head', (.18,2.493,7.193),(-.036,2.009,8.127),94),
    'engine':('cn_hxd3d', (.205,2.507,9.059),(.419,2.111,9.991),95),
    'coach':('cn_yz25g', (.06,2.35,4.29),(-.661,1.79,3.05),83),
    'sleeper':('cn_crh2e_sleep', (.743,2.159,.96),(-1.2,2.,.96),84),
    'economy':('cn_cr400af_mid', (-.083,2.312,-2.451),(.625,1.808,-1.342),68),
    'buffet':('cn_cr400bf_cafe', (.046,2.392,2.754),(-.532,1.829,.185),88),
    'fillet':('cn_cr400af_head',(1.15,1.959,14.677),(.427,1.689,12.474),55),
    'collector':('cn_cr400af_panto',(3.187,6.18,7.789),(.033,4.38,5.215),71),
    'club':('cn_cr400afz_head',(.041,2.233,2.87),(-.08,1.978,-.225),89),
    'freight':('cn_gq70', (4.196,2.832,7.2),(.122,2.003,3.052),79),
 },
 'Metro':{
    'beijing':('cmetro_bj1_head', (4.27,2.536,15.183),(.133,1.846,8.491),46),
    'shanghai':('cmetro_sh14_head', (4.526,2.479,17.64),(.113,1.798,9.94),44),
    'driver':('cmetro_gz3_head', (.087,2.497,7.739),(-.036,2.03,8.591),97),
    'emergency':('cmetro_sh14_head', (-.357,2.479,9.789),(-.549,2.051,10.654),85),
    'vip':('cmetro_sz11_pan_vip', (-.024,2.317,.074),(.162,1.972,-3.697),86),
    'lounge':('cmetro_gz1_mid', (.229,2.123,-5.571),(-.996,1.84,-7.015),82),
    'panda':('cmetro_cd3_head', (.035,2.508,1.775),(.745,2.568,-.012),55),
    'threshold':('cmetro_tp381_head', (-.59,2.4,-4.127),(1.36,2.078,-3.88),94),
    'express':('cmetro_gz18_head',(4.45,2.403,18.),(-.012,1.746,10.124),47),
    'airport':('cmetro_tyexp_mid_access',(-.12,2.437,-2.998),(.183,1.932,.008),89),
    'grab':('cmetro_hkq_head',(-.025,2.516,5.842),(.16,2.035,.01),88),
    'axle':('cmetro_bj1_head','bogie'),
 },
 'Urban':{
    'mag':('curban_smt_head', (5.498,3.033,21.203),(.084,2.006,10.918),45),
    'tram':('curban_gzh_head', (3.911,2.279,10.879),(.147,1.83,3.783),44),
    'cab':('curban_gzh_head', (.048,2.493,2.898),(.002,2.052,3.676),97),
    'wood':('curban_hkt_single', (.136,2.504,3.075),(.003,1.987,3.948),97),
    'seat':('curban_smt_mid_vip', (.08,2.38,6.682),(-.278,1.915,2.796),89),
    'rail':('curban_cq3_head','bogie'),
    'west':('curban_csm_head',(4.611,2.404,13.261),(.075,1.761,6.84),50),
    'ring':('curban_khlrt_head',(4.355,2.58,7.567),(.105,1.67,2.418),55),
    'carriage':('curban_cq3_head',(.195,2.308,2.945),(.01,1.82,-.7),91),
    'heritage':('curban_dlold_single', (.053,2.322,4.826),(-.192,1.982,-.142),90),
    'sky':('curban_whsky_head',(-.08,2.503,2.50),(.052,1.408,-1.229),91),
    'street':('curban_gzh_head',(.027,2.313,1.772),(-.219,2.029,-1.117),92),
 }}
TRACKS={'cq3':'saddle','csm':'maglev','khlrt':'tram','smt':'fast','gzh':'tram','hkt':'heritage','dlold':'heritage','whsky':'sky'}
PRESETS={
    'tw700t':('南下','左營','台中'),
    'gz18':('18','万顷沙','横沥'),'hkq':('觀塘','調景嶺','油塘'),
    'tyexp':('機場','機場第二航廈','新北產業園區'),
    'csm':('S1','磁浮机场','磁浮榔梨'),'khlrt':('C','順行','愛河之心'),
    'cr400afz':('G3','上海虹桥','济南西'),
    'cr400af':('G1','上海虹桥','南京南'), 'cr400bf':('G87','成都东','西安北'),
    'hxd3d':('T','上海','南京'),'bj1':('1','苹果园','建国门'),
    'sh14':('14','桂桥路','豫园'),'gz3':('3','机场北','广州东站'),
    'sz11':('11','碧头','机场'),'gz1':('1','西塱','公园前'),
    'tp381':('G','新店','中山'),'gzh':('1','广州塔','琶醍'),
    'smt':('SMT','浦东国际机场','龙阳路'),'hkt':('120','筲箕灣','炮台山'),
    'dlold':('201','华乐广场','大连火车站'),'cd3':('3','双流西站','春熙路'),
    'cq3':('3','鱼洞','两路口'),'whsky':('光谷','龙泉山','高新四路')}


def roadbed(renderer,mesh,key,extent=28):
    """Attach the actual guideway if present. Standard tracks use the same
    neutral ballasted display stand as the WebGL catalogue."""
    track=TRACKS.get(key)
    if track=='heritage':track='tram'
    if track:
        cfg=json.loads(renderer.z.read('assets/mtr/mtr_custom_resources.json'))
        spec=next(r for r in cfg['rails'] if r['id']=='curban_'+track)
        sheet=Image.open(BytesIO(renderer.read(spec['textureResource']))).convert('RGBA')
        segment=np.concatenate([v for _,v in parse(renderer.read(spec['modelResource']))]).astype('f4')
        step=spec['repeatInterval']
    else:
        segment=track_segment()['geo']
        sheet=Image.new('RGBA',(64,8))
        step=.625
        for i,(v,rust) in enumerate(sorted(set(map(tuple,segment[:,6:])))):
            col=np.array([v+rust,v*.98-rust*.12,v*.98-rust*.52])
            rgb=tuple(np.rint(col*255).astype('int').tolist())+(255,)
            sheet.paste(rgb,(8*i,0,8*i+8,8))
            same=(segment[:,6]==v)&(segment[:,7]==rust)
            segment[same,6:]=((8*i+4)/64,.5)
    body=Image.open(BytesIO(renderer.read(renderer.key))).convert('RGBA')
    W,H=body.size
    combined=Image.new('RGBA',(W+sheet.width,max(H,sheet.height)))
    combined.paste(body,(0,0))
    combined.paste(sheet,(W,0))
    mesh=mesh.copy()
    surface=mesh[:,8]<3.5
    mesh[surface,6]*=W/combined.width
    mesh[surface,7]=1.-(1.-mesh[surface,7])*H/combined.height
    segment[:,6]=(W+segment[:,6]*sheet.width)/combined.width
    segment[:,7]=1.-(1.-segment[:,7])*sheet.height/combined.height
    items=np.arange(-extent,extent+.001,step,dtype='f4')
    track=np.zeros((len(items),len(segment),9),'f4')
    track[:,:,:8]=segment
    track[:,:,2]+=items[:,None]
    renderer.atlas.release()
    renderer.atlas=renderer.ctx.texture(combined.size,4,combined.tobytes())
    renderer.key=None
    return np.concatenate([mesh,track.reshape(-1,9)])


def render(r,series,name,view,width,ss):
    ident,*camera=view
    key=ident.split('_')[1]
    car=r.cars[ident]
    r.message(*PRESETS.get(key,('','','')),car=car)
    data=r.car(car,doors=.16 if name=='threshold' else 0.)
    if camera==['bogie']:
        z=-car['bogie1Position']
        camera=(((3.5,.051,z+1.689),(.71,.024,z),70) if name=='rail' else
                ((3.56,.426,z+1.014),(.379,.649,z),67))
    if name in ('west','ring','collector','express','fillet','axle','rail','beijing','shanghai','mag','tram','hx','freight','af','driver','engine','cab','wood','sky','emergency'):
        data=roadbed(r,data,key)
    return r.frame(data,*camera,width,round(width*19/32),ss,True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('prior',type=Path,help='Earlier combined pack (v1.1.1)')
    parser.add_argument('current',nargs='?',type=Path,default=RELEASE)
    parser.add_argument('--output',type=Path,default=FINE)
    parser.add_argument('--width',type=int,default=1600)
    parser.add_argument('--ss',type=int,default=2)
    parser.add_argument('--only',nargs='+',choices=list(VIEWS))
    args=parser.parse_args()
    for pack,label in ((args.prior,'old'),(args.current,'new')):
        r=Inspector(pack)
        print('Comparison renderer:',r.ctx.info['GL_RENDERER'],flush=True)
        for series in args.only or VIEWS:
            target=args.output/series/'gallery/compare'
            target.mkdir(parents=True,exist_ok=True)
            for name,view in VIEWS[series].items():
                image=render(r,series,name,view,args.width,args.ss)
                image.save(target/(name+'-'+label+'.jpg'),quality=95,subsampling=0)
                print(label,series,name,flush=True)
        r.z.close()
        r.ctx.release()


if __name__=='__main__':main()
