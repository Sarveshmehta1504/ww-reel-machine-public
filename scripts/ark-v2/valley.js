import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
export const v=(...a)=>new T.Vector3(...a)
const {sin,cos,abs,PI}=Math
let seed=87499
export const R=(a=0,b=1)=>a+(b-a)*((seed=Math.imul(16807,seed)>>>0)/4294967296)
const maps={}, parts={}
export async function load(){
 const l=new T.TextureLoader()
 await Promise.all(['road','field','cliff','hay'].flatMap(name=>['','N'].map(async n=>{
 const map=maps[name+n]=await l.loadAsync('maps/'+name+n+'.jpg')
 map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=8
 if(!n)map.colorSpace=T.SRGBColorSpace
 })))
 const pack=(await new GLTFLoader().loadAsync('maps/orchard.glb')).scene
 pack.updateMatrixWorld()
 pack.traverse(a=>{if(a.isMesh)parts[a.name]=a.geometry.clone().applyMatrix4(a.matrixWorld)})
}
const sack=new T.SphereGeometry(1,12,8)
const coords=sack.attributes.position
for(let i=0;i<coords.count;i++){
 const a=v().fromBufferAttribute(coords,i),b=t=>Math.sign(t)*Math.pow(Math.abs(t),.57)
 coords.setXYZ(i,b(a.x),b(a.y)*(1-.22*a.x*a.x),b(a.z))
}
sack.computeVertexNormals()
const block=new T.BoxGeometry(),stone=new T.DodecahedronGeometry(1,0),pole=new T.CylinderGeometry(1,1,1,10)
const mat=(color,props)=>new T.MeshStandardMaterial({color,...props})
const wall=mat(0xffffff,{vertexColors:true,side:T.DoubleSide})
const plain=mat(0xffffff)
export function batch(g){
 const entries=new Map(),o=new T.Object3D()
 function add(geo,x,y,z,w,h,d,c,ry=0,rz=0,rx=0,m=plain){
 let a=entries.get(geo)
 if(!a){a={m,list:[]};entries.set(geo,a)}
 o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.set(rx,ry,rz,'YXZ');o.updateMatrix()
 a.list.push([o.matrix.clone(),new T.Color(c)])
 }
 function line(a,b,width,c){let p=v(...a),q=v(...b),t=p.clone().lerp(q,.5),e=new T.Euler().setFromQuaternion(new T.Quaternion().setFromUnitVectors(v(0,1,0),p.sub(q).normalize()),'YXZ')
 add(pole,...t,width,v(...a).distanceTo(q),width,c,e.y,e.z,e.x)}
 function end(){for(let [geo,{list,m}] of entries){
 let i=new T.InstancedMesh(geo,m,list.length)
 list.forEach(([mx,c],j)=>{i.setMatrixAt(j,mx);i.setColorAt(j,c)})
 g.add(i);i.castShadow=i.receiveShadow=true
 }}
 return {add,box:(...a)=>add(block,...a),line,end}
}
export function patch(parent,name,color,u,n,f,scale,bump=1){
 const pos=[],uv=[],faces=[],tints=[]
 for(let j=0;j<=n;j++)for(let i=0;i<=u;i++){
 let k=pos.length/3,[x,y,z,s=x,t=z,tint=1]=f(i/u,j/n,i,j)
 pos.push(x,y,z);uv.push(s/scale,t/scale);tints.push(tint,tint,tint)
 if(j*i)faces.push(k-u-2,k-1,k,k-u-2,k,k-u-1)
 }
 const geo=new T.BufferGeometry()
 for(let [k,arr,size] of [['position',pos,3],['color',tints,3],['uv',uv,2]])geo.setAttribute(k,new T.Float32BufferAttribute(arr,size))
 geo.setIndex(faces);geo.computeVertexNormals()
 let a=new T.Mesh(geo,mat(color,{vertexColors:true,side:T.DoubleSide,map:maps[name],normalMap:maps[name+'N'],normalScale:new T.Vector2(bump,bump)}))
 a.receiveShadow=true;parent.add(a);return a
}
export function mist(){
 const c=document.createElement('canvas');c.width=c.height=128;let g=c.getContext('2d'),d=g.createRadialGradient(64,64,0,64,64,64)
 for(let [a,b] of [[0,1],[.38,.58],[1,0]])d.addColorStop(a,'rgba(255,255,255,'+b+')')
 g.fillStyle=d;g.fillRect(0,0,128,128)
 return new T.CanvasTexture(c)
}
export function shade(p,w,d,alpha=.8){
 const m=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({color:0x100b16,map:mist(),transparent:true,opacity:alpha,depthWrite:false}))
 m.rotation.x=-PI/2;m.position.y=.026;p.add(m);return m
}
function sky(g){
 let a=new T.Mesh(new T.SphereGeometry(235,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:`
 varying vec3 dir;
 void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`
 varying vec3 dir;
 float hash(vec2 p){return fract(sin(dot(p,vec2(89.31,35.27)))*32961.72);}
 float n(vec2 p){vec2 f=fract(p);f=f*f*(3.-2.*f);vec2 i=floor(p);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
 void main(){vec3 d=normalize(dir);vec2 p=d.xz/max(.04,d.y+.08)*1.5;
 float m=0.;float s=.55;for(int i=0;i<6;i++){m+=s*n(p);p=p*2.12+5.;s*=.51;}
 vec3 col=mix(vec3(1.,.81,.60),vec3(.06,.28,.66),smoothstep(0.,.47,d.y));
 col=mix(col,vec3(1.,.93,.8)*(.87+.18*m),smoothstep(.48,.71,m));
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`}))
 g.add(a)
}
function grass(g,studio){
 const pts=[],col=[]
 for(let i=0;i<23500;i++){
 let x=R(-40,40),z=R(-24,24)
 if(abs(z)<(studio?6:3.65)||(!studio&&abs(x)<7))continue
 if(i<2200){x=R(-18,-7);z=R(4,11)}
 let size=R(.12,.44),base=new T.Color([0xb4a54c,0xd2af57,0x8b8932,0xb9b05c,0x989043][i%5])
 for(let j=0;j<7;j++){
 let a=R(-PI,PI),w=size*.09,h=size*R(.45,1.4),px=x+R(-.14,.14),pz=z+R(-.14,.14)
 pts.push(px-w,0,pz,px+w,0,pz,px+h*.63*cos(a),h,pz+h*.65*sin(a))
 for(let k of [.35,.58,1.35])col.push(base.r*k,base.g*k,base.b*k)
 }}
 let geo=new T.BufferGeometry()
 for(let [k,arr] of [['position',pts],['color',col]])geo.setAttribute(k,new T.Float32BufferAttribute(arr,3))
 geo.computeVertexNormals()
 let m=new T.Mesh(geo,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}));m.receiveShadow=true;g.add(m)
}
export function valley(studio=false){
 const scene=new T.Scene(),{add,box,line,end}=batch(scene)
 const sun=new T.DirectionalLight(0xffe1ad,3.35),hemi=new T.HemisphereLight(0xfff7f3,0xb88762,1.52)
 scene.add(hemi,sun,sun.target);sun.castShadow=true
 sun.shadow.mapSize.setScalar(2048);sun.shadow.bias=-.00014;sun.shadow.normalBias=.025;sun.shadow.radius=2
 Object.assign(sun.shadow.camera,{left:-19,right:19,top:19,bottom:-19,near:1,far:100})
 scene.fog=new T.FogExp2(0xffe3c6,.012)
 sky(scene)
 function plant(key,x,z,s,a=R(-PI,PI),y=0){add(parts[key],x,y,z,s,s,s,0xffffff,a,0,0,wall)}
 for(let j=0;j<3;j++){
 let radius=73+j*35
 patch(scene,'field',[0xa5b079,0x889bd5,0x95a2d0][j],200,13,(u,w)=>{
 let a=u*PI*2,r=radius+37*w,h=15+6*j+sin(a*7+j)*6+cos(a*19+j)*1.5+sin(a*42)*.9
 return [r*cos(a),-3+w*h+R(-.44,.44),r*sin(a),u*radius*6,38*w]},30)
 }
 if(!studio){
 // The sloping approach and the far lip are separate; the floor is at -2.20 m.
 patch(scene,'cliff',0x7f6a63,32,148,(u,w)=>[16*u-8,-2.225+R(-.02,.02),w*162-81],6)
 for(let s of [-1,1]){
 function edge(z){return 6.68+Math.min(1,abs(z)*.15)*(.26*sin(3*z)+.1*sin(z*11))}
 const cut=patch(scene,'cliff',0xf1aa70,19,450,(u,w,i,j)=>{
 let z=w*160-80,x=edge(z)-(1-u)*(s<0?2.8:1.25)
 return [s*x,-2.23+u*2.23+(i>0&&i<19?R(-.082,.082):0),z,u*3,z,.17+u*.92+.14*sin(z*5+u)+.05*cos(z*11)]},4,1.4)
 cut.castShadow=true
 for(let [lo,hi,tex,size] of [[-80,-3.8,'hay',7],[-3.8,3.8,'road',13],[3.8,80,'hay',7]]){
 patch(scene,tex,tex=='road'?0xffe5be:0xcac061,23,tex=='road'?26:128,(u,w,i,j)=>{
 let z=lo+(hi-lo)*w,x=s*(edge(z)-.14+u*84),y=abs(z)>5?R(-.07,.047):0
 z+=Math.min(1,abs(z)/3.8)*(.33*sin(x*.8)+.22*sin(x*1.76)+.12*cos(x*3.41))
 return [x,y,z,x,z,.89+.09*sin(x*.47+z*.13)+.055*cos(z*2)]},size)
 }
 for(let j=-22;j<=22;j++){
 if(abs(j)<3)continue
 let z=j*1.92
 if(s>0){
 box(6.89,.53,z,.13,1.21,.11,0x68472d,0,R(-.12,.12))
 // Coiled wire and retaining piles along the far crest.
 for(let k=0;k<18;k++){
  const p=i=>[6.96+.32*cos(i*PI/3),.44+.32*sin(i*PI/3),z+1.92*i/18]
  line(p(k),p(k+1),.017,0x392821)
 }
 for(let h of [.36,.72,.94])line([6.85,h,z],[6.85,h,z+1.92],.012,0x34251f)
 }
 if(j%2===0){box(s*5.72,-1.09,z,.19,2.42,.2,0x79503b,0,s*.4)
 for(let k=0;k<8;k++)box(s*(5.35+.12*k),-2+.25*k,z+.95,.12,.21,3.82,k%2?0x785236:0x633e28,0,s*.35)}
 }
 // Stone riprap, displaced clods and stripped roots at the scar.
 for(let j=0;j<291;j++){
  let z=R(-23,23),h=R(.06,.34),shore=j%3===0
  let x=edge(z)-(shore?(s<0?2.79:1.33):R(-.36,.04))
  add(stone,s*x,shore?-1.98:-.027,z,h*1.1,h*.61,h*1.46,[0x8a5c37,0x64402f,0x9f6845,0x603e33][j%4],R(-3,3))
 }
 for(let j=0;j<75;j++){
  const z=R(-18,18),x=edge(z)
  line([s*x,0,z],[s*(x-R(.35,.79)),-.56,z+.24],.027,0x603524)
 }
 // Embossed tracks embedded along the dirt road
 for(let i=0;i<264;i++)for(let side of [-1,1]){
 let x=s*(6.88+i*.205),z=side*1.14+.038*sin(.38*x)+.109*sin(.23*x)
 box(x,.005,z,.155,.008,.59,[0x593b29,0x72482f,0x755039,0x60402a][i%4],R(-.08,.08))
 box(x+.079,.009,z,.027,.011,.62,0x9d7048)
 }
 for(let i=0;i<560;i++){
 let x=s*R(6.95,32),z=R(-22,22),r=R(.03,.29)*(abs(z)<3?.22:1)
 add(stone,x,0,z,r,r*.7,r*.92,[0x988065,0xab8359,0x695139,0xc9ac88][i%4],x)
 }
 for(let i=0;i<14;i++){
 let x=s*(10+i*4.6)
 plant('Cypress',x,-8.8+R(-.46,.46),R(.56,1.01))
 if(i>4)plant('Cypress',x,6,R(.77,1.2))
 if(i%3===1)plant('Olive',x,-13,R(1,1.4))
 }
 for(let k=0;k<14;k++)for(let i=0;i<22;i++){
 let x=s*(12+i*2.14),z=-20-k*2.6
 add(sack,x,R(.34,.56),z,1.18,R(.59,.92),.87,[0x495321,0x687634,0x6b702d,0x596023][(k+i)%4],R(-.12,.12))
 }
 }
 for(let i=0;i<13;i++)plant('Casa',R(-58,58),R(-68,-49),R(.67,1.15),R(-.8,.8))
 for(let j=0;j<8;j++){
 let x=-21-j*8,z=4.8
 box(x,3,z,.16,6,.17,0x5b402d);box(x,5.65,z,.12,.12,2,0x563925)
 for(let side of [-.85,.85])for(let i=0;i<10;i++){
 const p=u=>[x-u*8,5.83-.6*sin(u*PI),z+side]
 line(p(i/10),p((i+1)/10),.019,0x261916)}
 }
 // Sacks and supply boxes around the observers
 for(let i=0;i<23;i++)for(let j=0;j<2;j++){
 let a=(i+j*.42)/22*PI,x=-11+3.22*cos(a),z=6+sin(a)*1.84
 add(sack,x,.088+.198*j,z,.286,.132,.257,[0xa38c5b,0xb79e6f,0x938255][i%3],a-PI/2,R(-.11,.11))
 if(j)line([x-.08,.315,z+.227],[x+.13,.31,z+.21],.011,0x806942)
 }
 for(let [x,z] of [[-9.33,5.64],[-12.49,5.7],[-9,4.9],[-13,5.8]]){
 box(x,.315,z,.92,.63,.72,0x886138)
 for(let j of [-1,1]){
  for(let i=0;i<4;i++)box(x,.14+.133*i,z+j*.372,.88,.018,.018,0x42281d)
  box(x,.382,z+j*.383,.391,.124,.015,0xdbc69b)
  for(let i=0;i<7;i++)box(x-.139+i*.046,.38,z+j*.398,.017,.072,.01,0x57392c)
 }
 for(let i=0;i<5;i++)box(x,.633,z-.284+i*.143,.893,.02,.016,0x54321f)
 for(let j of [-.32,.32])box(x+j,.32,z,.075,.69,.77,0x443527)
 for(let k=0;k<4;k++)box(x,.13+k*.13,z+.372,.85,.022,.015,0x51311e)
 }
 // Brass cartridge bundles in open ammunition boxes.
 for(let [x,z] of [[-9.3,5.65],[-12.44,5.7]]){
  box(x,.78,z,.56,.242,.37,0x625835)
  for(let i=0;i<5;i++)for(let j of [-.068,.068]){
   const px=x-.198+i*.099
   line([px,.87,z+j],[px,1.157,z+j],.044,0xb69846)
   line([px,1.15,z+j],[px,1.262,z+j],.032,0x4b442f)
  }
 }
 plant('Olive',-15.1,6.52,1.2)
 }else{
 patch(scene,'road',0xeab797,14,12,(u,w)=>[u*134-67,0,w*134-67],10)
 for(let i=-3;i<=3;i++)plant('Casa',i*12,-10+R(-1,1),1,0)
 for(let x of [-10,-6.1,6.1,10,16]){
 plant('Olive',x,-4.9,1.1);plant('Cypress',x+1,-5.6,1.25)
 }
 for(let i=0;i<108;i++)box(i*.45-24,.025,-4,.428,.086,.33,0xa98868)
 for(let x of [-6.25,5.12]){
 line([x,0,-2.9],[x,4,-2.9],.075,0x302a29)
 box(x,4.25,-2.9,.33,.52,.33,0xffdd91)
 box(x,4.56,-2.9,.47,.11,.47,0x30282a)
 }
 }
 grass(scene,studio);end()
 return {scene,sun,hemi}
}
