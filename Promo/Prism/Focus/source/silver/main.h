void create(){
 static int a[]={0x263353,0x212850,0x161450,0x533250,0x3b5168,0x22619a,0x272851,0x574380,0x172956,0x29779e,0x24273a,0x18255d};
 static int b[]={0xf59691,0xcc93c7,0x9c4173,0xffc08e,0xbcdffc,0xffd8a1,0xfdb591,0xffa27a,0xffac8a,0xbddddd,0xb38a64,0xd681a8};
 top=col(a[cell]);horizon=col(b[cell]);sunTint=col(cell==4||cell==1?0xb2cdff:0xffc685);
 seed=49*(cell+3);layer=0;
 switch(cell){case 0:silverLake();break;case 1:hkCourt();break;case 2:shop();break;
#ifdef COMPLETE
 case 3:station();break;case 4:studio();break;case 5:jiufeng();break;
 case 6:autumn();break;case 7:airfield();break;case 8:bridge();break;
 case 9:field();break;case 10:platform();break;case 11:tower();break;
#endif
 default:abort();
 }
}
int main(int argc,char**argv){
 string home=argv[1];
 for(int i=2;i<argc;i++){
  cell=atoi(argv[i]);sunU=331;sunV=186;for(auto&v:scene)v.clear();
  fill(sun.begin(),sun.end(),-100.f);Y=490;eye=6.7f;
  create();
  for(auto&v:scene)for(auto&b:v)draw<true>(b);
  FILE* fp=fopen((home+"/"+to_string(cell)+".env").c_str(),"wb");
  for(int j=0;j<3;j++)render(j,fp);
  fclose(fp);
  printf("%d blocks %d + %d + %d\n",cell,int(scene[0].size()),int(scene[1].size()),int(scene[2].size()));fflush(stdout);
 }
}
