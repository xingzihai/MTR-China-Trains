"""Render identical camera and door poses from two real packs, without image retouching."""
# SPDX-License-Identifier: AGPL-3.0-only
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from inspect_car import Inspector

SHOTS = [
    ('cn_tw700t_head','700T    /    门洞与车标',1, (1.423,1.98,4.18),5.52),
    ('cmetro_sz11_pan_vip','深圳地铁 11 号线    /    商务车厢',0,(1.465,1.39,2.28),3.36),
    ('curban_ts_mid_link','天水有轨电车    /    车侧字标与铭牌',0,(1.42,1.06,0),2.42),
    ('cn_ss8','韶山 8 型    /    驾驶室侧窗与车号',0,(1.423,2.393,6.911),2.53),
    ('cmetro_sh11_head','上海地铁 11 号线    /    南车株机厂标',0,(-1.23306,.564,-2.61875),.49),
    ('cn_cr300bf_head','复兴号 CR300BF    /    曲面车号',0,(-1.37,1.29,10.17),1.98),
    ('curban_gzh_head','海珠有轨电车    /    车头立体徽标',0,(0,.917,4.982),1.34),
]
def run(old,new,out):
    w,h,p=996,350,28
    img=Image.new('RGB',(w*2+3*p,152+len(SHOTS)*(h+70)+35),'#111920')
    d=ImageDraw.Draw(img)
    def label(x,y,s,size,color='#f5fafc'):
        d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2),anchor='lm',fill=color)
    label(30,49,'中国列车追加包    /    实车细节复查',46)
    label(1648,49,'powered by xingzihai',33,'#9ebbc9')
    for j,source in enumerate((old,new)):
        a=Inspector(source)
        print(a.ctx.info['GL_RENDERER'])
        x=p+j*(w+p)
        label(x,126,['上版    LIVERY','精修版    FIDELITY'][j],31,['#9db0bc','#71e8d0'][j])
        for i,(cid,text,doors,(xx,yy,zz),span) in enumerate(SHOTS):
            y=150+i*(h+70)
            if j==0:
                d.line((p,y,2*(w+p),y),'#35434d',2)
                label(p,y+31,'%02d     '%(i+1)+text,29)
            m=a.car(a.cars[cid],doors)
            eye=(xx+span*(1 if xx>0 else -1),yy+(.022 if i==4 else .01),zz+(.043 if i==4 else .0))
            if cid=='curban_gzh_head':eye=(.28,yy+.035,zz+span)
            shot=a.frame(m,eye,(xx,yy,zz),53,w,h,ss=2,studio=True)
            img.paste(shot,(x,y+61))
    img.save(out,quality=96,subsampling=0)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
