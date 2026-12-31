import * as T from 'three'
import {jet} from './jet.js'
import {sky} from './sky.js'
import {port} from './port.js'
import {passenger} from './passenger.js'
import words from './captions.json'
const V=(...a)=>new T.Vector3(...a)
const {sin,cos,abs,PI}=Math
const sat=x=>Math.min(1,Math.max(0,x)),lerp=(a,b,k)=>a+(b-a)*k
function ease(t,a,b){let u=sat((t-a)/(b-a));return u*u*(3-2*u)}
let scene,cam,r,out,g,sun,fill,edge,airframe,traveler,animate,clouds,skybox,studio,tmp,gradient
window.init=async W=>{
 document.fonts.add(await new FontFace('Title','url(maps/inter-800.woff2)').load())
 r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 r.setSize(W,Math.round(W*16/9));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
 scene=new T.Scene();cam=new T.PerspectiveCamera(42,9/16,.008,450)
 out=document.createElement('canvas');out.width=W;out.height=r.domElement.height;g=out.getContext('2d',{alpha:false});g.scale(W/1080,out.height/1920)
 gradient=g.createRadialGradient(540,817,290,540,922,1210)
 gradient.addColorStop(0,'#03172500');gradient.addColorStop(.7,'#0711251c');gradient.addColorStop(1,'#03041287')
 clouds=sky(scene);skybox=scene.children[0]
 const studioGeo=new T.SphereGeometry(89,30,24)
 studio=new T.Mesh(studioGeo,new T.ShaderMaterial({side:T.BackSide,vertexShader:`varying vec3 v;void main(){v=(modelViewMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*vec4(v,1.);}`,fragmentShader:`
 varying vec3 v;
 void main(){
  vec3 d=normalize(v);
  float key=exp(-8.*length(d.xy-vec2(.12,.07)));
  vec3 c=mix(vec3(.004,.012,.035),vec3(.021,.133,.227),smoothstep(-.3,.37,d.y));
  c+=vec3(.035,.16,.18)*key;
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
 }`}))
 scene.add(studio)
 sun=new T.DirectionalLight(0xffeed9,3.06);sun.castShadow=true;sun.shadow.mapSize.setScalar(2048)
 sun.shadow.bias=-.00017;sun.shadow.normalBias=.007
 fill=new T.HemisphereLight(0xe6f7ff,0xa5adc9,1.31)
 edge=new T.DirectionalLight(0x63dfff,2.14);edge.position.set(-2,4,-4)
 scene.add(sun,fill,edge)
 animate=port(scene);airframe=jet();traveler=passenger();scene.add(airframe,traveler)
}
function camera(p,at,fov,bank=0){
 cam.position.copy(p);cam.lookAt(at);cam.rotateZ(bank);cam.fov=fov
 cam.updateProjectionMatrix();cam.updateMatrixWorld()
}
function move(t){
 const jetShot=t>=4.4&&t<6.4||t>=29.55
 const human=t>=3&&t<4.4||t>=27.6&&t<29.55
 const diagram=t>=6.4&&t<27.6
 const warm=t>=27.6
 traveler.visible=human;airframe.visible=jetShot;skybox.visible=!diagram;studio.visible=diagram
 animate(t,jetShot)
 let size=jetShot?24:4
 Object.assign(sun.shadow.camera,{left:-size,right:size,top:size,bottom:-size,near:.12,far:jetShot?150:40})
 sun.shadow.camera.updateProjectionMatrix()
 sun.position.copy(jetShot?V(31,39,23):human?V(4,4,1.2):V(4.5,6,5.6))
 sun.color.set(warm?0xffcd8e:0xffedd2);sun.intensity=jetShot?3.6:human?2.1:2.92
 edge.color.set(warm?0xffae58:0x79dfff);edge.intensity=human?2.6:diagram?2.3:1.31
 fill.intensity=diagram?.73:1.3;scene.environmentIntensity=diagram?.81:.56
 if(t<3){
  let u=ease(t,.62,3.07),w=ease(t,0,1.5)
  camera(V(-.08+.17*w+.33*u,-.77+.84*u,.37+4.64*u),V(0,-.78+.58*u,-.045),42+5*u,.12*(1-u))
 }else if(human){
  let u=warm?ease(t,27.6,29.55):ease(t,3,4.4)
  traveler.position.set(-1.58+.12*u,-.04,1.36-.14*u)
  traveler.rotation.y=warm?1.85-.49*u:1.42+.38*u
  traveler.userData.pose(t,warm?'happy':'worried')
  camera(V(2.65-.42*u,.21-.11*u,3.68-.34*u),V(-1.23-.14*u,-.16,1.15),42-3*u,-.043+.052*u)
 }else if(jetShot){
  let u=warm?ease(t,29.55,32):ease(t,4.4,6.4)
  airframe.userData.pose(t)
  airframe.rotation.set(.13*sin(t*2),warm?-.19*u:.07*u,warm?.108:.034)
  if(!warm){
   const k=1-(1-u)**2.4
   camera(V(10.95+57*k,.4+29*k,3.55+40*k),V(10.95-10.68*k,.38-.38*k,1.92-1.92*k),48-.2*k,.07-.28*k)
  }else{
   const a=.67+.61*u
   camera(V(cos(a)*(93-34*u),13+5*u,sin(a)*(93-34*u)),V(1+1.28*u,0,0),49,-.27+.4*u)
  }
 }else if(t<10.4){
  let u=ease(t,6.4,10.43),ang=.23+1.3*ease(t,6.39,8.94)-.22*u
  camera(V((8.38+u)*sin(ang),1.37+.31*u,(8.38+u)*cos(ang)),V(0,-.08,0),47,-.11+.31*u)
 }else if(t<13.3){
  let u=ease(t,10.4,13.3)
  camera(V(-2.63+1.16*u,1.14-.75*u,5.87-1.37*u),V(0,.06,1.23),43,.08-.14*u)
 }else if(t<18.6){
  let u=ease(t,13.3,15.7),w=ease(t,15.95,18.6),a=.46+.73*u+.16*w,d=3.77-3.07*u+3.86*w
  camera(V(d*sin(a),-.36-.32*u+.89*w,d*cos(a)),V(0,-.78+.51*w,-.047-.4*w),43,-.12+.22*u-.18*w)
 }else if(t<22.6){
  let u=ease(t,18.6,22.6)
  camera(V(6.44+.21*u,1.57-.86*u,2.27-2.51*u),V(0,0,-.69),43,-.14+.28*u)
 }else{
  let u=ease(t,22.6,24.14),w=ease(t,24.27,26.87),e=ease(t,26.9,27.6)
  if(t<24.62)camera(V(3.48-1.87*u,.68+.36*u,-5.71+1.8*u),V(0,.085,-1.32),45,.1+.026*sin(t*89)*Math.exp(-12*abs(t-23.91)))
  else camera(V(7.32-1.05*w,.88-.63*w,.4+1.74*w+2.25*e),V(0,.035,-.58+.5*e),45,-.115+.21*w)
 }
 clouds(cam,t,warm?.86:.14)
}
function text(str,x,y,size,color='#fff',stroke=9){
 g.save();g.font=size+'px Title';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=stroke;g.fillStyle=color
 g.shadowBlur=12*out.width/1080;g.shadowOffsetY=7*out.width/1080;g.shadowColor='#03101e';g.strokeStyle='#091725';g.strokeText(str,x,y,936)
 g.shadowBlur=0;g.shadowOffsetY=0;g.fillText(str,x,y,936);g.restore()
}
function diagramTime(t){return t>10.39&&t<27.6}
function focus(t){
 let p=V(0,-.78,-.047).project(cam)
 let x=(1+p.x)*540,y=(1-p.y)*960
 let r0=65+179*(1-ease(t,.2,1.55))+6*sin(t*6)
 g.save();g.globalAlpha=ease(t,.55,.85)*(1-ease(t,1.96,2.79))
 g.beginPath();g.arc(x,y,r0,0,PI*2);g.strokeStyle='#ffb52a';g.lineWidth=9;g.shadowBlur=10;g.shadowColor='#461b03';g.stroke()
 g.restore()
}
window.paint=(t,preview=false)=>{
 move(t);r.render(scene,cam)
 g.drawImage(r.domElement,0,0,1080,1920)
 g.fillStyle=gradient;g.fillRect(0,0,1080,1920)
 if(t<3)focus(t)
 if(t>7.48&&t<10.4){
  let u=ease(t,7.48,7.9)
  g.save();g.globalAlpha=u;text('3 LAYERS',540,453+55*(1-u),110,'#ffba36');g.restore()
 }
 if(t>=11.1&&t<13.3||t>=18.92&&t<22.6||t>=24.63&&t<27.49){
  const [title,t0,t1]=t<13.3?['SCRATCH GUARD',11.1,13.3]:t<22.6?['OUTER PANE',18.92,22.6]:['BACKUP PANE',24.63,27.49]
  let k=ease(t,t0,t0+.25)*(1-ease(t,t1-.25,t1))
  g.save();g.globalAlpha=k;text(title,540,(t<13.3?265:382)+(1-k)*28,76,t<18||t>=24.63?'#83fdff':'#ffbc33',7);g.restore()
 }
 let cue=words.find(a=>t>=a[0]&&t<a[1])
 if(cue&&!window.hideCaptions){
  let k=sat((t-cue[0])/.145)
  text(cue[2],540,(diagramTime(t)?1462:1382)+9*(1-k),73+4*sin(PI*k),/bleed hole|take over|pressure difference|30,000/.test(cue[2])?'#ffc449':'white')
 }
 if(preview)return out
 return out.toDataURL('image/jpeg',.942).split(',')[1]
}
