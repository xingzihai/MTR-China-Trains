// SPDX-License-Identifier: AGPL-3.0-only
// Write RGB PNG with a single Sub filter and accelerated DEFLATE.
// Pixel layout matches the BGRA framebuffer shared with Skia.
#include <cstdio>
#include <cstdint>
#include <vector>
#include <cstring>
#include <arpa/inet.h>
#include <immintrin.h>
extern "C" {
 void* libdeflate_alloc_compressor(int);
 size_t libdeflate_zlib_compress(void*,const void*,size_t,void*,size_t);
 size_t libdeflate_zlib_compress_bound(void*,size_t);
 uint32_t libdeflate_crc32(uint32_t,const void*,size_t);
 void libdeflate_free_compressor(void*);
}
using B=uint8_t;
static bool chunk(FILE *f,const char key[5], const void *p, size_t n){
 uint32_t size=htonl(n);
 uint32_t crc=libdeflate_crc32(0,key,4);
 if(n)crc=libdeflate_crc32(crc,p,n);
 crc=htonl(crc);
 return fwrite(&size,4,1,f)&&fwrite(key,4,1,f)&&(!n||fwrite(p,n,1,f))&&fwrite(&crc,4,1,f);
}
extern "C" int pngOut(const char *name, const B *px, int w, int h){
 if(w%4) return 1;
 static std::vector<B> filtered(1+(w*3+1)*h+16);
 size_t size=(w*3+1)*h;
 for(int y=0;y<h;y++){
  B *p=filtered.data()+(w*3+1)*y;
  *p++=1;
  const B *src=px+4*w*y;
  auto last=_mm_setzero_si128();
  for(int x=0;x<w;x+=4){
   auto a=_mm_loadu_si128((const __m128i *)(src+x*4));
   auto b=_mm_alignr_epi8(a,last,12);
   auto c=_mm_sub_epi8(a,b);
   last=a;
   auto e=_mm_shuffle_epi8(c,_mm_setr_epi8(2,1,0,6,5,4,10,9,8,14,13,12,-1,-1,-1,-1));
   _mm_storeu_si128((__m128i *)(p+3*x),e);
  }
 }
 void *compress=libdeflate_alloc_compressor(1);
 if(!compress)return 2;
 static std::vector<B> encoded(libdeflate_zlib_compress_bound(compress,size));
 size_t n=libdeflate_zlib_compress(compress,filtered.data(),size,encoded.data(),encoded.size());
 libdeflate_free_compressor(compress);
 if(!n)return 3;
 FILE *f=fopen(name,"wb");
 if(!f)return 4;
 B header[13]={};uint32_t width=htonl(w),height=htonl(h);
 memcpy(header,&width,4);memcpy(header+4,&height,4);header[8]=8;header[9]=2;
 bool ok=fwrite("\x89PNG\r\n\x1a\n",8,1,f)&&chunk(f,"IHDR",header,13)&&chunk(f,"IDAT",encoded.data(),n)&&chunk(f,"IEND",nullptr,0);
 return fclose(f)==0&&ok?0:5;
}
