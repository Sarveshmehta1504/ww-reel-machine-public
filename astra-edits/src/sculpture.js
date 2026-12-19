import {orrery} from './halo.js'
import {silkVert,silkFrag} from './brocade.js'
import {carvings,finish} from './finish.js'
import {T,asp,W,H,PI,TAU,sin,cos,pow,abs,min,max,sqrt,exp,v,color,clamp,mix,ramp,s,ease,rand,between,group,mesh,shader,set,glsl,uvVert,port,sparkle,solid,dust,hoop,pill,paper,sheet,cam,scene} from './core.js'
import {meshData} from './geometry.js'
import head from '../models/cast.bin'
import body from '../assets/queen.bin'
import shards from '../assets/fragments.bin'
const vertex=glsl+`
attribute float lightAO;
#ifdef BREAK
attribute vec3 centerF;
#endif
uniform float split,tilt;
varying vec3 n,lpos,p; varying float occ,brk;
void main(){
 vec3 pt=position, nr=normal;
 lpos=position;occ=lightAO;brk=0.;

 #ifdef BODY
  // The pleats advect down the robe. Falloff leaves the belt and the upper body fixed.
  if(time>6.0){
   float w=ss(.023,-.94,pt.y);
   float a=atan(pt.z,pt.x);
   float q=-pt.y*4.6-time*5.;
   float fold=sin(8.*a+.44*sin(q)+2.*pt.y);
   float fl=.17*fold+.10*sin(14.*a-q*.52)+.08*cos(5.*a+q*.56);
   pt.xz*=1.+w*(.29+fl+.15*sin(q*.61));
   pt.y+=w*w*(.108*sin(a*3.+q*.44)+.18*fl+.034*cos(a*8.+time*5.3))-.143*w;
   pt.x+=w*(.128*sin(q*.77)+.069*sin(q*1.514)+.083);
   pt.z+=w*(.171+.062*sin(q*1.55));
   pt.xz=rot(w*(.28+.327*sin(q*.61)))*pt.xz;
   nr.xz=rot(w*(.28+.327*sin(q*.61)+fl*.6))*nr.xz;
   nr.y+=w*.43*cos(q*.92+fl);
  }
 #endif
 #ifdef BREAK
 vec3 c=centerF;
 float id=h3(c*16.);
 float amt=max(0.,split*(.55+1.47*id)+split*(.39*c.x-.21*c.y));
 vec3 a=pt-c;
 a.xz=rot((id-.47)*12.*amt)*a.xz;
 a.xy=rot((h3(c.yzx)-.38)*11.*amt)*a.xy;
 nr.xz=rot((id-.47)*12.*amt)*nr.xz;
 nr.xy=rot((h3(c.yzx)-.38)*11.*amt)*nr.xy;
 pt=c+a*max(.3,1.-amt*.5);
 pt+=amt*(c*vec3(1.,.7,.6)+vec3(h3(c.yxz*33.)-.6,.34+h3(c.yzx*48.),h3(c.zxy*51.)-.45));
 pt.xz=rot(amt*1.7)*pt.xz;
 brk=amt;
 #endif
 vec4 mv=modelViewMatrix*vec4(pt,1.);
 n=normalize(normalMatrix*nr);p=mv.xyz;
 gl_Position=projectionMatrix*mv;
}`
const fragment=glsl+`
varying vec3 n,p,lpos;
varying float occ,brk;
uniform float gild,dark,red,light,eyes,side,env,tear;
const vec3 R=vec3(1.,.016,.037);
#ifndef BODY
${carvings}
#endif
void main(){
#ifdef BODY
 if(lpos.y<-.913+ss(7.,7.3,time)*(.096+.024*tex3(lpos*24.)))discard;
#endif
 vec3 V=normalize(-p),N=normalize(n);if(!gl_FrontFacing)N=-N;
 float f=1.-sat(dot(V,N));
 vec3 L=normalize(vec3(side*1.28,.79,.235)),K=normalize(vec3(-side,.11,-.5));
 float diff=dot(N,L);
 float key=pow(sat((diff+.128)*.91),1.56);
 float ao=pow(sat(occ*1.09),1.72);
 float pore=tex3(lpos*245.);
 float wt=tex3(lpos*10.)+.35*tex3(lpos*31.)+.15*tex3(lpos*105.);
 float vein=exp(-abs(.67-wt)*130.);
 vec3 base=vec3(.957,.891,.867)*(.82+.09*wt+.245*pore-.1*vein);
 vec3 back=mix(vec3(.31,.34,.37),R,red);
 float knife=pow(sat(dot(K,N)),3.);
 float spec=pow(max(0.,dot(normalize(V+L),N)),28.);
 float sheen=pow(sat(dot(N,normalize(vec3(-.38,.65,-.79)))),1.64);
 vec3 stone=base*(vec3(.015,.012,.015)+key*light+spec*.193)*ao;
 stone+=back*(.007+.54*knife+.1*pow(sat(dot(N,normalize(K+V))),26.)+.17*pow(f,3.))*ao*1.4;
 stone+=ao*sheen*vec3(1.,.85,.7)*1.85;
 stone+=vec3(.42,.5,.58)*pow(f,4.)*(.14+.7*ao);
 vec3 r=reflect(-V,N);
 float b=r.y*.84+r.x*.12+.08*r.z+.08*(pore-.5)+.037*sin(6.*r.z+time*2.);
 float sp=ss(.38,.67,b)*1.5+ss(.88,.98,-b)*.74;
 float horizon=ss(.001,.027,abs(b))*(.1+.15*r.x);
 float sliver=pow(sat(dot(r,normalize(vec3(-.43,.65,.41)))),9.)*2.;
 float panes=bell(abs(r.x+.13*sin(3.*b))-.64,.066)*(.46+.54*ss(-.65,.27,r.z));
 float softbox=ss(.14,.06,abs(b+.24-.15*r.z))*(.7+.36*r.x)*ss(-.3,.19,-r.x);
 float stripe=bell(b-.16-.08*r.x,.021)+bell(r.x-.31,.011)*.35;
 float e=(.047+sp+sliver+panes*1.5+stripe+.96*softbox+horizon)*(1.-.62*ss(.72,.8,r.z));
 e*=.47+.83*ao;
 e+=.07*key+f*f*.53;e*=.83;
 vec3 metal=vec3(1.04,.516,.133)*pow(max(.01,e),1.48)+vec3(1.,.98,.83)*max(0.,e-1.2)*.69;
 metal*=.18+.89*ao;
 vec3 obsidian=stone*.047+(.25+.75*ao)*(vec3(.11,.084,.094)*e*e+.47*back*(pow(f,2.4)+knife*.75)+.25*sheen+vec3(.015,.009,.011));
 vec3 col=mix(stone,obsidian,dark);
 float trans=gild+(.46*wt-.35)*.39;
 float k=ss(-.022,.022,trans-lpos.y*.91);
 if(gild>1.18)k=1.;if(gild< -1.18)k=0.;
 col=mix(col,metal,k);
 if(abs(gild)<1.1)col+=vec3(2.,1.,.24)*bell(trans-lpos.y*.91,.008)*(.44+.73*wt);
#ifndef BODY
 ${finish}
#endif
 col+=.027*R*brk;
 #ifdef BODY
 if(time>6.) {
   float h=ss(-.742,-.817,lpos.y);
   col+=vec3(.84,.39,.109)*(.24+key)*bell(lpos.y+.771,.0028)*(.94-.61*f);
   col+=vec3(.68,.019,.036)*h*(.11+.31*key);
 }
 #endif
 #ifdef BREAK
 if(!gl_FrontFacing)col=mix(col,vec3(.20,.0003,.002),.78);
 #endif
 gl_FragColor=vec4(col*env,1.);
}`
export function marble(type=0){let m=shader(vertex,fragment,{split:0,gild:-2,dark:0,red:1,light:1.47,eyes:0,unmask:1,side:-1,env:1,tear:0},{side:T.DoubleSide,defines:type===1?{BODY:1}:type===2?{BREAK:1}:{}});return m}
export const queenGeo=meshData(body)
export function bodyMesh(parent,mat=marble(1)){let o=mesh(parent,queenGeo,mat);o.rotation.y=PI;return o}
export function aureole(g,r=1){
 const root=group(g);root.scale.setScalar(r)
 let geo=new T.BufferGeometry(),pos=[],cols=[]
 function tri(a,b,c,l){pos.push(...a,...b,...c);for(const e of [l,l,1.38*l])cols.push(e,.566*e,.19*e)}
 const point=(a,h,z)=>[cos(a)*h,sin(a)*h,z]
 for(let i=0;i<360;i++){
  let angle=i/360*TAU,A=1+between(.12,.33)+(i%15===0?.44:i%5===0?.22:0)
  let w=i%15===0?.024:i%5===0?.008:.0024
  let l=between(.12,.97),P=point(angle,A,-.12)
  tri(point(angle-w,.83,0),point(angle,.86,.025),P,l*.61);tri(point(angle+w,.83,0),point(angle,.86,.025),P,l)
 }
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('color',new T.Float32BufferAttribute(cols,3))
 mesh(root,geo,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}))
 for(let [x,w] of [[.77,.003],[.81,.009],[.84,.002],[1.,.005],[1.05,.0013],[1.28,.0015]])hoop(root,x,w,solid(1.32,.67,.18))
 let gem=new T.OctahedronGeometry(1),gm=solid(2.9,1.68,.43)
 for(let i=0;i<24;i++){let a=i*TAU/24;let m=mesh(root,gem,gm);m.scale.set(.021,.052,.032);m.position.set(.91*cos(a),.91*sin(a),.035);m.rotation.z=a-PI/2}
 return root
}
export const portrait=group(scene)
const pivot=group(portrait),marbleMesh=mesh(pivot,meshData(head),marble(0)),broken=mesh(pivot,meshData(head,shards),marble(2))
for(let o of [marbleMesh,broken]){o.rotation.x=PI;o.frustumCulled=false}
const halo=aureole(portrait,.605)
halo.position.set(0,.045,-.18)
const dial=orrery(halo)
const iris=v(-.052,.452,.461)
const bg=shader(uvVert,glsl+`
varying vec2 st;uniform float warm,pale,blood;
void main(){
 vec2 p=(st-.5)*vec2(.5625,1.);
 float n=fbm(p*4.+vec2(time*.07,-time*.12));
 float f=fbm(p*6.+n*2.6+time*.06);float radial=atan(p.x,p.y);
 float ray=pow(noise(vec2(radial*50.+time*.8,1.)),3.);
 float t=(.3+f*2.)*(.8+.24*ray);
 vec3 col=mix(vec3(.21,.002,.011),vec3(.29,.109,.022),warm)*pow(f*1.72,4.)*t;
 col+=mix(vec3(.53,.043,.044),vec3(.61,.294,.048),warm)*exp(-5.*length(p))*t;
 col+=vec3(.17,.12,.13)*max(0.,n-.39);
 vec3 back=mix(col*.18,vec3(.53+f*.61),pale);
 float redDisk=ss(.226,.223,length(p-vec2(0.,.023)));
 back=mix(back,vec3(.544,.002,.009),redDisk*blood);
 gl_FragColor=vec4(back,1.);
}`,{warm:0,pale:0,blood:0})
port(portrait,bg)
const scarf=mesh(pivot,new T.PlaneGeometry(3.8,.166,424,26),shader(glsl+silkVert,glsl+silkFrag,{fly:0},{side:T.DoubleSide}))
const dusts=dust(portrait,1900,1.58,1.67,1.22,color(1.63,.78,.31))
export function face({t,rot=0,pitch=0,tilt=0,dist=2.78,dx=0,dy=0,zoom=0,warm=0,pale=0,tear=1,fly=1,split=0,shine=1,gild=-2,side=-1,light=1.23,ink=0,showHalo=1,fx}){
 portrait.visible=true
 pivot.rotation.set(pitch,rot-.205,tilt+.089,'ZXY')
 let center=v(.064,.333,.142).applyQuaternion(pivot.quaternion)
 pivot.position.copy(center).multiplyScalar(-1)
 halo.visible=showHalo>0
 dial.rotation.z=-.081*t-.093*sin(3.7*t)
 halo.rotation.set(.065*cos(t*2.),rot*.44,t*.081+.36*s(.61,.926,t)-.12*s(.926,1.24,t)+.066*s(1.3,1.62,t))
 halo.scale.setScalar(.603*showHalo)
 halo.position.set(-.047*sin(rot),.107,-.21)
 set(bg,{warm,pale,blood:s(.083,.24,split)})
 const pick=split>0?broken:marbleMesh;marbleMesh.visible=split===0;broken.visible=split>0
 set(pick.material,{split,eyes:shine,unmask:fly,gild,tear,light,dark:ink,red:1-warm,side})
 scarf.visible=fly<1;set(scarf.material,{fly})
 dusts.visible=zoom<.74&&pale<.8
 dusts.rotation.z=t*.06
 let pt=iris.clone().applyQuaternion(pivot.quaternion).add(pivot.position)
 cam.position.set(mix(dx,pt.x,zoom),mix(dy,pt.y,zoom),dist+pt.z*zoom)
 cam.rotation.set(0,0,0)
 if(fx){fx.bloom=.093;fx.expo=.998;fx.grain=.026;fx.chrom=.55;fx.cent.set(.49-.1*zoom,.54)}
 if(t>1.49 && t<2.15){
  const rel=pt.clone().sub(cam.position)
  const focal=.5/(Math.tan(cam.fov*PI/360)*Math.max(.08,-rel.z))
  return {x:rel.x*focal,y:rel.y*focal,scale:focal*.02175/3.32}
 }
}
