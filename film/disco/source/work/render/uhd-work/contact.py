#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect one frame per variable-length vehicle shot from the PQ video, on one SDR print."""
from package import filename
from layout import rows
from retime import bounds,frame
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os,sys,subprocess
def selection(trial=False):
    cuts=list(zip(bounds,bounds[1:]))
    ranges=cuts[:4] if trial else cuts[4:174]
    # Preserve the same pose at the middle of each original shot, including the
    # three non-linear CR400AF speed keys inside the final station fly-by.
    picks=[frame(12+i*24) for i in range(4)] if trial else [frame(int(r['start_frame'])+12) for r in rows]
    assert len(ranges)==len(picks) and all(a<=n<b for (a,b),n in zip(ranges,picks))
    return ranges,picks

def expr(picks):
    # Balanced tree avoids FFmpeg expression-depth limits with 170 timestamps.
    if len(picks)==1:return f'eq(n,{picks[0]})'
    i=len(picks)//2
    return f'if(lt(n,{picks[i]}),{expr(picks[:i])},{expr(picks[i:])})'

def sheet(movie,dst,trial=False):
    w,h=480,270
    ranges,picks=selection(trial)
    count=len(picks)
    vf=(f"select='{expr(picks)}',"
        "scale_vaapi=w=960:h=540:format=p010,hwdownload,format=p010le,"
        "zscale=w=480:h=270:filter=lanczos:t=linear:npl=203,format=gbrpf32le,zscale=p=709,"
        "tonemap=mobius:param=0.73:desat=0:peak=3.6,zscale=t=iec61966-2-1:m=709:r=full,format=gbrp,format=rgb24")
    pipe=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-hwaccel','vaapi',
             '-hwaccel_output_format','vaapi','-hwaccel_device','/dev/dri/renderD128','-i',str(movie),
             '-map','0:v:0','-an','-filter_threads','1','-vf',vf,'-fps_mode','passthrough','-frames:v',str(count),
             '-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    cols=5
    canvas=Image.new('RGB',(cols*494+38,((count+4)//5)*322+140),'#090f1a')
    d=ImageDraw.Draw(canvas)
    def font(size):
        return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)
    title=font(46);micro=font(20);label=font(21);small=font(18);accent='#5af1f0'
    d.text((27,24),'轨变 · 万象    /    '+('片头复核' if trial else '170 款列车分镜索引'),font=title,fill='white')
    d.text((canvas.width-26,53),'MTR   /   EMBLEMS   /   P2      +      4K  60 FPS      +      powered by xingzihai',font=micro,fill=accent,anchor='ra')
    for i in range(count):
        raw=pipe.stdout.read(w*h*3)
        assert len(raw)==w*h*3,(i,len(raw))
        thumb=Image.frombytes('RGB',(w,h),raw)
        x,y=26+(i%cols)*494,113+(i//cols)*322
        canvas.paste(thumb,(x,y))
        d.text((x+1,y+h+5),f'{i+1:03}',font=micro,fill=accent)
        text='磁浮前灯' if trial else rows[i]['label']
        f=label if label.getlength(text)<323 else small
        d.text((x+53,y+h+5),text,font=f,fill='#eef1f6')
        start=ranges[i][0]
        d.text((x+w-2,y+h+7),f'{start//3600:02}:{(start//60)%60:02}.{start%60*100//60:02}',font=small,fill='#9aadc5',anchor='ra')
    assert not pipe.stdout.read() and pipe.wait()==0
    dst.parent.mkdir(exist_ok=True,parents=True)
    canvas.save(dst,quality=94,subsampling=0)
    print(dst.name,canvas.size,count)
    if count==170:
        for i in range(6):
            copy=canvas.crop((0,104+6*i*322,canvas.width,min(canvas.height,104+6*(i+1)*322)))
            copy.thumbnail((1254,1010));copy.save('review%02d.jpg'%i,quality=92)
if __name__=='__main__':
    if '--trial' in sys.argv: sheet('qa.mp4',Path('test-grid.jpg'),trial=True)
    else: sheet(filename,filename.parent/'制作记录/170款列车分镜索引-SDR.jpg')
