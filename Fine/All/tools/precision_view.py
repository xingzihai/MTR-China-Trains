"""Same camera, no studio shader, no image retouching. Use both ZIP paths separately."""
# SPDX-License-Identifier: AGPL-3.0-only
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

SHOTS=[
 ('afSeats','CR400AF   /   01 车席别与隔断','cn_cr400af_head',(-.1,2.32,4.59),(.2,1.63,1.22),98),
 ('emu','EMU3000   /   06 车腾云座舱','cn_emu3000_first',(0,2.23,-3.3),(0,1.9,2.1),92),
 ('business','700T   /   06 车商务席','cn_tw700t_first',(0,2.24,-2.3),(0,1.9,2.1),88),
 ('hxd','HXD3D   /   轮径与不等轴距','cn_hxd3d',(8.5,.64,5.88),(1.3,.73,5.88),51),
 ('gz','广州海珠   /   模块下的转向架','curban_gzh_head',(6,-3.95,.14),(0,.54,0),79),
 ('gzRoof','广州地铁 1 号线   /   空调机组','cmetro_gz1_mid',(3.5,7.48,7.9),(0,3.68,8.61),53),
 ('shRoof','上海地铁 11 号线   /   车顶设备','cmetro_sh11_mid',(3.5,7.48,7.9),(0,3.68,8.61),53),
 ('hk','香港电车   /   双层车身比例','curban_hkt_single',(5.7,3,13.5),(0,2.6,2.8),59),
 ('side','CR400AF   /   车号与底漆','cn_cr400af_head',(4.5,1.27,-4.78),(1.4,1.29,-4.75),49),
 ('bf','CR300BF   /   曲面贴字','cn_cr300bf_head',(-3.55,1.36,10.33),(-1.37,1.29,10.17),53),
 ('bjx','北京西郊线   /   车头编号','curban_bjx_head',(.6,1.264,4.72),(0,1.15,3.836),54),
 ('cq','重庆轨道交通 2 号线   /   检修盖板','curban_cq2_head',(4.7,.23,.05),(1.39,.25,.05),47),
 ('door','广州地铁 1 号线   /   开门','cmetro_gz1_head',(4.6,2,4.2),(1.22,1.95,6.53),71),
 ('dest','青藏 25T   /   线路示例','cn_qz25t_mid',(3.55,1.3,.06),(1.33,1.24,.02),65),
 ('cab','CRH380CL   /   驾驶视线','cn_crh380cl_head',(0,2.62,8.6),(0,2.17,11),85),
 ('joint1','MTR 3  /  CR400AF 车厢间的渡板'),
 ('joint2','MTR 3  /  贯通道内壁'),
 ('joint3','MTR 3  /  贯通道外侧')]
def draw(source,dest,full=False,keys=None):
    from inspect_car import Inspector,aim
    out=Path(dest)
    out.mkdir(exist_ok=True,parents=True)
    v=Inspector(source)
    print(v.ctx.info['GL_RENDERER'],flush=True)
    for key,name,cid,eye,at,fov in SHOTS[:-3]:
        if keys and key not in keys:continue
        c=v.cars[cid]
        if key=='dest':v.message('Z 21','拉萨','那曲',c)
        else:v.message()
        m=v.car(c,1 if key=='door' else 0)
        pic=v.frame(m,eye,at,fov,1104,552,ss=2)
        pic.save(out/(key+'.jpg'),quality=96,subsampling=0)
        print(key,cid,flush=True)
    if full:
        from precision_formations import catalogue
        forms=catalogue(list(v.cars.values()))
        def subject(k):
            seq=forms[k][2]
            return v.cars[next((i for i in seq if i.split('_')[1]==k or
                        k in ('25g','25k','25t') and i.startswith('cn_yz'+k)),seq[0])]
        for k in sorted(forms,key=lambda k:subject(k)['models'][0]['textureResource']):
            if keys and k not in keys:continue
            c=subject(k)
            eye,at,fov=aim(c,'front')
            if c['id'].startswith('cn_') and c['id'].endswith(('_front','70')):
                eye,at,fov=(12,4,12),(0,1.8,2),60
            if k in ('25g','25k','25t','25b','qz25t'):
                eye,at,fov=(18.8,5.2,17.5),(0,1.92,3.55),54
            if k in ('cdsky','red','whsky','dlold','cc54','qd','lr1','lr5','szu1','szu2'):
                h=c['length']/2
                eye,at,fov=(7.2,3.6,h+10.4),(0,2.72 if k in ('cdsky','red','whsky') else 2.36,h-3.6),44
            if k in ('hkt','hkt2'):eye,at,fov=(6,3,13),(0,2.58,2.2),56
            v.frame(v.car(c),eye,at,fov,704,396,ss=2).save(out/('v-'+k+'.jpg'),quality=89)
            print(k,c['id'],flush=True)

def sheet(old,new,result):
    keys=['joint1','emu','hxd','gzRoof','side','gz']
    w,h,p=852,426,26
    img=Image.new('RGB',(w*2+3*p,174+len(keys)*(h+70)+28),'#101920')
    d=ImageDraw.Draw(img)
    def label(x,y,s,size,color='#f5fafc'):
        d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2),anchor='lm',fill=color)
    label(26,56,'中国列车追加包    /    同机位细节对照',44)
    label(1374,56,'powered by xingzihai',29,'#93adbf')
    label(26,129,'上版    FIDELITY',30,'#acbfc9')
    label(2*p+w,129,'本版    PRECISION',30,'#79edd0')
    for i,key in enumerate(keys):
        y=164+i*(h+70)
        d.line((p,y,2*(w+p),y),'#304351',2)
        label(p,y+31,'%02d    '%(i+1)+dict((k,t) for k,t,*_ in SHOTS)[key],27)
        for j,source in enumerate([old,new]):
            photo=Image.open(Path(source)/(key+'.jpg'))
            img.paste(photo.resize((w,h),Image.Resampling.LANCZOS),(p+j*(p+w),y+62))
    img.save(result,quality=95,subsampling=0)

if __name__=='__main__':
    if sys.argv[1]=='sheet':sheet(*sys.argv[2:])
    else:draw(*sys.argv[1:3],full='--full' in sys.argv,keys=[k for k in sys.argv[3:] if k!='--full'])
