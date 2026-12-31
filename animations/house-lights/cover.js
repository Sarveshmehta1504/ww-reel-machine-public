import {T,mint,snow,hot,gold} from './world.js'
import {makeSet} from './locations.js'
import a from './bold.woff2'
import b from './sans.woff2'
import {ready,mark} from './brand.js'
window.init=async w=>{
 await ready
 for(let [n,url] of [['Cond',a],['Sans',b]])document.fonts.add(await new FontFace(n,'url('+url+')').load())
 const r=new T.WebGLRenderer({antialias:true});r.setSize(1080,1920)
 const out=document.createElement('canvas');out.width=1080;out.height=1920
 const c=out.getContext('2d')
 function txt(str,y,n,col,max=900,font='Cond'){
 c.font=n+'px '+font;c.fillStyle=col;c.textBaseline='middle';c.textAlign='center';c.fillText(str,540,y,max)}
 window.poster=i=>{
 const [set,from,focus,angle,t,k,col,l1,l2]=[
 ['hero',[-.68,1.52,4.45],[.06,1.73,0],49,3.47,.81,mint,'ONE LIGHT.','TWO CITIES.'],
 ['find',[.52,2.91,4.77],[0,2.23,0],55,28.27,.91,gold,'ONE LIGHT','MISSING.'],
 ['entrance',[.04,1.96,5.69],[0,2.55,.68],54,31.14,.61,'#ff9860','20 MINUTES.','2 LIGHTS.']
 ][i-1]
 let obj=makeSet(set),cam=new T.PerspectiveCamera(angle,9/16,.05,90)
 obj.update(t,k);cam.position.set(...from);cam.lookAt(...focus);cam.rotateZ(i===3?0:i===2?.047:-.05)
 r.render(obj.a,cam);c.drawImage(r.domElement,0,0)
 let g=c.createLinearGradient(0,0,0,1920)
 for(let [u,a] of [[0,'ff'],[.21,'ec'],[.42,'15'],[.58,'00'],[.71,'ad'],[.78,'ef'],[.91,'ff'],[1,'ff']])g.addColorStop(u,'#030715'+a)
 c.fillStyle=g;c.fillRect(0,0,1080,1920)
 c.fillStyle=col;c.fillRect(84,263,912,4)
 txt('HOUSE LIGHTS     /     PART 0'+i,331,43,col,850,'Sans')
 c.shadowColor='#010916';c.shadowBlur=34;c.shadowOffsetY=8
 txt(l1,464,176,snow,900);txt(l2,619,183,col,900)
 c.shadowBlur=0;c.shadowOffsetY=0
 mark(c,540,1452,630)
 txt('C U S T O M    S O F T W A R E',1611,35,col,791,'Sans')
 return out.toDataURL('image/jpeg',.978).split(',')[1]
 }
}
