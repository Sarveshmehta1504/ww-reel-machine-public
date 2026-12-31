// Dimensions in metres. The centre of each track run sits 1.13 m from centreline.
import * as T from 'three'
import {v,f} from './wheel.js'
const V=(...a)=>new T.Vector3(...a), pi=Math.PI, both=[-1,1]
const plate=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(v,3)).setIndex(f)
plate.computeVertexNormals()
const iron=0x494436, dark=0x28251f, track=0x413a32, edge=0x8f876d, brass=0xb9a072, red=0xb72d23, cream=0xece4cb
const drab=0x72744c, trim=0x545739, paint=0x656841
let seed=5719
function rand(){return (seed=Math.imul(48271,seed)>>>0)/4294967296}
// Tileable oxide stains, scratches, streaks and dust. Positions are projected in
// object space while batching the geometry to keep the grain fixed to each part.
function finish(){
 const n=512, data=new Uint8Array(n*n*4), noise=Float32Array.from({length:n*n},rand)
 function sample(x,y){
  const i=Math.floor(x), j=Math.floor(y), u=x-i, w=y-j
  function a(x,y){return noise[(y&511)*n+(x&511)]}
  return (1-w)*((1-u)*a(i,j)+u*a(i+1,j))+w*((1-u)*a(i,j+1)+u*a(i+1,j+1))
 }
 for(let i=0;i<n*n;i++){
  const x=i%n,y=i>>9
  const tarnish=sample(x/32,y/32)*.58+sample(x/8,y/8)*.27+noise[i]*.15
  const streak=sample(x/4,y/64)*.16+sample(x,y/16)*.07
  const c=Math.min(255,71+tarnish*144+streak*240+noise[i]*61)
  data.set([c,c*(tarnish<.31?.79:1),c*(tarnish<.31?.63:.98),255],i*4)
 }
 const map=new T.DataTexture(data,n,n)
 map.wrapS=map.wrapT=T.RepeatWrapping;map.generateMipmaps=true
 map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;map.needsUpdate=true
 return new T.MeshStandardMaterial({map,vertexColors:true,metalness:.15,roughness:.52,bumpMap:map,bumpScale:.003})
}
const steel=finish(), cube=new T.BoxGeometry(), up=V(0,1,0)
function batch(){
 const pos=[],idx=[],col=[],normal=[],uv=[]
 function add(g,c,x,y,z,w=1,h=1,d=1,r=0,tint=1){
  let q=r instanceof T.Quaternion?r:new T.Quaternion().setFromEuler(new T.Euler(0,0,r))
  let a=g.attributes.position,b=g.attributes.normal,start=pos.length/3,p=V(),m=V(),color=new T.Color(c).multiplyScalar(tint)
  for(let i=0;i<a.count;i++){
   p.fromBufferAttribute(a,i).multiply(V(w,h,d)).applyQuaternion(q)
   m.fromBufferAttribute(b,i).divide(V(w,h,d)).normalize().applyQuaternion(q)
   const k=h>.27&&g===cube?(.83+p.y/h*.44):1
   pos.push(p.x+x,p.y+y,p.z+z);normal.push(m.x,m.y,m.z);col.push(color.r*k,color.g*k,color.b*k)
   uv.push((p.x+x+.71*(p.z+z))*.64,(p.y+y+.73*(p.z+z)-.42*(p.x+x))*.64)
  }
  if(g.index)for(const i of g.index.array)idx.push(i+start)
  else for(let i=0;i<a.count;i++)idx.push(i+start)
 }
 function box(c,x,y,z,w,h,d,r=0,t=1){add(cube,c,x,y,z,w,h,d,r,t)}
 function rod(c,a,b,r,s=10,r2=r){
  const A=V(...a),B=V(...b),C=A.clone().lerp(B,.5)
  add(new T.CylinderGeometry(r2,r,A.distanceTo(B),s),c,...C,1,1,1,new T.Quaternion().setFromUnitVectors(up,B.sub(A).normalize()))
 }
 function geo(){
  const g=new T.BufferGeometry().setIndex(idx)
  for(const [key,arr,n] of [['position',pos,3],['normal',normal,3],['color',col,3],['uv',uv,2]])g.setAttribute(key,new T.Float32BufferAttribute(arr,n))
  return g
 }
 return {add,box,rod,geo}
}
const cache=new Map()
export function armor(ark=true){
 const root=new T.Group(), moves=[], key=ark?'ARK':'M4'
 root.name=key
 function mesh(id,b,count=0){
  const k=key+id
  if(!cache.has(k))cache.set(k,b.geo())
  const g=cache.get(k), obj=count?new T.InstancedMesh(g,steel,count):new T.Mesh(g,steel)
  obj.receiveShadow=obj.castShadow=true
  obj.name=id;root.add(obj);if(count)obj.frustumCulled=false
  return obj
 }
 const body=batch(), {box,rod,add}=body
 // Paired contact shadows, centered on the footprint of each tread.
 const maskKey='track-shadow'
 if(!cache.has(maskKey)){
  let size=64, a=new Uint8Array(size*size*4)
  for(let i=0;i<size*size;i++){
   let u=Math.abs(i%size-31.5)/32,w=Math.abs((i>>6)-31.5)/32
   a[4*i+1]=255*Math.min(1,4*(1-u))**2*Math.min(1,1.38*(1-w))**2
  }
  const map=new T.DataTexture(a,size,size,T.RGBAFormat)
  map.magFilter=map.minFilter=T.LinearFilter;map.needsUpdate=true
  cache.set(maskKey,new T.MeshBasicMaterial({alphaMap:map,transparent:true,color:0x140d08,depthWrite:false,opacity:.88}))
 }
 const ground=new T.InstancedMesh(new T.PlaneGeometry(ark?7.58:5.94,1.8),cache.get(maskKey),2)
 both.forEach((s,i)=>ground.setMatrixAt(i,new T.Matrix4().makeRotationX(-pi/2).setPosition(0,.033,s*1.13)))
 root.add(ground)

 const width=ark?.78:.55, half=ark?3.26:2.41, top=ark?1.92:1.36, radius=ark?.307:.346
 const flat=ark?2.75:1.94
 const path=[[-flat,.061],[flat,.061]]
 for(const s of [1,-1]){
  for(let i=0;i<=12;i++){
   const a=(-.28+(s===1?i:12-i)*.065)*pi
   path.push([s*(half-.08+.45*Math.cos(a)),top-.45+.45*Math.sin(a)])
  }
 }
 const lines=[];let total=0
 for(let i=0;i<path.length;i++){
  const [x,y]=path[i], [X,Y]=path[(i+1)%path.length],d=Math.hypot(X-x,Y-y)
  lines.push({x,y,u:(X-x)/d,v:(Y-y)/d,a:Math.atan2(Y-y,X-x),start:total,end:total+d})
  total+=d
 }
 const count=Math.round(total/.16), pitch=total/count, link=batch()
 link.box(track,0,0,0,pitch*.94,.073,width)
 link.box(0x746a56,0,-.046,0,.042,.028,width*.98)
 for(const s of both)link.box(iron,.048,0,s*width*.48,.082,.08,.082)
 const links=mesh('Running tracks',link,count*2), matrix=new T.Matrix4()
 moves.push(dist=>{
  for(let i=0;i<count;i++){
   const p=((i*pitch-dist)%total+total)%total, l=lines.find(j=>j.end>p)||lines[0]
   for(let j=0;j<2;j++)links.setMatrixAt(2*i+j,matrix.makeRotationZ(l.a).setPosition(l.x+l.u*(p-l.start),l.y+l.v*(p-l.start),both[j]*1.13))
  }
  links.instanceMatrix.needsUpdate=true
 })
 // Suspension bogies, spoked wheels, independent rotating wheel faces.
 const wheels=[]
 for(let j=0;j<(ark?10:6);j++){
  const x=ark?(j-4.5)*.575:(Math.floor(j/2)-1)*1.4+(j%2-.5)*.79
  wheels.push([x,radius+.09,radius])
 }
 for(const s of both)wheels.push([s*(half-.08),top-.45,.413])
 const face=batch()
 face.add(plate,0x817c59,0,0,0)
 face.rod(iron,[0,0,.14],[0,0,.27],.29,12,.23)
 face.rod(edge,[0,0,.27],[0,0,.32],.152,6)
 for(let i=0;i<6;i++){
  let a=i*pi/3,x=Math.cos(a)*.28,y=Math.sin(a)*.28
  face.rod(brass,[x,y,.14],[x,y,.2],.042,5)
 }
 const rotating=mesh('Sculta | wheel castings',face,wheels.length*2)
 for(const [x,y,r] of wheels){
  for(const s of both){
   rod(dark,[x,y,s*(1.13-width*.44)],[x,y,s*(1.13+width*.38)],r,18)
   if(y<.5){
    rod(iron,[x,y,s*1.1],[x+.15,.94,s*1.1],.105)
    box(iron,x,.97,s*1.13,.39,.81,width*.68)
   }
  }
 }
 moves.push(d=>{
  let i=0
  for(const [x,y,r] of wheels)for(const s of both){
   matrix.makeRotationZ(-d/r).multiply(new T.Matrix4().makeRotationY(s<0?pi:0)).scale(V(r,r,r))
   rotating.setMatrixAt(i++,matrix.setPosition(x,y,s*(1.13+width*.42)))
  }
  rotating.instanceMatrix.needsUpdate=true
 })
 box(trim,0,ark?1.08:.951,0,half*2,ark?1.41:1.08,1.8)
 function marking(x,y,z,s,size){
  box(red,x,y,z,size,size,.018)
  for(let i of both){
   let X=x+i*.153*size
   for(let j of [-1,0,1])box(cream,X,y+j*.225*size,z+s*.012,.228*size,.058*size,.007)
   for(let j of both)box(cream,X+j*i*.086*size,y+j*.113*size,z+s*.012,.058*size,.218*size,.007)
  }
 }
 function hatch(x,y,z,r){
  rod(dark,[x,y-.032,z],[x,y+.017,z],r,32)
  rod(0x121412,[x,y+.016,z],[x,y+.022,z],r*.86,32)
  let cap=batch()
  cap.rod(drab,[-r,-.02,0],[-r,.026,0],r,32)
  cap.box(iron,-r,.08,0,.038,.028,.18)
  for(const t of both)cap.box(iron,-r,.055,t*.08,.038,.062,.02)
  let lid=mesh('Access hatch',cap)
  lid.position.set(x+r,y+.044,z)
  root.userData.open=b=>{lid.rotation.z=b?-2.76:0}
  root.userData.open(ark)
 }
 if(ark){
  box(trim,0,1.921,0,7.6,.41,2.1)
  box(iron,0,2.112,0,7.58,.11,1.25)
  for(let i=-3;i<=3;i++){
   const x=i*1.08
   box(drab,x,2.17,0,1.064,.06,1.19,0,1-.026*Math.abs(i))
   for(const s of both)for(const t of both){
    rod(edge,[x+s*.47,2.198,t*.536],[x+s*.47,2.216,t*.536],.021,6)
   }
  }
  for(let x of [-1.06,.02,2.99]){
   box(iron,x,2.2,0,.8,.013,.88);box(paint,x,2.211,0,.763,.02,.84)
   for(let s of both)box(iron,x+s*.29,2.235,.36,.116,.032,.046)
  }
  for(const s of both){
   box(track,0,2.03,s*1.13,7.55,.169,1.03)
   box(trim,0,1.4,s*1.52,6.99,1.07,.12)
   for(let i=-4;i<=4;i++){
    let x=i*.78
    box(paint,x,1.49,s*1.594,.761,1.04,.051,0,.91+.04*(i%3))
    for(const a of both)for(const b of both)rod(edge,[x+a*.313,1.48+b*.432,s*1.61],[x+a*.313,1.48+b*.432,s*1.637],.026,6)
   }
   // Louvered radiator, towing shackles and winch return alongside the armour.
   box(dark,-1.55,1.51,s*1.636,1.19,.69,.046)
   for(let j=0;j<8;j++)box(drab,-1.55,1.224+j*.081,s*1.672,1.15,.054,.072)
   for(let t of both){
    let x=t*3.68
    box(iron,x,1.34,s*.592,.31,.36,.17)
    add(new T.TorusGeometry(.111,.03,6,16),edge,x+t*.14,1.18,s*.592)
    rod(iron,[1.42*t,1.96,s*1.661],[3.13*t,1.78,s*1.661],.022,6)
    box(dark,t*3.792,1.91,s*.39,.051,.144,.34)
    box(s>0?0xb92e19:cream,t*3.825,1.91,s*.39,.025,.085,.234)
   }
   for(let i=0;i<36;i++){
    let x=rand()*6.71-3.355
    box(i%4===1?iron:0xa59e7e,x,1.975-rand()*.044,s*1.621,rand()*.19+.018,.005+rand()*.013,.005,rand()*.19-.095)
   }
   marking(2.34,1.56,s*1.63,s,.41)
   for(let i=-23;i<=23;i++){
    box(iron,.16*i,2.13,s*1.13,.144,.082,.979,0,.95+rand()*.19)
    box(0x837961,.16*i,2.177,s*1.13,.04,.039,.98)
   }
   for(let t of both)box(drab,0,2.121,s*1.13+t*.49,7.59,.146,.064)
   for(let i=0;i<12;i++)box(iron,-2.88+i*.107,2.209,s*.271,.055,.035,.413)
   // Ramp geometry in its local hinge frame, +X extending outward.
   const ramp=batch()
   for(let t of both){
    let z=t*1.13
    for(let a of both){
     const Z=z+a*.475
     ramp.box(paint,2,-.132,Z,4,.242,.094)
     for(let h of [-.242,-.038])ramp.box(drab,2,h,Z,4,.044,.124)
     for(let j=0;j<11;j++)ramp.box(drab,.19+j*.354,-.128,Z,.049,.234,.154)
    }
    for(let j=0;j<23;j++){
     ramp.box(iron,.102+j*.171,-.081,z,.153,.122,.893,0,1+.12*rand())
     ramp.box(0x776f5e,.1+j*.171,-.014,z,.062,.03,.894)
    }
    for(let j=0;j<5;j++)ramp.box(cream,3.81,-.007,z+(j-2)*.174,.19,.022,.082,-.018)
    ramp.rod(trim,[0,-.104,z-.573],[0,-.104,z+.573],.114,14)
    for(let k of both)ramp.rod(edge,[0,-.104,z+k*.57],[0,-.104,z+k*.594],.077,8)
   }
   const pivot=mesh('Deployable trackways',ramp)
   pivot.position.set(s*3.8,2.2,0);pivot.rotation.order='YXZ';pivot.rotation.y=s<0?pi:0
   const cable=batch()
   for(let t of both)cable.rod(iron,[0,0,t*1.627],[1,0,t*1.627],.016,6)
   const lines=mesh('Rigging',cable)
   lines.position.set(s*1.41,2.18,0)
   moves.push((d,a,b)=>{
    let angle=s===1?a:b
    pivot.rotation.z=angle
    const x=s*(2.39+3.46*Math.cos(angle)), y=3.46*Math.sin(angle)
    lines.visible=angle>.02
    lines.rotation.z=Math.atan2(y,x);lines.scale.x=Math.hypot(x,y)
   })
  }
  // Stencilled deck chevrons, cable ties, grab handles and hinge pins.
  for(const s of both){
   for(let j=0;j<2;j++)rod(cream,[-3.51+.23*j,2.205,s*.365],[-3.33+.23*j,2.205,0],.028,6)
   for(let x of [-1.07,.03,3]){
    for(let t of both)box(iron,x+t*.107,2.245,s*.277,.023,.05,.026)
    box(edge,x,2.272,s*.277,.237,.024,.027)
   }
   for(let j=0;j<35;j++)box(j%3?edge:iron,rand()*7.44-3.72,2.201,s*(.546+.035*rand()),rand()*.106,.002,.006+rand()*.017)
  }
  rod(iron,[1.79,2.199,0],[1.79,2.214,0],.445,36)
  box(dark,1.17,2.222,-.21,.24,.04,.157)
  for(let j=0;j<4;j++)box(brass,1.073+j*.06,2.244,-.157,.018,.012,.034)
  hatch(1.79,2.2,0,.403)
  rod(red,[.39,2.274,.46],[.89,2.274,.46],.072,14)
  for(let x of [.48,.82])rod(iron,[x,2.274,.46],[x+.045,2.274,.46],.077,12)
  const lever=batch()
  lever.rod(iron,[0,0,0],[.14,.43,0],.022,10)
  lever.add(new T.SphereGeometry(.067,12,8),red,.14,.43,0)
  const release=mesh('Ramp release',lever)
  release.position.set(1.17,2.23,-.21)
  root.userData.release=t=>release.rotation.z=-t*.78
 }else{
  box(trim,-.34,1.535,0,4.52,.687,2.75)
  box(paint,-.391,1.912,0,4.47,.19,2.77)
  box(drab,2.163,1.568,0,1.252,.217,2.762,-.64)
  box(trim,-2.564,1.612,0,.402,.82,2.755,.212)
  for(const s of both){
   box(trim,0,1.373,s*1.14,5.62,.096,.658)
   box(drab,-.365,1.695,s*1.388,4.52,.596,.048)
   const cheek=new T.Shape()
   cheek.moveTo(1.84,1.395);cheek.lineTo(2.648,1.395);cheek.lineTo(1.84,1.996);cheek.closePath()
   add(new T.ExtrudeGeometry(cheek,{depth:.043,bevelEnabled:false}),drab,0,0,s*1.387-.021)
   for(let i=-1;i<=1;i++){
    const x=i*1.4
    box(paint,x,.902,s*1.373,.473,.392,.151)
    for(let t of both){
     rod(edge,[x+t*.31,.53,s*1.406],[x+t*.1,.921,s*1.403],.068,7)
     rod(iron,[x+t*.31,.53,s*1.411],[x+t*.31,.53,s*1.488],.084,8)
    }
    rod(track,[x,1.115,s*.963],[x,1.115,s*1.268],.144,10)
    box(paint,x,1.71,s*1.422,1.072,.43,.059)
   }
   marking(1.485,1.71,s*1.465,s,.359)
   for(let x of [-2.34,-1.87,-1.4])box(paint,x,2.212,s*.968,.362,.434,.24)
   rod(iron,[-1.903,2,.773*s],[-1.903,2.58,.773*s],.026,6)
   rod(trim,[1.589,1.998,s*.572],[1.589,2.081,s*.572],.274,14)
   rod(iron,[1.907,1.923,s*1.09],[2.167,1.954,s*1.09],.121,12)
   rod(cream,[2.167,1.954,s*1.09],[2.18,1.956,s*1.09],.093,12)
  }
  // Padded straps, turret periscope and cast transmission cover.
  rod(paint,[2.295,.94,-.846],[2.295,.94,.846],.43,20)
  for(const t of both){
   box(iron,2.566,1.089,t*.476,.31,.096,.115)
   add(new T.TorusGeometry(.082,.029,6,12),edge,2.727,1.06,t*.476)
   box(iron,.274,2.95,t*.372,.188,.123,.216)
   box(0x232532,.365,2.972,t*.372,.02,.064,.17)
   box(drab,.28,3.022,t*.372,.218,.041,.26)
   for(let x of [-2.34,-1.87,-1.4]){
    box(iron,x,2.446,t*.968,.215,.03,.12)
    for(let a of [-1,1])box(brass,x+a*.09,2.231,t*1.091,.024,.38,.018,a*.544)
   }
   for(let j=0;j<15;j++)rod(edge,[-2.47+.264*j,1.916,t*1.4],[-2.47+.264*j,1.916,t*1.428],.022,6)
   for(let j=0;j<27;j++)box(edge,rand()*4.14-2.3,1.997,t*(1.351+rand()*.05),rand()*.144,.014,.013)
  }
  // Stowed rolls, engine ventilation and cast turret.
  for(let i=0;i<9;i++)box(iron,-2.541+i*.136,2.014,0,.078,.037,1.391)
  rod(0x726040,[-2.422,2.183,-1.258],[-2.422,2.183,1.258],.168,14)
  for(const s of both)rod(iron,[-2.422,2.183,s*.793],[-2.422,2.183,s*.877],.176,14)
  rod(iron,[0,1.991,0],[0,2.112,0],1.051,28)
  const shape=[[0,0],[.91,0],[1,.11],[1.017,.49],[.963,.689],[.884,.785],[.736,.836],[0,.836]]
  add(new T.LatheGeometry(shape.map(p=>new T.Vector2(...p)),36),drab,-.083,2.104,0,1.213,1,1)
  rod(paint,[.868,2.511,0],[1.354,2.55,0],.455,20,.351)
  rod(trim,[1.293,2.557,0],[1.786,2.579,0],.209,16,.154)
  rod(drab,[1.773,2.579,0],[3.917,2.688,0],.102,14,.081)
  rod(iron,[3.919,2.688,0],[3.928,2.688,0],.062,14)
  rod(iron,[-1.098,2.601,-.397],[-1.416,4.177,-.397],.012,6)
  for(let s of both){
   // White recognition star on the turret flank.
   const star=new T.Shape()
   for(let k=0;k<10;k++){
    const a=k*pi/5,r=k%2?.102:.248
    star[k?'lineTo':'moveTo'](r*Math.sin(a),r*Math.cos(a))
   }
   star.closePath()
   add(new T.ExtrudeGeometry(star,{depth:.014,bevelEnabled:false}),cream,-.08,2.492,s*1.016-.007)
  }
  hatch(-.47,2.94,.28,.32)
 }
 mesh('Hull and fittings',body)
 root.userData.pose=(distance=0,a=1.36,b=1.36)=>{for(const update of moves)update(distance,a,b)}
 root.userData.pose()
 return root
}
