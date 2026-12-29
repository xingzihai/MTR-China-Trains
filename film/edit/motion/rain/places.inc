 void bank() {
  group(966,271,0);box(-132,-55,0,265,55,41,hex(0x564657));
  // Building lights and lamplit facades on the opposite bank.
  for(int j=-1;j<14;j++){
   int sx=142*j+32;
   group(sx,365+rand.n(99),.29f-rand.f()*.54f);
   apartments(0,-1,0,7,(sx<474?4:9)+rand.n(7),1.3f,city!=2,j%2);
  }
  if (city==0) {
   // Banqiao promenade starlight tree, rings of snow-coloured lamps, blue glass municipal high-rise.
   group(488,545,-.12f);
   for(int j=0;j<40;++j){
     float y=j*2.08f;
     step(y,12,.25f,10,hex(0x888aab));
     step(y+.25f,11.85,1.83f,9.8,hex(0x3a4c6a));
     for(int k=-5;k<6;k++)box(k*2.11f,y+.57f,-9.9f,1.2,1.1,.23,rand.n(3)?hex(0x42578e):hex(0xffcd86),.8);
   }
   step(83,12.9f,3,11,hex(0x8592af));
   box(0,85,0,.55f,9,.55f,ice,1);
   group(299,318,-.2f);
   step(0,13,1.77,8,hex(0xbc7562));step(1.77,11,.24,7.2,cream,1);
   for(int j=0;j<34;++j) {
    float r=(34-j)*.275f+.42f+((j%5==0)?.73f:0);
    float y=1.99f+j*.963f;
    V c=j%5==0?hex(0xffc778):hex(0x27608e);
    for(int k=0;k<12;++k) {
     float a=k*.523599f;
     float x0=r*sinf(a),z0=r*cosf(a);
     box(x0-r*.275f,y,z0-r*.24f,r*.55f,.99f,r*.49f,c,.69f);
     V bulb=(j+k)%3?hex(0x7eefff):hex(0xffdda4);
     box(1.26f*x0-.22f,y,.24f+1.33f*z0,.56f,.56f,.56f,bulb,1);
    }
   }
   group(299,318,.07f);
   for(int j=-4;j<=4;j++){
    float h=1.2f*(5-abs(j));
    box(j*.58f-.29f,37-h*.5f,0,.59f,h,.5f,sun,1.f);
   }
   glowAt(0,37,-1,4,{179,122,45});
   for(int x=-29;x<=33;x++){
     float y=7+.124f*abs(x);
     box(x,y,2,1,.15f,.32f,cream,1);
     if(x%3==0){box(x,y-.66f,2,.54,.54,.54,rose,1);glowAt(x,y-.61f,2,1.1f,{69,32,67});}
   }
  }else if(city==2){
   // Songshan skyline and an arched span with a crossing fan of tension rods.
   group(425,536,-.32f);
   V glass=hex(0x217683);
   step(0,11,12,10,glass);
   for(int j=0;j<8;j++){
     float h=12+j*6.9f;
     for(int k=0;k<5;k++){
       float r=6.25f+.47f*k;
       step(h+k*1.39f,r,1.42,r*.84f,glass);
       step(h+k*1.39f,r+.13f,.22,r*.85f,hex(0x71ebeb),.9f);
       if(k==4){step(h+5.98f,8.78f,.59,7.32f,hex(0xf9d590),1);glowAt(0,h+5.98f,-7.36f,2.1,{59,35,12});}
     }
   }
   step(67,4,7,4,glass);step(74,2,4,2,cream,.78f);step(78,.44f,8.2,.44,ice,1);
   glowAt(0,86,-.16,2.9,{51,102,132});
   group(202,253,.26f);
   box(-50,5,0,114,2.18,5,hex(0xb73323));box(-50,7,0,114,.33,5,amberLight,1);
   for(int i=-38;i<=38;i++){
    float y=7+(1.f-i*i/1444.f)*17.6f;
    box(i-1,y,0,2,1.58,1.88,hex(0xdb3438),.62f);
    box(i-1,y+1.44,-.37,2,.35,.61,hex(0xff7b50),1);
    if(i%3==0){
     for(int k=0;k<int((y-7)*2.4);++k){
       float h=k*.42f;
       for(int sign:{-1,1})
         box(i-h*.58f*sign,7+h,.59f,.27f,.48f,.22f,hex(0xf1b5a8),.63f);
     }
    }
    if(i%4==0)glowAt(i,y+1.3,-1,2.1,{90,16,31});
   }
  } else {
   // Formosa Boulevard, luminous glass canopy on red ribs.
   group(267,247,.11f);
   V glass[] = {hex(0x2278d9),hex(0x40cce5),hex(0xffbe52),hex(0xff5744),hex(0xff9062),hex(0xffdf96),hex(0x5278da)};
   for(int x=-39;x<40;x++){
    box(x,36,-2,1.1,4,13,hex(0x303654));
    box(x,35.5,-2.1,1.1,.46f,1,cream,1);
   }
   for(int j=0;j<=21;++j){
    float y=13+j;
    float w=2.37f+j*.31f+.044f*j*j;
    V c=glass[(j/3+1)%7];
    for(int k=-29;k<=29;++k) {
     float x=w*k/29.f,z=-w*.36f*cosf(k*.051f);
     box(x-w*.0173f,y,z,w*.0346f,.95f,1.16f,glass[(j/3+1+abs(k)/7+int(.05f*j))%7],.83f);
     if(k%3==0)box(x,y,z-.13,.14f,.99f,.18f,hex(0x57353f));
     if((k+j)%7==0)glowAt(x,y,z-.3,1.4f,c*.22f);
    }
   }
   for(int j=0;j<17;j++) {
    float w=1.88f+.02f*j;
    step(j,w,1.18,w,hex(0xd43f28),.54,0,-1);
    box(-.49f,j,-3.26,.35f,1.11f,.18f,hex(0xff672e),1);
   }
   for(int sign:{-1,1}){
    box(27*sign,0,-2,1.5,33,2.5,hex(0xb83236));
    box(27*sign,0,-2.3,.45,33,.5,hex(0xf46037),1);
   }
  }
 }
