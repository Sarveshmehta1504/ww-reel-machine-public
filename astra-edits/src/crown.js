import {T,W,H,PI,TAU,sin,cos,pow,abs,min,max,sqrt,exp,v,color,clamp,mix,ramp,s,ease,rand,between,group,mesh,shader,set,glsl,uvVert,port,sparkle,solid,dust,hoop,pill,paper,sheet,cam,scene} from './core.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {aureole} from './sculpture.js'
const jewel=(type,side)=>shader(`
varying vec3 n,p,o;
void main(){
 n=normalize(normalMatrix*normal);
 vec4 a=modelViewMatrix*vec4(position,1.);
 p=a.xyz;o=position;
 gl_Position=projectionMatrix*a;
}`,glsl+`
varying vec3 n,p,o;
uniform float type,side,gild;
void main(){
 vec3 N=normalize(n),V=normalize(-p);
 if(!gl_FrontFacing)N=-N;
 vec3 R=reflect(-V,N);
 float f=1.-sat(dot(V,N));
 float d=pow(sat(dot(N,normalize(vec3(-.5,.8,.4)))),2.);
 float sky=ss(.36,.72,R.y+.16*R.x);
 float light=pow(sat(dot(R,normalize(vec3(.31,.7,.51)))),12.);
 float big=ss(.17,.082,abs(R.x+.46+.15*R.y));
 float streak=bell(R.y-.13+.35*R.z,.04)+bell(abs(R.x)-.81,.061);
 float lit=.036+.28*f*f+sky*.67+1.72*light+1.43*big+2.1*streak+.175*d;
 lit*=.88+.25*tex3(o*220.);
 float wave=gild-length(o.xy*vec2(1.,.6))-.15*o.y;
 float k=ss(-.061,.061,wave);
 vec3 c=vec3(.94,.89,.91)*(.06+d+.18*lit+.31*f)*side;
 c+=vec3(.34,.001,.02)*(.47*f+.072*lit);
 vec3 g=gold(lit*1.1);
 if(type>1.5)g=vec3(.5,.247,.043)*lit*.56;
 c=mix(c,g,k);
 c+=vec3(1.,.65,.26)*bell(wave,.035)*2.98;
 if(type>.5&&type<1.5)c=vec3(.38,.002,.021)*(.24+lit+smoothstep(.04,.19,d))+.22*light+vec3(.85,.26,.096)*pow(sat(streak*.81),6.);
 gl_FragColor=vec4(c,1.);
}`,{type,side:side<0?.16:1,gild:-2},{side:T.DoubleSide})
const court=group(scene),crest=group(court)
const half=[]
for(let side of [-1,1]){
 const root=group(crest)
 const arr=[[],[],[]]
 const at=(a,r,h)=>v(r*sin(a),h,r*cos(a))
 function put(type,geo,pt,rz=0,ry=0,rx=0){geo.rotateX(rx);geo.rotateZ(rz);geo.rotateY(ry);geo.translate(...pt.toArray());arr[type].push(geo.index?geo.toNonIndexed():geo)}
 const wire=(pts,width,kind=0)=>put(kind,new T.TubeGeometry(new T.CatmullRomCurve3(pts),26,width,7,false),v())
 const gem=(a,r,h,w,l,type=1)=>put(type,new T.OctahedronGeometry(1).scale(w,l,w*.78),at(a,r,h),0,a)
 for(let [y,r,w] of [[-.204,.747,.021],[-.166,.74,.007],[-.082,.745,.012],[-.036,.747,.008],[-.012,.744,.018]]){
  let path=[];for(let i=0;i<=32;i++)path.push(at(i*PI/32*side,r,y))
  put(0,new T.TubeGeometry(new T.CatmullRomCurve3(path),99,w,9,false),v())
 }
 put(2,new T.CylinderGeometry(.732,.711,.186,126,1,true,side<0?PI:0,PI),v(0,-.103,0))
 for(let i=0;i<96;i++){
  let a=(i+.5)/96*PI*side
  put(0,new T.SphereGeometry(.0135,7,5),at(a,.747,-.048))
  if(i%3==0){gem(a,.732,-.121,.035,.047,0);gem(a,.747,-.121,.023,.036)}
 }
 for(let i=0;i<8;i++){
  let a=(i+.5)*side*PI/8,h=i===0?.63:i%2===0?.47:.302
  gem(a,.764,.178,.06,h*.76,0)
  gem(a,.812,.13,.043,.132,1)
  gem(a,.774,h+.074,.024,.082,0)
  put(0,new T.SphereGeometry(.029,10,9),at(a,.776,h+.024))
  for(let x of [1,-1]){
   let path=[[0,.01,.752],[.117,h*.34,.756],[.089,h*.59,.786],[.05,h*.68,.797],[.0,h,.776]]
   wire(path.map(([da,y,r])=>at(a+x*da,r,y)),.015)
   let swirl=[[.026,.018],[.112,h*.19],[.193,.16],[.17,.24],[.119,.216],[.141,.168],[.156,.179]]
   wire(swirl.map(([da,y])=>at(a+x*da,.75,y)),.009)
   wire([[.192,-.009],[.15,.051],[.086,.072],[.032,.114],[.0,.174]].map(([da,y])=>at(a+x*da,.765,y)),.012)
  }
  put(0,new T.TorusGeometry(.064,.011,8,38).scale(.96,1.78,1.),at(a,.801,.144),0,a)
  put(0,new T.IcosahedronGeometry(.027,1),at(a,.774,.37*h+.098))
  wire([at(a,.751,h),at(a,.741,.063),at(a,.74,-.174)],.018)
  gem(a,.76,-.108,.083,.094,0);gem(a,.795,-.107,.058,.067,1)
 }
 let mats=arr.map((geos,i)=>{let mat=jewel(i,side);mesh(root,mergeGeometries(geos),mat);return mat})
 half.push({side,root,mats})
}
let ruby=group(crest)
const bezel=mesh(ruby,new T.TorusGeometry(.108,.019,8,44),jewel(0,1));bezel.scale.y=1.41
const rubyGem=mesh(ruby,new T.OctahedronGeometry(.116,0),jewel(1,1));rubyGem.scale.y=1.54
ruby.position.set(0,.023,.84)
let glint=sparkle(ruby,color(3.11,.47,.13));glint.position.z=.12
const bg=shader(uvVert,glsl+`
 varying vec2 st;uniform float ign;
 void main(){
  vec2 uv=(st-.5)*vec2(.5625,1.);
  float d=length(uv);float ang=atan(uv.y,uv.x);
  float n=fbm(uv*5.+time*.77);
  float m=fbm(uv*5.8+n*1.96+vec2(.08,.17)*time);
  float ray=pow(noise(vec2(ang*16.+time*.13,1.)),3.)*.28;
  float e=(.019+pow(m*1.43,4.)*.29+.14*ray)*(.47+1.53*bell(d,.23));
  vec3 col=mix(vec3(.54,.001,.013),vec3(.22,.095,.018),ign)*e;
  gl_FragColor=vec4(col+.47*bell(d,.13)*mix(vec3(.79,.01,.06),vec3(1.,.36,.016),ign),1.);
 }`,{ign:0})
port(court,bg)
let ring=aureole(court,1.034);ring.position.set(0,0,-.92)
const grit=dust(court,3400,2.3,2.4,2.8,color(1.32,.44,.13))
const sparks=group(court),trails=[]
for(let i=0;i<140;i++){
 const a=rand()*TAU,stick=mesh(sparks,new T.OctahedronGeometry(1),solid(1.45,between(.12,1.6),.13))
 let l=between(.018,.208),base=rand();stick.rotation.z=a
 trails.push({stick,a,l,base})
}
export function coronation(t,fx){
 court.visible=true
 const u=t-9.85, pull=s(9.85,10.38,t),strike=s(10.22,10.61,t),comb=s(10.45,10.68,t),rise=s(10.5,10.82,t),push=s(11.005,11.29,t)
 set(bg,{ign:rise})
 for(let {side,root,mats} of half){
  root.position.set(side*(.38-.26*pull-.12*strike),side*.38*(1-strike),0)
  root.rotation.set(side*.39*(1-strike),.27*side*(1-strike),-.29*side*(1-strike))
  for(let m of mats)set(m,{gild:-.26+1.42*rise})
 }
 set(bezel.material,{gild:1.42*rise-.26})
 ruby.rotation.y=(1-comb)*PI*1.5
 ruby.position.z=.837+.38*(1-comb)
 ruby.scale.setScalar(.26+.79*s(10.02,10.5,t))
 glint.scale.setScalar(.137+.5*exp(-(((t-10.64)/.074)**2))+.12*push)
 grit.rotation.z=t*.31
 crest.rotation.set(.24-.33*pull+.33*strike-.34*push,.76-.81*pull-.42*strike+.45*push,.347-.47*pull+.24*rise-.17*push,'ZXY')
 const sweep=s(10.585,11.039,t), settle=s(10.94,11.244,t)
 const az=-.237+.417*pull-.15*strike-.64*sweep+.62*settle
 const r=2.63+2.12*pull+.15*strike-3.99*push
 cam.position.set(r*sin(az),.41-.4*pull+.34*strike-.58*sweep+.378*settle,r*cos(az))
 // Chase the setting as the two halves close, then aim through the ruby.
 const aim=ruby.position.clone().applyQuaternion(crest.quaternion).multiplyScalar(.14+.16*strike+.70*settle)
 cam.lookAt(aim.x,aim.y+(.05+.14*pull)*(1-settle),aim.z)
 ring.visible=t>10.41;ring.scale.setScalar(.61+.49*comb);ring.rotation.z=-t*.54
 sparks.visible=t>=10.54
 for(let {stick,a,l,base} of trails){
  let f=ramp(10.54,11.2,t),r=.12+f*(.7+base*2.67),w=max(0,1.-f*1.44)
  stick.position.set(r*cos(a),r*sin(a),.54+.77*f*base);stick.scale.set(l*w,.0026*w,.004*w)
 }
 fx.zoom=.144*(1-s(9.85,10.08,t))-.116*exp(-(((t-10.585)/.067)**2))+.17*push
 fx.spin=.053*(1-pull)+.063*push
 fx.bloom=.183
 fx.flash=.18*exp(-(((t-10.609)/.035)**2))
}
