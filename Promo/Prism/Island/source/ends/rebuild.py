"""Opening credits + tabletop credits. Only rebuild the GOPs containing the consist count."""
from pathlib import Path
import sys,os
import hashlib
import json
import subprocess as sp
import time
import inspect
from PIL import Image
import av
import numpy as np

here=Path(__file__).resolve().parent
project=here.parents[1]
pr=project.parent
for path in [pr/'source',pr.parent/'Shift/source',pr.parent/'Velocity/source']:
    sys.path.insert(0,str(path))
import prism as lib
tmp=Path(os.environ.get('ISLAND_ENDS','/tmp/isle/ends'))
tmp.mkdir(exist_ok=True,parents=True)
start=Path('/tmp/prism-firstwatch/ignite')
table=Path('/tmp/prism/segments/table.mp4')
ff=['ffmpeg','-y','-nostdin','-v','error']
flags=['-video_track_timescale','60000']
def meta(path,total):
    st=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
    assert len(st)==1 and st[0]['codec_name']=='h264'
    st=st[0]
    assert [st[k] for k in ['width','height','pix_fmt','color_space','color_transfer','color_primaries','time_base','avg_frame_rate','nb_frames','start_time']]==[1920,1080,'yuv420p','bt709','bt709','bt709','1/60000','60/1',str(total),'0.000000'], (path,st)
def writer(path):
    return sp.Popen(ff+['-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','60','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-g','96','-keyint_min','12','-crf','12','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']+flags+[str(path)],stdin=sp.PIPE)
def join(which,entries):
    manifest=tmp/(which+'.ffconcat')
    output=tmp/(which+'.mp4')
    for filename,count in entries:
        meta(filename,count)
    manifest.write_text("ffconcat version 1.0\n"+''.join("file '%s'\nduration %.6f\n"%(p,n/60.) for p,n in entries))
    sp.run(ff+['-f','concat','-safe','0','-i',manifest,'-c:v','copy','-movflags','+faststart']+flags+[output],check=True)
    meta(output,sum(n for p,n in entries))

def intro(talk):
    which='intro' if talk else 'intro-music'
    style=(pr/'Review/source/ignite.py').read_text()
    style=style[style.index('def rush('):style.index('def compile_intro(')]
    assert style.count('154 款编组')==1
    scope=vars(lib).copy()
    scope['talk']=talk
    exec(compile(style.replace('154 款编组','170 款编组').replace("if 'music' not in sys.argv:",'if talk:'),'original-intro','exec'),scope)
    cut=72 if talk else 67
    original=start/(which+'.mp4')
    head=tmp/('head-'+which+'.mp4')
    tail=tmp/('tail-'+which+'.mp4')
    process=writer(head)
    for q in lib.timeline_frames('short','launch',-1,0,96):
        if q==cut:break
        if q<24:
            lib.pix[:]=np.fromfile(start/f'lamp{q:02}.buf',dtype='u1').reshape(lib.pix.shape)
        scope['finish'](q)
        if q==9 and not talk:
            Image.fromarray(lib.pix[:,:,2::-1]).save(project/'封面.jpg',quality=96,subsampling=0)
        process.stdin.write(memoryview(lib.pix))
    process.stdin.close();assert process.wait()==0
    sp.run(ff+['-ss','%.6f'%(cut/60),'-i',original,'-c:v','copy']+flags+[tail],check=True)
    join(which,[(head,cut),(tail,96-cut)])
    return which,original,96,cut

def end():
    style=inspect.getsource(lib.finale)
    assert style.count('154 款编组')==1
    scope=vars(lib).copy()
    exec(compile(style.replace('154 款编组','170 款编组'),'original-finale','exec'),scope)
    head=tmp/'table-head.mp4'
    tail=tmp/'table-tail.mp4'
    sp.run(ff+['-i',table,'-c:v','copy','-frames:v','192']+flags+[head],check=True)
    process=writer(tail)
    with av.open(str(lib.paths['table'])) as mov:
        st=mov.streams.video[0]
        assert st.frames==384
        st.thread_count=1
        mov.seek(int(192/60/st.time_base),stream=st)
        for frame in mov.decode(video=0):
            q=round(frame.time*60)
            if q<192:continue
            lib.pix[:]=frame.to_ndarray(format='bgra',src_colorspace='ITU709')
            if q>=212:scope['finale'](q-212,384-212)
            process.stdin.write(memoryview(lib.pix))
    process.stdin.close();assert process.wait()==0
    join('table',[(head,192),(tail,192)])
    return 'table',table,384,192

def check(which,old,n,cut):
    maxdiff=0.;count=0;matched=0
    samples=([0,9,24,57,58,66,67,72,76,95] if n==96 else [0,179,191,192,211,217,228,305,367,383])
    with av.open(str(tmp/(which+'.mp4'))) as a,av.open(str(old)) as b:
        for f in (a,b):f.streams.video[0].thread_count=1
        for i,(f,orig) in enumerate(zip(a.decode(video=0),b.decode(video=0))):
            assert f.pts==i*1000==orig.pts
            assert all(u.line_size==v.line_size for u,v in zip(f.planes,orig.planes))
            y=np.frombuffer(f.planes[0],dtype='u1').reshape(1080,-1)[:,:1920]
            x=np.frombuffer(orig.planes[0],dtype='u1').reshape(1080,-1)[:,:1920]
            if (i>=cut if n==96 else i<cut):
                for u,v in zip(f.planes,orig.planes):
                    assert np.array_equal(np.frombuffer(u,dtype='u1').reshape(u.height,-1)[:,:u.width],np.frombuffer(v,dtype='u1').reshape(v.height,-1)[:,:v.width]),(which,i)
                matched+=1
            else:
                z=np.abs(x[::4,::4].astype('i2')-y[::4,::4])
                if n==96:z[908//4:1000//4,950//4:1270//4]=0
                else:z[575//4:716//4,:374//4]=0
                maxdiff=max(maxdiff,z.mean())
                assert z.mean()<4.8,(which,i,z.mean())
            if i in samples:f.reformat(format='rgb24',src_colorspace='ITU709').to_image().resize((720,405),Image.Resampling.LANCZOS).save(tmp/f'{which}-{i}.jpg',quality=95,subsampling=0)
            count+=1
        assert count==n and matched==(cut if n==384 else n-cut)
    print(which, 'frames',count,'decoded unchanged frames',matched,'maximum mean luma delta outside titles',round(float(maxdiff),3),flush=True)
if __name__=='__main__':
    if 'check' in sys.argv:
        for args in [('intro-music',start/'intro-music.mp4',96,67),('table',table,384,192)]:check(*args)
    else:
        for func,args in [(intro,(False,)),(end,())]:
            t=time.monotonic()
            output=func(*args)
            print('ready',output[0],round(time.monotonic()-t,2),flush=True)
            check(*output)
