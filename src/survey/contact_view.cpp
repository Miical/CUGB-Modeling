// Visibility of a cluster of shoe and body coordinates, in metres.
#include "visibility.cpp"
extern "C" void sightline(const V *from,const V *to,int n,float *hit){
  #pragma omp parallel for schedule(dynamic,32)
  for(int i=0;i<n;i++){
    V v=to[i]-from[i];
    cast(from[i],v,&hit[i]);
  }
}
