"""Specialise the previous deferred-light renderer. Maintains common focal length & optical centre."""
from pathlib import Path
import subprocess as sp, os
here=Path(__file__).resolve().parent
D=Path(os.getenv('SHIFT_TMP','/tmp/shift'))
s=(here.parents[1]/'Velocity/source/speed.cpp').read_text()
s=s.replace("float exhaust){","float exhaust,int mode,float u){\n const bool wet=mode==1, alpine=mode==2||mode==4, bridge=mode==4||mode==5, sonic=mode==3;")
s=s.replace("int worldOffset=(int)(metres*2.7f+36);", """
 if(alpine){hue=V{254,134,54};accent=V{255,201,111};}
 if(wet){hue=ice;accent=V{238,52,92};}
 if(sonic){hue=V{60,229,229};accent=V{254,83,40};}
 int worldOffset=(int)(metres*2.15f+36);
 float flareX=(mode==4? 985.f-u*640.f:627.f-u*324.f);
 """)
s=s.replace("float h=1.6f+pY*v.fac,z=v.farZ;", """float h=1.6f+pY*v.fac,z=v.farZ;
    if(bridge){
     float p=1.6+pY*v.extra;
     float e=line(v.tower,48.f);
     float cable=p-(2.3f+.035f*e*e);
     if(p>-3.f){
      float w=gate(line(v.tower,3.0f),.063f,blur*.7f);
      if(cable<=0)base=mix(base,V{32,29,42},.63f*w);
      if(p<1.3f)base=mix(base,V{39,27,30},.94f);
      if(e>22.72f||fabsf(cable)<.24f)base=V{31,25,39};
      float l=glow((cable+.17f)*16.f);
      base=base+amber*(l*.76f+.56f*glow((p-1.27f)*22.f));
      if(p<1.)base=base+amber*(glow((p-.56f)*12.f)*.37f);
     }
    }
    """).replace("if(track!=3 && h<7.05f)", "if(track!=3 && h<7.05f && !alpine)")
s=s.replace("if(track<2){","if(track<2&&!sonic){")
s=s.replace("if(q[3]){","""if(wet)color=color*V{.74f,.93f,1.f};
   if(alpine)color=color*V{1.14f,1.06f,.94f};
   if(q[3]){""")
s=s.replace("color=base*(1-cover)+car;", """if(alpine)car=car*V{1.11f,1.015f,.93f}+V{255,146,39}*(.095f*refl);
    if(wet)car=car*V{.83f,.92f,1.02f}+ice*(.059f*refl);
    if(sonic)car=car*V{.89f,1.04f,.97f};
    color=color*(1-cover)+car;""")
s=s.replace("color=(color+V{-6,-6,-5})", """// Steel passing between the camera and the vehicle
   if(bridge||sonic){
    float dist=(3.15f-eyeX)/v.dx;
    float yh=1.60f+dist*pY;
    float zz=eyeZ+dist*v.dz+cruise;
    float edge=line(zz+(sonic?0:.10f)*yh,sonic?31.f:76.f);
    float foil=gate(edge,sonic?.18f:.31f,blur+.13f);
    V iron=V{13,20,31}+hue*(.54f*glow((edge-.201f)*15.f)+.25f*glow((yh-.72f)*3.5f));
    if(!sonic&&yh>2.64f)foil=max(foil,.89f*gate(line(zz-yh*.42f,76.f),.185f,blur+.21f));
    color=mix(color,iron,foil*.93f);
    if(yh<.42f&&!sonic){
     float w=gate(line(zz,2.6f),.062f,blur+.095f);
     if(yh>.33f||fabsf(yh-.073f)<.032f)w=1.f;
     color=mix(color,V{22,24,45},w*.95f);
     color=color+amber*(.73f*glow((yh-.307f)*83.f));
    }
   }
   if(alpine){
    float x=(i-flareX)/190.f,y=(j-148)/165.f;
    float l=glow(y)*glow(x);
    if(!q[3])color=color+V{253,145,55}*(l*.74f);
    color=color+V{248,108,39}*(l*.32f+glow(x*.48f)*glow(y*12.f)*.14f);
   }
   if(sonic&&j>720){
    int mirror=max(32,int(2*(822-.079f*(i-590))-j+4.2f*cosf(j*2.6f)));
    auto b=veh+(mirror*W+i)*4;
    float a=sat((j-846+.079f*(i-590))/42.f);
    if(b[3])color=mix(color,rgb(b)*V{.40f,.61f,.71f},a*.55f);
   }
   color=(color+V{-6,-6,-5})""")
s=s.replace("color=(color+V{-6,-6,-5})", """if(mode==6 && i>0 && i<W-1 && j>0 && j<H-1){
     // A scanned boundary tracing the actual normals, depth discontinuities, texture edges and silhouette.
     float travel=u*2.f;
     float beam= -345+2640*sat(min(travel*1.85f,(2.f-travel)*1.95f));
     float qx=i+.187f*(j-520)-beam;
     if(qx<110){
      float z=0;
      for(int a:{-4,4,-4*W,4*W}){
       float e=abs(g[3]-g[a+3])+abs(g[0]-g[a])*6+abs(g[1]-g[a+1])*.71+abs(q[0]-q[a])*.7+abs(q[1]-q[a+1])*.7;
       z=max(e,z);
      }
      float attr=sat(z*.007f);
      float k=fmod((i+metres*26.f),48.f),h=j%48;
      float grid=(k<=1||h<1)?.29f:.03f;
      float fine=(abs(h-24)<.7f||abs(k-24)<.7f)?.06f:.01f;
      V trace=V{10,24,38}+color*(q[3]?.24f:.085f)+ice*(grid+fine);
      trace=trace+V{104,236,247}*attr+V{225,174,65}*(.67f*sat(z*.003f));
      trace=trace+V{255,66,26}*glow((qx+102.f)/74.f)*.46f;
      color=mix(color,trace,sat(.5f-qx*.026f));
      color=color+V{255,138,76}*(.95f*glow(qx/18.)+2.2f*glow(qx/3.));
     }
   }
   color=(color+V{-6,-6,-5})""")
(D/'lens.cpp').write_text(s)
sp.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-std=c++17','-fPIC',str(D/'lens.cpp'),'-o',str(D/'lens.so')])
