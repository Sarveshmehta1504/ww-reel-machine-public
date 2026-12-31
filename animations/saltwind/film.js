import * as T from 'three'
import {truck} from './truck.js'
import {desert,distance,line,turn,ground,sun} from './desert.js'
import {wake} from './wake.js'
const {sin,cos}=Math,V=T.Vector3
const smooth=q=>q*q*(3-2*q)
window.init=async width=>{
 const renderer=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true})
 renderer.setSize(width,Math.round(width*16/9))
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(53,9/16,.09,830)
 const world=desert(scene,renderer),{car,body,wheels}=truck(scene),dust=wake(scene)
 const buffer=new T.WebGLRenderTarget(width,Math.round(width*16/9),{type:T.HalfFloatType,samples:width<=360?0:4})
 buffer.depthTexture=new T.DepthTexture(buffer.width,buffer.height)
 const screen=new T.Scene(),cam2=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const hubs=wheels.map(()=>new T.Vector3())
 const wheelMatrix=new T.Matrix4()
 const uniforms={hubs:{value:hubs},vp:{value:wheelMatrix},frame:{value:buffer.texture},depth:{value:buffer.depthTexture},inv:{value:new T.Matrix4()},prev:{value:new T.Matrix4()},truckPos:{value:car.position},heading:{value:new T.Vector2()},tick:{value:0},sunPt:{value:new T.Vector2()}}
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms,
 vertexShader:`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`varying vec2 st;uniform sampler2D frame,depth;
 uniform vec3 hubs[4];uniform mat4 inv,prev,vp;uniform vec3 truckPos;uniform vec2 heading,sunPt;uniform float tick;
 vec3 highlight(vec2 p){return max(texture2D(frame,p).rgb-1.2,0.);}
 void main(){
 float d=texture2D(depth,st).x;
 vec4 world=inv*vec4(vec3(st,d)*2.-1.,1.);world/=world.w;
 vec3 delta=world.xyz-truckPos;
 vec2 carLocal=mat2(heading.x,-heading.y,heading.y,heading.x)*delta.xz;
 vec4 past=prev*world;
 vec2 vel=(st-.5-.5*past.xy/past.w);
 if(abs(carLocal.x)<1.31 && abs(carLocal.y)<2.53 && delta.y>.09) vel*=.018;
 for(int i=0;i<4;i++){
 vec3 hub=hubs[i],arm=world.xyz-hub;
 if(dot(arm,arm)<.294 && delta.y>.055){
 vec3 ax=vec3(heading.x,0.,heading.y);
 vec4 lead=vp*vec4(world.xyz-.39*cross(ax,arm),1.);
 vel=(lead.xy/lead.w*.5+.5)-st;
 }
 }
 vel=clamp(vel,vec2(-.041),vec2(.041));
 vec3 c=texture2D(frame,st).rgb;
 if(length(vel)>.0004){
 float sum=1.;
 for(int i=0;i<12;i++){
 vec2 uv=st+vel*((float(i)+.5)/12.-.5);
 float w=1.-smoothstep(.0006,.003,abs(texture2D(depth,uv).r-d));
 c+=texture2D(frame,uv).rgb*w;sum+=w;
 }c/=sum;
 }
 vec3 glow=vec3(0.);
 for(int i=0;i<16;i++){
 float a=float(i)*2.4;glow+=highlight(st+vec2(cos(a),sin(a)*.5625)*(.001+float(i)*.00125));
 }
 c+=glow*.013;
 vec2 uv=(st-.5)*vec2(.5625,1.);
 float glare=length((st-sunPt)*vec2(.5625,1.));
 c+=vec3(.062,.026,.012)*exp(-glare*6.);
 c*=1.-.91*dot(uv,uv);
 c*=.765;
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 c=pow(clamp(c,0.,1.),vec3(.4545));
 c=mix(vec3(dot(c,vec3(.21,.72,.07))),c,1.025);
 c+=vec3(.018,.022,.041)*(1.-c);
 c+=.021*(fract(52.982*fract(dot(gl_FragCoord.xy+tick,vec2(.06711056,.00583715))))-.5);
 gl_FragColor=vec4(c,1.);
 }`
 })))
 function cameraRig(t,shot){
 let s=distance(t),a=turn(s),x=line(s),y=ground(x,s)
 function offset(l,h,b){return new V(x+l*cos(a)-b*sin(a),y+h,-s+l*sin(a)+b*cos(a))}
 let eye,aim,fov
 if(shot===0){
 let k=smooth(t/3.6)
 eye=offset(-3.67+2.38*k,1.48+2.16*k,8.73+1.61*k)
 aim=offset(.11,.99+.17*k,.22);fov=56-5*k
 }else if(shot===1){
 let k=smooth((t-3.6)/2.8)
 eye=offset(4.42-2.68*k,1.16+.64*k,-8.55-.51*k)
 aim=offset(0,1.04,-.44);fov=56-6*k
 }else{
 let k=(t-6.4)/3.6
 eye=offset(2.18-6.5*k,1.84+7.5*k*k,8.65+12*k*k)
 aim=offset(0,1.11,-.12-7*k*k);fov=57-9*k
 }
 eye.y=Math.max(eye.y,ground(eye.x,-eye.z)+.42)
 eye.y+=.032*sin(13*t)+.014*sin(32*t)
 camera.position.copy(eye);camera.fov=fov
 camera.lookAt(aim);camera.rotateZ(.012*sin(5*t)+.0035*sin(32*t))
 camera.updateProjectionMatrix();camera.updateMatrixWorld()
 }
 // Arc length along the centre line, with an inner/outer correction on bends.
 const arc=[0]
 for(let i=1;i<=2000;i++)arc.push(arc[i-1]+.1/cos(turn((i-.5)*.1)))
 window.paint=(t,preview=false)=>{
 const s=distance(t),a=turn(s),x=line(s),y=ground(x,s)
 car.position.set(x,y,-s);car.rotation.y=-a
 let pitch=0,bank=0,heave=0
 for(let {mount,roll,z,s:side} of wheels){
 const dx=side*.985,h=ground(x+dx*cos(a)-z*sin(a),s-dx*sin(a)-z*cos(a))-y
 mount.position.y=.475+h;mount.rotation.y=z<0?(turn(s)-turn(s+3.1))*.83:0
 const i=Math.floor(s*10)
 roll.rotation.x=-(arc[i]+(s-.1*i)/cos(a)-dx*(a-turn(0)))/.491
 heave+=h/4;pitch-=h*z/(4*1.51**2);bank+=h*side/(4*.985)
 }
 body.rotation.set(pitch*.9+.012*sin(18*t),0,bank*.85+(turn(s+1)-turn(s-1))*.89)
 body.position.y=heave+.018*sin(21*t)+.022*sin(11.4*t)
 let shot=t<3.6?0:t<6.4?1:2
 cameraRig(t-.012,shot);uniforms.prev.value.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
 cameraRig(t,shot);uniforms.inv.value.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse)
 uniforms.tick.value=t*30;uniforms.heading.value.set(cos(a),sin(a))
 let spot=camera.position.clone().addScaledVector(sun,80).project(camera)
 uniforms.sunPt.value.set(spot.z>1?9:spot.x*.5+.5,spot.y*.5+.5)
 wheelMatrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
 wheels.forEach(({mount},i)=>mount.getWorldPosition(hubs[i]))
 world(camera,car,a);dust(t,camera)
 renderer.setRenderTarget(buffer);renderer.render(scene,camera)
 renderer.setRenderTarget(null);renderer.render(screen,cam2)
 return preview?renderer.domElement:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1]
 }
}
