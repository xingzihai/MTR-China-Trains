"""Render the eight trams against the environmental texture atlas at 60 fps.
Requires the previously rendered Velocity lighting, material and depth buffers.
"""
from prism import *
here=Path(__file__).resolve().parent
work=Path(os.getenv('PASS_TMP','/tmp/patlas/pass'))
work.mkdir(exist_ok=True,parents=True)
source=(here.parents[3]/'Velocity/source/speed.cpp').read_text()
def patch(a,b):
 global source
 assert a in source,a
 source=source.replace(a,b,1)
patch('int worldOffset=(int)(metres*2.7f+36);',r"""
 const int tile=int(tunnel);
 tunnel=0;
 // Landscape planes follow the 3D camera. A separate reflection card turns
 // in the opposite direction, indexed by window normal and carriage depth.
 const float metresHere=(phase-11.5f)*w/60.f;
 constexpr int tw=2352,th=924;
 const float offx[8]={95.f,97.f,176.f,730.f,100.f,82.f,145.f,357.f};
 const int offy[8]={-16,61,-19,26,0,83,0,22};
 const float depth[8]={112,136,104,151,122,166,90,132};
 const float xtex=offx[tile]-metresHere*focus*.815f/depth[tile];
 const int xtexi=int(xtex);
 const float sx=xtex-xtexi;
 const float tx[8]={113,390,115,127,188,66,190,283};
 const float ty[8]={141,349,126,163,169,224,140,458};
 const float gain[8]={1,.42f,1,.65f,1,.84f,.89f,1.f};
 const V sun[8]={{255,181,89},{255,219,197},{255,209,120},{255,234,184},{255,180,67},{255,159,80},{255,193,95},{255,144,62}};
 const V day=sun[tile];
 const float lumx=tx[tile]+offx[tile]-xtex;
 const V whiteBalance[8]={{1.04,.975,.92},{.988,1,1.02},{1.03,.997,.92},{.979,1.00,1.02},{1.06,.964,.865},{1.085,.94,.86},{1.07,.973,.902},{1.06,.873,.91}};
 float sunx[1920];
 for(int i=0;i<W;i++)sunx[i]=glow((i-lumx)*.0038f)*gain[tile];
 V bounce[256];
 for(int z=0;z<256;z++){
  int rx=clamp(int(750-4.45f*(z-128)+metresHere*44.f),2,tw-3);
  bounce[z]=rgb(sky+3*(rx+th/2*tw))*.48f+rgb(sky+3*(rx+th/3*tw))*.52f;
 }
 """)
patch('645+((j-597)*.91f)),0,H-1','j+offy[tile]),0,th-1')
patch('auto scn=sky+row*8192*3;',r"""
  auto scn=sky+row*tw*3;
  const float suny=glow((j-ty[tile])*.0038f);
  const float ray=glow((j-ty[tile])*.043f);
  int windowY=clamp(int((j-267.f)*1.39f+113.f),2,th-3);
  const byte8 *env=sky+tw*windowY*3;
 """)
patch('int ix=(i+worldOffset)&8191;', 'float pos=(tile==3?i*.81f:i)+xtex; int ix=clamp(int(pos),1,tw-3);')
patch('base=rgb(scn+ix*3)*V{.87f,.95f,1.04f};',r"""
    V plate=mix(rgb(scn+ix*3),rgb(scn+ix*3+3),fract(pos));
    base=plate*V{.913f,.923f,.962f}+V{10.f,10.f,17.f};
    base=base+day*(.087f*sunx[i]*suny); base=mix(base,V{8.f,14.f,29.f},sat((j-768.f)*.0115f));
 """)
patch("if(track<2){","if(track<2 && (tile==0||tile==1)){")
patch('ht<2.95f','ht<.48f')
patch('if(track!=3 && h<7.05f)', 'if(track!=3 && h<2.5f)')
patch('base=V{87,99,132}*(b*shade);',r"""
      base=(V{65,78,105}+day*.119f)*(b*shade);
      if((tile==6||tile==4||tile==2)&&fabsf(k-.751f)>.162f){
       float m=(.42f+.31f*glow(line(zz,2.4f)*1.91f)+.18f*glow(line(x,.24f)*21.f));
       base=(V{67,103,61}+day*.087f)*(shade*m);
      }
 """)
patch('car=car*(V{.90,.94,.98}*trans[z])+spec+V{.27,.24,.18}*(L*car.r);',r"""
    float glass=sat((material-.35f)*2.1f)*sat((.95f-material)*11.f);
    float distance=cruise+1.f-z*(48.f/255.f);
    float shade=glow(line(distance+1.1f,4.6f)*3.f);
    float canopy=(tile==4||tile==6||tile==2||tile==7)?1.f:.25f;
    float reflectX=1344.f-6.94f*(b-128.f)+metresHere*27.f-(z-23)*3.75f+(i-864.f)*.19f;
    int ex=clamp(int(reflectX),1,tw-3);
    V skycol=mix(rgb(env+ex*3),rgb(env+(ex+1)*3),fract(reflectX));
    skycol=skycol*V{.92f,.97f,1.f};
    V lighting=whiteBalance[tile];
    car=car*(lighting*(trans[z]*(1.063f-.105f*shade*canopy)))+spec*.72f+V{.15,.14,.117}*(L*car.r);
    car=mix(car,skycol*V{.72f,.81f,.89f}*cover,.269f*glass);
    car=car+bounce[b]*(.052f*refl*cover);
    car=car+day*(refl*cover*.37f*sunx[i]*glow((j-355.f)*.0057f));
 """)
patch('color=(color+V{-6,-6,-5})*(vign*1.07f);',r"""
   // Anamorphic scattering from each district's key light.
   float diffr=glow((i-lumx)*.00175f)*glow((j-ty[tile])*.184f);
   color=color+day*(.21f*suny*sunx[i]+.051f*sunx[i]*ray+.084f*gain[tile]*diffr);
   color=(color+V{-6,-6,-5})*(vign*1.052f);
 """)
(work/'pass.cpp').write_text(source)
sp.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-std=c++17','-fPIC',str(work/'pass.cpp'),'-o',str(work/'pass.so')])
sc=ct.CDLL(str(work/'pass.so'))
sc.frame.argtypes=lib.frame.argtypes
sc.frame.restype=None
keys='lr5 sy ha hs njql ts gzhp sytr'.split()
def scene_texture(index):
 # Guard bands on each side prevent bilinear bleeding between atlas UV cells.
 path=here/'environments.png'
 x=(index%2)*701+4
 y=(index//2)*280+4
 cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-filter_threads','1','-vf',f'crop=693:272:{x}:{y},scale=2352:924:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-']
 return np.frombuffer(sp.check_output(cmd),dtype='u1').reshape((924,2352,3))
def go(test=False):
 start=time.monotonic()
 if not test:
  cmd='ffmpeg -v error -y -nostdin -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  proc=sp.Popen(cmd+[str(work/'all.mp4')],stdin=sp.PIPE)
 board=Image.new('RGB',(1120,1260))
 refs={}
 for j,k in enumerate(keys):
  bg=scene_texture(j)
  for i in ([11] if test else range(24)):
   n=792+j*24+i
   key,d,p,h=detail('all',n)
   assert k==key and catalog[k]['speed']==70
   sc.frame(pix,car(k),bg,bytype[catalog[k]['kind']],d,70.,strong(i,7),.11+j*.076,i,0,1,float(j),0.)
   if k=='sy':travel.weather(n/60,False,.6)
   if n>=977:travel.wipe((n-985)/42,.87)
   stamp('all','alps',n,792,984,True)
   if not test:proc.stdin.write(memoryview(pix))
   if i in (0,11,23):
    refs[str(n-792)]=pix[::9,::9,2::-1].copy()
   if i==11:
    board.paste(Image.fromarray(pix[:,:,2::-1]).resize((560,315),Image.Resampling.LANCZOS),(j%2*560,j//2*315))
    print(j,k,round(time.monotonic()-start,2),flush=True)
    board.save(work/('preview.jpg' if test else 'all.jpg'),quality=94,subsampling=0)
 if not test:
  proc.stdin.close()
  assert proc.wait()==0
  np.savez(work/'refs.npz',**refs)
if __name__=='__main__':go('test' in sys.argv)
