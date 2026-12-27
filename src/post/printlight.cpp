// Achromatic light transport after view transform. The beauty render
// already contains the colour of the light, the HDR sky and its reflections.
// One exposure factor and one optical path per pixel. No chroma boost.
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
inline float bound(float v) {return min(1.f,max(0.f,v));}
inline float smooth(float x){float v=bound(x);return v*v*(3-2*v);}
inline uint8_t output(float v){return uint8_t(255.f*bound(v)+.5f);}
extern "C" void develop(const uint8_t *src,uint8_t *dst,int w,int h,
                        const float *fields,const float *knobs){
    const float retain=knobs[0];
    constexpr float unit=1.f/255.f;
    for(int i=0;i<w*h;i++,src+=3,dst+=3,fields+=4){
        float r=src[0]*unit,g=src[1]*unit,b=src[2]*unit;
        float y=.2126f*r+.7152f*g+.0722f*b;
        float peak=max(r,max(g,b)),base=min(r,min(g,b));
        float sky=fields[0],haze=fields[1],light=fields[2],glow=fields[3];
        // Small exposure changes in display space, with headroom at both ends.
        // Keep bright cloud cores, glass reflections and lettering intact.
        float open=1.f-smooth((y-.765f)*4.25f);
        float under=smooth(y*17.f);
        float key=y*(1.f+sky*.59f*open);
        float path=(light-key*haze)*open*under;
        // Suppress flare on the unoccluded sky, and leave shadow definition
        // in front of the scattering volume. Limit how far it can lift black.
        if(path>0.f){
            float span=(.033f+.094f*smooth(y*3.97f))*(1.f-smooth((y-.40f)*2.05f));
            path=path*span/(span+path);
        }
        float x=bound(key+path);
        x+=glow*under*(1.f-x);
        float chroma=peak-base;
        float envelope=min(1.f,min(x/max(y,1e-8f),(1.f-x)/max(1.f-y,1e-8f)));
        float ratio=retain-.052f*smooth((chroma-.21f)*2.42f);
        float scale=ratio*envelope*(1.f-min(.27f,haze*.48f));
        dst[0]=output(x+(r-y)*scale);
        dst[1]=output(x+(g-y)*scale);
        dst[2]=output(x+(b-y)*scale);
    }
}
