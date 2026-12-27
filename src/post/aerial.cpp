// An auxiliary optical pass in campus metres. Build with -O3 -fPIC -shared -fopenmp.
// It reuses the two-level triangle acceleration structure from the architecture
// inventory. Single-scattering approximation with moving viewpoint and world-
// aligned shadows. All illumination and surfaces in the beauty pass are retained.
#include "../survey/visibility.cpp"
namespace optics {
constexpr int W=3072,H=1536;
constexpr float res=2.4f;
static vector<float> source;
static V sun,hor,up;
static V unit(V v){return v*(1.f/sqrtf(v.dot(v)));}
extern "C" void sunlight(V *angle){
  sun=unit(*angle);
  hor=unit(sun.cross(V{0,0,1}));
  up=hor.cross(sun);
  source.resize(W*H);
  // Depth measured *towards* the sun. The occluder closest to it wins.
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    V p=sun*1350.f + hor*((i+.5f-W*.5f)/res) + up*((j+.5f-H*.5f)/res);
    float depth; cast(p,sun*(-1.f),&depth);
    source[i+j*W]=1350.f-depth;
  }
}
static inline float clamp1(float f){return fmaxf(0.f,fminf(1.f,f));}
static float light(float x, float y, float z){
   int i=int(x),j=int(y);
   if(i<0||j<0||i>=W-1||j>=H-1) return .6f;
   float f=x-i,g=y-j;int k=i+j*W;
   return (1-g)*((1-f)*clamp1((z-source[k])*.94f+.4f)+f*clamp1((z-source[k+1])*.94f+.4f))+
              g*((1-f)*clamp1((z-source[k+W])*.94f+.4f)+f*clamp1((z-source[k+1+W])*.94f+.4f));
}
// A local, per-frame acceleration structure for the near cyclist and the
// oncoming bicycles. It clips the view integral but never casts a second
// shadow on the static background.
static Tree foreground;
extern "C" void update_foreground(const Tr *p,int n){
   foreground=Tree{};
   if(!n)return;
   foreground.tris.assign(p,p+n);
   foreground.make();
}
// World-space transmittance integral. More samples in the first 40 m.
// Each channel is band limited later in screen space. No per-frame randomness.
extern "C" void daylight(const V *v,int w,int h,uint8_t *out){
   V eye=v[0];
   float x=eye.dot(hor)*res+W*.5f-.5f,y=eye.dot(up)*res+H*.5f-.5f,z=eye.dot(sun);
   #pragma omp parallel for schedule(dynamic,3)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
      V ray=unit(v[1]+v[2]*(i+.5f-.5f*w)+v[3]*(.5f*h-.5f-j));
      float hit;cast(eye,ray,&hit);
      if(!foreground.nodes.empty()){
         V normal;foreground.hit(eye,ray,hit,normal);
      }
      float dx=ray.dot(hor)*res,dy=ray.dot(up)*res,dz=ray.dot(sun);
      float depth=fminf(320.f,hit);
      float mass=0.f,lit=0.f;
      constexpr int steps=48;
      float delta=depth/(steps*steps);
      for(int k=0;k<steps;k++){
         float s=delta*(k+.5f)*(k+.5f);
         float height=eye[2]+s*ray[2];
         float hgt=fmaxf(0.f,height-2.f);
         float t=1.f+.019f*hgt+.007f*s;
         float rho=(2*k+1)*delta/(t*t);
         mass+=rho;
         lit+=rho*light(x+s*dx,y+s*dy,z+s*dz);
      }
      int k=(j*w+i)*4;
      // Bounded values in [0, 1] encoded in 8 bits, using a square root
      // transfer on the two integrals for resolution near ground level.
      out[k]=lrintf(255.f*sqrtf(clamp1(lit*.0096f)));
      out[k+1]=lrintf(255.f*sqrtf(clamp1(mass*.0096f)));
      out[k+2]=lrintf(255.f*clamp1(hit/(hit+108.f)));
      out[k+3]=lrintf(255.f*clamp1((dz+.12f)/1.12f));
   }
}
}
