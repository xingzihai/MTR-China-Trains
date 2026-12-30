"""Side-by-side details from the final MTR 4 archive via the studio inspector."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
from inspect_car import Inspector

def preview(source,output):
    viewer=Inspector(source)
    print(viewer.ctx.info['GL_RENDERER'])
    db=json.loads((Path(__file__).resolve().parents[2]/'detail/identity_tiles.json').read_text())
    plates={r[0]:r for d in db.values() for box,k,items in d['plates'] for r in items}
    sheet=Image.new('RGB',(2048,1616),'#101821')
    pen=ImageDraw.Draw(sheet)
    def label(pos,text,sz=32,col='#f7fafb'):
        f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',sz,index=2)
        pen.text(pos,text,col,font=f,anchor='lm')
    label((42,52),'中国列车追加包    /    车身标识与制造铭牌',43)
    label((1630,52),'powered by xingzihai',31,'#7be7dd')
    def frame(eye,at,fov,width,height):
        return viewer.frame(mesh,eye,at,fov,width,height,ss=2,studio=True)
    for i,(cid,title,cz,y,span) in enumerate([
        ('cn_cr400af_head','01     复兴号  CR400AF-2007',2.15,2.105,8.4),
        ('cmetro_sh11_head','02     上海地铁  11 号线  11A01',1.31,1.25,2.85),
        ('cmetro_hkm_head','03     港铁  荃湾线  M-Train',-7.15,2.94,2.25)]):
        row=89+390*i
        label((42,row+25),title)
        mesh=viewer.car(viewer.cars[cid])
        sheet.paste(frame((1.44+span,y,cz),(0,y,cz),51,1224,318),(40,row+58))
        _,_,x,y,z,_,_=plates[cid]
        sheet.paste(frame((x+(.44 if x>0 else -.44),y+.025,z+.052),(x,y,z),50,728,318),(1280,row+58))
    for i,(k,title,xx,yy,zz) in enumerate([('cq2','04     重庆单轨  2 号线  020281',-.071,1.29,7.43),
                                       ('cq2n','05     重庆单轨  2 号线  020601',.296,1.31,7.49),
                                       ('cq3','06     重庆单轨  3 号线  030121',.296,1.31,7.44)]):
        x=40+662*i
        label((x,1282),title,30)
        mesh=viewer.car(viewer.cars['curban_'+k+'_head'])
        sheet.paste(frame((xx,yy,zz+1.12),(xx,yy,zz),51,644,244),(x,1315))
    sheet.save(output,quality=96,subsampling=0)
if __name__=='__main__':preview(Path(sys.argv[1]),Path(sys.argv[2]))
