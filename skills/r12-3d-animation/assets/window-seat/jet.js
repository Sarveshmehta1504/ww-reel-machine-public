import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
const {PI,sin,cos}=Math, V=(...a)=>new T.Vector3(...a)
const enamel=(color,metalness=.25,roughness=.34)=>new T.MeshStandardMaterial({color,roughness,metalness,side:T.DoubleSide})
const ink=0x092248,blue=0x009d9e,fire=0xff641c
function paint(s){
 const c=document.createElement('canvas')
 c.width=6144;c.height=1088
 const a=c.getContext('2d'),navy='#092248',teal='#00a8a7',orange='#ff671b'
 a.fillStyle='#f4f6f8';a.fillRect(0,0,c.width,c.height)
 a.translate(3072,544);a.scale(6144/36,1088/6.174)
 const X=x=>x*s
 function swoop(c,h){
  a.beginPath();a.moveTo(X(-19),-5+h)
  a.bezierCurveTo(X(-11),-5+h,X(-10),1.2+h,X(-2),1.04+h)
  a.bezierCurveTo(X(4),.97+h,X(14),.77+h,X(19),2.42+h)
  a.lineTo(X(19),5);a.lineTo(X(-19),5);a.closePath();a.fillStyle=c;a.fill()
 }
 swoop(orange,-.22);swoop('#fff',-.112);swoop(teal,-.08);swoop(navy,.27)
 function rect(x,y,w,h,r,fill,stroke,line=.012){
  a.beginPath();a.roundRect(X(x)-w/2,y-h/2,w,h,r)
  if(fill){a.fillStyle=fill;a.fill()}
  if(stroke){a.strokeStyle=stroke;a.lineWidth=line;a.stroke()}
 }
 for(let i=0;i<52;i++){
  let x=i*.67-17.5
  rect(x,0,.005,7,0,'#10264642')
  for(let j=-36;j<=36;j++)rect(x+.024,j*.085,.009,.01,.004,'#11294769')
 }
 for(let y of [-1.56,-.688,-.052,.56,1.18,1.87,2.66])rect(0,y,36,.008,0,'#09224833')
 a.textAlign='center';a.fillStyle=navy;a.font='italic 900 100px Arial'
 a.save();a.translate(X(8.84),-.825);a.scale(.0098,.0098);a.fillText('SUNARC',0,0);a.restore()
 a.save();a.translate(X(8.84)-2.533,-1.161);a.fillStyle=orange;a.beginPath();a.arc(0,0,.375,PI,2*PI);a.fill()
 a.fillStyle=teal;a.rotate(-.18);a.fillRect(-.56,.065,1.04,.121);a.restore()
 const gradient=a.createLinearGradient(0,-.63,0,-.13)
 for(const [p,c] of [[0,'#020913'],[.48,'#163451'],[.5,'#416382'],[1,'#132331']])gradient.addColorStop(p,c)
 for(let i=0;i<31;i++){
  const x=12.55-i*.8
  if(i===15||i===16||i===17)continue
  rect(x,-.38,.368,.519,.16,'#d3d6d9','#566373',.022)
  rect(x,-.38,.31,.454,.144,gradient,'#19202d',.018)
  if([1,7,11,22,27].includes(i))rect(x,-.506,.289,.199,.066,'#a8bac3')
  rect(x-.11,-.38,.015,.196,.007,'#bfd9eb9a')
 }
 for(let x of [13.67,.55,-1.05,-12.13]){
  let full=Math.abs(x)>10
  rect(x,-.105,full?1.02:.715,full?2.043:1.24,.139,'#eaeff5','#233245',.027)
  rect(x,-.38,.258,.347,.122,gradient,'#6c757d',.024)
  rect(x,.049,.25,.065,.026,'#79868a','#35373c')
  rect(x+.201,.171,.089,.112,.008,'#be4b30')
  for(let i=0;i<4;i++)rect(x+.41,-.893+i*.46,.091,.058,.008,'#8f989e')
  rect(x,.823,.915,.043,.003,orange)
 }
 a.fillStyle='white';a.save();a.translate(X(-9.9),.34);a.scale(.0025,.0025);a.font='bold 100px monospace';a.fillText('SA-726',0,0);a.restore()
 function poly(p){
  a.beginPath();for(let [x,y] of p)a.lineTo(X(x),y);a.closePath();a.fillStyle='#102034';a.strokeStyle='#52677b';a.lineWidth=.043;a.fill();a.stroke()
 }
 poly([[14.84,-.76],[15.43,-.846],[15.58,-.238],[14.84,-.185]])
 poly([[15.49,-.851],[16.16,-1.21],[16.497,-.474],[15.655,-.242]])
 poly([[16.21,-1.261],[16.48,-3.051],[17.01,-3.01],[16.55,-.512]])
 for(let j=0;j<9;j++)rect(14.841+j*.071,.047,.024,.041,.002,navy)
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
 let material=enamel(0xffffff,.23,.29);material.map=map
 return material
}
export function jet(){
 const ship=new T.Group(),parts=new Map(), fans=[],strobes=[]
 const white=enamel(0xe3ebf2),silver=enamel(0xabb8c3,.69,.21), iron=enamel(0x303844,.58,.37), dark=enamel(0x08111d),navy=enamel(ink),teal=enamel(blue),orange=enamel(fire)
 function add(geometry,material,x=0,y=0,z=0,q=null){
  if(q)geometry.applyQuaternion(q)
  const g=geometry.index?geometry.toNonIndexed():geometry
  g.translate(x,y,z)
  if(!parts.has(material))parts.set(material,[])
  parts.get(material).push(g)
 }
 function line(a,b,r,m,r2=r,n=20){
  let A=V(...a),B=V(...b),C=A.clone().lerp(B,.5)
  add(new T.CylinderGeometry(r2,r,A.distanceTo(B),n),m,...C,new T.Quaternion().setFromUnitVectors(V(0,1,0),B.sub(A).normalize()))
 }
 function shell(rows,cols,fn,m){
  const pts=[],uv=[],idx=[]
  for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
   const [x,y,z,u=i/cols,v=j/rows]=fn(i/cols,j/rows,i,j)
   pts.push(x,y,z);uv.push(u,v)
   const k=j*(cols+1)+i
   if(i*j)idx.push(k-cols-2,k-1,k,k-cols-2,k,k-cols-1)
  }
  let g=new T.BufferGeometry().setIndex(idx)
  g.setAttribute('position',new T.Float32BufferAttribute(pts,3))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();add(g,m)
 }
 function lamp(x,y,z,color,flash=false){
  const o=new T.Mesh(new T.SphereGeometry(.065,10,8),new T.MeshBasicMaterial({color}))
  o.position.set(x,y,z);ship.add(o);if(flash)strobes.push(o)
 }
 const profile=[[-18,.16,.94],[-16,.52,.75],[-13,1.49,.29],[-10.82,1.889,.054],[-9,1.965,0],[12.46,1.965,0],[14.13,1.91,-.026],[15.43,1.66,-.102],[16.38,1.254,-.265],[16.99,.996,-.38],[17.61,.66,-.48],[17.924,.31,-.539],[18,.004,-.55]]
 const path=new T.CatmullRomCurve3(profile.map(p=>V(...p)))
 for(const s of [-1,1]){
  shell(76,132,(u,v)=>{
   const {x,y:r,z:h}=path.getPoint(u),a=(v-.5)*PI
   return [x,h+r*sin(a),s*r*cos(a),.5+s*x/36,v]
  },paint(s))
  // Swept airfoil sections. Each tuple gives leading edge, height, halfspan, chord and thickness.
  function foil(stations,m,tail=false){
   function p(i,t,b=1){
    const [x,y,z,c,h]=stations[i],f=h*Math.sqrt(Math.max(0,1-t))*sin(Math.sqrt(t)*PI)*b
    return tail?[x-t*c,z,f]:[x-t*c,y+f,z*s]
   }
   shell(stations.length-1,36,(u,v,k,i)=>p(i,(1-cos(u*PI*2))*.5,u<.5?1:-1),m)
   if(!tail)for(let t of [.135,.681,.83]){
    for(let i=1;i<stations.length;i++)line(p(i-1,t),p(i,t),.017,iron,.012,5)
   }
  }
  foil([[4.44,-.87,1.23,7.92,.61],[2.33,-.705,5.63,5.18,.437],[-.57,-.401,11.13,3.45,.247],[-3.99,.132,16.3,1.886,.124],[-4.39,.317,16.71,1.61,.107]],white)
  foil([[-4.39,.317,16.71,1.61,.107],[-4.76,.659,16.99,1.36,.086],[-5.39,2.16,17.36,.747,.063]],orange)
  foil([[-5.39,2.16,17.36,.747,.063],[-5.519,2.54,17.41,.6,.031]],navy)
  foil([[-12.23,.726,.351,4.06,.27],[-15.94,1.59,6.19,1.596,.11]],white)
  for(let i=0;i<4;i++){
   let z=4.2+3.07*i,x=-3.07-.51*i,y=-1.02+i*.19
   add(new T.SphereGeometry(1,12,6).scale(1.661,.159,.18),silver,x,y,s*z)
  }
  lamp(-4.521,.356,16.83*s,s>0?0x72ff50:0xff1900)
  lamp(-5.82,2.544,17.41*s,0xffffff,true)
  // Two high bypass turbofans with brushed intake lips and individual swept blades.
  const z=s*5.546,y=-2.11
  add(new T.BoxGeometry(3.48,.91,.48).rotateZ(-.14),silver,2.49,-.951,z)
  const tube=(x,x2,r,r2,m)=>line([x,y,z],[x2,y,z],r,m,r2,54)
  tube(-.41,.85,.544,.823,iron);tube(.73,1.54,.89,1.199,silver)
  tube(1.54,2.41,1.199,1.32,navy);tube(2.41,2.64,1.32,1.34,teal)
  tube(2.64,2.711,1.34,1.341,white);tube(2.711,4.06,1.341,1.284,navy)
  tube(4.06,4.21,1.284,1.263,orange)
  function rim(x,r,w,m){
   add(new T.TorusGeometry(r,w,10,54).rotateY(PI/2),m,x,y,z)
  }
  rim(4.223,1.184,.102,silver);rim(4.23,1.07,.031,iron)
  tube(4.212,4.232,1.107,1.107,dark)
  let fan=new T.Group();fan.position.set(4.238,y,z)
  let blades=[]
  for(let i=0;i<23;i++)blades.push(new T.BoxGeometry(.058,.833,.096).translate(0,.646,.071).rotateX(2*PI*i/23))
  fan.add(new T.Mesh(mergeGeometries(blades),iron))
  ship.add(fan);fans.push(fan)
  tube(4.234,4.47,.278,.089,iron)
  if(s===1){
   foil([[-9.39,0,1.509,7.9,.34],[-12.26,0,2.24,4.51,.282],[-15.57,0,6.688,1.828,.151]],navy,true)
   foil([[-15.57,0,6.688,1.828,.151],[-15.896,0,7.099,1.597,.062]],orange,true)
  }
  for(const [x,h,r,m] of [[-15.16,4.15,.873,orange],[-15.179,4.16,.601,navy]]){
   add(new T.CircleGeometry(r,34),m,x,h,s*(m===navy?.276:.27))
  }
  line([-13.63,3.06,s*.321],[-16.89,4.39,s*.312],.186,teal,.052)
 }
 lamp(1.04,1.987,0,0xff1414,true);lamp(-1.17,-1.983,0,0xff1515,true)
 line([-17.87,.94,0],[-18.028,.94,0],.16,iron)
 for(let x of [-7.21,4.9])add(new T.BoxGeometry(.387,.292,.058).rotateZ(.431),silver,x,2.04,0)
 for(const [m,list] of parts){
  let mesh=new T.Mesh(mergeGeometries(list),m)
  mesh.castShadow=mesh.receiveShadow=true;ship.add(mesh)
 }
 ship.userData.pose=t=>{
  for(let f of fans)f.rotation.x=87*t
  for(let i=0;i<strobes.length;i++){
   let p=(t+i*.015)%1.13
   strobes[i].visible=p<.077||p>.163&&p<.21
  }
 }
 return ship
}
