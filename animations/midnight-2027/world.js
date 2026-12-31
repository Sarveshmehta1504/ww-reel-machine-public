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
