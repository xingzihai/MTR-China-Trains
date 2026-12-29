/* Rail · static cab scenery in metres. The lead coupler starts at 0; stop board at +420.
   Includes its own rails. +z is ahead, -x is to the driver’s right. */
(() => {
'use strict';
// Rasterized wayfinding characters, 20px Noto Sans CJK SC. No fonts or servers at runtime.
const han={"停":"000003600vv7gvv7g100opv3sov3sov3uov3s000ouv7ouv7o606osv7oov1o0e0o0e0ogf0og700000","复":"000003000300gvv7ovv7s100svv1g3g1gvv1g3g1gvv10vv10vv1gvv1ofu0gsf00uf0svv7s3g70000","兴":"000008000s07co07soh3ooh3ohh1gho1g1s00000svv7svv7000007c007s0g3o3s1g3s00780020000","号":"00000000gvv1gvv1g1g1gvv1gvv100000000svv7svv707000vv1gvv100o100o100o00gv00gf00000","和":"00000800gv00sfv783v703370337sv37sv37g337g737of37ov37cb37e3v743v70377033303000000","谐":"00000oo0ooo0opv6grv70po10oo0spv6str7gtu7g160gpv3gpv3gv03gvv3grv3opv3oov30o030000","货":"0000063007j7o3v3srf0sr3603v703u30000gvv1gvv1ghh1ghh1ghh1gph10sv0gvu3s7g7o0020000","车":"00000s000s000c00svv7svv707000330g330ovv3gvv3003000300030svv7svv70030003000300000","动":"0000000000c0svc0svc000c000v7svu7svc6g1c6g9c6odc6ooe6ou66sv76sr778g370gr300p30000","所":"00000002gfo7svu7s1u0s060sf60sf60scufscvfsf73sf73s073c033c033cg33cg13eo134g030000","场":"0000g100gpv1gpv1g1s0g1e0s770svv7gpv7g1r6g1r6ghp6grd6ovc6sf67s0774g330op30go10000","高":"00000g100g10svv7svv70vv0gvv1g3o1gvv10vv0ovv3svv7s007suf7suf7suf7suf7s6o380g10000","原":"00000000ovv7ovv7o030osv3ouv3o603ouv3ouv3o603ouv3osv3s470scn1cen3c777cr760g300000","站":"0000g1c0g3c003c0sfc0sfs700s7c6c086c0o6c0omv7omv7om16on16gv16sv16shv70gv70g160000","机":"0000g300g3v1g3v1g3j1sfj1sfj1g3j1g3j1o7j1o7j1ofj1svj1ujh1kjhdkjhdgrhdgvgfgb070000","务":"00000c000e000vv3gvv3o7s1ouf00sf0svv7s3o70o100o10ovv3ovv30cg30eg3g7g1s3v1o0v00000","段":"00000600gfv1o7v1o0j1o0j1ofj1ofj7og17ov10ovv3ogv3o0j3ofm1ufu1s1s0o0v3oon7og160000","滨":"00000060o0e0otv7gtv70cg70sv3sof0sp00gov30ov7goo0gpo0ovv7ouv7sgh1csh3cu0704020000","江":"00000000o100ovv7grv700e000e0c0e0s1e0o1e000e000e003e003e0g3e0o1e0otvfssvf00000000","东":"00000o000o100s00svv7svv706000730g330ovv3gvv3003001j003r1g3j3o1j3o137ss360o100000","雪":"00000000ovv3ovv3svv7svv7cg16cvt6cg16gvt10nt0gvv1gvv100g1gvv1gvv1gvv1ovv100g10000","岭":"0000g1c0g1c0g1u0k5u0s5j1slj3stf7stc6s580slv3slv3s5g1s5o1s7r0s7v0c6s000o100g00000","北":"000004600e600e600e600e67sfm7sfu30eu00e600e600e600e60of6esf6ece660eu70eu700000000","南":"00000g100g10svv7svv70g10ovv3ovv3oc63oc63oc63ouf3ouf3og13ouf3ouf3og13ogp3o0o10000","湖":"00000000oos7ops7gpc60uf60uv7sos7soc6goc60uf60uv7g7v7o7f6ouf6ouf6s666c4m700230000","西":"00000000svv7svv70c600c60ovv7ovv7oc67oc67oe67o7u7o3u7o007o007o007ovv7ovv7o0030000","编":"0000g1c0g1c0opv7oov7oq06cvv7srv7sr00gpv7oov7srv7srv7cov70vv7sfv7scv74cv700120000","组":"00000100g3v3ghv3gh33ok33ou33snv3sjv3gj33gh33on33snv3sgv30g33gn33sn33spv70ov70000","山":"00000g100g100g100g10og13og13og13og13og13og13og13og13og13og13ovv3ovv3000300030000","临":"000003300330cjv7cjv7cr50cvd0cvs1cbo1c3g0cjv7cjv7cjd6cjd6cjd6cjd6cjv70jv70j160000","青":"00000g10ovv3ovv3gvv1gvv10g10svv7svv70vv1gvv1g3g1gvv1g3o1g3o1gvv1g3o1g3u1g1u00000","電":"0000gvv1ovv30g10svv7svv7cnt6cg16gnt10000gvv1gvv1gph1gvv1gvv1gvv7gh160gv700v30000","車":"00000g100g10svv7svv70g10gvv1gvv1gvv1gvv1ghh1gvv1gvv10g10svv7svv70g100g100g100000","茶":"000007s007s0svv7svv70nt00o300s700fu1snp7sh17gvv1gvv10g100nt0gjp1ohh3os130s100000","餐":"000003000vv3g7u3ofm1ccu1k7v3gj73st70cfu1snt7svv70vv00vv00vv103v30vv1gvp303010000","廳":"00000g10ovv7ovv7o000ovv7oru7ouo0oqu7oua7ouu7sv00sov7svu7cqo2cvv6cqf7uvf74os10000","永":"000004000u100s700070gv30gv100g330gj7snr3snv00nf00jf0gjt0ohp1shh7sg178u120s000000","安":"00000o100o10svv7svv7s007so070s000s00svv7svv707s007e0gv700s700sv0gvu3s7o7o0030000","藥":"000006c0svv7svv70md0ggh1osn1svv6stv3gdm3ovn7svv70i10svv7svv70vf0ont3shh78g120000","房":"00000g100g10ovv3ovv3o003ovv3ovv3o030o070ouv7ouv7oo10oov3sov3ssg3ceg3e7u1c2s00000","雲":"00000000ovv3ovv1svv7svv7cg16cnt6cg16gnt10g10gvv1gvv1svv7svv707s0gvv1gvv3g1010000","海":"00000g00op10orv70tv70c000uv3csv3sp63ooc30uvf0uvfgp63gtc3otv7osv7s0g3c0s100s00000","銀":"00000300g3v7o7v7su36ssv7s7v7o736g136sfv7sfv7g5r2sfr7s7r3o7j1ofr3svf7shf60g100000","行":"00000300gjv7ohv7s100s200c7000700grv7opv7s1g1u1g1s1g1g1g1g1g1g1g1g1o1g1u1g1u00000","港":"00008gh1ohp1ovv70tv70gp10gp1cuvfsvvfgoh10sv30uvfgvp7gnv1ohv0og16sg16sgv780v30000","風":"00000000ovv3ovv3o1k3ovv3ovj3ohh3ovv3ovv3omt3omt3ouv3ouv3ogd3ooffsvffcvofc0060000","酒":"00008000svv7ovv7g0r000r00sv7ssv7sdb6ocb60sp70sp7gd06otv7osv7oc06ssv7csv70c060000","店":"00000g300030ovv7ovv7o000o030o030o0v7o0v7o030o030ouv3ouv3s603s603cuv3euv306030000","開":"00000000sfv7sfv7sc77sfv7sc77sfv7sfu7suf7suf7sc67sc67svv7svv7sc67se67s6u7s2m30000","業":"0000gc61gdm3gdm1svv7svv706c0ovv3ovv30g10gvv1gvv30g10svv7svv70uv0ont7shh78g120000","商":"00000g100g30svv7svv706c00ec0ovv3ovv3oc63oee3o7s3ovv3ouf3o6c3ouf3ou73o0o3o0o10000","花":"000006c006c0svv7svv706c0064007700773g3v3o3v1s3f0sr700r70037e037603v703u703000000","園":"00000000svv7svv7cg16cuf6cg16cvv6c006cuf6c6c6cuf6cor6cuf6sjt7cg06svv7svv7c0060000","書":"00000g10gvv10gh1svv7svv70gh1ovv10g10ovv3svv7svv70000gvv1g1g1gvv1g1g1gvv1g3g10000","局":"00000000ovv1ovv1o1g1ovv1ovv1o100o100ovv7ovv7o007ouf7ouf7s6e7suf3cuf3c6o300o10000","黃":"000006c0ovv3ovv306c00uf00uf0svv7svv7gvv1gvv1ghh1gvv1gph1gvv1gvv107s1s3o7s0030000","台":"00000c000e00074007e0g3s0o1o1svv3svv7c0030000ovv1ovv1o1o1o0o1o0o1o1o1ovv1ovv1o0o1","板":"o002o0s3oov7oof0ur00ur00opv7opv3sr33sr73svm3uou1usu1qss0qcs0ocu1ouv7ov37o4160000","桥":"o0g3oov3oov0o060u360uvv7oov7ohj1sjh3sv17uvj7uoj7v0j1qgj1qgj1ogh1ooh1osg1o8g10000","桃":"o0r0o0r0o0r0ocr6uvr6uvr7oor3spr3s1r0s3r1ujr3usr7uurevsp4qgp0oopcoooeouo7oco70000","园":"0000uvv7uvv7e007evf7evf7e007e007uvv7uvv7ee37e637e7r7u7v7u3f7e007uvv7uvv7e0070000","新":"g101g1s3uvv3uv70ce70c670c670uvv7uvv7g1n3uvn3uvn3g1j3sfj3mtj3mpj3ghj3ohh3o1g30000","竹":"o160o160o170s070svvfsvvfurr1urh1mrh1kjg1g3g1g3g1g3g1g3g1g3g1g3g1g3o1g3u1g3u00000","苗":"03c003c0uvv7uvv703e003c00000ovv3ovv3ooh3ooh3ovv3ovv3ooh3ooh3ooh3ovv3ovv3o0g10000","栗":"0000uvv7uvv70670svv3svv3c6n3c6n3svv3svv30o100o10uvv7uvv70u70gvv0upt7uoh74o120000","中":"0o100o100o100o10svv3svv3co13co13co13co13svv3svv3co134o100o100o100o100o100o100000","彰":"00000300uv17uvh3oss1uvv0uv300007svh3cop3cot1svv0co52sv170307uvh3uvt103u003e00300","化":"03300j30gj30gj33oh37shj3uhr1uhv1uhv0ohf0op30ov30ov32ol3eoh36oh36o1v7o1v3o1000000","云":"0000ovv1ovv1000000000000uvv7uvv70v000f0007c0g7s0g3s1o1s1svv3svv3s707000300000000","林":"g1s0g1s0g1s0g1s0uvv7uvv7o3s1o3u1o7u1sfv1sfv3ulv3mht7mpteips6ghs0g1s0g1s0g1s00000","嘉":"0o10uvv7uvv70o10svv3ovv1ovv1ovv1ovv1ovv107e0uvv7uvv7g100uvv3sfv3sc33efv366v30000","义":"00000o000o000oh3ooh3ohh1o1o1g1o0g3s007e00ee00u700s300s300u70gfv0s3s7u1o760020000","左":"0c000e000e000e00uvv7uvv7070007000300gvv7gvv7o170o170s070u070e0706vv70vv700000000","营":"03c003c0uvv7uvv703c0uvv7uvv7evf7uvv7g3s0gvv0gvv00000ovv1ovv1o0g1ovv1ovv1o0g10000","瑞":"0060ude7ude7sce7ssv7ssv7s000uvv7uvv7s060s060ssv7ssv7scr6sfr6udr66cr60cr70cr70000","芳":"03c003c0uvv7uvv703c00rd00o10uvv7uvv7060006000vv10vv107o1g3o1o3o1s1o0ugv060f00000","宜":"00000o000o10uvv7uvv7e007e007uvf7gvf0g3c0gvf0gvf0g3c0g3c0gvf0gvf0g3c0uvv7uvv70000","兰":"00000180g3s003s007e007e0uvv7uvv7000000000000svv1svv10000000000000000uvv7uvv70000","罗":"0000svv3svv3c673c673svv3svv30e000e000vv1ovv1s1o1s7s00ef00s700s30ov00s700s0000000","莲":"03c0uvv7uvv703c04g30euv7suv78o000se0usv3usv3o0e0ouv7ouv7o0e0s1e0u7446vv76sv70000","玉":"0000svv3svv30o100o100o100o100o10ovv3ovv30o900od00ot00op10oh10o10uvv7uvv700000000","里":"0000ovv3ovv3ooh3ooh3ovv3ovv3ooh3ovv3ovv30o100o10svv3svv30o100o10uvv7uvv700000000","屏":"0000svv7svv7s007svv7svv7sco1sco1svv7svv7sso0cso0svv7svv7eso0eeo0efo067o042o00000","雄":"o120o1v1o1j1uvj1uvv7oov7ooj1soj1s7v7c3v7c3j1e7j1mfv7ndv7udj1ovj1ovv7opv700300000","基":"0000g3o0g3s0svv7svv3gvv0gvv0g3s0gvv0gvv0g3s0vvv7uvv7opp1uvv7evf70o10svv3svv30000","隆":"0070u3v3ujv36vj3mvv1m1v0mpv7utj7mtv763v16rc06rv36vv7ufc0upv36gv360c06sv76sv70000","七":"06000e000e000e000e000e070uv7svv7uv70uf000e000e000e030e070e070e070uv30sv300000000","堵":"o030o037osv7osv3o0j1u3r1uvvfouvfog70oo30ouv3ouv3on13ujv3ugv36g130gv30gv30g130000","松":"o100o1r1ohr1ohj1unh3uvh3op17ote7sve6s370s770u7n1unj1vhj3qh13opv7otv7opf6o1020000","树":"o003s003s003su33utv7uhv7sm13su13std3std3urt3upp3uop3vs33uc33se13s603s6o3s0o10000"};
const digit=['f99999f','2622227','f11f88f','f11f11f','999f111','f88f11f','f88f99f','f112244','f99f99f','f99f11f'];
const square=(x)=>x*x;
const minus=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function unit(a){const len=Math.hypot(...a)||1;return a.map(x=>x/len)}
const steel=0x83949d,milk=0xf1ede2,ice=0xe7eef5,deep=0x25334a,dark=0x3e4955,concrete=0xb9bfbe,warning=0xffbf38,glass=0x759eb2;
const greens=[0x95ba48,0x478650,0x64a662,0x4e9257,0x7aab54,0x56853d];
const paints=[0xeeeeec,0x276799,0xabcad1,0xca4236,0x488176,0xf3c349];
const building=[0xe0d7c6,0xeff1e9,0xbed0d1,0xc8bba5,0xd4d6d1,0x9daab2];
const windows=[0x60859e,0x7499ae,0x8bb5c6,0x4c697d,0x93bacc,0x94b4c3];
const neon=[0xbd3a3e,0x1e6c72,0x385272,0xe2892f];
const shop=['茶餐廳','永安藥房','雲海銀行','港風酒店','電車','花園書局'];
window.cityRoute=function cityRoute(card){
 const {key}=card;
 const metro=false,tunnel=false,hk=false;
 const high=['复兴号','和谐号'].includes(card.category)&&key!=='cr200j';
 const freight=card.category==='货车'||['hxd1','hxd2','hxd1c','hxd3','ss4g','df8b','df4b'].includes(key);
 const plateau=key==='qz25t';
 const wire=!card.formation[0].id.startsWith('cn_df')&&!plateau;
 const snow=['qz25t','cr400bfc','crh5a','crh2g','crh380b','hxd3','ss4g','df8b'].includes(key);
 const spring=['cr400af','cr400afa','cr400afz','cr300af','crh2a','crh2e','crh380a','hxd3d','25g','cr200j','ss8','df11g'].includes(key);
 const fall=['cr400bf','cr400bfb','crh380cl','crh6a','crh3c','crh380d','hxd1d','df4d','df11','25k','25b','ss9g'].includes(key);
 const palm=['crh6a','crh1a'].includes(key);
 const water=['cr400af','cr400bf','cr400afz','cr400afb','cr400bfb','crh380a','crh380cl','crh2a','crh2eng','crh6a','crh1a','cr300bf','hxd3d','25g','25k','ss8','25t'].includes(key);
 const viaduct=high||water;
 const ground=viaduct?-7.16:-1.56;
 const start=card.stations?.[0]|| (high?'动车所':freight?'货场':plateau?'高原站':'机务段');
 const dest=card.stations?.at(-1)|| (high?(water?'滨江东站':snow?'雪岭北站':'南湖西站'):freight?'北编组场':plateau?'雪山站':water?'临江站':'青山站');
 const accent=parseInt(card.color,16)||0x3f8185;
 card.tunnel=false;
 let seed=12881;
 for(const s of key)seed=Math.imul(seed,31)+s.charCodeAt(0);
 const rnd=()=>((seed=(Math.imul(1664525,seed)+1013904223)|0)>>>0)/4294967296;
 const choose=palette=>palette[Math.floor(rnd()*palette.length)];
 const range=(a,b)=>a+(b-a)*rnd();
 // Interleaved stream. Growing in slabs avoids allocating a separate JS object per vertex.
 let data=new Float32Array(900000),ptr=0;
 function quad(p,q,r,s,n,c,e=0){
  if(ptr+60>data.length){const more=new Float32Array(data.length+600000);more.set(data);data=more}
  const red=((c>>>16)&255)/255,green=((c>>>8)&255)/255,blue=(c&255)/255;
  for(const v of [p,q,r,p,r,s]){
   data[ptr++]=v[0];data[ptr++]=v[1];data[ptr++]=v[2];
   data[ptr++]=n[0];data[ptr++]=n[1];data[ptr++]=n[2];
   data[ptr++]=red;data[ptr++]=green;data[ptr++]=blue;data[ptr++]=e;
  }
 }
 // Facing the driver at -Z, or facing the tracks on either side.
 function plate(x,y,z,w,h,c,e=0,dir=0){
  const u=dir?0:w/2,v=dir*w/2;
  quad([x-u,y-h/2,z-v],[x-u,y+h/2,z-v],[x+u,y+h/2,z+v],[x+u,y-h/2,z+v],[dir,0,dir?0:-1],c,e);
 }
 function top(x,y,z,w,d,c,e=0){
  quad([x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2],[0,1,0],c,e);
 }
 function box(x,y,z,w,h,d,c,e=0){
  const a=x-w/2,A=x+w/2,b=y-h/2,B=y+h/2,f=z-d/2,F=z+d/2;
  const p=[a,b,f],q=[A,b,f],r=[A,B,f],s=[a,B,f],P=[a,b,F],Q=[A,b,F],R=[A,B,F],S=[a,B,F];
  quad(p,s,r,q,[0,0,-1],c,e);quad(P,Q,R,S,[0,0,1],c,e);
  quad(p,P,S,s,[-1,0,0],c,e);quad(q,r,R,Q,[1,0,0],c,e);
  quad(p,q,Q,P,[0,-1,0],c,e);quad(r,s,S,R,[0,1,0],c,e);
 }
 function beam(a,b,w,c,e=0){
  const D=unit(minus(b,a)),U=unit(cross(D,Math.abs(D[1])>.95?[1,0,0]:[0,1,0])),V=cross(D,U);
  const map=(p,i,j)=>p.map((v,k)=>v+w*.5*(i*U[k]+j*V[k]));
  const offsets=[[1,1],[-1,1],[-1,-1],[1,-1]];
  const aa=offsets.map(p=>map(a,...p)),bb=offsets.map(p=>map(b,...p));
  for(let i=0;i<4;i++){
   const j=(i+1)%4;quad(aa[i],aa[j],bb[j],bb[i],unit(cross(minus(aa[j],aa[i]),D)),c,e);
  }
  quad(aa[3],aa[2],aa[1],aa[0],D.map(v=>-v),c,e);quad(...bb,D,c,e);
 }
 function glyph(letter,x,y,z,size,c,e=1,side=0){
  const mask=han[letter];if(!mask)return;
  const u=size/20;
  for(let j=0;j<20;j++){
   let bits=parseInt(mask[j*4+3],32)*32768+parseInt(mask[j*4+2],32)*1024+parseInt(mask[j*4+1],32)*32+parseInt(mask[j*4],32);
   for(let i=0;i<20;i++)if(bits>>i&1){
    const start=i;while(bits>>(i+1)&1)i++;
    const l=(start+i-19)*.5*u;
    plate(x-(side?0:l),y+(9.5-j)*u,z-side*l,(i-start+1)*u,u,c,e,side);
   }
  }
 }
 function digits(num,x,y,z,height,color){
  const s=String(num),u=height/7;
  for(let i=0;i<s.length;i++){
   const bits=digit[+s[i]];
   for(let j=0;j<7;j++)for(let k=0;k<4;k++){
    if(parseInt(bits[j],16)&(8>>k))plate(x+((s.length-1-2*i)*2.5+1.5-k)*u,y+(3-j)*u,z,u,u,color,1);
   }
  }
 }
 function tree(x,z,h,flavor){
  const green=choose(greens),tone=flavor?choose(flavor):green;
  const y=ground;
  box(x,y+h*.41,z,.42,.82*h,.42,0x745039);
  top(x+.38,y+.034,z+.47,2.5,2,0x628558);
  if(snow){
   for(let i=0;i<4;i++){
    const y0=y+h*(.46+i*.175),w=(4.75-i)*.76;
    box(x,y0,z,w,.21*h,w,0x306455);box(x,y0+.11*h,z,w+.01,.15,w+.01,ice);
   }
  }else if(palm){
   for(let i=0;i<6;i++){
    const a=i*Math.PI/3,dx=Math.cos(a),dz=Math.sin(a);
    beam([x,y+h*.83,z],[x+1.15*dx,y+h*.98,z+1.15*dz],.414,tone);
    beam([x+1.1*dx,y+h*.98,z+1.1*dz],[x+2.1*dx,y+h*.85,z+2.1*dz],.496,tone);
   }
  }else{
   const r=.31*h;
   for(let j=0;j<5;j++){
    const a=j*Math.PI*.50;
    const x0=x+Math.sin(a)*(j===4?0:r*.59),z0=z+Math.cos(a)*(j===4?0:r*.59);
    box(x0,y+h*(j===4?1:.798)+range(-.21,.17),z0,r*1.29,r*1.17,r*1.29,j===4&&flavor?choose(flavor):tone);
   }
  }
 }
 function skyline(x,z,w,h,d,detail,heritage){
  const s=x>0?1:-1, wall=heritage?choose([0xa55846,0xe4c092,0xd09b62,0xaeb59e]):choose(building);
  const pane=choose(windows),near=x-s*w/2,levels=Math.min(17,Math.floor(h/2.85));
  box(x,ground+h*.5,z,w,h,d,wall);
  box(x,ground+h+.21,z,w+.36,.45,d+.24,concrete);
  if(detail){
   box(x,ground+h+.81,z,w*.52,1.34,d*.45,steel);
   if(rnd()<.44)box(x,ground+h+1.73,z,.134,3.56,.134,deep);
  }
  for(let i=0;i<levels;i++){
   const y=ground+(i+.59)*h/levels;
   const win=(h/levels)*(heritage?.49:detail?.66:.79);
   plate(near-s*.023,y,z,d-.85,win,pane,0,-s);
   plate(x,y,z-d*.5-.01,w-.71,win,pane);
   if(detail&&i%3===2)plate(near-s*.039,y,z+.19*d,.9,win,0xffdc8a,1,-s);
  }
  if(!detail)return;
  for(let i=-3;i<=3;i++){
   plate(near-s*.047,ground+h/2,z+i*d/8,.26,h,wall,0,-s);
   plate(x+i*w/8,ground+h/2,z-d/2-.036,.21,h,wall);
  }
  if(heritage){
   box(near-.43*s,ground+2.71,z,1.04,.38,d-.4,choose(neon));
   plate(near-s*.041,ground+1.37,z,d-.99,2.25,0x394c52,0,-s);
   for(let i=-3;i<=3;i++)plate(near-s*.074,ground+1.37,z+d*i/8,.087,2.55,deep,0,-s);
   const shopName=choose(shop), x0=near-s*1.11, z0=z-.35*d;
   box(x0,ground+5.714,z0,1.43,4.94,.47,deep);
   plate(x0,ground+5.714,z0-.251,1.29,4.79,choose(neon));
   for(let j=0;j<shopName.length;j++)glyph(shopName[j],x0,ground+5.714+(shopName.length-1-2*j)*.528,z0-.274,1.055,0xffe7a7);
  }
 }
 const leaves=spring?[0xea9baf,0xf4aebc,0xf7ccd2,0xc77596,0xb9cf69]:fall?[0xe1a53e,0xd25c30,0xba502f,0xdda349,0xa5ac48]:null;
 const formation=card.formation.reduce((a,v)=>a+v.length,0);
 // Only the leading end of a 16/17-car train fits in this short exercise.
 const arrival=420-Math.min(156,Math.max(78,formation+4));
 const stopEnd=426.6, startEnd=6.6;
 function legend(name,x,y,z,h,c,e=1,side=0){
  const chars=Array.from(name);
  for(let i=0;i<chars.length;i++){
   const a=((chars.length-1)/2-i)*h;
   glyph(chars[i],x+(side?0:a),y,z+a*side,h,c,e,side);
  }
 }
 // Rail heads, webs and feet, rail fastenings, and a stiffened inspection trough.
 function rails(x){
  const track=metro?0x666e7a:high?0x9a9d9b:0x80796e;
  box(x,-.091,272,3.28,.162,568,track);
  for(let i=-17;i<850;i++){
   const z=i*.65;
   top(x,.017,z,2.56,.251,metro?0x949eac:high?0xbbbbb5:0x9c9084);
   plate(x,.008,z-.126,2.55,.018,0x505562);
   if(!x){
    for(const s of [-1,1])top(.754*s,.023,z,.381,.176,0x343d45);
   }
  }
  for(const s of [-1,1]){
   const X=x+s*.754;
   box(X,.040,272,.144,.036,568,0x655b56);
   box(X,.108,272,.03,.111,568,0x7c6556);
   box(X,.158,272,.073,.044,568,0xb8bdc5);
   top(X,.181,272,.048,568,0xf8f5e9,.34);
  }
  if(metro&&!wire){
   box(x+1.251,.289,272,.192,.121,568,0x593c38);
   box(x+1.243,.38,272,.265,.084,568,0xf6ce72);
   for(let z=-7;z<530;z+=5.2)box(x+1.279,.13,z,.273,.257,.242,steel);
  }
  if(metro&&key==='gz5')box(x,.078,272,.465,.076,568,steel);
  if(x)return;
  for(let z=17;z<510;z+=53){
   box(0,.065,z,.67,.093,.472,deep);
   box(0,.12,z,.456,.031,.35,warning);
   box(0,.141,z,.292,.023,.198,0xf4e898);
  }
 }
 rails(0);
 if(!tunnel)rails(5.22);
 function wireRun(){
  const y=5.393;
  if(!wire)return;
  if(tunnel){
   box(0,5.478,272,.14,.16,568,steel);
   for(let z=-7;z<543;z+=11){
    const h=z<startEnd||(z>arrival&&z<stopEnd)?6.205:6.044;
    box(0,(5.55+h)*.5,z,.105,h-5.55,.104,dark);
    box(0,5.583,z,.472,.083,.147,0xa7704f);
   }
   return;
  }
  const gap=metro?28:38;
  for(const x of [0,5.22])box(x,y,272,.026,.026,568,0x4c4140);
  for(let z=-7;z<543;z+=gap){
   for(const s of [-1,1]){
    const x=2.61+s*5.354;
    box(x,3.42,z,.214,7.181,.236,steel);
    box(x,.236,z,.516,.825,.571,concrete);
    for(let j=0;j<4;j++)box(x,1.14+j*.256,z,.238,.126,.254,j%2?warning:deep);
    beam([x,5.41,z],[x-s*1.912,6.717,z],.118,steel);
    const a=2.61+s*2.61;
    const zig=Math.round((z+7)/gap)%2?.19:-.19;
    beam([a+zig,6.73,z],[a,5.412,z],.042,dark);
    for(let j=0;j<3;j++)box(a+zig*.78,6.317+j*.09,z,.224,.055,.141,0x915538);
    for(let i=0;i<4;i++){
     const cy=j=>6.439-.385*(1-square((j-2)*.5));
     beam([a,cy(i),z+gap*i/4],[a,cy(i+1),z+gap*(i+1)/4],.027,0x5b4e44);
     if(i)box(a,(cy(i)+y)*.5,z+gap*i/4,.023,cy(i)-y,.021,dark);
    }
   }
   box(2.61,6.734,z,10.85,.17,.257,steel);
   box(2.61,6.99,z,10.85,.065,.115,dark);
  }
 }
 wireRun();
 function signal(x,z,go){
  box(x,1.114,z,.142,2.41,.153,steel);
  box(x,.262,z,.324,.522,.402,dark);
  box(x,2.602,z,.493,1.272,.292,deep);
  for(let i=-1;i<2;i++){
   const active=go?i===-1:i===1;
   const c=active?(go?0x64ffc4:0xff413b):0x556776;
   plate(x,2.603+i*.374,z-.171,.26,.264,c,active?1:0);
   if(active)plate(x,2.603+i*.374,z-.174,.164,.168,go?0xddffe3:0xffa181,1);
   box(x,2.755+i*.374,z-.26,.341,.045,.264,dark);
  }
 }
 signal(-2.155,9.7,true);
 signal(-2.171,132.8,true);
 signal(-2.171,254.5,true);
 signal(-2.155,435.7,false);
 for(const m of [300,200,100,50,20,10,0]){
  const z=420-m,x=2.108,y=m?2.435:2.681;
  const w=m===0?.848:m>=100?.985:.799;
  const color=m===0?0xb72f1f:m<=50?0xdb881f:0x255779;
  box(x,(y-.31)/2,z,.092,y-.31,.092,steel);
  box(x,y,z,w,.777,.088,milk);
  plate(x,y,z-.054,w-.071,.708,color,.33);
  if(m)digits(m,x,y,z-.065,.43,0xffffff);
  else glyph('停',x,y,z-.065,.614,0xffffff);
 }
 for(const s of [-1,1])for(const i of [-1,1])beam([s*2.05,1.462+i*.24,420.13],[s*1.744,1.462,420.13],.077,0xffd474,1);
 // Platform top is level with the actual passenger floor. Roof colours and
 // mechanical screens follow the service; this short segment is fictional.
 function station(arrive){
  const from=arrive?arrival:-13,to=arrive?stopEnd:startEnd;
  const name=arrive?dest:start;
  const mid=(from+to)/2,w=to-from,span=metro?4.82:6.4,near=1.65,x=-near-span/2;
  box(x,.372,mid,span,1.184,w,0x8f98a1);
  box(x,.953,mid,span,.094,w-.021,0xd9d8d1,.144);
  box(-1.809,1.003,mid,.231,.011,w-.065,warning,.2);
  top(-2.129,1.011,mid,.082,w-.15,accent,.32);
  box(-1.677,.722,mid,.086,.255,w,0x45515f);
  for(let z=from+.69;z<to;z+=.891){
   top(-1.812,1.015,z,.167,.085,0xcd801b);
   if((z-from)%2.67<.892)top(x-.128,1.005,z,span-.896,.039,0xaaaeb5);
  }
  const h=metro?5.061:high?5.935:4.782;
  if(!tunnel){
   box(x,h,mid,span-.195,.296,w,high?milk:concrete);
   box(x-(span-.315)*.5,1.51,mid,.163,1.029,w,steel);
   box(x-(span-.315)*.5,2.103,mid,.087,.11,w,ice);
  }else{
   box(x,h,mid,span-.195,.224,w,0xc8d5dd);
   box(-6.479,3.21,mid,.164,4.42,w,0xb9c4c8,.221);
   box(-6.364,2.927,mid,.064,.387,w,accent,.45);
   for(let z=from+3;z<to-1;z+=3.1)box(-6.37,2.98,z,.141,3.933,.124,steel);
  }
  box(-1.823,h-.097,mid,.171,.339,w,accent,.42);
  for(const a of [x+.984,x-.743])box(a,h-.168,mid,.154,.075,w,0xfff4d7,.921);
  const gap=metro?9.8:12;
  for(let z=from+2.71;z<to-1.9;z+=gap){
   const a=x-.835;
   box(a,h*.5+.421,z,.418,h-.843,.527,tunnel?0xd6d8d8:steel,.12);
   box(a,2.6,z,.438,.512,.546,accent,.29);
   box(a,1.218,z,.614,.456,.682,dark);
   for(const s of [-1,1])beam([a,h-1.152,z],[a+s*1.748,h-.201,z],.177,0x9caebd);
   box(a+.516,1.456,z+1.597,.588,.146,2.457,metro?steel:0xab724c);
   box(a+.368,1.221,z+1.59,.135,.436,2.311,dark);
   if(!tunnel)box(a,ground*.5-.041,z,.822,-ground-.045,.873,concrete);
  }
  if(metro){
   // Screen-door rail, vertical mullions and alternating glass bands. The train
   // side stays visible through open intervals, without a full-opacity pane.
   box(-1.644,3.625,mid-3.78,.092,.318,w-7.56,0x4b6073);
   box(-1.641,3.523,mid-3.78,.111,.055,w-7.56,accent,.84);
   const step=(card.formation[0].length-.7)/(card.headDoors||4);
   for(let j=0;to-9.385-j*step>from+.37;j++){
    const z=to-9.385-j*step;
    for(const s of [-1,1])box(-1.644,2.246,z+s*.83,.105,2.467,.095,0x94a5b5);
    box(-1.655,1.323,z,.067,.623,1.627,0x7a8f9f);
    box(-1.655,2.161,z,.044,.075,1.626,warning,.42);
    box(-1.647,3.382,z,.059,.082,1.623,0xf0f9ea,.83);
   }
  }
  const letter=Math.min(.599,3.562/name.length);
  const y=metro?3.347:3.522;
  const board=(z)=>{
   const x=-3.682, span=4.682;
   box(x,y,z,span-.694,.989,.169,deep);
   plate(x,y-.388,z-.088,span-.713,.167,accent,.76);
   for(const a of [-1,1])box(x+a*(span/2-.674),(h+y+.472)/2,z,.061,h-y-.479,.057,dark);
   legend(name,x,y+.054,z-.103,letter,0xfff3cc,.95);
  };
  board(to-.535);if(arrive)board(from+.354);
 }
 station(false);station(true);

 // Mainline roadbed. The visible track datum is y=.18, matching vehicle wheels.
 top(0,ground,250,850,850,snow?0xe7eff4:0x86aa5e);
 box(2.61,-.473,261,11.435,.584,565,high?0x9ca3a7:0x7c7565);
 if(viaduct){
  box(2.61,-.887,260,10.739,.52,563,concrete);
  box(2.61,-1.269,260,6.09,.375,563,0x949799);
  for(let z=-15;z<542;z+=22.371){
   box(2.61,(ground-1.05)*.5,z,2.194,-ground-1.051,1.612,concrete);
   box(2.61,-1.788,z,4.08,.721,1.883,0xb9b9b7);
  }
 }else{
  box(2.61,-1.01,260,12.91,.711,562,0x898477);
  box(2.61,-1.42,260,14.82,.42,562,0x7d7a6a);
 }
 for(const s of [-1,1]){
  const edge=2.61+5.53*s;
  const spans=s<0?[[startEnd,arrival],[stopEnd,543]]:[[-11,543]];
  for(const [a,b] of spans){
   const w=b-a,mid=(a+b)*.5;
   box(edge,-.066,mid,.312,.227,w,concrete);
   if(viaduct){
    box(edge,.45,mid,.18,.87,w,0xbac4c6);
    box(edge,.941,mid,.194,.113,w,snow?ice:milk);
    box(edge,1.314,mid,.079,.094,w,steel);
    for(let z=a+.273;z<b;z+=6.25)box(edge,1.094,z,.104,.431,.113,steel);
   }else{
    const fence=edge+s*1.693;
    for(let i=0;i<4;i++)box(fence,-.904+i*.423,mid,.046,.054,w,0x44585b);
    for(let z=a+.623;z<b;z+=6.33)box(fence,-.509,z,.153,2.046,.167,dark);
   }
  }
 }
 function farmhouse(x,z){
  const y=ground,wall=choose([0xf1eddd,0xe9d2b9,0xb76c4e,0xd3bfad]),roof=choose([0x454958,0x435267,0x884439]);
  box(x,y+2.648,z,8.07,5.28,7.074,wall);
  for(const side of [-1,1]){
   for(let k=0;k<4;k++)box(x,y+5.319+k*.442,z+side*(3.432-k*.963),8.82,.489,1.014,roof);
   for(let k=0;k<2;k++){
    for(let j=-1;j<2;j++){
     plate(x+j*2.51,y+1.53+k*2.599,z-3.548,1.27,1.447,0x46586b);
     plate(x+side*4.054,y+1.536+k*2.601,z+j*2.251,1.256,1.472,0x778daa,0,side);
    }
   }
   box(x,y+5.03,z+side*3.603,8.547,.181,.462,deep);
  }
  box(x,y+6.85,z,8.36,.285,.586,roof);
  if(snow)box(x,y+6.996,z,8.467,.083,.609,ice);
 }
 if(water){
  top(38,ground+.026,236,55.29,641,0x659db7);
  for(let i=0;i<86;i++)top(range(12,63),ground+.072,range(6,525),range(.89,4.608),.33,0xa8d3df);
  box(10.641,ground+.118,238,.621,.514,622,concrete);
 }
 for(const s of [-1,1]){
  const bank=water&&s>0?66.3:12.36;
  const field=s>0&&water?bank+5:bank;
  if(!snow){
   const tones=fall?[0xe7bc58,0xd8a359,0xc5a561,0xa1a94b]:[0x96b44c,0xa5bd59,0x678c3f,0x839d55,0xcacb5c];
   for(let j=0;j<29;j++){
    const z=16.77*j+6;
    top((field+37)*s,ground+.043,z,67,15.662,choose(tones));
    for(let k=0;k<5;k++)top((field+15)*s,ground+.069,z-5.54+2.76*k,22.131,.223,0x6e813a);
   }
  }
  if(!plateau){
   const count=snow?18:25;
   for(let i=0;i<count;i++){
    const z=13.742*i+range(-3.1,3.1);
    const height=range(viaduct?8.751:4.335,viaduct?13.112:8.68);
    tree((field+range(.05,3.318))*s,z,height,leaves);
   }
   if(!freight)for(let i=0;i<8;i++)farmhouse(s*(field+range(8.32,15.66)),25.19*i+range(-.355,4.83));
   else for(let i=0;i<5;i++){
    const x=(field+11)*s,z=54*i+16;
    box(x,ground+4.012,z,11.41,8,19.4,0x899cac);
    box(x,ground+8.025,z,11.776,.408,19.825,0x3d596e);
    for(const side of [-1,1]){
     plate(x+3.092*side,ground+2.001,z-9.715,4.287,4.008,deep);
     plate(x+5.728*side,ground+5.026,z,17.342,2.131,0x688397,0,side);
    }
   }
   if(high||water)for(let i=0;i<10;i++){
    const x=field+range(8.112,18.632),z=i*23.57+266;
    skyline(s*x,z,range(10.5,15.882),range(15,39),range(11.33,18),i%2===1,false);
    skyline(s*(x+range(17,47)),z+7.666,range(11.92,19),range(21,64),range(13,21),false,false);
   }
  }
  for(let i=0;i<21;i++){
   const x=s*(bank+range(53,121)),z=i*25.631;
   const peak=plateau?range(51,94):snow?range(27,65):range(19,41);
   for(let j=0;j<7;j++){
    const w=(8-j)*7.122;
    box(x+s*j*.987,ground+peak*(j+.487)/7,z-j*.818,w,peak/7+.814,w+.5,snow&&j>=4?ice:j>3?0x7e9791:0x638473);
   }
  }
 }
 // The through bridge uses crossbeams clear of the catenary.
 if(water||high){
  const tint=fall?0xbd4e33:0xd6dfe2;
  for(const s of [-1,1]){
   const x=2.61+6.212*s;
   const arch=t=>[x,.791+17.65*(1-square((t-9)/9)),107+t*6.278];
   box(x,.149,163.502,.767,.736,114.242,steel);
   for(let j=0;j<18;j++){
    const [,y,z]=arch(j);
    beam(arch(j),arch(j+1),.824,tint);
    box(x,y*.5,z,.106,y,.097,dark);
    if(s>0&&j>2&&j<16&&j%2)box(2.61,y-.326,z,12.448,.413,.493,tint);
   }
  }
 }
 if(plateau||snow){
  for(const z of [31,152,218]){
   const x=15+range(-1,2);
   box(x,ground+5.925,z,.467,11.85,.463,milk);
   box(x,ground+11.709,z,.696,.971,1.901,steel);
   for(let t=0;t<3;t++){
    const a=t*Math.PI*2/3+z;
    beam([x,ground+11.66,z-1.043],[x+6.13*Math.cos(a),ground+11.66+6.13*Math.sin(a),z-1.043],.321,ice);
   }
  }
 }
 if(freight) {
  for(const z of [281,351,401]){
   const x=16;
   box(x,ground+4.061,z,1.468,8.122,1.196,warning);
   box(x+10.44,ground+4.061,z,1.468,8.122,1.196,warning);
   box(x+5.224,ground+8.342,z,19.88,1.241,1.391,warning);
   box(x-1.77,ground+7.621,z,1.776,1.651,1.76,steel);
   plate(x-1.77,ground+7.635,z-.904,1.439,1.025,0x3f5266);
   for(let k=0;k<5;k++)for(let i=0;i<2;i++){
    const a=x+3.713+i*3.024,b=z+3.91+k*6.28;
    const c=choose([0xae4438,0x71674e,0x0e6776,0xd9a151]);
    box(a,ground+1.349,b,2.65,2.698,5.969,c);
    for(let j=0;j<7;j++)box(a-.9+j*.3,ground+1.38,b-3.001,.082,2.24,.074,dark);
   }
  }
 }
 if(high) {
  // Arrival hall and ribbed, skylit canopy beyond the leading-end stop bar.
  const span=stopEnd-arrival,mid=(arrival+stopEnd)*.5;
  for(const side of [-1,1]){
   const x=2.61+side*9.371;
   box(x,4.382,mid,.343,8.812,span,0x678092);
   box(x-side*.206,7.034,mid,.122,1.666,span,glass);
  }
  box(2.61,9.582,mid,19.82,.273,span,0xdae0df);
  for(let z=arrival+.74;z<stopEnd-1;z+=11.7){
   box(2.61,8.932,z,19.86,.34,.469,steel);
   for(const s of [-1,1]){
    const x=2.61+s*9.02;
    box(x,4.286,z,.556,9.034,.601,concrete);
    beam([x,6.253,z],[x-s*2.947,8.993,z],.32,milk);
    box(x-s*5.14,8.673,z,.288,.17,4.48,0xfff5dc,1);
   }
  }
  box(2.61,9.014,arrival+.122,20.13,1.452,.539,deep);
  legend(dest,2.61,9.021,arrival-.17,1.119,0xffe3ac);
 }

 return data.slice(0,ptr);
};
})();
