// Cake Case — deterministic CPU 3D animation, camera looks along -Z.
#include <cmath>
#include <array>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
using namespace std;
constexpr float pi=3.14159265;
float sat(float x){return clamp(x,0.f,1.f);}
struct V{float x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V norm()const{return *this*(1.f/sqrtf(max(1e-14f,dot(*this))));}
 V yaw(float a)const{return{x*cosf(a)+z*sinf(a),y,z*cosf(a)-x*sinf(a)};}
 V roll(float a)const{return{x*cosf(a)-y*sinf(a),x*sinf(a)+y*cosf(a),z};}
};
V col(int c){return {float(c>>16),float(c>>8&255),float(c&255)};}
struct P{float x,y,d;V c;};
int w,h;vector<float> depth;vector<V> pix;vector<unsigned char> out;
float t,u,dist,theta,pitch; V center,origin;float rot,roll;
V sun=V{-.52,.8,.72}.norm(),spec=V{-.3,.64,1.4}.norm();
P proj(V p,V n,int color){
 p=(p.roll(roll).yaw(rot)+origin-center).yaw(theta);
 n=n.roll(roll).yaw(rot).yaw(theta);
 float y=p.y*cosf(pitch)-p.z*sinf(pitch),z=p.y*sinf(pitch)+p.z*cosf(pitch);
 float d=1/(max(.1f,dist-z)),f=w*1.82f*d;
 float key=sat(n.dot(sun)*.73+.27),shine=sat(n.dot(spec));
 float s=shine*shine;s*=s;s*=s;s*=s;s*=s;
 float edge=powf(1-sat(n.z),3)*sat(n.y*.55+.55);
 V c=col(color)*(.68+.42*key+.05*n.y)+V{64,60,52}*(s*s)+V{68,55,45}*edge+V{6,5,11}*(1-key);
 return{w*.5f+p.x*f,h*.5f-y*f,d,c};
}
void tri(P a,P b,P c){
 float X=b.x-a.x,Y=b.y-a.y,J=c.x-a.x,K=c.y-a.y,A=X*K-Y*J;
 if(fabsf(A)<.0001)return;
 int l=max(0,int(min({a.x,b.x,c.x}))),r=min(w-1,int(max({a.x,b.x,c.x})));
 int lo=max(0,int(min({a.y,b.y,c.y}))),hi=min(h-1,int(max({a.y,b.y,c.y})));
 if(l>r||lo>hi)return;
 for(int y=lo;y<=hi;y++)for(int x=l;x<=r;x++){
  float q=x+.5f-a.x,k=y+.5f-a.y,v=(q*K-k*J)/A,j=(k*X-q*Y)/A;
  if(v<-.0001||j<-.0001||v+j>1.0001)continue;
  int i=y*w+x;float d=a.d+v*(b.d-a.d)+j*(c.d-a.d);
  if(d>depth[i]){depth[i]=d;pix[i]=a.c+(b.c-a.c)*v+(c.c-a.c)*j;}
 }
}
template<class F>void grid(int N,int M,F fn){
 P a[65],b[65];for(int i=0;i<=M;i++){
 for(int j=0;j<=N;j++)b[j]=fn(float(j)/N,float(i)/M);
 if(i)for(int j=0;j<N;j++){tri(a[j],b[j],b[j+1]);tri(a[j],b[j+1],a[j+1]);}
 copy(b,b+N+1,a);}
}
void ball(V p,float x,float y,float z,int c,float a=0){
 int n=max({x,y,z})>.34?28:16;
 grid(n,n/2,[&](float i,float j){float b=(j-.5)*pi,s=i*2*pi;
 V v{cosf(s)*cosf(b),sinf(b),sinf(s)*cosf(b)};
 return proj(p+V{v.x*x,v.y*y,v.z*z}.roll(a),V{v.x/x,v.y/y,v.z/z}.norm().roll(a),c);});
}
void box(V p,float x,float y,float z,int c,float r=.03,float a=0){
 r=min({x,y,z,r});int N=r>0?7:1;
 for(int k=0;k<3;k++)for(int side:{-1,1}){
 V m{x-r,y-r,z-r};auto axis=[](V v,int k){return k==0?v:k==1?V{v.y,v.z,v.x}:V{v.z,v.x,v.y};};
 grid(N,N,[&](float i,float j){
 auto coord=[](float q){return clamp((q-.5f)*7,-1.f,1.f);};
 auto curve=[](float q){return q<.5f?q*7/3-1:1-(1-q)*7/3;};
 V v=axis({coord(i),coord(j),float(side)},k),n=axis({curve(i),curve(j),float(side)},k).norm();
 if(!r)n=axis({0,0,float(side)},k);
 return proj(p+(V{m.x*v.x,m.y*v.y,m.z*v.z}+n*r).roll(a),n.roll(a),c);});
 }}
void tube(V a,V b,float r,int color){
 V v=b-a;box((a+b)*.5,r,sqrtf(v.dot(v))*.5f+r*.55f,r,color,r,atan2f(-v.x,v.y));}
void cyl(V p,float r,float h,int c){
 grid(48,6,[&](float i,float j){float a=i*pi*2;int k=roundf(j*6);
 float R[]={0,.94,1,1,1,.94,0},Y[]={-1,-1,-.85,0,.85,1,1},N[]={-1,-.85,-.18,0,.18,.85,1};
 V d{cosf(a),0,sinf(a)};return proj(p+d*(R[k]*r)+V{0,h*Y[k],0},d*sqrtf(1-N[k]*N[k])+V{0,N[k],0},c);});}
const int white=0xfff2d9,brown=0x532433,pink=0xff8193,red=0xdc2647,navy=0x21243f,teal=0x097578,gold=0xffb42d,skin=0xe99658,hair=0x281c2b;
void cake(V p,float R,bool choc,bool candle){
 V save=origin;origin=origin+p;int ice=choc?brown:pink;
 cyl({0,0,0},R*1.17,.06,white);cyl({0,.37f*R,0},R,.34*R,ice);
 cyl({0,.71f*R,0},1.01*R,.065*R,choc?0x873e2a:0xffcad3);
 for(int i=0;i<18;i++){
 float a=i*2*pi/18;V q=V{R*.84f,.80f*R,0}.yaw(a);
 ball(q,.15*R,.115*R,.15*R,white);
 if(i%3==0){ball(q+V{0,.12f*R,0},.106*R,.145*R,.106*R,red,.28);ball(q+V{0,.25f*R,0},.075*R,.033*R,.085*R,teal);}
 if(i%2==0)ball(V{.965f*R,.67f*R,0}.yaw(a),.08*R,(.09+.05*cosf(i))*R,.08*R,choc?0x873e2a:0xffcad3);
 }
 if(candle){cyl({0,1.06f*R,0},.055*R,.3*R,gold);ball({0,1.5f*R,0},.079*R,.15*R,.08*R,0xffcc24,.17*sinf(13*t));ball({0,1.48f*R,.045f*R},.05*R,.091*R,.05*R,white);}
 origin=save;
}
void actor(bool girl,bool angry,bool happy,float side){
 float bounce=.044*sinf(t*5),look=.17*sinf(t*3)+side;
 origin={0,bounce,0};rot=look;
 int shirt=girl?0x3051b4:teal;
 box({0,-.99,0},.695,.83,.46,shirt,.27);
 for(int s:{-1,1}){
 box({s*.378f,-2,0},.29,.6,.34,navy,.16);box({s*.378f,-2.58f,.08},.335,.17,.47,hair,.14);
 tube({s*.44f,-.24,.32},{s*.36f,-.84,.47},.075,white);
 float raise=.48+.43*sinf(4*t+s*1.8f);if(angry&&s==1)raise=1;
 V shoulder{s*.54f,-.59f,.02},elbow{s*.95f,-1.f+raise*.46f,.09},hand{s*(1.03f+.23f*raise),-1.43f+1.83f*raise,.36f};
 tube(shoulder,elbow,.212,shirt);tube(elbow,hand,.174,shirt);
 ball(hand,.224,.234,.215,skin);ball(hand+V{-s*.164f,.08,.055},.106,.14,.098,skin,s*.42);
 if(angry&&s==1)ball(hand+V{.04,.245,0},.093,.231,.092,skin);
 }
 box({0,-1.28,.424},.57,.53,.07,girl?0xff982c:0xf7cc8d,.055);
 box({0,-1.34,.506},.345,.17,.025,girl?brown:teal);
 origin.y+=.54+.071*sinf(6*t);roll=.077*sinf(t*4)+(angry?-.075:.042);
 if(girl){box({0,.02,-.3},1.03,1.15,.62,hair,.54);ball({.58,1.05,-.13},.51,.51,.49,hair);}
 box({0,0,0},.93,.88,.77,skin,.34);
 for(int s:{-1,1}){
 ball({.917f*s,-.135,0},.164,.234,.166,skin);
 if(girl)ball({.98f*s,-.32,.12},.078,.098,.077,gold);
 float eye=1-.95*powf(max(0.f,cosf(3.8f*t+1.2f)),130);
 float X=s*.346f;
 ball({X,.053,.747},.208,.265*eye,.108,white);
 ball({X+.052f*sinf(4*t),.036,.836},.099,.141*eye,.055,hair);
 if(eye>.55)ball({X-.026f+.052f*sinf(4*t),.093,.887},.036,.047,.014,0xffffff);
 box({X,.37f+.047f*sinf(5*t+s),.78},.204,.052,.043,hair,.04,s*(angry?.34f:-.17f));
 if(girl)ball({X*1.62f,-.222,.758},.119,.063,.018,0xf67859);
 else ball({X*.54f,-.31,.806},.243,.082,.085,hair,-s*.17);
 }
 ball({0,-.15,.814},.147,.132,.146,0xf48a4a);
 float my=girl?-.431:-.515;
 if(happy){ball({0,my,.766},.225,.134,.041,brown);box({0,my+.045f,.8},.173,.041,.012,white,.01);}
 else if(angry){for(int s:{-1,1})box({s*.094f,my,.778},.109,.028,.026,brown,.025,-s*.32);}
 else ball({0,my,.774},.099,.117,.032,brown);
 box({0,.75,-.032},.989,.32,.839,hair,.226);
 ball({-.339,.7,.632},.681,.235,.248,hair,.24);
 ball({.536,.766,.636},.487,.23,.174,hair,-.32);
 if(!girl){cyl({0,1.14,0},.79,.185,white);for(int i=-1;i<=1;i++)ball({.51f*i,1.381f-.129f*abs(i),0},.52,.44,.62,white);}
 rot=roll=0;origin={};
}
void shop(){
 box({0,0,-5},14,9,.12,0x64b9ae,0);box({0,-2.85,0},14,.1,12,0xc5804a,0);
 for(int j=-5;j<=5;j++){
 box({j*1.05f,3.81f,-4.59},.523,1.12,.32,j%2==0?0xf65c51:white,.16);
 box({j*1.05f,-1.84f,-4.59},.5,.92,.25,teal,.06);}
 for(int s:{-1,1}){
 for(int j=0;j<2;j++){
 float y=j*1.62f-1;
 box({s*2.64f,y,-3.64},1.63,.083,.71,0x824335);
 for(int i=0;i<3;i++){float x=s*(1.52f+1.065f*i);cyl({x,y+.419f,-3.69},.4,.339,(i+j)%2?pink:gold);cyl({x,y+.75f,-3.69},.414,.069,white);ball({x,y+.9f,-3.69},.118,.123,.119,red);}
 }
 cyl({s*1.91f,3.62,-1.8},.026,1.37,brown);ball({s*1.91f,2.23,-1.8},.443,.324,.443,gold);ball({s*1.91f,2.08,-1.8},.235,.263,.235,white);
 }
 box({0,-1.89,1.91},7,.11,1.36,0xf3ab62);
 box({0,-2.63,1.91},7,.63,1.23,0x91402d);
}
void scene(int shot,float q){
 u=q;t=shot*3.2f+q*3.2f;float e=1-powf(1-q,3);
 theta=.114*sinf(.9*t);pitch=.07;dist=6.6-.6*e;center={0,.17,0};
 origin={};rot=roll=0;
 bool girl=shot==1||shot==3,angry=shot==0||shot==2||shot==6||shot==13;
 bool macro=shot==7||shot==9||shot==10||shot==11||shot==12||shot==17;
 bool screen=shot==4||shot==5||shot==8||shot==14||shot==15||shot==16||shot==18;
 if(shot==0){dist=8.1-1.05*e;center.y=-.46f;pitch=.131;}
 if(shot==1||shot==19){dist=8.24-.7*e;center.y=-.37;pitch=.178;}
 if(shot==2||shot==3||shot==6||shot==13){dist=5.91-.88*e;center.y=.50;theta=(shot==3?-.16:.17)*cosf(q*2);}
 if(macro){dist=6.89-.59*e;center={0,-.97,1.85};pitch=.32;theta=.32-.66*q;}
 if(screen){center.y=-.17;dist=8.59-.41*e;theta=.16*cosf(shot)*sinf(t*.86f);}
 if(shot==5||shot==16){dist=7.75f-.83*e;center.y=-.33;}
 if(shot==7){dist=6.3-.5*e;pitch=.51;center.y=-1.28;}
 if(shot==10){dist=5.2+1.66*e;pitch=.48;}
 if(shot==19){theta=.23-.4*e;}
 shop();actor(girl,angry,shot==19||shot==1||shot==3,(girl?-.18f:.12f));
 if(!screen){
 float r=macro?1.22:.95;
 for(int i=0;i<5;i++)ball({.09f-.016f*i,-1.776f+.002f*i,1.78f},r+.19-.04*i,.006,r+.12-.031*i,0xca7b43-i*0x0c0804);}
 if(!screen)cake({0,-1.708f,1.83},macro?.94:.72,shot==7||shot==19,shot<9||shot==19);
 if(shot==12||shot==17){
 float down=shot==12?sat(q*3):1-sat(q*2);
 origin={0,2.82f-3.05f*down,1.83f};rot=.45f*sin(t*2);
 box({0,.1,0},.79,.11,.51,red,.066);
 cyl({0,.46,0},.164,.34,brown);
 ball({0,.81,0},.37,.22,.35,brown);origin={};rot=0;
 }
 if(shot==19||shot==1||shot==0)for(int j=0;j<63;j++){
  float x=2.35*sinf(j*67.71f)+.22*sinf(5*t+j),y=3.6-fmodf(j*.739f+t*1.39f,6.3f);
  box({x,y,.8f+sinf(j*12.5f)},.059,.024,.023,j%3==0?gold:j%3==1?red:white,0,j+6*t);}
}
void render(){
 for(int i=0;i<w*h;i++){
 int x=i%w,y=i/w;
 float a=(x-w*.5)/w,b=(y-h*.5)/h,m=1-.34f*(a*a+b*b),oc=0,line=0;
 if(i>20*w+20&&i<w*h-20*w-20){
 float d=depth[i];for(int k:{1,-1,w,-w,w+1,-w-1,w-1,1-w}){
 float gap=depth[i+k*2]-d;
 if(gap>.004f&&x>2&&x<w-3)line+=.13;
 for(int off:{4,10,19}){float delta=depth[i+k*off]-d;
 oc+=sat((delta-.00043f*off)*420)*sat(1-delta*15)*.022;}
 }}
 V c=pix[i]*(m*(1-min(.52f,oc+line)));
 out[3*i]=clamp(c.x,0.f,255.f);out[3*i+1]=clamp(c.y,0.f,255.f);out[3*i+2]=clamp(c.z,0.f,255.f);
 }}
int main(int argc,char**argv){
 if(argc!=5)return 2;w=atoi(argv[1]);h=w*16/9;pix.resize(w*h);depth.resize(w*h);out.resize(w*h*3);
 int frames=atoi(argv[4]);
 for(int s=atoi(argv[2]);s<=atoi(argv[3]);s++)for(int j=0;j<frames;j++){
 fill(depth.begin(),depth.end(),0.f);fill(pix.begin(),pix.end(),col(teal));
 scene(s,frames==1?.42f:float(j)/frames);render();
 fwrite(out.data(),1,out.size(),stdout);}
}
