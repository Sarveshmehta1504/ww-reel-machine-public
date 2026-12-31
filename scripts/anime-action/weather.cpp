#include <cstdio>
#include <cmath>
#include "igs_perlin_noise.h"
int main(){
 unsigned char pixels[160*90];
 for (int i=0;i<1080;i++){
  double t=i/24.;
  igs::perlin_noise::change(pixels,160,90,90,1,8,true,.026,.004,.49*t,0,.028,.14*t,.52*t,0,4,.51);
  if(fwrite(pixels,1,sizeof pixels,stdout)!=sizeof pixels)return 1;
 }
}
