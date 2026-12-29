"""Evaluate motion in the background on the left of the cab for each replacement shot."""
import argparse,csv,subprocess as sp
from pathlib import Path
import cv2,numpy as np
cv2.setNumThreads(1)
def flow(a,b):
 mask=np.zeros_like(a)
 mask[59:217,6:153]=255
 p=cv2.goodFeaturesToTrack(a,320,.002,5,mask=mask)
 if p is None:return np.nan
 q,ok,err=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(15,15),maxLevel=3)
 valid=(ok.ravel()==1)&(err.ravel()<24)
 x=q[valid,0,0]-p[valid,0,0]
 return np.median(x) if len(x)>4 else np.nan
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('movie',type=Path,help='Full 170-train film or its directory')
 parser.add_argument('--table',type=Path,default=Path(__file__).resolve().parents[1]/'170.tsv')
 args=parser.parse_args()
 movie=args.movie/'MTR-China-Trains-170-Music.mp4' if args.movie.is_dir() else args.movie
 if not movie.is_file():parser.error(f'Missing film: {movie}')
 with args.table.open(encoding='utf-8-sig') as f:
  rows=list(csv.DictReader(f,delimiter='\t'))
 rows_to_test=[r for r in rows if r['key']==r['plate'] or r['key'] in ['nx70','x70']]
 print('beat\tstart_s\tkey\tspeed_kmh\tp10_px\tmedian_px\tp90_px\tpositive_pairs\ttracked_pairs')
 for r in rows_to_test:
  pos=int(r['start_frame'])/60
  cmd=['ffmpeg','-nostdin','-v','error','-threads','3','-ss',str(pos),'-i',movie,'-frames:v','24','-vf','scale=640:360','-filter_threads','1','-f','rawvideo','-pix_fmt','gray','-']
  data=np.frombuffer(sp.check_output(cmd),dtype='u1').reshape(24,360,640)
  moves=np.array([flow(a,b) for a,b in zip(data,data[1:])])
  stats=np.nanpercentile(moves,[10,50,90])
  print(r['beat'],'%.1f'%pos,r['key'],r['speed_kmh'],*('%.2f'%x for x in stats),sum(moves>0),sum(np.isfinite(moves)),sep='\t',flush=True)
  assert stats[1]>0,r['key']
if __name__=='__main__':main()
