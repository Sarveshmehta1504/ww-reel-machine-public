import { edit } from '../edit.js'
import {T,W,H,PI,TAU,sin,cos,pow,abs,min,max,sqrt,exp,v,color,clamp,mix,ramp,s,ease,rand,between,group,mesh,shader,set,glsl,uvVert,port,sparkle,solid,dust,hoop,pill,paper,sheet,cam,scene} from './core.js'
import {aureole,bodyMesh} from './sculpture.js'
const space=group(scene)
const cosmic=shader(uvVert,glsl+`
varying vec2 st;
uniform float maskEye;uniform vec2 irisPos;uniform float radius,iris,turn,planet,accret,rotor,rise,rollz;
vec3 textureIris(vec2 P,float r,float a,float f){
 float x=a/TAU;float y=r;
 float ribs=fbm(vec2(a*24.+time*.7,y*2.6));
 float n=fbm(vec2(a*92.+ribs*3.,y*1.9));
 float wire=0.,q=sin(y*12.-time*3.)*.13;
 for(int i=0;i<5;i++){
  float fi=float(i);
  float seg=sin((a+time*.1*(fi-2.))*float(9+i*3));
  float lens=abs(fract(1.5*y+seg*.16+fi*.43)-.5);
  wire+=bell(lens,.009)*.29;
 }
 float mote=ss(.69,.98,n);
 float rays=.74+ribs*1.52+1.76*pow(n*1.68,5.);
 float k=ss(1.,1.15,r)*ss(3.34,1.9,r);
 vec3 c=hot(.25*pow(n*1.73,3.)*ss(3.28,1.2,r)+.044*rays*k);
 c+=vec3(.39,.37,.41)*(wire*(.42+.8*f)+1.3*mote);
 c+=vec3(.89,.78,.8)*(bell(r-3.28,.021)+.31*bell(r-3.19,.014)+.6*bell(r-1.33,.012));
 c+=vec3(.35,.37,.37)*ss(.91,.99,cos(a*144.))*ss(3.2,3.06,r)*ss(2.63,2.92,r);
 c+=vec3(.96,.9,.87)*exp(-length((P-vec2(-1.6,1.6))*vec2(1.,1.4))*7.)*3.;
 c+=vec3(.62,.67,.76)*bell(r-3.08,.078)*(.46+.39*sin(2.*a+.66));
 c*=ss(1.,1.05,y)*ss(3.54,3.28,y);
 c+=vec3(.016,.0,.003)*ss(3.48,4.7,r)+vec3(.019,.002,.004)*f;
 return c;
}
float stars(vec2 p,float sc){
 vec2 a=p*sc;vec2 uv=fract(a)-.5;float id=h2(floor(a));
 return ss(.90,1.,id)*exp(-dot(uv,uv)*(130.+150.*id));
}
void main(){
 vec2 st0=(st-.5)*vec2(.5625,1.)-irisPos;
 vec2 p=rot(rollz)*(st0-vec2(.208+.089*ss(3.36,3.98,time),-.421)*rise);
 vec2 P=p/radius;float r=length(P);float ang=atan(P.y,P.x);
 vec2 u=rot(turn)*p;
 float n=fbm(u*5.+turn);float f=fbm(u*vec2(3.6,6.)+2.8*n);
 float star=stars(u,75.)+.66*stars(u,142.)+.77*stars(u,286.);
 vec3 c=(vec3(.009,.004,.009)+vec3(.018,.009,.013)*pow(f*1.59,4.)+vec3(.13,.08,.08)*pow(n,5.));
 c+=vec3(.76,.64,.71)*star*(.2+1.64*f);
 float d=r-1.;
 float flares=noise(vec2(ang*90.,time*1.6));
 float plumes=fbm(P*5.4+f+time*.39);
 c+=hot((.147+plumes*plumes*.82)*bell(d,.248)+.167*f*bell(d,.96));
 if(iris>.001)c=mix(c,textureIris(P,r,ang+turn,f),iris);
 if(r<1.){
  vec3 nrm=vec3(P,sqrt(1.-r*r));nrm.xz=rot(.8*time)*nrm.xz;
  float crag=tex3(nrm*12.)*.21+tex3(nrm*36.)*.34+tex3(nrm*99.)*.24+tex3(nrm*332.)*.21;
  float heat=pow(sat(crag*1.3),12.);
  c=vec3(.004,.001,.003)+vec3(.23,.12,.118)*pow(crag,4.)*planet;
  c+=planet*vec3(.7,.068,.032)*heat*(.2+r*r);
  c+=vec3(.17,.008,.021)*pow(r,10.)*mix(1.,.24,accret);
 }
 float glint=pow(.5+.5*cos(ang-2.3+.96*turn),15.);
 float corona=bell(d,.015)*(.48+2.21*fl ares)+bell(d,.057)*(.15+.52*plumes)+bell(d,.006)*2.6;
 c+=hot(corona*.74+glint*bell(d,.095)*2.7);
 c+=vec3(1.,.32,.26)*glint*bell(d,.016)*3.9;
 if(accret>0.){
  vec2 disk=rot(rotor)*P;
  float z=disk.y;
  float distortion=.41*exp(-sq(disk.x*.82));
  float dy=z+distortion;
  float tight=ss(-.5,.4,disk.x);
  float w=.046+.025*abs(disk.x);
  float plane=dy/w;
  float orb=sqrt(disk.x*disk.x+plane*plane);
  float a1=atan(plane,disk.x);
  float flow=fbm(vec2(orb*27.+sin(a1*3.+time*4.)*.7,a1*.8+time*5.));
  float bands=ss(.79,1.1,orb)*ss(3.15,1.3,orb);
  float hotSide=1.9-.89*tight;
  float falloff=ss(4.1,1.,abs(disk.x));
  float fil=bell(dy,.028)*falloff;
  float rim=bell(r-1.2,.12)*ss(-.1,.51,z)*(1.4-tight)*(.3+2.6*fbm(vec2(d*39.,ang*2.+time*4.)));
  vec3 add=hot(hotSide*(.77*rim+1.26*bands*pow(1.73*flow,3.)+2.58*fil+.21*bell(dy,.14)*falloff));
  add+=vec3(.95,.76,.71)*fil*(.51+hotSide);
  c+=accret*add;
 }
 if(rise>0.){
  float sky=ss(.03,.17,d);
  c+=rise*vec3(1.,.58,.39)*(1.31*bell(d,.246)+sky*pow(max(0.,.94-st0.y),4.)*(.43+f));
  c+=rise*vec3(.61,.16,.06)*f-f*rise*ss(-.063,-.22,d)*vec3(.58,.142,.052);
 }
 gl_FragColor=vec4(c,max(0.,1.-maskEye*ss(3.32,3.51,r))*ss(1.503,1.628,time));
}`.replace('fl ares','flares'),{irisPos:new T.Vector2(0,0),maskEye:0,radius:.17,iris:0,turn:0,planet:0,accret:0,rotor:0,rise:0,rollz:0})
const disk=port(space,cosmic)
const specks=dust(space,3100,2,2.3,2.3,color(1.2,.48,.41))
export function debris(parent,num=250){
 let g=new T.IcosahedronGeometry(1,1),ps=g.getAttribute('position')
 for(let i=0;i<ps.count;i++){
  let a=v().fromBufferAttribute(ps,i);a.multiplyScalar(.75+.32*sin(a.x*13.1+a.y*7.+a.z));ps.setXYZ(i,a.x,a.y,a.z)
 }
 g.computeVertexNormals()
 const mat=shader(glsl+`
 varying vec3 n; varying vec3 pt;
 void main(){vec3 a=position;
 a.xy=rot(time*1.29+instanceMatrix[3].x*17.)*a.xy;
 vec3 nm=normal;nm.xy=rot(time*1.29+instanceMatrix[3].x*17.)*nm.xy;
 n=normalize(normalMatrix*mat3(instanceMatrix)*nm);
 vec4 p=instanceMatrix*vec4(a,1.);pt=p.xyz;gl_Position=projectionMatrix*modelViewMatrix*p;}`,`varying vec3 n,pt;uniform float dark;void main(){
 float k=pow(max(0.,dot(normalize(n),normalize(vec3(-pt.xy,-.65)))),3.);
 float g=pow(max(0.,dot(n,normalize(vec3(-1.,.8,.2)))),6.);
 vec3 c=vec3(.013,.008,.011)+vec3(.69,.075,.039)*k+g*vec3(.18,.14,.16);
 gl_FragColor=vec4(mix(.57*vec3(g+.18)+.9*c,c,dark),1.);}`,{dark:1})
 let ob=new T.InstancedMesh(g,mat,num),o=new T.Object3D()
 for(let i=0;i<num;i++){
  let a=rand()*TAU,r=.36+rand()*1.84
  o.position.set(cos(a)*r,sin(a)*r,between(-1.8,1.8))
  o.rotation.set(rand()*4,rand()*6,rand()*5)
  let sz=.008+pow(rand(),7.)*.105
  o.scale.set(sz*between(.28,.82),sz*1.32,sz*.66);o.updateMatrix();ob.setMatrixAt(i,o.matrix)
 }
 ob.frustumCulled=false;parent.add(ob);return ob
}
const stones=debris(space,410)
const cliff=group(space)
const queen=bodyMesh(cliff);queen.scale.setScalar(.254);queen.position.set(.0,-.034,.05);queen.rotation.y=1.2
set(queen.material,{env:.17,dark:1,light:.31})
let rock=new T.PlaneGeometry(5.4,5.6,321,223),R=rock.attributes.position
function ridges(x,y){
 let h=0.,f=.76
 for(let i=0;i<8;i++){h+=f*abs(sin(x*15.+cos(18.*y)*.65)*cos(y*13.6+x*.54));x=x*1.87+.6;y=y*2.05+.5;f*=.54}
 return h
}
for(let i=0;i<R.count;i++){
 let x=R.getX(i),z=R.getY(i),r=sqrt(x*x+z*z)
 let h=-.21-r*.95+(ridges(x*.77,z*.64)-1.)*(.08+.5*s(.05,.71,r))
 R.setXYZ(i,x,h,-z)
}
rock.computeVertexNormals()
mesh(cliff,rock,shader(`varying vec3 n,p;void main(){n=normalize(normalMatrix*normal);p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,glsl+`varying vec3 n,p;void main(){
float L=pow(sat(dot(normalize(n),normalize(vec3(.87,.24,-.75)))),3.);
float k=tex3(p*28.);
gl_FragColor=vec4(vec3(.022,.008,.015)*(1.+k)+vec3(.81,.229,.13)*L*(.29+.85*k)+vec3(.17,.024,.017)*ss(0.,-2.,p.z),1.);}`,{},{side:T.DoubleSide}))
const dial=group(scene)
const dialBG=shader(uvVert,glsl+`varying vec2 st;uniform float pale;void main(){
vec2 p=(st-.5)*vec2(.5625,1.);float a=atan(p.y,p.x);float r=length(p);
float n=fbm(p*4.1+time*.91);
float fl=fbm(rot(time+.95*r)*p*10.+vec2(n,1.));
float ray=pow(noise(vec2(a*18.+sin(r*4.+time*5.),time)),5.);
vec3 ruby=vec3(.028,.002,.006)+vec3(.54,.003,.023)*(pow(fl*1.5,4.)+.9*ray)*ss(.075,.35,r)+hot(.28*bell(r-.192,.071));
gl_FragColor=vec4(mix(ruby,vec3(.64,.59,.498)*(.7+fl),pale),1.);}`,{pale:0})
port(dial,dialBG)
const clock=group(dial),wheels=[]
const glyphs=paper(4096,256,(ctx,w,h)=>{
 ctx.fillStyle='#eee3d1';ctx.fillRect(0,0,w,h)
 ctx.fillStyle='#260510'
 ctx.font='116px Didot, serif';ctx.textAlign='center'
 const nums='I II III IV V VI VII VIII IX X XI XII'.split(' ')
 for(let i=0;i<12;i++)ctx.fillText(nums[i],w*(i+.5)/12,161)
 for(let i=0;i<360;i++){
  let x=i*w/360,l=i%30===0?44:i%5===0?25:12;ctx.fillRect(x,0,2,l);ctx.fillRect(x,h-l,2,l)
 }
 for(let y of [5,34,213,251])ctx.fillRect(0,y,w,2)
})
const redglyph=paper(4096,256,(ctx,w,h)=>{
 ctx.fillStyle='#75071b';ctx.fillRect(0,0,w,h);ctx.fillStyle='#ead69d';ctx.textAlign='center'
 ctx.font='90px Didot,serif'
 for(let i=0;i<4;i++)ctx.fillText('✧   PER  ASPERA   ✴   AD  ASTRA',(i+.5)*1024,154,1000)
 for(let y of [10,19,230,238])ctx.fillRect(0,y,w,3)
 for(let i=0;i<240;i++){ctx.fillRect(i*w/240,20,3,i%5==0?31:15);ctx.fillRect(i*w/240,210,3,12)}
})
for(let i=0;i<9;i++){
 let r=.87+i*.121, w=group(clock),u=group(w)
 let geo=new T.CylinderGeometry(r,r,.228+i*.021,274,1,true)
 let m=mesh(u,geo,new T.MeshBasicMaterial({map:i%3?redglyph:glyphs,side:T.DoubleSide}))
 u.rotation.x=PI/2
 for(let j of [-1,1])hoop(w,r,.0057,solid(.53,.18,.043)).position.z=j*(.114+i*.0105)
 for(let j of [-1,1])hoop(w,r+.02,.0014,solid(.8,.52,.2)).position.z=j*(.13+i*.0105)
 wheels.push({w,m})
}
const sun=aureole(dial,.886);sun.position.z=-.47
const dialDust=dust(dial,1650,1.8,1.88,2,color(1.54,.91,.4))
const sigil=sheet(dial,paper(1280,1280,(c,w,h)=>{
 c.translate(w/2,h/2);c.strokeStyle='#FFEDE0'
 for(let j of [500,547,568]){c.lineWidth=5;c.beginPath();c.arc(0,0,j,0,TAU);c.stroke()}
 for(let j=0;j<8;j++){
  c.rotate(PI/4);c.beginPath();c.moveTo(0,-490);c.quadraticCurveTo(112,-197,257,-47);c.lineTo(0,256);c.lineTo(-148,112);c.closePath();c.lineWidth=16;c.stroke()
  c.strokeStyle='#ffddb5'
 }
}),1.04,1.04)
sigil.position.z=.36
const titleMap=paper(2048,956,(c,w,h)=>{
 c.fillStyle='white';c.textAlign='center'
 c.font='384px Didot, "Bodoni 72",serif';c.fillText(edit.title,1024,594,1925)
 c.font='67px Didot, serif';c.fillText(Array.from(edit.name).join('   '),1024,218,521)
 c.fillRect(668,698,701,3);c.fillRect(312,189,360,3);c.fillRect(1376,189,360,3)
 c.beginPath();c.moveTo(1024,644);c.lineTo(1044,698);c.lineTo(1024,755);c.lineTo(1004,698);c.fill()
})
const title=sheet(dial,titleMap,1.086,.506);title.position.z=.28
const coreRing=hoop(dial,.743,.004,solid(1.7,.59,.27))
export function universe(t,fx,gaze=null){
 if(t<5.09){
  space.visible=true
  let u=t-1.73,opening=t<2.84
  let rise=t>=3.36&&t<3.98?1:0,accret=s(3.95,4.05,t)
  let radius=opening?.037*s(1.535,1.76,t)+.036*s(1.73,2.14,t)+.041*s(2.08,2.47,t)+.235*pow(ramp(2.37,2.84,t),2.13):.171+.148*(1-s(2.84,3.21,t))-.02*s(3.,3.36,t)
  cosmic.uniforms.irisPos.value.set(gaze?.x||0,gaze?.y||0)
  if(gaze)radius=mix(gaze.scale,radius,s(1.557,1.752,t))
  if(rise)radius=.553+.212*s(3.36,4,t)
  if(t>=3.98)radius=.127+.061*(1-s(3.98,4.26,t))+.028*s(4.12,4.91,t)+.32*pow(ramp(4.85,5.12,t),3.)
  let swing=-.4+.66*s(3.97,4.72,t)+.57*s(4.44,4.68,t)+.35*s(4.84,5.09,t)
  const onEye=t<2.14;disk.renderOrder=onEye?18:-1000;cosmic.transparent=onEye;set(cosmic,{maskEye:1-s(2.026,2.139,t),radius,iris:1-s(2.64,2.9,t),planet:s(2.84,3.15,t)*(1-s(3.23,3.36,t)),turn:sin(t*2.)*.3-.3*t-.79*s(1.694,1.88,t)+.61*s(2.064,2.54,t)+.18*s(2.63,2.84,t),accret,rotor:-swing,rise,rollz:rise*.42})
  specks.rotation.z=u*.14;specks.position.z=-1.2+.41*u
  stones.visible=t>2.82;stones.rotation.z=u*.28;stones.position.z=rise?.68:-.57+u*.12
  cliff.visible=!!rise
  if(t<1.73)return;if(rise){
   const climb=s(3.35,4.01,t),pan=.37-.74*climb,r=3.02-1.1*climb
   cam.position.set(r*sin(pan),.27-.63*climb,r*cos(pan));cam.lookAt(0,-.009+.064*climb,0)
   stones.scale.setScalar(.67)
  }else stones.scale.setScalar(1)
  fx.zoom=.12*exp(-(((t-1.73)/.13)**2))+.165*exp(-(((t-2.8)/.15)**2))-.08*exp(-(((t-3.4)/.066)**2))+.22*s(4.87,5.1,t)
  fx.flash=.31*exp(-(((t-3.356)/.032)**2))
  fx.spin=.17*s(4.87,5.11,t);fx.bloom=.279
 }else{
  dial.visible=true
  let u=t-5.09
  const pale=s(5.61,5.736,t)*(1-s(6.45,6.65,t))
  set(dialBG,{pale})
  let pull=.48*s(5.07,5.335,t)+.58*s(5.25,5.84,t)-.06*s(5.8,5.99,t)
  cam.position.z=1.95+2.587*pull-.23*s(6.1,7.36,t)-1.26*s(7.24,7.45,t)
  clock.rotation.set(.16*cos(u*3.),.18*sin(u*3.),2.34*(1-pull)-.21*u+.189*s(5.53,5.72,t)-.097*s(5.69,6.02,t))
  for(let [i,{w,m}] of wheels.entries()){
   w.rotation.set(sin(i*13.+u*.7)*.49,cos(u*.8+i*31.)*.53,i*.873+u*(i%2?.088:-.13),'ZXY')
   m.rotation.y=u*(i%2?1:-1)*(.8+.04*i)+i+pull*1.7
   m.material.color.setRGB(.58-.51*(1-pale),.55-.523*(1-pale),.51-.481*(1-pale))
  }
  sun.rotation.z=-u*.39
  sigil.visible=t<5.694;sigil.rotation.z=3.81-4.18*ease(u*1.6);sigil.scale.setScalar(.81+.23*s(.13,.59,u))
  sigil.material.opacity=(1-s(5.535,5.686,t))*.95
  title.visible=t>5.63;title.scale.setScalar(.48+.52*s(5.616,5.767,t))
  title.material.color.setRGB(1.64*(1-s(.09,.28,pale))+.003,1.32*(1-s(.09,.28,pale))+.001,1.2*(1-s(.09,.28,pale))+.009)
  coreRing.rotation.y=sin(u*2.)*.29
  fx.zoom=.21*(1-s(5.09,5.49,t))-.24*s(7.16,7.435,t)
  fx.spin=.22*(1-s(5.09,5.55,t))-.06*s(7.2,7.43,t);fx.bloom=.066;fx.edge=.88
  fx.solar=t>=6.55&&t<6.6?.87:0
 }
}
