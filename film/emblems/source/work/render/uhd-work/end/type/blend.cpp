// SPDX-License-Identifier: AGPL-3.0-only
// Source-over a premultiplied, native-resolution Skia RGBA image on packed RGB.
#include <cstdint>
#include <immintrin.h>
extern "C" void render24(const uint8_t* __restrict src,const uint8_t* __restrict layer,uint8_t* __restrict dst){
    constexpr int n=3840*2160;
    const __m128i zero=_mm_setzero_si128(), add=_mm_set1_epi16(128),full=_mm_set1_epi8(-1);
    const __m128i colors=_mm_setr_epi8(0,1,2,4,5,6,8,9,10,12,13,14,-1,-1,-1,-1);
    const __m128i alpha=_mm_setr_epi8(3,3,3,7,7,7,11,11,11,15,15,15,-1,-1,-1,-1);
    int i=0;
    for(;i<n-4;i+=4){
        __m128i bg=_mm_loadu_si128(reinterpret_cast<const __m128i*>(src+3*i));
        __m128i over=_mm_loadu_si128(reinterpret_cast<const __m128i*>(layer+4*i));
        __m128i a=_mm_xor_si128(_mm_shuffle_epi8(over,alpha),full);
        auto mix=[&](__m128i c,__m128i inv){
            auto m=_mm_add_epi16(_mm_mullo_epi16(c,inv),add);
            return _mm_srli_epi16(_mm_add_epi16(m,_mm_srli_epi16(m,8)),8);
        };
        __m128i l=mix(_mm_unpacklo_epi8(bg,zero),_mm_unpacklo_epi8(a,zero));
        __m128i h=mix(_mm_unpackhi_epi8(bg,zero),_mm_unpackhi_epi8(a,zero));
        auto out=_mm_adds_epu8(_mm_shuffle_epi8(over,colors),_mm_packus_epi16(l,h));
        _mm_storeu_si128(reinterpret_cast<__m128i*>(dst+3*i),out);
    }
    for(;i<n;++i)for(int j=0;j<3;++j){
        int t=src[3*i+j]*(255-layer[4*i+3])+128;
        dst[3*i+j]=layer[4*i+j]+((t+(t>>8))>>8);
    }
}
