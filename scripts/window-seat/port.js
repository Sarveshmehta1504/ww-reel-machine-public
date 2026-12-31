import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
const {sin,cos,PI,abs,pow,max,min}=Math
const tau=2*PI,V=(...p)=>new T.Vector3(...p)
const sat=x=>min(1,max(0,x))
const ease=x=>(x=sat(x),x*x*(3-2*x))
let seed=691
const rnd=()=>((seed=Math.imul(seed,16807)>>>0)/4294967296)
const mat=(color,roughness=.4,metalness=.1,more={})=>new T.MeshStandardMaterial({color,roughness,metalness,...more})
const add=(g,o,x=0,y=0,z=0)=>{g.add(o);o.position.set(x,y,z);return o}
function mesh(g,geo,m,...p){
 let o=add(g,new T.Mesh(geo,m),...p);o.receiveShadow=true;o.castShadow=!m.transparent;return o
}
function curve(g,p,r,m){
 return mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(p.map(q=>V(...q))),max(8,p.length*2),r,6,false),m)
}
const tint=mat(0x192f42,.53,.3),seal=mat(0x101b29,.67),rim=mat(0x91a8b9,.29,.69),trim=mat(0xe7e1d4,.51,.03)
function contour(rx,ry,f=1){
 const p=[],sq=k=>Math.sign(k)*abs(k)**.76
 for(let i=0;i<100;i++){
  let a=tau*i/100;p.push(new T.Vector2(rx*sq(cos(a))*f,ry*sq(sin(a))*f))
 }
 return p
}
function extrusion(shape,h,b){
 return new T.ExtrudeGeometry(shape,{depth:h,curveSegments:36,bevelEnabled:b>0,bevelSegments:3,bevelSize:b,bevelThickness:b}).translate(0,0,-h/2)
}
function rimBand(g,rx,ry,w,z,h,m,b=.006){
 const s=new T.Shape(contour(rx,ry))
 s.holes.push(new T.Path(contour(rx-w,ry-w).reverse()))
 return mesh(g,extrusion(s,h,b),m,0,0,z)
}
function edge(g,rx,ry,z,w,m){
 const p=contour(rx,ry).map(a=>V(a.x,a.y,z))
 return mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(p,true),150,w,6,true),m)
}
function unit(g,rx,ry,idx){
 let root=add(g,new T.Group()),holes=idx===1
 const color=[0xd5effa,0x498cba,0x165687][idx],h=[.033,.034,.108][idx]
 const geo=new T.Shape(contour(rx,ry))
 if(holes){let circle=new T.Path();circle.absarc(0,-.78,.037,0,tau,true);geo.holes.push(circle)}
 const glass=mat(color,.09,.31,{transparent:true,opacity:.16+idx*.084,depthWrite:false,side:T.DoubleSide,envMapIntensity:1.5})
 let sheet=mesh(root,extrusion(geo,h,.003),glass)
 sheet.renderOrder=4-idx
 const band=mat([0xbfd7e2,0x497085,0x1d3543][idx],.21,.49)
 rimBand(root,rx+.067,ry+.067,.066,0,h+.018,band)
 edge(root,rx+.055,ry+.055,h/2+.01,.009,rim)
 edge(root,rx+.004,ry+.004,h/2+.002,.009,seal)
 // Narrow diagonal reflection strips integrated into the glass.
 const glint=new T.MeshBasicMaterial({color:0xe2faff,transparent:true,opacity:.2,depthWrite:false,side:T.DoubleSide})
 const sm=new T.Shape()
 sm.moveTo(-.75,.02);sm.lineTo(-.75,.18);sm.lineTo(.078,1.053);sm.lineTo(.22,1.02);sm.closePath()
 let sheen=mesh(root,new T.ShapeGeometry(sm),glint,0,0,h*.5+.004);sheen.renderOrder=6
 if(holes){
  let steel=mat(0x91c9e8,.13,.1,{transparent:true,opacity:.45,depthWrite:false})
  let bore=mesh(root,new T.CylinderGeometry(.037,.037,h*.75,56,1,true),steel,0,-.78,0)
  steel.side=T.DoubleSide;bore.rotation.x=PI/2
  for(let s of [-1,1])mesh(root,new T.TorusGeometry(.038,.0028,10,56),rim,0,-.78,s*h/2)
 }
 let led=new T.MeshBasicMaterial({color:0x56eeff,transparent:true,opacity:0,depthWrite:false})
 edge(root,rx+.026,ry+.026,h/2+.014,.014,led)
 return {root,glass,led,glint}
}
function cabin(p){
 let wall=new T.Shape([[-8,-7],[8,-7],[8,7],[-8,7]].map(q=>new T.Vector2(...q)))
 wall.holes.push(new T.Path(contour(1.025,1.345).reverse()))
 mesh(p,extrusion(wall,.18,.072),trim,0,0,.27)
 rimBand(p,1.032,1.352,.178,.19,.41,mat(0xd1cbbd,.57),.037)
 rimBand(p,.905,1.225,.087,.044,.21,mat(0x435263),.019)
 rimBand(p,.847,1.167,.04,-.08,.36,tint,.009)
 edge(p,1.035,1.359,.454,.008,rim)
 edge(p,.972,1.298,.414,.009,trim)
 edge(p,.837,1.156,.163,.012,seal)
 for(let s of [-1,1])mesh(p,new T.BoxGeometry(.014,10,.007),rim,s*1.82,0,.433)
 mesh(p,new RoundedBoxGeometry(.7,.14,.12,5,.043),trim,0,1.23,.45)
 mesh(p,new RoundedBoxGeometry(.43,.032,.03,4,.011),rim,0,1.235,.515)
 for(let j=0;j<=1;j++){
  const chair=add(p,new T.Group(),-2.45,-.48,1.75+j*2.8)
  for(let [w,h,d,c,y,z] of [[2,3,.45,0x102845,-.68,0],[1.91,1.24,.54,0x1d486b,.29,.08],[1.12,.75,.56,0xede7dd,.59,.12]]){
   mesh(chair,new RoundedBoxGeometry(w,h,d,5,.145),mat(c,.77,0),0,y,z)
  }
  chair.rotation.y=1.38
 }
 // The aircraft wing seen through the cabin aperture.
 let wing=add(p,new T.Group(),0,-3.4,-13)
 const plan=new T.Shape();plan.moveTo(-11,0);plan.lineTo(8,7);plan.lineTo(9.6,7);plan.lineTo(0,0)
 let face=mesh(wing,extrusion(plan,.17,.035),mat(0xd4dfed,.34,.32));face.rotation.x=-1.16
 for(let i=0;i<5;i++)curve(wing,[[-5+i*.61,.07,0],[3.2+i*.42,1.99,-4.5],[8.1+i*.3,2.86,-6.4]],.016,rim)
 const tip=mesh(wing,new RoundedBoxGeometry(1.64,2.4,.22,5,.08),mat(0xfe5826),9.31,3.83,-6.53);tip.rotation.z=-.43
}
function crack(parent){
 let g=add(parent,new T.Group()),m=new T.MeshBasicMaterial({color:0xffffff}),dark=mat(0x103146)
 const start=V(.15,.19,.068)
 for(let i=0;i<15;i++){
  let angle=tau*(i+.18*rnd())/15,l=.28+.49*rnd(),p=[start.clone()]
  for(let j=1;j<=8;j++){
   let a=angle+(rnd()-.5)*.22,u=l*j/8
   p.push(start.clone().add(V(cos(a)*u,sin(a)*u,0)))
  }
  p=p.filter(v=>abs(v.x)<.78&&abs(v.y)<1.06)
  if(p.length<2)continue
  curve(g,p.map(v=>v.toArray()),.005,dark)
  curve(g,p.map(v=>[v.x+.004,v.y+.003,v.z+.004]),.0045,m)
  let q=p[3];if(q)curve(g,[q.toArray(),[q.x+.043,q.y+.077,q.z],[q.x+.09,q.y+.091,q.z]],.003,m)
 }
 g.children.forEach(c=>c.geometry.translate(-.15,-.19,0));g.position.set(.15,.19,0)
 return g
}
export function port(scene){
 const shell=add(scene,new T.Group()),assembly=add(scene,new T.Group())
 cabin(shell)
 const layers=[0,1,2].map(i=>unit(assembly,.79,1.103,i))
 const broken=crack(layers[2].root)
 // The guard takes the abrasion. Small streaks remain only on this front face.
 const scratches=add(layers[0].root,new T.Group())
 const streak=new T.MeshBasicMaterial({color:0xc6f8ff,transparent:true,opacity:.7,depthWrite:false})
 for(let n=0;n<21;n++){
  let x=rnd()*.5-.19,y=rnd()*.24-.09,l=rnd()*.2+.04
  let line=curve(scratches,[[x,y,.03],[x+l*.45,y+l*.31,.03],[x+l,y+l*.62,.03]],.0013+rnd()*.001,streak);line.renderOrder=9
 }
 const finger=add(scene,new T.Group())
 let skin=mat(0xd48558,.61,0),nail=mat(0xebad88,.37,0)
 let pad=mesh(finger,new T.CapsuleGeometry(.131,.92,10,28),skin,.46,0,.145);pad.rotation.z=PI/2
 let tip=mesh(finger,new T.SphereGeometry(1,26,18),nail,.027,.0,.262)
 tip.scale.set(.124,.089,.024)
 for(let i of [0,1,2]){let wrinkle=mesh(finger,new T.TorusGeometry(.131,.0028,5,34),mat(0xb97047),.29+.018*i,0,.145);wrinkle.rotation.y=PI/2}
 finger.rotation.z=-.39
 
 const arrows=add(scene,new T.Group()),lit=new T.MeshBasicMaterial({color:0xffb027})
 for(let i=0;i<=0;i++)for(let j=-1;j<=1;j++){
   const base=add(arrows,new T.Group(),.32*i,.56*j,0)
   mesh(base,new T.CylinderGeometry(.026,.026,.54,14),lit,0,0,.413).rotation.x=PI/2
   mesh(base,new T.ConeGeometry(.095,.18,18),lit,0,0,.078).rotation.x=-PI/2
 }
 const drops=add(scene,new T.Group()),dot=new T.SphereGeometry(1,10,8)
 const dots=new T.InstancedMesh(dot,new T.MeshBasicMaterial({color:0x70fcff}),186)
 const o=new T.Object3D(),params=Array.from({length:186},()=>[rnd(),rnd(),rnd()])
 drops.add(dots);dots.frustumCulled=false
 return (t,external)=>{
 const inside=t<6.4||t>=27.6
 finger.visible=t>=10.4&&t<13.3
 let touch=ease((t-10.43)/.69),slide=ease((t-11.16)/1.04),retract=ease((t-12.36)/.69)
 finger.position.set(1.67-1.79*touch+.45*slide+1.18*retract,-.37+.29*touch+.28*slide-.19*retract,1.312+.36*(1-touch+retract))
 scratches.visible=t>=11.16&&t<13.3;scratches.scale.x=.005+slide
 shell.visible=inside&&!external;assembly.visible=!external
 const open=ease((t-6.4)/1.44)*(1-ease((t-26.84)/.76))
 const z=[.09+open*1.2,-.047,-.208-open*1.12]
 let take=ease((t-24.28)/.76)
 let split=t>=22.6&&t<27.6
 broken.visible=split&&t>=23.86
 broken.scale.setScalar(.001+ease((t-23.86)/.32))
 for(let i=0;i<3;i++){
  const item=layers[i];item.root.position.z=z[i]
  item.root.visible=i!==0||t<13.3||t>=27.6
  let on=i===0?ease((t-10.25)/.4)*(1-ease((t-12.73)/.5)):i===1?max(ease((t-13.3)/.6)*(1-ease((t-18.22)/.44)),take*(1-ease((t-26.88)/.6))):ease((t-18.45)/.53)*(1-take)
  item.led.opacity=on;item.led.color.set(i===2?0xffb323:0x68ffff)
  item.glass.opacity=(inside?.062:.17+i*.074)+on*.11;item.glint.opacity=inside?.069:.135
 }
 arrows.visible=t>=18.6&&t<27.25
 let k=ease((t-18.6)/.5)*(1-ease((t-26.55)/.57))
 arrows.scale.setScalar(.001+k);arrows.position.z=z[2]+.123+.05*sin(t*10)+take*(z[1]-z[2])
 arrows.visible=arrows.visible&&(t<22.6||t>=24.62)
 lit.color.set(take>.6?0x7ffaff:0xffb92b)
 drops.visible=t>=13.3&&t<18.6
 if(!drops.visible)return
 params.forEach(([a,b,c],i)=>{
 let q=(a+t*.49)%1,j=q*2-1
 const u=abs(j),dist=u**1.6,theta=b*tau+q*.41
 let x=cos(theta)*(.013+.57*dist)*c
 let y=-.78+sin(theta)*.013+ (sin(theta)*.16+.71*c)*dist
 let zz=z[1]-(j<0?j*1.13:j*1.07)
 o.position.set(x,y,zz);o.scale.setScalar(.002+.013*dist+.003*c);o.scale.z*=2.15;o.updateMatrix()
 dots.setMatrixAt(i,o.matrix)
 })
 dots.instanceMatrix.needsUpdate=true
 }
}
