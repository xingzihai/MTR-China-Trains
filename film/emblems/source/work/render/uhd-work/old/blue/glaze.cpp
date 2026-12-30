// A per-pixel relight on the original car coverage pass. Scene is a stack of
// vector cels: a deep elevation, a floating steel section and the running rails.
#include "glass.cpp"
inline C plan(const B*src,float x,float y) {
 constexpr int X=4864, Y=2240;
 x=clamp((x+256)*2+.5f,0.f,X-2.f);y=clamp(y*2+.5f,0.f,Y-2.f);
 const B* d=src+(int(y)*X+int(x))*4;
 float fx=x-int(x),fy=y-int(y);
 return mix(mix(col(d),col(d+4),fx),mix(col(d+X*4),col(d+X*4+4),fx),fy);
}
extern "C" void engrave(B*pic,const B*veh,const B*wall,const B*sheet,const B*flare,
 float dx,float dy,float pos,float scan,float orb,int number,int row){
 C stamp={float(number&255),float((number>>8)&255),float((number>>16)&255)};
 const float beam=-345+2640*sat(min(scan*3.7f,(1.f-scan)*3.9f));
 const float light=pos*3.5f;
 #pragma omp parallel for num_threads(4) schedule(static)
 for(int sy=0;sy<H;sy++){
  float j=(sy+.5f)*.5f-.5f;
  const float u=j-491.f;
  const float lamp=glow((j-433.f)*.019f);
  const float vign=1.f-u*u*.0000011f;
  for(int sx=0;sx<W;sx++){
   float i=(sx+.5f)*.5f-.5f;
   const int off=(sy*W+sx)*4;
   float xx=i+.187f*(j-520);
   float q=xx-beam,mark=smooth(.5f-q*.026f);
   float x=i-dx,y=j-dy;
   float trans=veh[off+3]/255.f;
   C a=col(pic+off);
   float e=i-light;
   float cut=(i-698+u*.125f-pos*1.9f);
   float flash=glow(cut*.007f);
   float rail=1.f-smooth((j-838.f+.105f*i)/32.f);
   if(trans<1.f&&rail>.0001f){
    float fold=glow((j-442.f)*.0034f)*glow((i-267.f)*.0024f);
    C front=plan(sheet,x,y),back=plan(wall,i-dx*.312f,j-dy*.31f);
    C bloom=plan(flare,x,y);
    float grain=(rand2(sx+row,sy)-.5f);
    float brush=rand2(int((x+290)*.013f),int(y))-.5f;
    float soft=glow((i-294.f)*.0026f);
    float w=glow((j-337.f+.043f*i)*.014f);
    float spec=glow((q+80.f)*.012f);
    float foil=glow((i-1600-.79f*u+dx*3)*.004f);
    float edge=glow((i-475.f+.38f*u-dx*1.8f)*.007f);
    C field=mix(C{41,23,6},C{53,26,3},mark)+C{44,24,6}*(.9f*fold+.28f*foil+flash*.5f);
    field=field+stamp*(.072f*edge+.029f*w+.117f*flash);
    float grid=(sx+2*row)%128<2||sy%128<2?.065f:.0f;
    field=field+cyan*(grid*(.37f+.63f*mark)+.03f*brush+.019f*grain);
    field=field+back*(.59f+.22f*mark)*(.85f+.4f*edge);
    float paperHue=.21f*mark;
    front=mix(front,C{1.1f,.90f,.67f}*front,paperHue);
    field=field+(front*(.88f+spec*.54f+flash*.23f)+bloom*(.22f+.31f*soft+.31f*mark))*(.43f+.34f*soft+.16f*fold);
    field=field*vign+cream*(.23f*spec+.57f*glow(q*.093f));
    const float lane=1-smooth((j-550.f+.0125f*i)/81.f);
    float amount=(.88f+.099f*mark)*(.75f+.235f*lane+.19f*soft);
    amount*=1-.34f*smooth((i-790.f)/890.f);
    const float fade=sat(amount)*rail*(1.f-trans);
    a=mix(a,field,fade);
   }else if(trans>0.f){
    const B* g=veh+W*H*4+off;
    const float shine=glow((g[0]*.0067f+.00076f*pos-.68f)*13.f);
    float ylight=glow((j-350.f-.037f*i)*.024f);
    float t=trans*(1.f-mark)*(shine*.18f+flash*.13f+ylight*.091f);
    a=a+stamp*(t*(.38f+.71f*(g[2]/255.f)))+cyan*(.085f*glow(q*.0053f)*mark);
   }
   if(q>-240&&q<160){
     float strength=smooth((2200.f-abs(beam-960))*0.001f);
     a=a+cream*(strength*(.31f*glow(q*.017f)+1.f*glow(q*.47f)))+cyan*(.35f*glow((q+21.f)*.53f));
   }
   float valve=glow((i-298.f-.93f*dx)*.0025f);
   a=a+stamp*(.027f*lamp*valve+.042f*orb*glow((i-723.f)*.0013f));
   put(pic+off,a);
  }
 }
}
