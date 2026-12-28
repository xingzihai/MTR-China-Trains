// Shadow-mapped block scenery through the camera's original projection.
if(tunnel>0.f && h>.02f){
 float tx=clamp(i*.75f-.125f,.0f,1438.99f);
 float ty=clamp(j*.75f-.125f,.0f,658.99f);
 auto station=art+3*(int(tx)+1440*int(ty));
 V hall=mix(mix(rgb(station),rgb(station+3),fract(tx)),mix(rgb(station+4320),rgb(station+4323),fract(tx)),fract(ty));
 float sd=1.51f-h;
 if(sd>.15f){
  float d=sd-.15f;
  float line0=gate(line(z,2.56f),.010f,blur*.66f);
  float f=.35f+.5f*glow((d-.25f)*3.f);
  V wall=V{49,63,72}*f+hue*(glow((d-.065f)*56.f)*.47f)+V{135,148,158}*(glow((d-.12f)*38.f)*.30f);
  wall=wall*(1.f-line0*.59f);
  if(d<.022f)wall=V{249,221,185};
  if(d>.022f&&d<.05f)wall=V{221,154,71}*(.74f+.20f*gate(line(z,.13f),.055f,blur));
  if(d>.19f)wall=wall*(.61f+.10f*glow(line(z,5.f)));
  hall=mix(hall,wall,sat((d-.03f)*25.f));
 }
 base=hall;
}
