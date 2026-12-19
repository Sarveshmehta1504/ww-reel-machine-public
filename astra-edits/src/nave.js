import { edit } from '../edit.js'
import {T,W,H,PI,TAU,sin,cos,pow,abs,min,max,sqrt,exp,v,color,clamp,mix,ramp,s,ease,rand,between,group,mesh,shader,set,glsl,uvVert,port,sparkle,solid,dust,hoop,pill,paper,sheet,cam,scene} from './core.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {debris} from './cosmos.js'
import {angel} from './wings.js'
const nave=group(scene)
const bg=shader(uvVert,glsl+`varying vec2 st;uniform float sun,ash;
void main(){
 vec2 p=(st-.5)*vec2(.5625,1.);
 float g=fbm(p*4.+vec2(.04,-.35)*time);
 float v=fbm(p*7.2+g*1.77+time*.2);
 float ray=pow(noise(vec2(atan(p.y,p.x)*14.,time)),3.);
 float q=pow(v*1.77,2.)*.72+.36+ray*.32;
 vec3 col=mix(vec3(.037,.001,.006),vec3(.54,.002,.018),sun)*q+vec3(.3,.005,.01)*bell(length(p),.34);
 gl_FragColor=vec4(mix(col,vec3(.669,.663,.616)*(.944+.34*g),ash),1.);
}`,{sun:0,ash:0})
port(nave,bg)
function churchMat(type=0){
 return shader(`
 varying vec3 p,n,q;
 void main(){vec4 w=modelMatrix*vec4(position,1.);q=w.xyz;vec4 mv=viewMatrix*w;n=normalize(normalMatrix*normal);p=mv.xyz;gl_Position=projectionMatrix*mv;}`,glsl+`
 varying vec3 p,n,q;uniform float type,white,ash,fall;
 void main(){
  vec3 N=normalize(n),V=normalize(-p);
  float light=sat(dot(N,normalize(vec3(-p.x,2.6,-2.1))));
  vec3 r=reflect(-V,N);
  float gloss=pow(sat(dot(r,normalize(vec3(-.7*sign(p.x),.26,-.39)))),14.);
  float strip=bell(abs(r.y)-.64,.067)*.42;
  float key=pow(1.-sat(abs(dot(N,V))),2.7);
  float grain=tex3(q*11.8)+.4*tex3(q*126.);
  float lit=(.053+.73*light*light+gloss*1.6+key*.78+strip)*(.72+grain*.39);
  float depth=length(p);
  vec3 red=mix(vec3(.78,.021,.042),vec3(.54,.48,.45),white);
  vec3 metal=vec3(.16,.147,.18)*lit+red*(.19*lit+gloss*.6+key*.14);
  vec3 c=.434*metal;
  if(type>.5)c=vec3(.6,.26,.076)*lit*lit+vec3(.038,.012,.004);
  if(type>1.5)c=mix(vec3(1.37,.066,.014),vec3(.93,.55,.19),white);
  if(type>2.5)c=vec3(.017,.008,.013)*lit+vec3(.005,.002,.003);
  c+=vec3(.12,.006,.01)*pow(sat(1.-abs(p.x)*.09),3.)*ss(3.,31.,depth)*(1.-white);
  c=mix(c,vec3(.63,.68,.72)*(.84+.36*grain),ash*(.01+.78*ss(3.,20.,depth)));
  gl_FragColor=vec4(c,1.);
 }`,{type,white:0,ash:0,fall:0},{side:T.DoubleSide})
}
const mats=[0,1,2,3].map(churchMat)
function assembler(){
 let parts=[[],[],[],[]]
 function put(t,geo,x,y,z,rz=0,ry=0,rx=0){
  if(rx)geo.rotateX(rx);if(ry)geo.rotateY(ry);if(rz)geo.rotateZ(rz)
  geo.translate(x,y,z);if(!geo.index)geo=geo.toNonIndexed();parts[t].push(geo)
 }
 function block(t,x,y,z,w,h,d){put(t,new T.BoxGeometry(w,h,d),x,y,z)}
 function rod(t,x,y,z,r,h,r2=r,n=10){put(t,new T.CylinderGeometry(r,r2,h,n),x,y,z)}
 function pipe(t,pts,r,sub=25){put(t,new T.TubeGeometry(new T.CatmullRomCurve3(pts),sub,r,7,false),0,0,0)}
 function build(group){parts.forEach((list,i)=>{if(list.length)mesh(group,mergeGeometries(list),mats[i])})}
 return {put,block,rod,pipe,build}
}
const arch=assembler(),{rod,block,put,pipe}=arch
for(let sign of [1,-1]){
 const x=sign*2.62
 block(3,sign*3.34,3.9,0,.28,8.9,2.94)
 block(0,sign*3.09,.295,0,.52,.59,2.94)
 for(let [y,r,h] of [[.05,.483,.1],[.16,.46,.12],[.29,.425,.11],[.41,.35,.12],[.56,.31,.18],[4.27,.34,.14],[4.43,.38,.19],[4.57,.425,.09],[4.68,.45,.1]]){
  rod(0,x,y,0,r,h,r*.94,12);rod(1,x,y+.5*h,0,r*1.04,.019,r*1.06,12)
 }
 rod(0,x,2.42,0,.21,3.94,.232,18)
 for(let j=0;j<12;j++){
  const a=j*TAU/12,xx=x+.23*cos(a),z=.23*sin(a)
  rod(0,xx,2.42,z,.065,3.94,.072)
  rod(1,xx,4.18,z,.1,.23,.043)
  rod(0,xx,4.4,z,.079,.32,.123)
  if(j%3===0)rod(1,xx,2.38,z,.077,.026)
 }
 for(let j=0;j<5;j++){
  let dx=.095*j
  const curve=[v(sign*(2.43+dx),4.61,0),v(sign*(2.31+dx),5.73,0),v(sign*(1.63+dx*.84),6.78,0),v(0,7.78+dx,0)]
  pipe(j===2?1:0,curve,j===2?.026:.081)
 }
 for(let e of [-1,1])pipe(0,[v(x,4.68,.12*e),v(x*.84,5.8,.65*e),v(x*.61,6.76,1.14*e),v(0,7.78,e*1.46)],.062)
 for(let z of [-.75,-.25,.25,.75]){
  block(0,sign*3.03,2.42,z,.18,3.65,.067)
  block(2,sign*3.05,2.86,z+.087,.09,2.54,.019)
  block(1,sign*3.01,3.02,z+.15,.13,2.41,.038)
 }
 for(let h of [1.68,3.068]){
  let xx=sign*2.22
  rod(1,xx,h-.15,0,.1,.22,.035);rod(2,xx,h+.087,0,.062,.24,.081);rod(1,xx,h+.253,0,.012,.099,.12)
  block(1,x,h-.25,0,.83,.06,.09)
 }
}
block(3,0,7.94,0,6.74,.26,2.97)
const section=group(null);arch.build(section)
const corridor=group(nave),hall=group(corridor)
for(let i=0;i<13;i++){let o=section.clone();hall.add(o);o.position.z=i*2.92+.36}
const rose=group(hall)
const roseMap=paper(2048,2048,(ctx,w,h)=>{
 ctx.translate(1024,1024);ctx.fillStyle='#130306';ctx.beginPath();ctx.arc(0,0,1023,0,TAU);ctx.fill()
 function arc(r,l,c){ctx.strokeStyle=c;ctx.lineWidth=l;ctx.beginPath();ctx.arc(0,0,r,0,TAU);ctx.stroke()}
 for(let i=0;i<6200;i++){
  let a=TAU*rand(),r=1000*sqrt(rand())
  ctx.fillStyle=['#590417','#951328','#fb2333','#ff725b','#ffd289','#b11722','#cd2336'][floorRand(7)]
  ctx.fillRect(r*cos(a),r*sin(a),between(7,22),between(12,23))
 }
 function floorRand(n){return Math.floor(rand()*n)}
 for(let r of [102,162,353,405,726,812,955,999]){arc(r,24,'#190411');arc(r+6,3.6,'#ffce93')}
 for(let i=0;i<16;i++){
  ctx.rotate(TAU/16)
  for(let [y,rx,ry] of [[572,98,161],[899,60,62],[258,43,92]]){
   ctx.beginPath();ctx.ellipse(0,y,rx,ry,0,0,TAU);ctx.lineWidth=18;ctx.strokeStyle='#250711';ctx.stroke()
   ctx.lineWidth=4;ctx.strokeStyle='#f1c8a1';ctx.stroke()
   ctx.fillStyle='#ffe1b0';ctx.beginPath();ctx.moveTo(0,y-ry*.82);ctx.lineTo(rx*.16,y-8);ctx.lineTo(rx*.64,y);ctx.lineTo(rx*.14,y+9);ctx.lineTo(0,y+ry*.84);ctx.lineTo(-rx*.15,y+9);ctx.lineTo(-rx*.62,y);ctx.lineTo(-rx*.15,y-9);ctx.closePath();ctx.fill()
  }
  ctx.fillStyle='#21030b';ctx.fillRect(-13,102,26,288);ctx.fillRect(-9,744,18,73)
 }
 for(let i=0;i<72;i++){ctx.rotate(TAU/72);ctx.fillStyle=i%3?'#ff754e':'#ffe4ca';ctx.fillRect(-7,746,14,43)}
 ctx.beginPath();ctx.arc(0,0,91,0,TAU);ctx.fillStyle='#fff2cf';ctx.fill()
})
const windowPane=sheet(rose,roseMap,4.35,4.35);windowPane.material.color.setRGB(2.27,1.23,1.12);windowPane.material.alphaTest=.47;windowPane.material.transparent=false
for(let i=0;i<10;i++)hoop(rose,2.125+i*.037,.026,mats[i%4===0?1:0]).position.z=.031*i
for(let i=0;i<16;i++){
 let r=group(rose);r.rotation.z=i*TAU/16
 const c=mesh(r,new T.CylinderGeometry(.015,.033,.79,8),mats[0]);c.position.set(0,1.22,.067)
 let l=mesh(r,new T.TorusGeometry(.276,.026,6,64),mats[1]);l.position.set(0,1.225,.11);l.scale.set(.72,1.14,1)
}
rose.position.set(0,3.794,.03)
const far=mesh(hall,new T.PlaneGeometry(7,9),mats[3]);far.position.set(0,4.,-.2)
const god=sparkle(rose,color(1.94,.143,.086));god.scale.set(3.1,2.8,1);god.position.z=.21
const door=group(hall)
for(let sign of [-1,1]){let side=mesh(door,new T.PlaneGeometry(2.4,10),mats[3]);side.position.set(sign*3.03,4,-.25)}
let topWall=mesh(door,new T.PlaneGeometry(7,3.83),mats[3]);topWall.position.set(0,8.13,-.24)
const well=mesh(door,new T.PlaneGeometry(4.53,8.33),solid(1.88,1.78,1.72));well.position.set(0,3.11,-3.31)
const gates=[]
for(let side of [-1,1]){
 let g=group(door);g.position.set(1.88*side,0,.06)
 let G=assembler()
 G.block(3,-side*.94,3.12,0,1.89,6.26,.13)
 for(let q of [.036,.106,.16,.27]){
  for(let b of [-1,1]){
   G.block(q===.16?1:0,-side*.94+b*(.941-q),3.12,.1,.038,6.25-2*q,.11)
   G.block(q===.106?1:0,-side*.94,3.12+b*(3.11-q),.11,1.87-q*2,.047,.103)
  }
 }
 for(let i=0;i<14;i++){G.rod(i%2?0:1,-side*(.38+i*.086),3.08,.086,.021,5.52)}
 for(let i=0;i<3;i++)G.put(1,new T.TorusGeometry(.33+i*.025,.012,7,44),-.94*side,3.05,.204)
 G.build(g);gates.push({g,side})
}
const shade=angel(door);shade.actor.position.set(0,2.92,-.84);shade.actor.scale.setScalar(1.23);shade.wings.visible=true;set(shade.mat,{spread:.253});shade.spark.visible=false;shade.veil.visible=false;shade.halo.visible=false
set(shade.body.material,{env:.095})
const reflection=hall.clone();reflection.scale.y=-1;corridor.add(reflection)
const floorMat=shader(`varying vec3 q;void main(){q=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,glsl+`
varying vec3 q;
void main(){
 vec2 p=q.xy;float n=fbm(p*vec2(2.,9.));float a=abs(p.x);
 vec2 d=abs(fract(q.xy*.63)-.5);
 float seam=ss(.009,0.,.5-max(d.x,d.y));
 float trim=bell(a-1.42,.015)+bell(a-1.56,.028)+.19*bell(a-1.6,.008);
 vec3 c=vec3(.021,.005,.013)*(.32+n)+vec3(.155,.061,.017)*trim;
 float shine=pow(sat(1.-a*.52),3.)*.41;
 gl_FragColor=vec4(c,sat(.82-.11*n+.18*seam+.18*trim-.18*shine));
}`,{},{transparent:true,depthWrite:false,side:T.DoubleSide})
const ground=mesh(corridor,new T.PlaneGeometry(7.6,44),floorMat);ground.rotation.x=-PI/2;ground.position.z=17.2;ground.renderOrder=7
const flying=angel(nave);flying.wings.visible=false
const wallText=sheet(nave,paper(2048,720,(c,w,h)=>{c.fillStyle='#fff2de';c.textAlign='center';c.font='624px Didot, serif';c.fillText(edit.name,w/2,594,2000)}),4.19,1.473);wallText.renderOrder=3
const flakes=debris(nave,277),motes=dust(nave,5800,3.4,5.2,7,color(2.2,.42,.13))
let slits=group(nave)
for(let i=0;i<67;i++){
 let q=mesh(slits,new T.BoxGeometry(.003,.82+rand()*1.79,.004),solid(.25,.22,.23))
 q.position.set(between(-3.3,3.3),between(-5,5),between(-2,1.1))
}
function reflect(){
 let it=0;const list=[]
 hall.traverse(o=>list.push(o))
 reflection.traverse(o=>{const a=list[it++];o.visible=a.visible;o.position.copy(a.position);o.quaternion.copy(a.quaternion);if(o!==reflection)o.scale.copy(a.scale)})
}
export function cathedral(t,fx){
 nave.visible=true
 let fall=t<10,ash=fall?1-s(8.41,8.46,t):0,gate=t>=14.01
 set(bg,{sun:fall?1:0,ash})
 mats.forEach(m=>set(m,{white:fall?ash:gate?.93:.04,ash,fall:fall?1:0}))
 door.visible=gate;rose.visible=!fall&&!gate;far.visible=!fall&&!gate
 flying.actor.visible=fall;wallText.visible=fall&&!ash
 reflection.visible=!fall;ground.visible=!fall;slits.visible=false;flakes.visible=fall
 if(fall){
  let u=t-7.4,hit=s(8.31,8.55,t),attack=s(9.04,9.89,t)
  corridor.position.set(-.01,-3.78,-14+(t-7.4)*3.5)
  corridor.rotation.set(0,0,.061*cos(t*4.1))
  const travel=s(7.41,8.45,t),bank=s(7.87,8.12,t)
  const yaw=.279-.31*travel-.16*bank+.222*hit+.174*s(8.73,9.42,t)-.35*attack
  const range=4.89+1.58*s(7.4,7.87,t)-1.25*hit-2.84*attack
  cam.position.set(sin(yaw)*range,.86-1.49*travel+.51*hit-.28*s(8.86,9.21,t)+.73*attack,cos(yaw)*range)
  cam.lookAt(0,.09+.57*attack,0);cam.rotateZ(-.26+.56*s(7.4,8.43,t)-.37*hit+.24*attack)
  let A=flying.actor
  A.position.set(.19*sin(t*4.),.183*sin(3.18*u),0)
  A.rotation.set(-.22+.37*cos(u*2.87),.87-1.48*s(7.58,9.13,t)+.75*attack,-1.47+1.038*s(7.4,8.43,t)+.18*hit+.42*attack,'ZXY')
  flying.trails.rotation.set(.02,0,-.14-.37*cos(u*3.1))
  flying.halo.visible=ash<.23;flying.halo.rotation.z=t*1.36
  set(flying.body.material,{env:.52-.29*ash,dark:.954,red:1.-ash})
  wallText.position.set(-2.34*sin(yaw),1.339-.16*hit,-2.34);wallText.scale.setScalar(.547+.092*attack)
  wallText.material.opacity=1-s(8.977,9.284,t)
  set(flakes.material,{dark:.76});flakes.rotation.z=u*.48;flakes.position.set(0,.27*sin(u*3.8),.09)
  flakes.scale.set(2.16,2.49,.96);slits.position.y=(u*5.1)%3.4-1.7;motes.position.z=0
  fx.zoom=.24*(1-s(7.4,7.62,t))+.089*exp(-(((t-8.44)/.09)**2))+.12*s(9.62,9.87,t)
  fx.spin=.186*(1-s(7.4,7.66,t))-.09*exp(-(((t-8.44)/.08)**2));fx.bloom=.086;fx.edge=1.12;fx.mono=ash*.88;fx.solar=t>=8.43&&t<8.47?.69:0
 }else{
  corridor.position.set(0,0,0);corridor.rotation.set(0,0,0)
  let u=(t-12.67)/1.34
  // Pass the columns in three accelerations with the rose window held on center.
  const drive=.354*u+.236*s(-.015,.3,u)+.195*s(.325,.57,u)+.215*s(.7,1.016,u)
  let z=gate?18.16-3.78*s(14.02,15.27,t):mix(34.9,2.72,drive)
  let shut=s(14.36,15.27,t)
  gates.forEach(({g,side})=>g.rotation.y=side*(1.27*(1-shut)))
  shade.actor.rotation.z=.14-.38*cos((t-14)*4.);shade.actor.rotation.y=-.76+1.36*s(14,15.26,t)
  shade.actor.position.y=2.61+.47*sin((t-14)*2.82)
  reflect()
  const side=.99*cos(PI*1.97*u+.41)*(1.-s(.64,1,u))
  cam.position.set(gate?.59*cos((t-14.)*3.06):side,gate?1.31+.82*shut:1.37+1.88*drive-.37*sin(2*PI*u),z)
  cam.lookAt(0,gate?2.41:3.76,0)
  cam.rotateZ(gate?.074*sin((t-14.)*4.8):.81*(1-s(12.67,13.112,t))-.187*sin(u*5.87)-.57*s(13.79,14,t))
  motes.position.z=z-5
  fx.zoom=gate?.091*(1-s(14.02,14.25,t))+.086*s(15.12,15.43,t):.093-.072*sin(PI*u)+.209*s(13.81,14.01,t)
  fx.spin=gate?0:.36*(1-s(12.67,12.99,t))+.144*s(13.85,14.01,t)
  fx.bloom=gate?.152:.167;fx.flash=1.43*exp(-(((t-14.01)/.069)**2));fx.flare=gate?0:2.27*s(13.75,14.04,t)
  fx.expo=gate?1.07*(1-.99*s(15.21,15.43,t)):1.11
 }
}
