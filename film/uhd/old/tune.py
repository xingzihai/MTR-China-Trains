"""Limit peaks on the halftone and photochemical grain shots. Regrade directly from the plates."""
from master import *
from windows import sizes
def tune(i,lo,hi,qp):
 base=out/('%02d'%i)
 src=base.with_suffix('.hevc')
 info=base.with_suffix('.json')
 previous=Path('previous')
 previous.mkdir(exist_ok=True)
 saved=previous/('%02d-original.hevc'%i)
 if not saved.exists():
  import shutil
  shutil.copyfile(src,saved)
  shutil.copyfile(info,saved.with_suffix('.json'))
 data=json.loads(saved.with_suffix('.json').read_text())
 start,end=starts[i:i+2]
 assert (lo-start)%24==0 and (hi-start)%24==0 and start<=lo<hi<=end
 render(i,qp,(lo,hi))
 with av.open(str(saved),'r','hevc') as dec:
  packets=[p for p in dec.demux(video=0) if p.size]
  assert all(packets[k].is_keyframe for k in range(0,len(packets),24))
  pos0=packets[lo-start].pos
  pos1=packets[hi-start].pos if hi<end else saved.stat().st_size
 raw=saved.read_bytes()
 alt=Path(f'trial{lo}.hevc')
 combined=raw[:pos0]+alt.read_bytes()+raw[pos1:]
 data['records'][lo-start:hi-start]=json.loads(alt.with_suffix('.json').read_text())['records']
 data['change']=[lo,hi,qp]
 src.write_bytes(combined);info.write_text(json.dumps(data))
 x=sizes(i);assert len(x)==end-start
 print('adjusted',i,qp,round(np.convolve(x,np.ones(60),mode='valid').max(),2),'peak',' '.join(str(int(v)) for v in x.reshape(-1,24).mean(axis=1)*60),flush=True)
if __name__=='__main__':
 gpu()
 for arg in sys.argv[1:]:tune(*map(int,arg.split(',')))
