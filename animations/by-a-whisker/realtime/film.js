import * as T from 'three'
const vertexShader=`
varying vec3 wp,wn;
void main(){
mat4 m=modelMatrix*instanceMatrix;
wp=(m*vec4(position,1.)).xyz;
wn=normalize(transpose(inverse(mat3(m)))*normal);
gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`
const frag=`
varying vec3 wp,wn;
uniform vec3 albedo;
uniform float emiss,metal,rough,road,actor,mirror,frame;
uniform vec2 res;
uniform vec3 A,B,K;
uniform sampler2D refl;
float rand(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise(vec2 p){vec2 f=fract(p),i=floor(p);f=f*f*(3.-2.*f);return mix(mix(rand(i),rand(i+vec2(1,0)),f.x),mix(rand(i+vec2(0,1)),rand(i+1.),f.x),f.y);}
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float shade(vec2 q,vec2 dims){q/=dims;return exp(-dot(q,q));}
vec3 car(vec3 P,vec3 O){
vec2 q=P.xy-O.xy;
float sh=shade(q,vec2(.84,1.31))*.92+.6*shade(q+vec2(0,.89),vec2(.17,.29))+.31*shade(vec2(abs(q.x)-.65,q.y-.81),vec2(.184,.26));
return vec3(1.,.724,.328)*shade(q+vec2(0.,2.13),vec2(.63,1.21))*.32-vec3(min(.975,sh));
}
vec3 light(vec3 N,vec3 V,vec3 L,vec3 col,float p){
 float len=length(L);L/=len;
 float df=sat(dot(N,L)*.82+.18);
 float high=pow(sat(dot(N,normalize(V+L))),p);
 return (albedo*df*(1.-metal*.49)+mix(vec3(.2),albedo,metal)*high*(1.+metal))*col;
}
void main(){
vec3 E=cameraPosition-wp;float depth=length(E);
vec3 N=normalize(wn),V=E/depth;
vec3 R=reflect(-V,N);float edge=pow(1.-sat(dot(N,V)),3.);
vec2 st=vec2(wp.x+wp.y*.36,wp.z+wp.y);
float grain=rand(st*438.)-.5;
vec3 tint=vec3(.025,.075,.152);
vec3 color;
if(road>.5){
 vec2 q=wp.xy;
 float f=noise(q*3.5)+noise(q*10.)*.34+grain*.15;
 vec2 uv=gl_FragCoord.xy/res;
 uv+=vec2(.009,.076)*vec2(noise(q*25.)-.5,f-.72);
 vec3 reflections=texture2D(refl,uv).rgb;
 float shadecat=shade(q-K.xy,vec2(.338,.457));
 vec3 c1=car(wp,A),c2=car(wp,B);
 vec3 lit=max(vec3(.015),vec3(1.)+c1+c2-.93*shadecat);
 color=vec3(.044,.066,.1)*(.42+f*.75)+reflections*(.069+.47*edge+.13*sat(1.5-f*1.65));
 color+=max(vec3(0.),c1+c2)*.95;
 color*=lit*(.95+.22*grain);
} else {
 float p=5.+114.*pow(1.-rough,2.);
 vec3 base=vec3(.044,.076,.148)+sat(N.z*.68+.36)*vec3(.131,.211,.287);
 float z=wp.z;
 float ar=actor;
 color=albedo*base;
 color+=light(N,V,vec3(-.63,-.53,1.),vec3(.56,.77,1.07),p)*(.23+.41*ar);
 color+=light(N,V,vec3(1.,.6,.49),vec3(.121,.33,.57),p);
 vec3 co=abs(wp.y-A.y)+abs(wp.x-A.x)<abs(wp.y-B.y)+abs(wp.x-B.x)?A:B;
 if(ar>.5){
  vec3 d=wp-co;
  float driver=step(1.11,z)*step(z,1.95)*step(-.476,d.y)*step(d.y,.37);
  vec3 key=mix(vec3(-1.4,-2.4,2.2),vec3(-.33,-.548,1.76)-d,driver);
  color+=light(N,V,key,vec3(1.88,1.064,.626),p);
  color+=light(N,V,vec3(.89,-.6,.35),vec3(.154,.246,.409),p);
  color+=light(N,V,vec3(-1.,1.,.61),vec3(1.33,.43,.13),p);
  color+=edge*mix(vec3(.097,.42,.69),vec3(1.,.48,.15),sat(-N.x))*.78;
  color*=.28+.72*smoothstep(0.,.43,z);
 } else {
  float lamps=1.-abs(fract((wp.y-1.)/5.25)*2.-1.);
  vec3 ll=vec3(sign(wp.x)*2.8-wp.x,(.5-fract((wp.y-1.)/5.25))*5.25,3.51-z);
  color+=light(N,V,ll,vec3(2.31,1.161,.48)*lamps,p)/(1.+.12*dot(ll,ll));
  color*=(.55+.21*grain+.45*noise(st*4.))*(.63+.37*smoothstep(0.,1.,z));
 }
 color+=metal*mix(vec3(.043,.06,.091),albedo,.06);
 color+=metal*vec3(.77,.81,1.)*pow(1.-abs(R.z),27.)*(.4+.5*sin(wp.y*.6+wp.x*2.6));
 float sheen=pow(max(0.,1.-abs(R.z-.48)),28.);
 color+=vec3(1.,.65,.32)*sheen*(1.-rough)*metal;
 color+=vec3(.2,.6,1.)*pow(max(0.,1.-abs(R.x-.22)),48.)*metal*.47;
 if(actor>.5){
  vec3 local=wp-co;
  float cabin=step(1.11,wp.z)*step(local.y,.5)*step(-.48,local.y);
  color*=1.-cabin*(.23+.39*smoothstep(1.67,1.94,wp.z));
  if(wp.y<.97 && wp.z<1.15){
    vec3 kit=wp-K;
    color*=1.-.6*exp(-13.*dot(kit.xy,kit.xy))*(1.-smoothstep(.28,.49,wp.z));
  }
 } else color*=.79;
 color+=albedo*emiss*1.25;
 color*=1.+.115*grain;
}
if(road<.5){
  vec3 q=wp-K;
  if(actor<.5)color*=1.-.94*shade(q.xy,vec2(.267,.396))*(1.-smoothstep(.012,.15,wp.z));
  if(wp.z>.04&&wp.z<1.95){
   vec3 dA=wp-A-vec3(0,-1.195,.876),dB=wp-B-vec3(0,-1.195,.876);
   color+=vec3(1.,.65,.26)*.051/(.032+min(dot(dA,dA),dot(dB,dB)));
  }
 }
color=mix(color,tint,1.-exp(-max(0.,depth-3.)*.034));
gl_FragColor=vec4(color,actor);
}`
const post=`
varying vec2 uv0;
uniform sampler2D frameTex,zTex;
uniform float focus,lens,ap;uniform mat4 flow;
uniform vec2 res;
float depth(vec2 p){return .045*170./(170.-texture2D(zTex,p).r*169.955);}
float coc(float z){return clamp(lens*lens/(ap*36.*1000.)*(1.-focus/z)/(focus-lens*.001),-.025,.026);}
vec3 get(vec2 uv){return texture2D(frameTex,uv).rgb;}
void main(){
vec2 unit=vec2(1.,res.x/res.y);
float z=depth(uv0);float c=coc(z);
vec4 center=texture2D(frameTex,uv0);
vec4 move=flow*vec4(uv0*2.-1.,texture2D(zTex,uv0).r*2.-1.,1.);
vec2 vel=clamp((move.xy/move.w-(uv0*2.-1.))*.5,vec2(-.18),vec2(.18))*(1.-center.a);
vec3 sum=center.rgb;float w=1.;
float phi=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283;vec2 dir=vec2(cos(phi),sin(phi));
vec3 occ=vec3(0.);
float ao=0.;
for(int i=0;i<44;i++){
 dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
 float dis=sqrt((float(i)+.31)/44.);
 vec2 off=dir*unit*dis;
 vec2 q=uv0+off*max(abs(c),.86/res.x)+vel*(fract(float(i)*.4386)-.5)*.56;
 float d=depth(q);
 float blend=1.-smoothstep(.018,.115,(z-d)/max(.35,z));
 vec3 s=textureLod(frameTex,q,max(0.,log2(abs(c)*res.x*.19+.85))).rgb;
 float f=blend*(1.+min(1.7,dot(s,vec3(.25))));
 sum+=s*f;w+=f;
 float v=depth(uv0+off*.032);
 float g=z-v;
 ao+=smoothstep(.002,.019,g/z)*(1.-smoothstep(.04,.164,g/z));
}
vec3 col=sum/w;
if(z>168.)col*=mix(vec3(1.62,1.32,1.18),vec3(.26,.38,.6),smoothstep(.42,1.,uv0.y));
col*=1.-min(.53,ao*.034);
vec3 bloom=vec3(0.);
for(float j=2.;j<=6.;j+=1.){
 vec3 haze=textureLod(frameTex,uv0,j).rgb;
 bloom+=max(haze-vec3(.42),vec3(0.))*.036;
}
col+=bloom;
col*=.884-.917*dot(uv0-.5,uv0-.5);
col=pow(max(col,vec3(0.)),vec3(1.083,1.078,1.05));
col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14);
gl_FragColor=vec4(pow(max(vec3(0.),col),vec3(.454545)),1.);
}`
window.init=async ([W,wide])=>{
 const H=wide?W*9/16:W*16/9;
 const [data,bin,ab]=await Promise.all(['layout.json','scene.bin','animation.bin'].map(async f=>{const r=await fetch(f);return f.endsWith('json')?r.json():r.arrayBuffer()}))
 const {spec,parts,n,camera}=data,anim=new Float32Array(ab)
 let engine=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 engine.setSize(W,H);engine.setClearColor(0x2f6392,1)
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(45,W/H,.045,170)
 const target=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,samples:2,depthTexture:new T.DepthTexture(W,H)})
 const ref=new T.WebGLRenderTarget(Math.floor(W*.48),Math.floor(H*.48),{type:T.HalfFloatType})
 const u=value=>({value})
 const shared={A:u(new T.Vector3()),B:u(new T.Vector3()),K:u(new T.Vector3()),res:u(new T.Vector2(W,H)),frame:u(0),refl:u(null),mirror:u(0)}
 let sets=new Map(),road
 for(let [i,id,M] of parts){
  let v=sets.get(i)
  if(!v){v=[];sets.set(i,v)}
  v.push([id,new T.Matrix4().fromArray(M)])
 }
 const draws=[]
 for(let [i,list] of sets){
  let [offset,count,base,metal,rough,emiss,name]=spec[i]
  let buffer=new T.InterleavedBuffer(new Float32Array(bin,offset,6*count),6)
  let geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.InterleavedBufferAttribute(buffer,3,0))
  geo.setAttribute('normal',new T.InterleavedBufferAttribute(buffer,3,3))
  geo.computeBoundingSphere()
  let mat=new T.ShaderMaterial({vertexShader,fragmentShader:frag,side:T.DoubleSide,uniforms:{...shared,albedo:u(new T.Vector3(...base)),emiss:u(emiss),metal:u(metal),rough:u(rough),actor:u(list[0][0]<0?0:1),road:u(name=='Bitumen'?1:0)}})
  let obj=new T.InstancedMesh(geo,mat,list.length)
  obj.frustumCulled=false;scene.add(obj)
  if(name==='Bitumen')road=obj
  draws.push({obj,list,sphere:geo.boundingSphere,count})
 }
 const postScene=new T.Scene(),postCam=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const U={flow:u(new T.Matrix4()),res:shared.res,frameTex:u(target.texture),zTex:u(target.depthTexture),focus:u(1),lens:u(36),ap:u(2)}
 postScene.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:'varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:post,uniforms:U})))
 let bones=Array.from({length:n},()=>new T.Matrix4()),m=new T.Matrix4(),sp=new T.Sphere()
 const fr=new T.Frustum(),f2=new T.Frustum(),proj=new T.Matrix4(),cm=new T.Matrix4(),flip=new T.Matrix4().makeScale(1,1,-1)
 cam.matrixAutoUpdate=false
 function use(M,F){
  cam.matrix.copy(M);cam.updateMatrixWorld(true);F.setFromProjectionMatrix(proj.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
 }
 window.paint=(f,q=.95)=>{
  let [lens,focus,ap]=camera[f-1];U.focus.value=focus;U.lens.value=lens;U.ap.value=ap;
  bones.forEach((b,i)=>b.fromArray(anim,((f-1)*n+i)*16))
  shared.A.value.setFromMatrixPosition(bones[4]);shared.B.value.setFromMatrixPosition(bones[17]);shared.K.value.setFromMatrixPosition(bones[27])
  const spread=wide?[1.79,2.06,2.06,1.74,1.71,1.87,1.98,2.59,1.85,1.97,1.78,1.88,1.84,2.31][data.shots.filter(x=>x<=f).length-1]:1
  cam.fov=360/Math.PI*Math.atan(18*spread*H/W/lens);
  if(wide)U.ap.value*=1.54;if(wide&&f>=329)cam.setViewOffset(W,H,-.161*W,0,W,H)
  else if(wide&&f>=28&&f<76)cam.setViewOffset(W,H,f<52?-.113*W:.113*W,-.055*H,W,H)
  else cam.clearViewOffset()
  cam.updateProjectionMatrix()
  use(bones[0],fr);cm.multiplyMatrices(flip,bones[0]);use(cm,f2)
  for(let {obj,list,sphere,count} of draws){
   let j=0
   for(let [id,M] of list){
    if(id>=37&&(f<308||bones[id].elements[14]>=3.59))continue
    let x=id<0?M:m.multiplyMatrices(bones[id],M)
    sp.copy(sphere).applyMatrix4(x)
    if(!fr.intersectsSphere(sp)&&!f2.intersectsSphere(sp))continue
    if(sp.center.distanceTo(shared.A.value)>42+sp.radius&&count>12000)continue
    obj.setMatrixAt(j++,x)
   }
   obj.count=j;obj.visible=j>0;obj.instanceMatrix.needsUpdate=true
  }
  road.visible=false;shared.refl.value=null;engine.setRenderTarget(ref);engine.render(scene,cam)
  road.visible=true;shared.refl.value=ref.texture;use(bones[0],fr)
  engine.setRenderTarget(target);engine.render(scene,cam)
  let nxt=(f==384||data.shots.includes(f+1))?f-2:f
  let neighbor=new T.Matrix4().fromArray(anim,nxt*n*16).invert()
  U.flow.value.copy(cam.projectionMatrix).multiply(neighbor).multiply(bones[0]).multiply(cam.projectionMatrixInverse)
  engine.setRenderTarget(null);engine.render(postScene,postCam)
  return engine.domElement.toDataURL('image/jpeg',q).split(',')[1]
 }
}
