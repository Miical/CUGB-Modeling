// Radiative transfer through a broken layer over the Xueyuan Lu campus.
// Distances in kilometres. Writes extinction, direct transmittance and ambient
// light for an equirectangular projection of the upper hemisphere. No libraries.
// Build with -O3 -fopenmp. Change camera offset, wind shear, cover below.
#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <random>
#include <cstdlib>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator*(float d)const{return{x*d,y*d,z*d};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
};
constexpr float pi=3.141592653589793f;
float a[128*128*128];
float sat(float x){return min(1.f,max(0.f,x));}
float smooth(float x){x=sat(x);return x*x*(3-2*x);}
float lerp(float a,float b,float t){return a+(b-a)*t;}
inline int idx(int j,int k){return ((j&127)<<7)+((k&127)<<14);}
inline float noise(float x,float y,float z){
 int i=floorf(x),j=floorf(y),k=floorf(z);
 x=smooth(x-i);y=smooth(y-j);z=smooth(z-k);
 int p=i&127,q=(i+1)&127;
 auto horiz=[&](int l){int m=idx(j,l),n=idx(j+1,l);
  return lerp(lerp(a[m+p],a[m+q],x),lerp(a[n+p],a[n+q],x),y);};
 return lerp(horiz(k),horiz(k+1),z)-.5f;
}
float n(V p){return noise(p.x,p.y,p.z);}
V rot(V p){return {1.69f*p.x+.98f*p.y-.45f*p.z+3.3f,
                      1.51f*p.y-1.29f*p.x+.62f*p.z,
                      1.886f*p.z+.734f*p.y+6.531f};}
float ox=-6.784f,oy=52.417f,cover=.108f;
// Fractal border erosion and sheared, turbulent cloud caps above a flatter base
float rho(V p,int bands) {
 float y=(p.z-1.42f)/.925f;
 if(y<=-.11f||y>=1.25f)return 0;
 p.x+=ox-.327f*y;p.y+=oy+.152f*y;
 V k={p.x*.471f,p.y*.526f,p.z*.622f};
 float primary=n(k*.214f)*.76f+n(k*.57f)*.35f;
 float foot=smooth((.23f-y)*3.18f)*.53f+smooth((y-.451f)*1.356f)*.54f;
 V w=k+V{.326f,-.305f,.189f}*n(k*4.31f);
 float c=primary+.83f*n(w)+cover-foot;
 if(c<-.526f)return 0;
 float strength=.528f;
 for(int j=1;j<bands;j++){
  w=rot(w);float r=n(w);
  float billow=.26f-abs(r);
  c+=strength*(r*.82f+billow*.78f-.059f);
  strength*=.634f;
  if(c<-strength*1.63f)return 0;
 }
 return smooth(c*3.76f)*smooth(9.f*y+.818f)*smooth(7.8f-6.7f*y);
}
struct Pixel {float opacity,sun,soft,sky;};
Pixel shade(V view,V light,int ns) {
 if(view.z<.006f)return {0,0,0,0};
 // Limit the path towards the horizon; remote cloud detail is lost in haze.
 float vz=sqrtf(view.z*view.z+.001711f);
 float dt=1.19f/ns;
 float through=1.f, sun=0, soft=0, sky=0;
 for(int j=0;j<ns;j++){
  float z=1.331f+(j+.5f)*dt;
  V p=view*(z/vz);p.z=z;
  float sigma=rho(p,9);
  if(sigma<=.0005f)continue;
  float d=1.f-expf(-sigma*dt*8.8f/vz);
  // Integrate along the light ray. A narrow peak and a wider diffusion term
  // describe warm directional light on the crown and in the thinner fringe.
  float tau=0.f, t=.0f, step=.031f;
  for(int l=0;l<13;l++){
    V q=p+light*(t+step*.5f);
    if(q.z>2.544f)break;
    tau+=rho(q,l<6?6:4)*step*7.32f;
    t+=step;step*=1.236f;
  }
  float weight=d*through;
  sun+=weight*expf(-tau);
  soft+=weight*expf(-tau*.264f);
  sky+=weight*(.397f+.342f*sat(z-1.32f)+.261f*(1.-sigma));
  through*=1.f-d;
  if(through<.0022f)break;
 }
 return {1.f-through,sun,soft,sky};
}
int main(int argc,char**argv){
 if(argc<4)return 1;
 int w=atoi(argv[1]),h=w/4,ns=atoi(argv[2]);
 if(argc>4)ox=atof(argv[4]);
 if(argc>5)oy=atof(argv[5]);
 if(argc>6)cover=atof(argv[6]);
 float az=(argc>7?atof(argv[7]):124.)*pi/180,el=(argc>8?atof(argv[8]):14.3)*pi/180;
 V light={sinf(az)*cosf(el),cosf(az)*cosf(el),sinf(el)};
 mt19937 g(4297757);
 for(float& f:a)f=ldexpf(float(g()),-32);
 vector<Pixel> output(w*h);
 #pragma omp parallel for schedule(dynamic,1)
 for(int j=0;j<h;j++){
  float alt=2*pi*(j+.5f)/w;
  for(int i=0;i<w;i++){
   float b=2*pi*(.5f-(i+.5f)/w);
   output[j*w+i]=shade({cosf(b)*cosf(alt),sinf(b)*cosf(alt),sinf(alt)},light,ns+int(184*smooth(1.f-alt*4.2f)));
  }
 }
 FILE *out=fopen(argv[3],"wb");
 if(!out)return 2;
 auto r=fwrite(output.data(),sizeof(Pixel),output.size(),out);
 fclose(out);return r==output.size()?0:3;
}
