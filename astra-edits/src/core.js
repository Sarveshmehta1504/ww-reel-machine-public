import { edit } from '../edit.js'
import {lens} from './motion.js'
import * as T from 'three'
export {T}
export const W=innerWidth,H=innerHeight,asp=W/H, PI=Math.PI, TAU=PI*2, {sin,cos,pow,sqrt,abs,min,max,floor,exp}=Math
export const clamp=(x,a=0,b=1)=>min(max(x,a),b),mix=(a,b,t)=>a+(b-a)*t, ramp=(a,b,x)=>clamp((x-a)/(b-a)),s=(a,b,x)=>{let v=ramp(a,b,x);return v*v*(3-2*v)}, smooth=x=>s(0,1,x),ease=u=>1-pow(1-clamp(u),3),v=(...a)=>new T.Vector3(...a),color=(r,g,b)=>new T.Color(r,g,b)
let seed=8746
export const rand=()=>((seed=Math.imul(16807,seed)>>>0)/4294967296),between=(a,b)=>mix(a,b,rand())
export const group=(parent)=>{const g=new T.Group();parent?.add(g);return g},mesh=(parent,g,m)=>{const o=new T.Mesh(g,m);parent.add(o);return o}
export const gl= new T.WebGLRenderer({antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
gl.setSize(W,H)
document.body.innerHTML=''
document.body.append(gl.domElement)
export const scene=new T.Scene(),cam=new T.PerspectiveCamera(40,asp,.008,110)
export const U=o=>Object.fromEntries(Object.entries(o).map(([key,value])=>[key,{value}]))
export const time={value:0},uvVert='varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}'
export const shader=(vertexShader,fragmentShader,vals={},params={})=>new T.ShaderMaterial({vertexShader,fragmentShader,uniforms:{...U(vals),time},...params})
export const set=(o,props)=>{for(let a in props)o.uniforms[a].value=props[a]}
export const glsl=`
#define PI 3.14159265
#define TAU 6.2831853
#define sat(a) clamp(a,0.,1.)
#define ss(a,b,c) smoothstep(a,b,c)
uniform float time;
float sq(float x){return x*x;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float h1(float p){p=fract(p*.1031);p*=p+33.33; p*=p+p;return fract(p);}
float h2(vec2 p){vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
float fbm(vec2 p){float f=0.,a=.5;for(int i=0;i<6;i++){f+=a*noise(p);p=rot(1.132)*p*2.12+2.7;a*=.5;}return f;}
float tex3(vec3 p){return noise(p.xy+vec2(7.6,.5)*p.z)*.55+noise(p.yz-vec2(.4,2.)*p.x)*.45;}
float glow(float d,float r){return r/(abs(d)+r);}
float bell(float d,float width){return exp(-abs(d)/width);}
vec3 hot(float e){return e*vec3(1.,.018,.031)+vec3(.5,.46,.35)*pow(max(e-1.,0.),1.15);}
vec3 gold(float e){return vec3(1.,.51,.118)*e+vec3(.45,.6,.71)*max(0.,e-1.3);}
`
export const plane=new T.PlaneGeometry(2,2)
const front=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,2)
const post=mesh(front,plane,null);post.frustumCulled=false
const target=(w,h,depth=false)=>new T.WebGLRenderTarget(Math.ceil(w),Math.ceil(h),{depthBuffer:depth,type:T.HalfFloatType,format:T.RGBAFormat,samples:0})
const ratio=W>=1650?1.24:W>=900?1.52:1.17,base=target(W*ratio,H*ratio,true)
const bucket=target(base.width,base.height,true)
const shutter=shader(uvVert, 'varying vec2 st;uniform sampler2D src;uniform float weight; void main(){gl_FragColor=vec4(weight*texture2D(src,st).rgb,1.);}',{src:bucket.texture,weight:.28},{blending:T.AdditiveBlending,transparent:true,depthTest:false,depthWrite:false})
const overscan={value:1}
const blur=shader(uvVert,`
 varying vec2 st;uniform sampler2D tex;uniform vec2 px;uniform float thresh;
 void main(){
  vec3 col=texture2D(tex,st).rgb*.25;
  col+=.125*(texture2D(tex,st+px*vec2(-.55,0.)).rgb+texture2D(tex,st+px*vec2(.55,0.)).rgb+texture2D(tex,st+px*vec2(0.,.55)).rgb+texture2D(tex,st-px*vec2(0.,.55)).rgb);
  col+=.0625*(texture2D(tex,st+px).rgb+texture2D(tex,st-px).rgb+texture2D(tex,st+px*vec2(1.,-1.)).rgb+texture2D(tex,st-px*vec2(1.,-1.)).rgb);
  if(thresh>0.)col*=smoothstep(.29,1.07,max(max(col.r,col.b),col.g));
  gl_FragColor=vec4(min(col,vec3(9.)),1.);
 }`,{tex:null,px:new T.Vector2(),thresh:1})
const bl=Array.from({length:6},(_,i)=>target(W/2**(i+1),H/2**(i+1)))
const final=shader(uvVert,glsl+`
uniform sampler2D tex,b0,b1,b2,b3,b4,b5;
uniform float lower,flash,flare,zoom,spin,bloom,grain,expo,edge,chrom,mono,solar,skew;
uniform vec2 cent;
uniform vec4 lA,lB,lC;
uniform float warp,os,jolt,portraitFocus,accent;
vec2 transformLens(vec2 p,vec4 state){
 vec2 q=(p-state.yz)*vec2(.5625,1.);
 q=rot(-state.w)*q*state.x;
 q*=1.+(.018-1.87*warp)*dot(q,q)*3.8;
 return .5+q*vec2(1.7777778,1.)/os;
}
vec2 protect(vec2 uv){return 1.-abs(mod(uv,2.)-1.);}
varying vec2 st;
vec3 aces(vec3 x){return sat((x*(2.51*x+0.03))/(x*(2.43*x+.59)+.14));}
void main(){
 vec2 d=st-cent;
 vec2 p=st-.5;
 vec2 uv=transformLens(p,lC);
 float z=dot(p,p);
 vec2 k=d*vec2(.5625,1.);
 vec2 trail=transformLens(p,lB)-transformLens(p,lA);
 trail+=(k*zoom+vec2(k.y,-k.x)*spin)*vec2(1.77778,1.)/os;
 float track=1.-portraitFocus*(.70-.31*smoothstep(.12,.61,length(k)));
 trail*=track;
 float gn=h2(gl_FragCoord.xy+fract(time*.319)*34.);
 vec2 rgb=(chrom+3.*jolt+25.*warp)*(.00028+.003*z)*p/os;
 vec3 c=vec3(0);
 float blurSize=length(trail);
 if(blurSize>.00125){
  vec2 curve=transformLens(p,lA)+transformLens(p,lB)-2.*uv;
  for(int i=0;i<26;i++){
   float t=(float(i)+gn)/26.-.5;
   vec2 a=protect(uv+trail*t+2.*curve*track*track*t*t);
   vec3 v=texture2D(tex,a).rgb;
   c+=v*vec3(1.-.846*t,1.,1.+.846*t);
  }
  c/=26.;
 }else{
  c=vec3(texture2D(tex,protect(uv+rgb)).r,texture2D(tex,protect(uv)).g,texture2D(tex,protect(uv-rgb)).b);
 }
 uv=protect(uv);
 vec3 gl=texture2D(b0,uv).rgb*.25+texture2D(b1,uv).rgb*.34+texture2D(b2,uv).rgb*.46+texture2D(b3,uv).rgb*.54+texture2D(b4,uv).rgb*.51+texture2D(b5,uv).rgb*.43;
 c+=gl*(bloom+.043*jolt)*vec3(1.,.76,.69);
 c+=flare*vec3(1.65,1.09,.73)*exp(-7.*length(k));
 c*=expo*(1.+.21*jolt)*max(.13,1.-edge*(z*.85+z*z*2.3));
 c*=1.-lower*.84*ss(.52,.29,st.y)*ss(.026,.16,st.y);
 c+=flash*(.29+.7*exp(-2.*length(k)))*vec3(1.,.86,.8);
 c=pow(aces(max(vec3(0),c)),vec3(.465));
 if(mono>0.)c=mix(c,vec3(dot(c,vec3(.24,.68,.08))),mono);
 if(abs(solar)>.01){
  float l=dot(c,vec3(.32,.56,.12));
  vec3 ink=mix(vec3(.018,.005,.012),vec3(.98,.97,.935),ss(.39,.53,l));
  if(solar>0.)ink=1.-ink;
  ink=mix(ink,vec3(.85,.012,.085),ss(.28,.67,c.r-max(c.g,c.b)));
  c=mix(c,ink,abs(solar));
 }
 if(abs(accent)>.001){
   // Grade the saturated red highlights. Preserve silver, gold and the sky.
   vec3 ramp=clamp(abs(mod(vec3(accent)+vec3(0.,4.,2.),6.)-3.)-1.,0.,1.);
   float delta=max(c.r-max(c.g,c.b),0.);
   float amount=ss(.028,.134,delta)*(1.-ss(.11,.38,c.g-c.b));
   c=mix(c,c-vec3(delta,0.,0.)+delta*ramp,amount);
  }
  c+=(gn-.5)*grain*(.67+.43*c.g);
 gl_FragColor=vec4(c,1.);
}`,{tex:base.texture,os:1,lA:[1,0,0,0],lB:[1,0,0,0],lC:[1,0,0,0],jolt:0,portraitFocus:0,accent:((edit.accentDegrees%360)+360)%360/60,warp:0,...Object.fromEntries(bl.map((b,i)=>['b'+i,b.texture])),lower:0,flash:0,flare:0,zoom:0,spin:0,bloom:.25,grain:.043,expo:1,edge:1,chrom:1.4,mono:0,solar:0,skew:0,cent:new T.Vector2(.5,.5)})
export const effects=()=>({lower:0,flash:0,flare:0,zoom:0,spin:0,bloom:.295,grain:.052,expo:1.02,edge:1.02,chrom:1.42,mono:0,solar:0,skew:0,cent:new T.Vector2(.5,.5)})
const pass=(mat,target)=>{post.material=mat;gl.setRenderTarget(target);gl.render(front,ortho)}
export function render(fx,frame,exposure){
 const l=lens(frame)
 fx.portraitFocus=(frame<120||frame>1124||(frame>=681&&frame<751)||(frame>=1051&&frame<1100))?1.-.6*s(.049,.22,Math.abs(l.lA[0]-l.lB[0])):0
 Object.assign(fx,l)
 // The visible edges are genuine rendered scenery, including sky and water.
 overscan.value=l.os
 cam.zoom=1/l.os;cam.updateProjectionMatrix()
 // Integrate the actual spatial movement in linear light before bloom.
 if(exposure){
  gl.setRenderTarget(bucket);gl.render(scene,cam)
  gl.autoClear=exposure===1||exposure===4
  shutter.uniforms.weight.value=exposure>=4?1/7:exposure===3?.46:.27
  pass(shutter,base);gl.autoClear=true
  if(exposure!==3&&exposure!==6)return
 }else{gl.setRenderTarget(base);gl.render(scene,cam)}
 let last=base
 for(let i=0;i<bl.length;i++){
  set(blur,{tex:last.texture,thresh:i===0?1:0});blur.uniforms.px.value.set(1.24/last.width,1.24/last.height)
  pass(blur,bl[i]);last=bl[i]
 }
 set(final,fx);pass(final,null)
}
export function paper(w,h,draw){
 let el=document.createElement('canvas');el.width=w;el.height=h
 let ctx=el.getContext('2d');draw(ctx,w,h)
 const map=new T.CanvasTexture(el);map.anisotropy=8;map.colorSpace=T.SRGBColorSpace;return map
}
export const sheet=(parent,map,w,h)=>mesh(parent,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,side:T.DoubleSide}))
export const pill=(g,pts,width,mat,n=64)=>mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(pts),n,width,6,false),mat)
export const solid=(r,g,b)=>new T.MeshBasicMaterial({color:color(r,g,b),side:T.DoubleSide})
export const hoop=(g,r,width,m)=>mesh(g,new T.TorusGeometry(r,width,6,192),m)
export const port=(g,f)=>{f.vertexShader='uniform float os;'+f.vertexShader.replace('st=uv;','st=.5+(uv-.5)*os;');f.uniforms.os=overscan;const m=mesh(g,plane,f);m.frustumCulled=false;m.renderOrder=-1000;f.depthTest=false;f.depthWrite=false;return m}
export function sparkle(parent,shade){
 let m=mesh(parent,plane,shader('varying vec2 st;void main(){st=position.xy;vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);p.xy+=position.xy*vec2(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz));gl_Position=projectionMatrix*p;}',`
 varying vec2 st;uniform vec3 shade;
 void main(){float r=length(st);vec3 col=shade*max(0.,exp(-r*5.)-.00675);col+=shade*pow(max(0.,1.-abs(st.x)),3.)*exp(-abs(st.y)*94.)*.63;
 gl_FragColor=vec4(col,1.);}`,{shade},{transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
 m.renderOrder=12;return m
}
export function dust(parent,count,w,h,z,tint){
 let g=new T.BufferGeometry(),a=[]
 for(let i=0;i<count;i++)a.push(between(-w,w),between(-h,h),between(-z,z))
 g.setAttribute('position',new T.Float32BufferAttribute(a,3))
 const m=shader(`uniform float time,wind,size;varying float fade;
 void main(){
 float id=position.x*300.;vec3 p=position;
 p.x+=.18*cos(id+time*.92)+wind*time*.13;
 p.y+=.24*sin(time*.8+id*12.)+.12*sin(id)*sin(time);
 vec4 mv=modelViewMatrix*vec4(p,1.);
 gl_Position=projectionMatrix*mv;
 float r=fract(sin(id*91.1)*43512.);
 float h=length(modelMatrix[0].xyz);
 float width=size*h/(max(.01,-mv.z))*(.0013+.021*pow(r,13.));
 gl_PointSize=clamp(width,1.,size*.044);
 fade=min(1.,width*width)*(.1+.9*pow(.5+.5*cos(id+time*4.),2.))*(.25+.75*pow(1.-r,1.7));
 }`,`uniform vec3 tint;varying float fade;void main(){vec2 p=gl_PointCoord-.5;gl_FragColor=vec4(tint*fade*exp(-dot(p,p)*22.),1.);}`,{size:H,wind:0,tint},{blending:T.AdditiveBlending,transparent:true,depthWrite:false})
 let o=new T.Points(g,m);o.frustumCulled=false;parent.add(o);return o
}
