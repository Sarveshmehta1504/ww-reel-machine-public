import {T,W,H,PI,TAU,sin,cos,pow,abs,min,max,sqrt,exp,v,color,clamp,mix,ramp,s,ease,rand,between,group,mesh,shader,set,glsl,uvVert,port,sparkle,solid,dust,hoop,pill,paper,sheet,cam,scene} from './core.js'
import {aureole,bodyMesh} from './sculpture.js'
import {debris} from './cosmos.js'
const plumage=(()=>{
 const pos=[],uv=[],idx=[],act=[]
 const pt=(u,z=0)=>v(.11+1.12*u,.44+.66*sin(u*2.43)+.077*pow(u,8),-.23-.33*u+.25*sin(3.4*u)+z)
 function feather(from,end,w,bend,z,layer){
  const base=pos.length/3,seed=rand(),dx=end.x-from.x,dy=end.y-from.y,l=sqrt(dx*dx+dy*dy)
  const nx=-dy/l,ny=dx/l
  let N=26
  for(let i=0;i<=N;i++){
   let f=i/N,q=pow(max(0,sin(pow(f,1.45)*PI)),.63)*.64+.32*pow(1-f,.31)
   let x=mix(from.x,end.x,f)+nx*bend*sin(f*PI), y=mix(from.y,end.y,f)+ny*bend*sin(f*PI)
   for(let j=0;j<7;j++){
    const a=j/3-1,k=w*q*a,zz=mix(from.z,end.z,f)+w*(.51-.7*a*a+a*.33)+z*sin(PI*f)
    pos.push(x+nx*k,y+ny*k,zz);uv.push(f,a);act.push(seed,layer)
    let m=base+i*7+j
    if(i>0&&j>0)idx.push(m-8,m-1,m,m-8,m,m-7)
   }
  }
 }
 for(let i=0;i<14;i++){
  let u=i/13,p=pt(.52+u*.45)
  let end=v(1.01+u*1.13+.14*sin(u*PI),-.63+u*2.47+.16*sin(u*PI*1.67),-.3-.49*u+between(-.08,.08))
  feather(p,end,between(.121,.172),-.252+.052*sin(i),-.16,0)
 }
 for(let i=0;i<21;i++){
  let u=i/20,p=pt(.12+.64*u,.04)
  feather(p,v(.16+1.28*u,-.78+.63*u+.124*sin(u*5.)+between(-.092,.11),-.63+.51*u),between(.083,.123),-.08+u*.22,-.21,.13)
 }
 for(let j=0;j<5;j++){
  let num=26+5*j
  for(let i=0;i<num;i++){
   let u=i/num,f=j/5,p=pt(.028+.963*u,.036+j*.029)
   let l=(1.14-.9*f)*(.63+sin(u*PI)*.397)+between(.017,.145)
   const a=-1.56+1.91*pow(u,2.38)+.072*sin(i*13)+f*.14
   let end=v(p.x+l*cos(a),p.y+l*sin(a),p.z-.24*l+.076)
   feather(p,end,between(.061,.117)*(1-f*.34),-.045*sin(u*6.5)-.067,.05,.25+.15*j)
  }
 }
 for(let i=0;i<104;i++){
  let u=i/104,p=pt(u,.12)
  feather(p,v(p.x+.028+.118*rand(),p.y+.025+.13*rand(),p.z+.03),.047,-.027,.04,.98)
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('detail',new T.Float32BufferAttribute(act,2));geo.setIndex(idx)
 return geo
})()
function wingPair(parent){
 const mat=shader(glsl+`
 attribute vec2 detail;
 uniform float spread,phase;
 varying vec2 st,f;varying vec3 p;
 void main(){
 vec3 a=position;float arm=ss(.16,2.8,position.x);
 float flex=sin(time*3.7+position.x*1.69+phase);
 float flap=1.-spread;
 float wind=sin(time*5.+detail.x*12.+2.*position.x);
 a.y+=.05*uv.x*wind+.53*flex*arm+.229*arm;
 a.z+=arm*.52*cos(time*3.4+position.x*.83+phase)+.091*wind*uv.x*uv.x;
 a.xy=rot(.06*sin(time*3.6+phase)-1.1*flap)*(a.xy-vec2(.13,.49))+vec2(.13,.49);
 a.xz=rot(-1.04*flap)*(a.xz-vec2(.15,-.24))+vec2(.15,-.24);
 a.x=max(.055,a.x);
 st=uv;f=detail;
 vec4 mv=modelViewMatrix*vec4(a,1.);p=mv.xyz;
 gl_Position=projectionMatrix*mv;
 }`,glsl+`
 varying vec2 st,f;varying vec3 p;
 void main(){
 float v=abs(st.y);
 float u=st.x-.087*v*(1.-.43*st.x);
 float barb=noise(vec2(u*192.,f.x*10.));
 float split=noise(vec2(u*45.,f.x*33.));
 if(v>.68+split*.49+barb*.31)discard;
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 float rim=pow(1.-sat(dot(n,normalize(-p))),2.3);
 float edge=ss(.79,1.,v);
 float shine=pow(sat(dot(n,normalize(vec3(-.6,.89,.69)))),3.4);
 float k=(.066+.64*st.x+.27*f.y)*(.72+.57*barb);
 float shaft=bell(v,.044)*ss(1.,.43,st.x);
 vec3 col=(vec3(.008,.006,.012)+vec3(.059,.047,.078)*shine+.095*shaft+.038*barb*barb)*k;
 col+=vec3(.49,.031,.041)*rim*.32+.044*shine*f.x;
 col+=vec3(.91,.525,.21)*(edge*(.038+.165*shine)+(.035+.6*shine)*ss(.973,.992,st.x));
 col+=vec3(.68,.11,.084)*edge*pow(st.x,3.)*.41;
 gl_FragColor=vec4(col,1.);
 }`,{spread:1,phase:0},{side:T.DoubleSide})
 for(let i of [1,-1]){let m=mesh(parent,plumage,mat);m.scale.x=i;m.frustumCulled=false}
 return mat
}
export function cloth(parent,n=9,red=true){
 let all=group(parent),mats=[]
 for(let i=0;i<n;i++){
  let band=shader(glsl+`
  uniform float phase,side,width,len,reach;
  varying vec3 p;varying vec2 st;
  void main(){
    float u=uv.x,d=uv.y-.5;
    float a=phase+time*3.;
    float q=7.*u-a+.26*sin(u*12.+time*3.);
    float z=-.14-u*.68+u*(.53*sin(q*.67)+.24*sin(q*1.71));
    float y=.67-u*len+u*(.24*cos(q)+.18*sin(1.37*q+a*.51));
    float x=.08+u*reach+.31*u*sin(5.*u+a*.52)+.1*sin(u*8.+phase);
    float w=width*(1.-.61*u)*d;
    vec3 v=vec3(side*x+w*sin(q),y+.08*d*u,z+w*cos(q));
    st=uv;
    vec4 mv=modelViewMatrix*vec4(v,1.);p=mv.xyz;
    gl_Position=projectionMatrix*mv;
  }`,glsl+`
  uniform float red;varying vec3 p; varying vec2 st;
  void main(){
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    float l=.035+pow(sat(dot(n,normalize(vec3(-.8,.81,.09)))),2.)+.097*pow(sat(1.-n.z),2.);
    vec3 col=mix(vec3(.096,.078,.101),vec3(.69,.002,.013),red)*l;
    col+=vec3(.57,.27,.06)*ss(.475,.49,abs(st.y-.5))*.64;
    gl_FragColor=vec4(col,1.);
  }`,{phase:rand()*6.28,side:i%2?1:-1,width:i<3?.304:between(.035,.105),len:between(.97,2.27),reach:between(.39,1.37),red:red?(i%3===0?.42:1):.04},{side:T.DoubleSide})
  const bandGeo=new T.PlaneGeometry(1,1,104,3)
  let o=mesh(all,bandGeo,band);o.frustumCulled=false;mats.push(band)
 }
 return all
}
export function angel(root,extras=true){
 const actor=group(root),body=bodyMesh(actor),wings=group(actor),mat=wingPair(wings),halo=aureole(actor,.235)
 halo.position.set(.05,.836,.023)
 const trails=cloth(actor,13,true)
 set(body.material,{dark:1,red:.86,light:1.2,env:.684})
 const veil=mesh(actor,new T.PlaneGeometry(.236,.042,48,6),shader(glsl+`varying vec2 st;void main(){vec3 p=position;p.z+=.14-.132*pow(abs(p.x)*6.94,2.)+.004*sin(p.y*360.+p.x*24.);p.y-=.27*p.x*p.x;st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,glsl+`varying vec2 st;void main(){gl_FragColor=vec4(.39+.19*cos(st.y*28.+st.x*2.),.001,.009,1.);}`,{},{side:T.DoubleSide}))
 veil.position.set(.061,.793,.201)
 const spark=sparkle(actor,color(1.8,.046,.068));spark.position.set(.065,.795,.342);spark.scale.set(.32,.095,1)
 return {actor,body,wings,mat,halo,trails,spark,veil}
}
const last=group(scene)
const lunar=shader(uvVert,glsl+`
varying vec2 st;
uniform float radius,rise,white,scroll,trackX;
float sea(vec2 q){
 float k=0.,amp=.48;
 for(int i=0;i<5;i++){
  q=mat2(1.93,.57,-.51,1.92)*q;
  k+=amp*abs(noise(q+time*float(i+1)*.21)*2.-1.);
  amp*=.49;
 }
 return k;
}
vec3 water(vec2 uv){
 vec2 p=vec2(uv.x/(.18-uv.y)*4.,1./(.037-uv.y)*1.5);
 p.y+=scroll*.56;
 float f=sea(p),x=sea(p+vec2(.007,0.))-f,y=sea(p+vec2(0.,.006))-f;
 vec3 n=normalize(vec3(x,.041,y));
 float a=sat(.2+dot(n,normalize(vec3(-uv.x*2.,.22,.95))));
 float r=pow(a,6.5)*(.52+.44*f);
 float stripe=exp(-abs(uv.x)*6.8);
 vec3 c=vec3(.006,.001,.006)+vec3(.138,.014,.027)*f*f;
 c+=vec3(.91,.039,.056)*(r*.66+.32*a*a)*(.25+.9*stripe);
 c+=vec3(1.,.733,.63)*r*r*(.27+9.2*stripe)*ss(-.35,.0,uv.y);
 c+=vec3(.29,.015,.024)*exp(uv.y*24.);
 return c;
}
void main(){
 vec2 p=(st-.5)*vec2(.5625,1.);
 vec2 q=p-vec2(trackX,rise);float d=length(q)-radius;
 float a=atan(q.y,q.x);float n=fbm(p*4.2+vec2(time*.17,.1*time));
 float f=fbm(p*8.4+n*1.97+time*.157);
 float g=fbm(p*4.9+f*1.74+vec2(.08,.18)*time);
 float rays=pow(noise(vec2(a*27.,time*.54)),3.);
 float smoke=pow(g*1.92,3.3)*(.55+.27*rays);
 vec3 c=vec3(.012,.002,.009)+vec3(.176,.001,.009)*smoke*ss(-.6,.32,n);
 c+=vec3(.57,.013,.051)*exp(-abs(d)*7.)*(.13+f*.59+1.1*pow(g,3.));
 c+=vec3(.96,.13,.132)*bell(d,.078)*(.11+1.55*g*g);
 float moon=ss(.004,-.003,d+.019*(g-.48));
 c=mix(c,vec3(1.91,1.72,1.67)*(.61+.54*f+.14*g),moon);
 c+=vec3(.22,.021,.045)*rays*bell(d,.2);
 float bolt=0.;
 for(int k=0;k<3;k++){
  float id=float(k);
  float when=15.96+.74*id;
  float intensity=bell(time-when,.089)+.61*bell(time-when-.14,.041);
  vec2 e=rot(1.05+1.91*id)*p;
  float n=fbm(vec2(10.*e.x,12.11*id))-.5;
  float line=e.y-.048-.18*n;
  float branch=line-.084+.084*fbm(vec2(23.*e.x,id));
  float flicker=bell(line,.0012)+.24*bell(line,.009)+.51*bell(branch,.00073);
  bolt+=intensity*flicker*ss(.08,.16,e.x)*ss(.46,.25,e.x);
 }
 c+=vec3(2.8,1.44,1.64)*bolt;
 float horizon=-.18-.031*scroll;
 if(white<.5){
  if(p.y<horizon)c=water(p-vec2(0.,horizon));
  c+=vec3(.19,.013,.03)*(1.+g)*bell(p.y-horizon,.017);
  c+=vec3(.42,.034,.068)*pow(g,2.)*bell(p.y-horizon,.13);
 }else c=mix(vec3(.69,.663,.62)*(.75+.4*f),vec3(.61,.003,.01),moon);
 gl_FragColor=vec4(c,1.);
}`,{radius:.25,rise:.1,white:0,scroll:0,trackX:0})
port(last,lunar)
const a=angel(last)
const dusts=dust(last,3200,2.8,3.3,3.4,color(1.36,.54,.26)),bits=debris(last,149)
export function finale(t,fx){
 last.visible=true
 let white=t>=18.35, u=t-15.47, rear=s(16.75,17.57,t), burst=.33*s(15.47,15.767,t)+.705*s(15.69,15.963,t)-.035*s(15.966,16.087,t)
 let scale=white?.754-.27*s(18.34,18.91,t):1
 a.actor.scale.setScalar(scale)
 set(a.mat,{spread:white?.94:.06+.94*burst+.127*sin(u*4.2),phase:0})
 a.actor.rotation.set(.058*sin(u*3.),white?.76-1.36*s(18.35,19,t):-1.18+1.3*burst+.22*s(15.97,16.42,t)-.86*s(16.49,16.66,t)-.73*rear,.084*cos(u*3.),'ZXY')
 a.actor.rotation.z+=white?0:.078*cos(4.*u)+.101*(1-burst);
 a.actor.position.set(0,white?.0:.131*sin(u*3.),0)
 a.halo.rotation.z=t*.55
 a.trails.visible=true
 const az=white?.13-.31*s(18.36,19.,t):-.33+.49*burst-.37*s(16.04,16.568,t)+.51*s(16.536,16.838,t)-.41*rear
 const distance=white?7.8+3.3*s(18.88,19,t):3.41+7.71*burst-.75*s(16.01,16.38,t)-2.56*s(16.46,16.56,t)+.78*s(16.57,16.79,t)-5.77*rear
 const height=white?0:-.81+1.12*burst-.65*s(16.11,16.61,t)+.71*s(16.63,16.87,t)-1.17*rear
 cam.position.set(sin(az)*distance,height,cos(az)*distance)
 cam.lookAt(0,white?0:.27+.094*cos(u*2.9)+.29*rear,0)
 cam.rotateZ((1-burst)*.29-.12*rear)
 set(lunar,{radius:white?.246-.026*sin(7.*u):.287-.093*burst+.017*cos(t*4.)+.033*s(16.44,16.62,t)+.144*rear,rise:white?.036:.09+.018*burst+.048*rear,white:white?1:0,scroll:rear+u*.23,trackX:-.099*az})
 set(bits.material,{dark:white?.2:1});bits.rotation.z=t*.31-.41;bits.rotation.y=0;bits.position.z=-1.52
 bits.scale.setScalar(2.08);dusts.rotation.z=t*.11;dusts.position.z=.21*u
 fx.bloom=white?.063:.121;fx.expo=white?1:.898
 fx.spin=.068*(1-burst)+.14*s(17.44,17.58,t)*(1-s(17.57,17.68,t))
 fx.zoom=.088*(1-burst)+.066*s(16.87,17.23,t)*(1-s(17.2,17.54,t))+.18*s(18.83,19.01,t)
 fx.flash=.17*exp(-(((t-15.54)/.058)**2))
}
