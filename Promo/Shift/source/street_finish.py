"""Street anti-alias and light halation. Invoked by street.py after rendering."""
from pathlib import Path
import json,os,subprocess as sp,time
def check(video):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))
    assert len(info['streams'])==1
    v=info['streams'][0]
    assert (v['codec_name'],v['color_space'],v['width'],v['height'],v['nb_frames'],v['r_frame_rate'])==('h264','bt709',1920,1080,'384','60/1'),v
def finish(tmp):
    t=time.time()
    tmp=Path(tmp)
    source=tmp/'plate.mp4'
    dest=tmp/'all.mp4'
    draft=tmp/'developing.mp4'
    check(source)
    sp.run(['g++','-O3','-march=native','-ffast-math','-std=c++17','-o',tmp/'finish',Path(__file__).with_suffix('.cpp')],check=True)
    with sp.Popen(['ffmpeg','-v','error','-threads','1','-i',source,'-filter_threads','1','-pix_fmt','yuv420p','-f','rawvideo','-threads','1','-'],stdout=sp.PIPE) as a:
        with sp.Popen([tmp/'finish'],stdin=a.stdout,stdout=sp.PIPE) as b:
            a.stdout.close()
            sp.run('ffmpeg -y -v error -f rawvideo -pixel_format yuv420p -video_size 1920x1080 -framerate 60 -i - -filter_threads 1 -threads 2 -an -c:v libx264 -crf 12 -preset veryfast -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart'.split()+[draft],stdin=b.stdout,check=True)
            b.stdout.close()
            assert b.wait()==0
        assert a.wait()==0
    check(draft)
    draft.replace(dest)
    print('Street print verified, 16 × 24 frames, 60p BT.709.',round(time.time()-t,2),flush=True)
if __name__=='__main__':finish(Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'street')
