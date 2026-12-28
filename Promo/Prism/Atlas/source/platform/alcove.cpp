// Textured station hall behind the vehicle. The closer parapet, solid portals,
// light and steel pass faster than ceiling and wall, and obey train occlusion.
if(tunnel>0.f && h>.02f){
 float xg=float(i)/1920.f, yg=float(j)/1080.f;
 float t=u/24.f;
 float edge=gate(line(z+7.f,12.f),.155f,blur+.03f);
 float panel=gate(line(z+7.f,12.f),.103f,blur+.03f);
 const float cut=(float(j)-16.f)*.337f;
 float x=8.f+(.287f*i)+(1.f-t)*(1.f-xg*.93f)*58.f+((mode==2||mode==4)?72.f*(1.f-xg):0.f);
 float y=5.f+(.395f*j)+10.f*(t-.5f)*yg;
 int sx=(mode%2)*627+clamp((int)x,3,621);
 int sy=(mode/2)*313+clamp((int)y,4,307);
 const auto p=art+3*(sx+1254*sy);
 V hall=mix(mix(rgb(p),rgb(p+3),fract(x)),mix(rgb(p+3762),rgb(p+3765),fract(x)),fract(y));
 // Keep the sky of the wave ceiling bright enough to retain its carved detail.
 float a=.935f-.12f*sat((j-370.f)/160.f);
 V gold={252,167,81};
 float glint=glow(((float)i-(665.f+1150.f*t))*.0085f);
 hall=hall*(V{.845f,.902f,.99f}*a)+V{3.3f,8.5f,15.f};
 hall=hall+hue*(.069f*glint);
 if(h<3.8f){
  hall=mix(hall,V{24,39,55},.87f*edge);
  hall=hall+hue*(.22f*panel*sat((h-1.f)*3.f));
  hall=hall+V{140,165,165}*(.3f*glow((h-3.76f)*30.f));
 }
 float sd=1.56f-h;
 if(sd>.15f){
  float d=sd-.15f;
  float line0=gate(line(z,2.56f),.010f,blur*.66f);
  float f=.35f+.5f*glow((d-.25f)*3.f);
  V wall=V{49,63,72}*f+hue*(glow((d-.065f)*56.f)*.47f)+V{135,148,158}*(glow((d-.12f)*38.f)*.30f);
  wall=wall*(1.f-line0*.59f);
  if(d<.022f)wall=V{249,221,185};
  if(d>.022f&&d<.05f)wall=V{221,154,71}*(.74f+.20f*gate(line(z,.13f),.055f,blur));
  if(d>.19f)wall=wall*(.61f+.10f*glow(line(z,5.f)));
  hall=mix(hall,wall,sat(d*145.f));
 }
 base=hall;
}
