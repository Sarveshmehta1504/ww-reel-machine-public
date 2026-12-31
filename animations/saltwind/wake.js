import * as T from 'three'
import {random,distance,line,turn,ground} from './desert.js'
const {sin,cos}=Math
// Sample previous tire positions so the wake remains behind on turns.
export function wake(scene){
 const r=random(1994),g=new T.PlaneGeometry(1,1),n=156
 const alpha=new T.InstancedBufferAttribute(new Float32Array(n),1)
 g.setAttribute('density',alpha)
 let puffs=new T.InstancedMesh(g,new T.ShaderMaterial({
 transparent:true,depthWrite:false,side:T.DoubleSide,
 vertexShader:`attribute float density;varying vec2 v; varying float op;
 void main(){v=uv;op=density;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}`,
 fragmentShader:`
 varying vec2 v;varying float op;
 float hash(vec2 a){vec3 p=fract(a.xyx*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
 float noise(vec2 p){vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);
 return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);}
 void main(){
 float f=noise(v*5.)*.48+noise(v*11.)*.26+noise(v*24.)*.15+noise(v*47.)*.08+noise(v*91.)*.03;
 float d=clamp(1.-length(v-.5)*2.+.74*(f-.5),0.,1.);
 gl_FragColor=vec4(mix(vec3(.23,.095,.032),vec3(1.27,.696,.308),f),op*d*d);
 }`
 }),n)
 puffs.frustumCulled=false;scene.add(puffs)
 let grit=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({color:0xe3ae72}),1400)
 grit.frustumCulled=false;scene.add(grit)
 let temp=new T.Object3D(),seeds=Array.from({length:n+grit.count},()=>Array.from({length:6},r))
 return (t,camera)=>{
 puffs.visible=grit.visible=!window.clearAir
 for(let i=0;i<seeds.length;i++){
 let [phase,lateral,high,size,twist,vel]=seeds[i],side=i%2?1:-1,cloud=i<n
 let life=cloud?2.25:.22+.43*vel,age=(t+phase*life)%life,k=age/life
 let s=distance(t-age)-1.51,theta=turn(s)
 let x=line(s)+side*.99*cos(theta),z=-s+side*.99*sin(theta)
 let y=ground(x,-z)+.06
 let spread=side*(lateral-.05)*age*(cloud?2.8:4.1)
 let push=age*(cloud?2:5)*vel
 temp.position.set(x+spread-push*sin(theta),y+(cloud?age*(.35+high*2.1):4.905*age*(life-age)*1.55),z+push*cos(theta))
 if(cloud){
 let w=(.84+age*6.05)*(.75+size*.72)
 temp.quaternion.copy(camera.quaternion);temp.rotateZ(twist*6+age*(lateral-.5))
 temp.scale.set(w,w,.8)
 alpha.setX(i,(.19+.20*size)*(1-k)**3.25*Math.min(1,age*18)*Math.min(1,temp.position.distanceTo(camera.position)*.31))
 temp.updateMatrix();puffs.setMatrixAt(i,temp.matrix)
 }else{
 let w=.002+.006*size**3
 temp.rotation.set(twist+age*6,theta,0)
 temp.scale.set(w,w,w*(2+2*high));temp.updateMatrix();grit.setMatrixAt(i-n,temp.matrix)
 }
 }
 alpha.needsUpdate=puffs.instanceMatrix.needsUpdate=grit.instanceMatrix.needsUpdate=true
 }
}
