// Static ID pass for the architectural coverage sheet. Two levels of instancing.
// c++ -O3 -march=native -fopenmp -shared -fPIC visibility.cpp -o visibility.so
#include <algorithm>
#include <vector>
#include <cmath>
#include <array>
#include <cstdio>
#include <cstdint>
#include <utility>
#include <omp.h>
using namespace std;
struct V {
 float x[3];
 float operator[](int d) const {return x[d];}
 V operator+(V b)const{return{x[0]+b[0],x[1]+b[1],x[2]+b[2]};}
 V operator-(V b)const{return{x[0]-b[0],x[1]-b[1],x[2]-b[2]};}
 V operator*(float k)const{return{x[0]*k,x[1]*k,x[2]*k};}
 float dot(V b) const{return x[0]*b[0]+x[1]*b[1]+x[2]*b[2];}
 V cross(V b)const{return{x[1]*b[2]-x[2]*b[1],x[2]*b[0]-x[0]*b[2],x[0]*b[1]-x[1]*b[0]};}
 V inv()const{V r;for(int d=0;d<3;d++)r.x[d]=abs(x[d])<1e-20f?1e20f:1.f/x[d];return r;}
};
struct Tr{V a,b,c;};
struct Box{
 V lo{1e25,1e25,1e25},hi{-1e25,-1e25,-1e25};
 void add(V a){for(int j=0;j<3;j++){lo.x[j]=min(lo[j],a[j]);hi.x[j]=max(hi[j],a[j]);}}
 void add(const Box& b){add(b.lo);add(b.hi);}
 bool hit(V p,V r,float h)const{
  float near=.002f,far=h;
  for(int d=0;d<3;d++){float a=(lo[d]-p[d])*r[d],b=(hi[d]-p[d])*r[d];near=max(near,min(a,b));far=min(far,max(a,b));}
  return near<=far;
 }
};
struct Part{int start,count,right,axis;Box b;};
struct Item{int idx;V c;Box b;};
struct Tree {
 vector<Part> nodes;
 vector<Item> refs;
 vector<Tr> tris;
 void add(const Box& b){refs.push_back({int(refs.size()),(b.lo+b.hi)*.5f,b});}
 void build(int a,int z,int step){
  int idx=nodes.size();
  Part node{a,z-a,-1,-1};Box center;
  for(int j=a;j<z;j++){node.b.add(refs[j].b);center.add(refs[j].c);}
  for(int d=0;d<3;d++){node.b.lo.x[d]-=.0001f;node.b.hi.x[d]+=.0001f;}
  nodes.push_back(node);
  if(z-a<=step)return;
  V span=center.hi-center.lo;int d=(span[1]>span[0]);if(span[2]>span[d])d=2;
  float t=.5f*(center.lo[d]+center.hi[d]);
  int q=partition(refs.begin()+a,refs.begin()+z,[d,t](const Item& i){return i.c[d]<t;})-refs.begin();
  if(min(q-a,z-q)<(z-a+11)/12){
   q=(a+z)/2;nth_element(refs.begin()+a,refs.begin()+q,refs.begin()+z,[d](const Item& i,const Item& j){return i.c[d]<j.c[d];});
  }
  nodes[idx].axis=d;
  build(a,q,step);
  nodes[idx].right=nodes.size();
  build(q,z,step);
 }
 void make(){
  refs.reserve(tris.size());
  for(auto& t:tris){Box b;b.add(t.a);b.add(t.b);b.add(t.c);add(b);}
  nodes.reserve(tris.size()/2+2);build(0,int(tris.size()),6);
  vector<Tr> r; r.reserve(tris.size());for(auto& i:refs){auto q=tris[i.idx];r.push_back({q.a,q.b-q.a,q.c-q.a});}
  swap(tris,r);vector<Item>().swap(refs);
 }
 bool hit(V o,V ray,float& h,V& normal)const{
  int k=1,stk[160]={};V dir=ray.inv();bool result=false;
  while(k){
   int n=stk[--k];auto& node=nodes[n];
   if(!node.b.hit(o,dir,h))continue;
   if(node.right!=-1){bool f=dir[node.axis]<0;stk[k++]=f?n+1:node.right;stk[k++]=f?node.right:n+1;continue;}
   for(int j=node.start;j<node.start+node.count;j++){
    const Tr& t=tris[j];V v=ray.cross(t.c);float det=t.b.dot(v);
    if(abs(det)<1e-11f)continue;
    float inv=1.f/det;V p=o-t.a;
    float u=p.dot(v)*inv;
    if(u<0||u>1)continue;
    V w=p.cross(t.b);float b=ray.dot(w)*inv;
    if(b<0||u+b>1)continue;
    float d=t.c.dot(w)*inv;
    if(d>.027f&&d<h){h=d;normal=t.b.cross(t.c);result=true;}
   }
  }
  return result;
 }
};
struct Instance{
 int mesh,tag;V a,b,c,offset;
 V apply(V p)const{return {p.dot(a),p.dot(b),p.dot(c)};}
 float roof(V n)const{V r=a*n[0]+b*n[1]+c*n[2];return r[2]*r[2]>.61f*r.dot(r);}
};
static vector<Tree> geos;
static vector<Instance> objs;
static Tree scene;
extern "C" int mesh(const V *p,const int *ids,int n){
 int k=geos.size();geos.emplace_back();auto& v=geos.back().tris;v.resize(n);
 for(int j=0;j<n;j++)v[j]={p[ids[3*j]],p[ids[3*j+1]],p[ids[3*j+2]]};
 return k;
}
extern "C" int object(int key,int code,const V *inverse,const V *box){
 int k=objs.size();objs.push_back({key,code,inverse[0],inverse[1],inverse[2],inverse[3]});
 scene.add(Box{box[0],box[1]});return k;
}
extern "C" void build(int threads){
 omp_set_num_threads(threads);
 #pragma omp parallel for schedule(dynamic,2)
 for(int i=0;i<int(geos.size());i++)geos[i].make();
 scene.build(0,int(objs.size()),3);
}
int cast(V eye,V ray,float *distance=nullptr){
 V dir=ray.inv();int code=0;float h=5000;
 int k=1,stk[160]={};V normal;
 while(k){
  int n=stk[--k];auto& node=scene.nodes[n];
  if(!node.b.hit(eye,dir,h))continue;
  if(node.right!=-1){bool f=dir[node.axis]<0;stk[k++]=f?n+1:node.right;stk[k++]=f?node.right:n+1;continue;}
  for(int j=node.start;j<node.start+node.count;j++){
   const auto& it=scene.refs[j];if(!it.b.hit(eye,dir,h))continue;
   const auto& o=objs[it.idx];
   if(geos[o.mesh].hit(o.apply(eye)+o.offset,o.apply(ray),h,normal))code=o.tag?o.tag*(o.roof(normal)?-1:1):0;
  }
 }
 if(distance) *distance=h;
 return code;
}
extern "C" void idmap(const V *v,int w,int h,int16_t *buf){
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)
 buf[y*w+x]=cast(v[0],v[1]+v[2]*(x+.5f-.5f*w)+v[3]*(.5f*h-.5f-y));
}
// Same scene, but translate the ray origin across the sensor plane of B01.
extern "C" void orthomap(const V *v,int w,int h,int16_t *buf){
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)
 buf[y*w+x]=cast(v[0]+v[2]*(x+.5f-.5f*w)+v[3]*(.5f*h-.5f-y),v[1]);
}
