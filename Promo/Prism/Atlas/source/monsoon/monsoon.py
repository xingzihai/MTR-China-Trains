"""Render the eight on-line station tableaux with glossy local IBL and rain optics."""
from prism import *
srcdir=Path(__file__).resolve().parent
where=Path(os.getenv('MONSOON_TMP','/tmp/patlas/monsoon'))
where.mkdir(parents=True,exist_ok=True)
target=[r.split('\t')[0] for r in (srcdir/'routes.tsv').read_text().splitlines()]
def build():
 source=(D/'lens.cpp').read_text()
 def edit(old,new):
  nonlocal source
  assert source.count(old)==1,old
  source=source.replace(old,new)
 edit('extern "C" void frame', '#include "world.hpp"\nextern "C" void frame')
 edit('if(wet){hue=ice;accent=V{238,52,92};}', '''World world(sky,u);
 if(wet){hue=mix(ice,world.lamp,.23f);accent=world.lamp;}''')
 edit('auto scn=sky+row*8192*3;', '''auto scn=sky;
  float ripple=0.f;
  if(j>=576)ripple=13*sinf(2.3f*j+phase*3.6f)+5*cosf(.55f*j-phase*5.2f);''')
 i=source.index('    int ix=(i+worldOffset)')
 j=source.index('    float ht=',i)
 source=source[:i]+'''    base=world.project(i,j,ripple);
'''+source[j:]
 edit('if(wet)color=color*V{.74f,.93f,1.f};', '''if(wet){
    if(j>650&&j<932&&i<1690){
       float gloss=sat((j-650.f)/86)*sat((932.f-j)/220);
       V puddle=world.project(i+ripple,clamp(1395-j,175,570),ripple);
       color=color+puddle*(gloss*.25f);
    }
   }''')
 edit('if(wet)car=car*V{.83f,.92f,1.02f}+ice*(.059f*refl);','''if(wet) {
      car=car*V{.87f,.91f,.97f}+hue*(.019f*refl);
      if(g[2]<239){
       V local=world.radiance(i,j,z,b,refl);
       car=car*(1.f-.115f*refl)+local*cover;
       car=car+world.lamp*(.062f*glow((i-480.f)*.0023f)*cover);
      }
    }''')
 edit('base=base+hue*(l*1.36f);','base=base+hue*(l*.67f);')
 edit('V spec=(hue*(.25f*L+.78f*mirror)+accent*(.48f*Y))*(refl*cover);','V spec=(hue*(.19f*L+.57f*mirror)+accent*(.41f*Y))*(refl*cover);')
 cpp=where/'moist.cpp'; cpp.write_text(source)
 so=where/'moist.so'
 sp.check_call(['g++','-std=c++17','-O3','-march=native','-ffast-math','-fopenmp','-fPIC','-shared','-I',str(srcdir),str(cpp),'-o',str(so)])
 lib=ct.CDLL(str(so));lib.frame.argtypes=travel.lens.frame.argtypes;lib.frame.restype=None
 travel.lens=lib
 travel.sky=np.frombuffer(sp.check_output('ffmpeg -v error -threads 1 -i'.split()+[str(srcdir/'cities.png')]+'-filter_threads 1 -pix_fmt rgb24 -f rawvideo -'.split()),dtype='u1').reshape(1254,1254,3).copy()
def run():
 build();t=time.time()
 check='test' in sys.argv
 if not check:
  cmd='ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  p=sp.Popen(cmd+[str(where/'all.mp4')],stdin=sp.PIPE)
 for i,k in enumerate(target):
  key,d,_,_=detail('all',1944+i*24+12)
  assert key==k
  for f in ([12] if check else range(24)):
   q=i*24+f
   local_scene('all','storm',1944+q,q,192)
   stamp('all','storm',1944+q,1944,2136,True)
   if f==12:
    save(where/(k+'.jpg'),1024)
    print(i,k,round(time.time()-t,2),flush=True)
   if not check:p.stdin.write(memoryview(pix))
 if not check:p.stdin.close();assert p.wait()==0
 print('done',round(time.time()-t,2))
if __name__=='__main__':run()
