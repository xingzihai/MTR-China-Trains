"""Conform the longer race to the same dramatic beats without repeating any consist."""
from surge import *
d=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))
flags='-an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
p=sp.Popen('ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i -'.split()+flags+[str(d/'express.mp4')],stdin=sp.PIPE)
n=0
for movie,cnt in [(P/'comic/all.mp4',456),(d/'surge/station.mp4',24),(d/'fly/fly.mp4',120)]:
 pipe=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',str(movie),'-frames:v',str(cnt),'-filter_threads','1','-f','rawvideo','-pix_fmt','bgra','-'],stdout=sp.PIPE)
 for j in range(cnt):
  assert pipe.stdout.readinto(spare)==spare.nbytes
  if n<480:
   ii=np.interp(n,[0,45,94,168,240,288,312,341,380,417,456,479],[0,23,47,96,120,192,216,235,243,251,264,287])
   pars=data(round(ii))
   for center in (365,413):
    if abs(n-center)<12:
     amt=(1.+cos(pi*(n-center)/12))/2
     pars[0]+=amt*.51
     pars[1]+=amt*234;pars[2]+=amt*68
     pars[4:6]=0
   dll.chase(pix,spare,pars)
   stamp('all','race',3288+n,3288,3768,True)
  else:
   pix[:]=spare
   if j<72:
    quad(61,815,276,55,12,SHADE)
    for x in range(4):quad(80+x*23,849,17,5,2,'#FF673E' if x==1 else PAPER,1.0 if x==1 else .48)
    numerals('154',177,858,34,PAPER,.99,0,-.135)
    txt(' / 154',229,858,22,PAPER,.89,1,-.11)
  p.stdin.write(memoryview(pix))
  if n%24==9 or n in (365,413,468,479,480,551,560,599):
   save(d/f'hero{n:03d}.jpg',624);print(n,flush=True)
  n+=1
 assert pipe.wait()==0
p.stdin.close();assert p.wait()==0 and n==600
