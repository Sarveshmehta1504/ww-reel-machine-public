#include <metal_stdlib>
using namespace metal;
struct Vertex {packed_float3 p,n,c;float type;packed_float2 uv;};
struct Pose {float4 shot;float4x4 cam;float4x4 model[16];};
struct Scene { Pose now,prev; float4 size; };
struct Call {int group,mirror;};
struct V {float4 pos[[position]];float3 world,n,c;float type;float2 uv;float4 old;float3 obj;};
float4 project(float3 p,constant Pose& s,int mirror){
 if(mirror)p.z=-p.z;
 float3 v=(p-s.cam[3].xyz)*float3x3(s.cam[0].xyz,s.cam[1].xyz,s.cam[2].xyz);
 return float4(v.x*s.shot.x,v.y*s.shot.x*.5625,-v.z*1.00008-.075,-v.z);
}
vertex V model(uint id[[vertex_id]],device const Vertex *vs[[buffer(0)]],constant Scene &s[[buffer(1)]],constant Call& a[[buffer(2)]]){
 Vertex v=vs[id];float4 o=float4(float3(v.p),1.);
 if(v.type==14)o.y+=.135*sin(s.now.shot.w*13.+floor(o.x)*2.+o.y*.9);
 float4 p=s.now.model[a.group]*o;
 V b;b.world=p.xyz;b.pos=project(p.xyz,s.now,a.mirror);b.old=project((s.prev.model[a.group]*o).xyz,s.prev,a.mirror);
 b.n=(s.now.model[a.group]*float4(float3(v.n),0.)).xyz;b.c=v.c;b.type=v.type;b.uv=v.uv;b.obj=o.xyz;
 return b;
}
constexpr sampler samp(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
float hash(float2 p){float3 p3=fract(float3(p.xyx)*float3(.1031,.11369,.13787));p3+=dot(p3,p3.yzx+19.19);return fract((p3.x+p3.y)*p3.z);}
float noise(float2 p){
 float2 a=floor(p),u=fract(p);u=u*u*(3.-2.*u);
 return mix(mix(hash(a),hash(a+float2(1,0)),u.x),mix(hash(a+float2(0,1)),hash(a+1.),u.x),u.y);
}
float3 sky(float3 v){
 float h=clamp(v.z,0.,1.);
 float3 b=mix(float3(.177,.292,.49),float3(.007,.017,.062),smoothstep(-.19,.59,h));
 return b+.018*noise(v.xy*9./(h+.19))+float3(.31,.086,.028)*pow(saturate(dot(v,normalize(float3(.77,.62,.12)))),13.);
}
float3 env(float3 r,float3 w){
 float3 e=sky(r)*.7;
 float2 q=w.xy+r.xy*(7.-w.z)/max(.05,r.z);
 float over=smoothstep(.91,.99,cos(q.y*.41+q.x*.31))*.8+smoothstep(.98,.999,cos(q.x*.61-q.y*.23))*.62;
 float angle=atan2(r.y,r.x);
 float city=sin(angle*19.+w.y*.32+w.x*.3);
 e+=float3(1.44,1.94,2.6)*(over*.64+.14)*smoothstep(.06,.6,r.z);
 float band=smoothstep(.085,.113,r.z)*(1.-smoothstep(.125,.171,r.z));
 e+=mix(float3(1.,.34,.052),float3(.19,.67,1.),smoothstep(-.04,.04,r.x))*band*(1.4+.88*city);
 e+=float3(.77,.95,1.45)*smoothstep(.95,.999,city)*smoothstep(.0,.42,r.z)*(1.-smoothstep(.3,.67,r.z));
 return mix(float3(.023,.025,.036),e,smoothstep(-.22,.045,r.z));
}
struct Output {half4 color[[color(0)]];half4 motion[[color(1)]];};
fragment Output paint(V b[[stage_in]],constant Scene& s[[buffer(1)]],constant Call& a[[buffer(2)]],texture2d<float> labels[[texture(0)]],texture2d<float> reflected[[texture(1)]]){
 int k=int(round(b.type));if(a.mirror&&(k==6||k==9))discard_fragment();
 float3 cam=s.now.cam[3].xyz;if(a.mirror)cam.z=-cam.z;
 float3 p=b.world,v=normalize(cam-p),n=normalize(b.n);if(dot(v,n)<0)n=-n;
 float3 r=reflect(-v,n);
 float t=s.now.shot.w, dist=distance(cam,p);
 float2 uv=b.pos.xy/s.size.xy;
 float2 dv=(uv-(b.old.xy/max(.01,b.old.w)*float2(.5,-.5)+.5));
 float3 c=b.c*b.c, col;
 float sun=.28+.72*saturate(dot(n,normalize(float3(-.58,.14,.8))));
 float light=.62+.38*cos(p.x*.21+p.y*.246);
 float fr=pow(1.-saturate(dot(n,v)),4.);
 float3 key=float3(.89,1.06,1.38)*sun+float3(1.38,.67,.28)*saturate(dot(n,normalize(float3(.86,-.4,.54))))*(.54+light);
 float3 fog=sky(-v)*.71;
 col=c*(.15+key*(.48+.49*light));
 if(k==1||k==2||k==3||k==11||k==4){
  float3 ref=env(r,p);
  if(k==1)col=c*(.235+key*(.63+.29*light))+ref*(.089+fr*.57)*(.61+c*.55);
  if(k==2)col=c*.23+ref*(.292+fr*.79);
  if(k==3)col=c*(.245+key*.62)+ref*(.08+fr*.64)*(.24+c);
  if(k==11)col+=ref*(.033+.27*fr);
  if(k==4)col=c*(.6+1.6*key)+.026*ref*fr;
  if(a.group>0)col*=.32+.68*smoothstep(.045,.52,p.z);
 }
 if(k==7||k==12){
  float3 al=labels.sample(samp,b.uv).rgb;
  col=al*al*(k==12?1.22:.78+key*.33);
 }
 if(k==5||k==13)col=c*(k==5?4.1:((t>31.39&&t<34.5)||(t>11.61&&t<13.94)||(t>22&&t<24)?9.:3.8));
 if(k==10){
  float idx=round(p.x/.84)+2.;
  col=t>=4.78?float3(.04,5.,.59):(t>=2.88+idx*.42?float3(6.,.019,.003):float3(.132,.006,.004));
 }
 if(k==8){
  float2 q=float2(abs(n.x)>.61?p.y:p.x,p.z)*float2(.72,.336);
  float2 tile=fract(q);
  float x=hash(floor(q)+float2(83.3,67.));
  float win=step(.15,tile.x)*step(.31,tile.y)*step(tile.y,.82)*step(tile.x,.88);
  col=c*(.29+.62*light)+win*(x>.69?mix(float3(.97,.537,.229),float3(.26,.631,.9),step(.885,x))*(.34+.47*hash(floor(q))):float3(.004,.017,.019));
 }
 if(k==6||k==9){
  float2 q=p.xy;float grit=hash(floor(q*148.));
  float dry=noise(q*.93)*.57+noise(q*3.25)*.24+grit*.19;
  float2 offset=float2(noise(q*5.27)-.5,grit-.5)*float2(.018,.041);
  float2 coord=uv+offset*(.13+dry);
  float3 reflection=0.;
  for(int i=-2;i<=2;i++)reflection+=reflected.sample(samp,coord+float2(0,i)*(.0017+dry*.006)).rgb*.2;
  float3 base=c*(.22+dry*.81)*(.73+light*.38);
  col=base*(k==6?.55:1.)+reflection*(.105+.38*fr)*(.38+1.19*(1.-dry))*(k==6?1.:.34);
  float shade=1.;
  for(int j=1;j<16;j+=5){
   float4x4 A=s.now.model[j];float3 z=p-A[3].xyz;
   float2 o=float2(dot(z,A[0].xyz),dot(z,A[1].xyz));
   float2 edge=max(abs(o)-float2(.83,1.95),float2(0));
   shade*=1.-.915*exp(-dot(edge,edge)*4.);
   float y=o.y-2.14;
   if(y>0.){
    float dx=(abs(o.x)-.724)/(.33+.155*y);
    col+=float3(.31,.555,.84)*smoothstep(0.,1.2,y)*exp(-dx*dx-.155*y)*(.49+grit);
   }else if(o.y< -2.18){
    float y2=abs(o.y)-2.18;
    col+=float3(.44,.009,.005)*exp(-6.*powr(abs(abs(o.x)-.67),2.)-y2*.73)*(.38+.64*grit);
   }
  }
  col*=shade;
 }
 if(!a.mirror && t>5.1 && p.z<6.){
  // Analytic tyre plumes, evaluated along the camera ray and depth limited by the visible surface.
  for(int j=1;j<=11;j+=5){
   float4x4 A=s.now.model[j];float3 ax=A[0].xyz,ay=A[1].xyz;
   float3 from=cam-A[3].xyz;
   float3 d=float3(dot(from,ax),dot(from,ay)+3.68,from.z-.49);
   float3 r=float3(dot(v,ax),dot(v,ay),v.z);
   float3 weight=float3(.86,.135,2.77);
   float vdist=clamp(dot(d*weight,r)/max(.01,dot(r*weight,r)),0.,dist);
   float3 q=d-r*vdist;
   q.x=abs(q.x)-.867;
   q.z+=q.y*.124;
   float foggy=exp(-dot(q*q,float3(6.,.26,5.1)))*smoothstep(0.,1.2,dist-vdist);
   if(foggy>.003)col=mix(col,float3(.46,.56,.69),foggy*(.13+.26*noise(p.xy*3.+t*17.))*smoothstep(5.1,8.,t));
  }
 }
 col=mix(col,fog,1.-exp(-max(dist-4.,0.)*.0063));
 float blur=clamp(abs(1./max(dist,.1)-1./s.now.shot.y)*.015,0.,.013);
 return {half4(half3(col),1),half4(half2(dv),half(blur),1)};
}
kernel void bloom(texture2d<half,access::read> src[[texture(0)]], texture2d<half,access::write> dst[[texture(1)]],uint2 id[[thread_position_in_grid]]){
 float3 v=0.;for(uint i=0;i<4;i++)for(uint j=0;j<4;j++){float3 c=float3(src.read(id*4+uint2(i,j)).rgb);v+=max(c-.73,0.);}
 dst.write(half4(half3(v*.0625),1),id);
}
kernel void finish(texture2d<float> src[[texture(0)]],texture2d<float> motion[[texture(1)]],texture2d<float> glow[[texture(2)]],texture2d<float,access::write> dest[[texture(3)]],constant Scene& s[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
 float2 uv=(float2(id)+.5)/s.size.xy;
 float4 fx=motion.sample(samp,uv);
 float3 rd=normalize(s.now.cam[0].xyz*(2.*uv.x-1.)+s.now.cam[1].xyz*((1.-uv.y*2.)/.5625)-s.now.cam[2].xyz*s.now.shot.x);
 float2 vel=fx.xy*(min(.026/max(.0001,length(fx.xy)),.43));
 float3 color=0.;float tot=.0;
 float seed=hash(float2(id));
 for(int i=0;i<10;i++){
  float h=(float(i)+seed)*.1;
  float2 xy=uv+(h-.5)*vel+float2(cos(15.*h),sin(15.*h)*.5625)*fx.z*sqrt(h);
  float4 z=src.sample(samp,xy);color+=z.a>.01?z.xyz:sky(rd);tot+=1.;
 }
 color/=tot;
 float3 halo=glow.sample(samp,uv,level(1.3)).xyz*.23+glow.sample(samp,uv,level(3.3)).xyz*.261+glow.sample(samp,uv,level(5.)).xyz*.28;
 for(int j=-6;j<=6;j++)halo+=glow.sample(samp,uv+float2(.0085*j,0),level(1.)).xyz*.023;
 color+=halo*.56;
 float2 center=uv-.5;
 color*=.84*(1.-.91*dot(center,center));
 color=max(color-.003,0.);
 color=(color*(2.51*color+.03))/(color*(2.43*color+.59)+.14);
 color=pow(saturate(color),float3(.4545));
 color=mix(float3(dot(color,float3(.24,.64,.12))),color,1.131);
 color+=.014*(hash(float2(id)+s.now.shot.w)-.5);
 dest.write(float4(color.bgr,1.),id);
}
