#include <cstdint>
// Alpha-over on a clipped subrectangle of a BGR movie frame.
extern "C" void paste(uint8_t* a, const uint8_t* b, int h,int w,int as,int bs){
    for(int y=0;y<h;y++,a+=as,b+=bs) for(int x=0;x<w;++x){
        int k=b[4*x+3]; if(k==0) continue;
        for(int j=0;j<3;++j) a[x*3+j]=(k*b[x*4+j]+(255-k)*a[3*x+j]+127)/255;
    }
}
