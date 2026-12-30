"""Check timing and scene provenance against the reviewed edit."""
from layout import *
from retime import anchors
from package import filename,verify_pcm,pcm_id
import shutil,sys,subprocess as sp
os.chdir(work)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check_native():
 evidence=[r for n in gops for r in checkpoint(n)['native']]
 assert [n for n,size,h in evidence]==list(range(total))
 assert len(set(h for n,size,h in evidence))==total
 assert all(size>0 and len(h)==64 for n,size,h in evidence)
 assert all(clock(y)==x for x,y in anchors)
 assert all(clock(n)>clock(n-1) for n in range(1,total))
 assert all(clip(n).is_file() for n in gops)
 with Path('native.tsv').open('w',encoding='utf-8-sig') as f:
  print('帧号','时间（秒）','镜头','原工程时钟','PNG 字节数','SHA-256',sep='\t',file=f)
  for n,size,h in evidence:print(n,f'{n/60:.8f}',scene(n),f'{clock(n):.8f}',size,h,sep='\t',file=f)
 print('Unique native frames',len(evidence),'anchors',len(anchors),'GOPs',len(gops),flush=True)
def check_media():
 o=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',filename]))
 v,a=o['streams'][:2]
 assert v['codec_name']=='hevc' and v['pix_fmt']=='yuv420p10le' and (v['width'],v['height'])==(3840,2160)
 assert (v['color_space'],v['color_transfer'],v['color_primaries'])==('bt2020nc','smpte2084','bt2020')
 assert v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==total
 assert a['codec_name']=='alac' and a['sample_rate']=='48000' and int(a['bits_per_raw_sample'])==24
 assert len(o['chapters'])==22 and all(c['tags']['title'].strip() for c in o['chapters'])
 assert [float(c['start_time'])*60 for c in o['chapters']] and all(abs(float(c['start_time'])*60-f)<.0001 for c,f in zip(o['chapters'],starts))
 dv=next(d for d in v['side_data_list'] if 'dv_profile' in d)
 assert dv['dv_profile']==8 and dv['dv_bl_signal_compatibility_id']==1 and dv['rpu_present_flag']==1
 assert verify_pcm(filename,total)==pcm_id
 m=json.loads(Path('qa-final.json').read_text())
 assert m['sha256']==sha(filename) and not m['identical']
 assert m['pcm_sha256']==pcm_id
 assert len(Path('motion.tsv').read_text().splitlines())==44
 assert len(Path('coverage.tsv').read_text().splitlines())==171
 assert len(json.loads(Path('final.json').read_text())['shots'])==174
 Path('inspection.json').write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
 print('Verified',filename)
if __name__=='__main__':
 check_native()
 if 'media' in sys.argv:check_media()
