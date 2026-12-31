import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
export {T}
export const {sin,cos,PI,abs}=Math,tau=2*PI
export const mint='#73ffdb',hot='#ff6145',gold='#ffac4c',snow='#f6f3e7',coal='#121927',iron='#263346',steel='#8192ab',blue='#48bcff',violet='#a270ff'
export const rand=i=>(Math.sin(i*88.725+17)*9897%1+1)%1,cl=x=>Math.min(1,Math.max(0,x)),ease=x=>cl(x)**2*(3-2*cl(x))
export const pt=(...p)=>new T.Vector3(...p)
export function put(p,o,x=0,y=0,z=0){p.add(o);o.position.set(x,y,z);return o}
export const group=(p,...a)=>put(p,new T.Group,...a)
let cache=new Map
const memo=(key,fn)=>{if(!cache.has(key))cache.set(key,fn());return cache.get(key)}
export const lit=(col)=>memo('l'+col,()=>new T.MeshBasicMaterial({color:col}))
export const mat=(col)=>typeof col!='string'?col:memo('m'+col,()=>new T.MeshPhongMaterial({color:col,specular:col===steel?0xadbcd4:0x384255,shininess:col===steel?42:24}))
export const mesh=(p,g,m,...a)=>put(p,new T.Mesh(g,mat(m)),...a)
export function box(p,x,y,z,w,h,d,m,r=0){
 const g=memo([w,h,d,r].join(':'),()=>r?new RoundedBoxGeometry(w,h,d,1,r):new T.BoxGeometry(w,h,d))
 return mesh(p,g,m,x,y,z)
}
export function cyl(p,x,y,z,r,h,m,axis='y',n=28,r2=r){
 const g=memo('c'+[r,h,n,r2].join(':'),()=>new T.CylinderGeometry(r,r2,h,n))
 const o=mesh(p,g,m,x,y,z);if(axis==='x')o.rotation.z=-PI/2;if(axis==='z')o.rotation.x=PI/2;return o
}
export function ball(p,x,y,z,w,h,d,m,n=22){
 let o=mesh(p,memo('s'+n,()=>new T.SphereGeometry(1,n,Math.ceil(n*.66))),m,x,y,z);o.scale.set(w,h,d);return o
}
export function rod(p,a,b,r,m,n=9){
 let v=pt(...b).sub(pt(...a)),c=pt(...a).addScaledVector(v,.5)
 let o=cyl(p,c.x,c.y,c.z,r,v.length(),m,'y',n)
 o.quaternion.setFromUnitVectors(pt(0,1,0),v.normalize());return o
}
export function tube(p,points,r,m){return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(a=>pt(...a))),18,r,8,false),m)}
export function texture(w,h,paint){
 let a=document.createElement('canvas');a.width=w;a.height=h;paint(a.getContext('2d'),w,h)
 let tex=new T.CanvasTexture(a);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;return tex
}
export function panel(p,x,y,z,w,h,tex){
 return mesh(p,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false}),x,y,z)
}
export function label(p,str,x,y,z,w,h,color=snow,bg=0){
 return panel(p,x,y,z,w,h,memo([str,color,bg,w,h].join('~'),()=>texture(900,Math.round(900*h/w),(c,W,H)=>{
 if(bg){c.fillStyle=bg;c.fillRect(0,0,W,H)}
 c.fillStyle=color;c.font=H*.96+'px Cond';c.textAlign='center';c.textBaseline='middle';c.fillText(str,W/2,H*.46,W*.94)
 })))
}
export function batch(p){
 p.updateWorldMatrix(true,true);let inv=p.matrixWorld.clone().invert(),b=new Map()
 p.traverse(o=>{if(o.isMesh&&!o.material.transparent&&!o.userData.moving){
 let l=b.get(o.material)||[];l.push(o);b.set(o.material,l)}})
 for(let [m,objects] of b){if(objects.length<2)continue
 let geos=objects.map(o=>{let g=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();g.applyMatrix4(inv.clone().multiply(o.matrixWorld));o.removeFromParent();return g})
 mesh(p,mergeGeometries(geos),m);geos.forEach(g=>g.dispose())
 }
}
function radial(){return memo('rad',()=>texture(192,192,c=>{
 let g=c.createRadialGradient(96,96,0,96,96,96)
 for(let [n,a] of [[0,1],[.13,.8],[.35,.39],[.65,.12],[1,0]])g.addColorStop(n,'rgba(255,255,255,'+a+')');c.fillStyle=g;c.fillRect(0,0,192,192)
}))}
export function glow(p,x,y,z,w,h,col,alpha=.66){
 const o=put(p,new T.Sprite(new T.SpriteMaterial({map:radial(),color:col,opacity:alpha,transparent:true,blending:T.AdditiveBlending,depthWrite:false})),x,y,z)
 o.scale.set(w,h,1);o.renderOrder=4;return o
}
export function shadow(p,x,z,w,d,y=.006,alpha=.95,col='#000009'){
 const mesh1=mesh(p,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:radial(),transparent:true,depthWrite:false,opacity:alpha,color:col,blending:col==='#000009'?T.NormalBlending:T.AdditiveBlending}),x,y,z);mesh1.rotation.x=-PI/2;return mesh1
}
export function beam(p,x,y,z,col,dist,width,r0=.13){
 let g=new T.CylinderGeometry(width,r0,dist,28,1,true)
 g.translate(0,dist/2,0);g.rotateX(PI/2)
 let map=memo('beam',()=>texture(128,256,(c,w,h)=>{
 let gr=c.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#fff0');gr.addColorStop(.67,'#ffffff62');gr.addColorStop(1,'#fff');c.fillStyle=gr;c.fillRect(0,0,w,h)
 }))
 let o=mesh(p,g,new T.MeshBasicMaterial({map,color:col,transparent:true,side:T.DoubleSide,depthWrite:false,blending:T.AdditiveBlending,opacity:.23}),x,y,z);o.material.forceSinglePass=true;return o
}
export function fixture(p,x=0,y=0,z=0,col=mint,serial='08',detail=true){
 const rig=group(p,x,y,z),base=group(rig)
 box(base,0,.18,0,1.62,.36,1.14,coal,.065)
 box(base,0,.3,0,1.65,.035,1.135,iron)
 for(let i of [-1,1]){
 box(base,i*.76,.92,0,.21,1.43,.57,iron,.082)
 box(base,i*.763,1.06,.28,.115,.83,.025,coal)
 cyl(base,i*.813,1.49,0,.285,.19,coal,'x')
 cyl(base,i*.919,1.49,0,.205,.032,steel,'x')
 cyl(base,i*.94,1.49,0,.158,.019,iron,'x')
 box(base,i*.57,.035,0,.24,.085,.86,'#0c0e19')
 }
 cyl(base,0,.45,0,.57,.19,iron);box(base,0,.6,0,1.53,.23,.61,iron,.09)
 label(base,'LX–'+serial,-.255,.178,.577,.78,.24,coal,gold)
 for(let j=0;j<5;j++)cyl(base,.23+j*.094,.17,.58,.026,.02,lit(j?steel:mint),'z',8)
 if(detail)batch(base)
 const head=group(rig,0,1.49,0),case1=group(head)
 cyl(case1,0,0,-.18,.596,1.08,coal,'z',18,.48)
 cyl(case1,0,0,.278,.64,.21,iron,'z',36)
 cyl(case1,0,0,.392,.641,.032,lit(col),'z',40)
 cyl(case1,0,0,.463,.65,.116,coal,'z',40)
 cyl(case1,0,0,.525,.586,.018,steel,'z',44)
 cyl(case1,0,0,.543,.565,.022,'#050b18','z',44)
 for(let i=0;i<24;i++){
 let a=i*tau/24
 if(detail)box(case1,.58*sin(a),.58*cos(a),-.117,.048,.067,.48,iron).rotation.z=-a
 if(i%3===0)cyl(case1,.608*sin(a),.608*cos(a),.524,.022,.014,steel,'z',6)
 }
 const optic=group(head)
 for(let j=0;j<7;j++){
 let a=j*tau/6,u=j?.343*sin(a):0,v=j?.343*cos(a):0
 cyl(case1,u,v,.549,.168,.031,iron,'z',20)
 ball(optic,u,v,.567,.146,.146,.048,lit(col),16)
 ball(optic,u,v,.584,.099,.099,.049,lit('#fffdf0'),12)
 }
 batch(case1);batch(optic)
 const halo=glow(optic,0,0,.766,3.6,3.6,col,.75),streak=glow(optic,0,0,.74,5,.19,col,.84)
 const cone=beam(optic,0,0,.61,col,6.5,1.55,.49)
 shadow(rig,0,0,3.4,2.5)
 return {rig,head,optic,halo,cone,streak}
}
export function truss(p,x,y,z,l=12,vertical=false){
 let b=group(p,x,y,z);if(vertical)b.rotation.z=PI/2
 for(let h of [-.17,.17])for(let depth of [-.12,.12])rod(b,[-l/2,h,depth],[l/2,h,depth],.034,steel)
 let n=Math.ceil(l/.37);for(let i=0;i<n;i++)rod(b,[-l/2+i*l/n,i%2?.17:-.17,.12],[-l/2+(i+1)*l/n,i%2?-.17:.17,.12],.021,steel)
 return b
}
export function flight(p,x,y,z,name='LX  /  08',col=gold){
 let k=group(p,x,y,z),base=group(k)
 box(base,0,.76,0,2.38,1.12,1.68,'#111724',.045)
 for(let h of [.22,1.3])box(base,0,h,0,2.44,.078,1.76,steel,.022)
 for(let i of [-1,1]){
 for(let v of [-1,1]){
 box(base,1.166*i,.8,.82*v,.105,1.08,.105,steel)
 cyl(base,1.02*i,.121,.66*v,.125,.11,coal,'x')
 for(let h of [.28,1.28])box(base,1.137*i,h,.802*v,.205,.18,.18,steel,.04)}
 box(base,.835*i,1.13,.86,.278,.32,.047,steel,.022)
 box(base,.835*i,1.127,.89,.19,.221,.024,coal)
 box(base,.835*i,1.139,.91,.084,.185,.031,steel,.018)
 for(let h=0;h<6;h++)cyl(base,1.169*i,.32+.17*h,.878,.021,.016,coal,'z',8)
 }
 label(base,name,0,.783,.858,1.23,.43,coal,col)
 box(base,0,1.338,0,2.26,.05,1.52,'#030508')
 batch(base)
 let lid=group(k,0,1.348,-.852)
 box(lid,0,.204,.855,2.4,.355,1.72,iron,.034)
 for(let h of [.04,.38])box(lid,0,h,.855,2.45,.068,1.765,steel,.02)
 box(lid,0,.005,.86,2.14,.018,1.45,coal)
 for(let i of [-1,1])box(lid,1.17*i,.22,.85,.115,.36,1.76,steel)
 batch(lid);shadow(k,0,0,4.7,3.25)
 return {k,lid}
}
export function dust(scene,n=480){
 let g=new T.BufferGeometry(),arr=[]
 for(let i=0;i<n;i++)arr.push(rand(i)*16-8,rand(i+251)*11-3,rand(i+518)*12-5)
 g.setAttribute('position',new T.Float32BufferAttribute(arr,3))
 return put(scene,new T.Points(g,new T.PointsMaterial({size:.026,map:radial(),color:'#ffc894',transparent:true,opacity:.56,depthWrite:false,blending:T.AdditiveBlending})))
}

