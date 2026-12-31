// Section through the ARK. Local time 0..4s.
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {armor} from './armor.js'
import {soldier} from './crew.js'

export function cabin(){
 const scene=new T.Scene(), hull=new T.Group(), parts=[]
 const {PI,sin,cos,abs,exp,min,max}=Math
 const steel=0x5b6358, iron=0x303133, sand=0xb5a486, brass=0xcb8b40, red=0xb03225
 const v=(...p)=>new T.Vector3(...p)
 let seed=789
 const random=()=>((seed=Math.imul(seed,16807)>>>0)/4294967296)
 scene.background=new T.Color(0xacc5dc)
 scene.add(hull)
 function part(geo,color,x,y,z,a=0,b=0,r=0){
   geo.rotateX(a).rotateY(b).rotateZ(r).translate(x,y,z)
   const p=geo.attributes.position,n=geo.attributes.normal,uv=geo.attributes.uv,col=[]
   const tint=new T.Color(color)
   for(let i=0;i<p.count;i++){
    const light=.88+.11*n.getY(i)+.04*n.getX(i)+.08*random()
    col.push(tint.r*light,tint.g*light,tint.b*light)
    uv.setXY(i,p.getX(i)+p.getZ(i)*.62,p.getY(i)+p.getZ(i)*.47)
   }
   geo.setAttribute('color',new T.Float32BufferAttribute(col,3))
   parts.push(geo)
 }
 function box(c,x,y,z,w,h,d,r=0){part(new T.BoxGeometry(w,h,d),c,x,y,z,0,0,r)}
 function rod(c,x,y,z,r,h,axis='z',s=12){
   part(new T.CylinderGeometry(r,r,h,s),c,x,y,z,axis==='z'?PI/2:0,0,axis==='x'?PI/2:0)
 }
 function mesh(geo,mat,x,y,z,root=hull){
  const obj=new T.Mesh(geo,mat);obj.position.set(x,y,z);root.add(obj);return obj
 }
 function bulb(c,x,y,z,r){
   return mesh(new T.SphereGeometry(r,10,8),new T.MeshBasicMaterial({color:c}),x,y,z)
 }
 function texture(draw,size=256){
   const c=document.createElement('canvas');c.width=c.height=size
   draw(c.getContext('2d'))
   const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;return m
 }
 const glow=texture(g=>{
   let p=g.createRadialGradient(128,128,0,128,128,128)
   for(const [a,b] of [[0,'#fffeb9'],[.12,'#ffb135cb'],[.35,'#ff91275c'],[1,'#ff841200']])p.addColorStop(a,b)
   g.fillStyle=p;g.fillRect(0,0,256,256)
 })
 function lamp(x,y,z,size){
   bulb(0xffefb7,x,y,z,.049)
   const obj=new T.Sprite(new T.SpriteMaterial({map:glow,blending:T.AdditiveBlending,depthWrite:false}))
   obj.position.set(x,y,z+.064);obj.scale.setScalar(size);hull.add(obj)
   const light=new T.PointLight(0xffac58,1.72*size,2.1,1.6)
   light.position.set(x,y-.1,z+.1);hull.add(light)
   return obj
 }
 // Cut plates, stiffeners, track links and roof rails.
 box(0x52574d,0,1,-.84,8,2,.14)
 for(let i=-3;i<=3;i++){
  const x=i*.81
  box(0x7e7c64,x,1,-.76,.77,1.94,.035)
  box(iron,x+.4,1,-.728,.064,1.95,.071)
  for(let j=0;j<8;j++)rod(sand,x+.4,.19+.23*j,-.68,.014,.025,'z',6)
 }
 box(iron,0,.14,-.14,8,.17,1.64)
 box(0x8c8069,0,.26,-.12,8,.07,1.68)
 box(iron,0,2.02,-.08,8,.175,1.77)
 for(let i=-20;i<=20;i++){
  box(steel,i*.2,2.131,-.07,.185,.078,1.75)
  box(sand,i*.2,2.178,-.07,.055,.035,1.75)
  box(iron,i*.2,.003,.34,.18,.11,.6)
  box(0x645a44,i*.2,.016,.665,.15,.066,.064,-.05)
  for(const y of [.19,2.006])rod(sand,i*.2,y,.843,.017,.03,'z',6)
  for(let j=0;j<6;j++)box(steel,i*.2,.302,-.6+j*.23,.184,.017,.201)
 }
 for(const y of [.19,2.006]){
   box(steel,0,y,.79,8,.107,.08)
   for(let s of [-1,1])box(sand,0,y+s*.062,.8,8,.018,.108)
 }
 // Fuel and oil pressure dials.
 const needles=[]
 const gauge=texture(g=>{
  g.fillStyle='#171a19';g.fillRect(0,0,256,256);g.translate(128,128)
  for(let i=0;i<41;i++){
   let a=(i-20)*.12
   g.save();g.rotate(a)
   g.fillStyle=i<33?'#ffe5a1':'#f64223';g.fillRect(-2,-113,4,i%5?11:21)
   if(i%5===0){g.font='bold 19px sans-serif';g.textAlign='center';g.fillText(i*2,0,-67)}
   g.restore()
  }
  g.fillStyle='#ffe99d';g.font='bold 17px sans-serif';g.textAlign='center';g.fillText('PSI',0,64)
 })
 function dial(x,y,z,r){
   rod(iron,x,y,z,r*1.2,.065,'z',32)
   rod(brass,x,y,z+.042,r*1.1,.022,'z',32)
   mesh(new T.CircleGeometry(r,40),new T.MeshBasicMaterial({map:gauge}),x,y,z+.055)
   needles.push(mesh(new T.BoxGeometry(.01,r,.009).translate(0,r*.31,0),new T.MeshBasicMaterial({color:0xff6f28}),x,y,z+.069))
   rod(sand,x,y,z+.08,.017,.023)
 }
 box(0x374341,-.825,1.083,-.473,.94,1.01,.4)
 box(0x777766,-.825,1.083,-.254,.884,.964,.03)
 for(let i=0;i<2;i++)dial(-1.024+i*.406,1.327,-.232,.146)
 for(let i=0;i<5;i++){
   let x=-1.14+i*.156
   rod(iron,x,1,-.219,.055,.066)
   bulb(i===4?0xfa461c:i===3?0x8bea9f:0xffcf63,x,1,-.174,.034)
   rod(iron,x,.784,-.215,.051,.063)
   box(i>3?red:sand,x,.789,-.151,.025,.096,.049,sin(i*4)*.8)
 }
 for(let s of [-1,1]){
   for(let j=0;j<2;j++){
     const x=s*(1.42+j*.124)
     rod(j?brass:steel,x,1.07,-.512,.052,1.8,'y')
     for(let i=0;i<4;i++)rod(iron,x,.56+i*.39,-.512,.06,.07,'y')
   }
   for(let i=0;i<2;i++){
     const y=1.71+i*.11
     rod(i?brass:iron,s*.98,y,-.64,.032,1.8,'x')
     for(let j=0;j<5;j++)rod(steel,s*(.3+j*.33),y,-.64,.045,.041,'x')
   }
 }
 // Right-side radio and stowage rack.
 box(iron,1.065,.582,-.47,1.185,.52,.469)
 box(0x637061,1.065,.582,-.23,1.135,.47,.045)
 for(let i=0;i<11;i++)box(iron,.6+i*.031,.57,-.201,.015,.298,.02)
 for(let i=0;i<3;i++){
   for(let j=0;j<2;j++)rod(j?brass:iron,1.045+i*.173,.519+j*.172,-.191,.058,.069)
 }
 for(let j=0;j<2;j++){
   let y=.91+j*.382
   box(steel,1,y,-.493,1.115,.04,.457)
   rod(iron,1,y+.105,-.24,.018,1.169,'x')
   for(let i=0;i<5;i++){
     const x=.591+i*.198,h=.238+.09*random()
     rod([red,0x475a54,brass,0x8b9843,sand][(i+3*j)%5],x,y+.02+h/2,-.483,.088,h,'y',20)
     rod(sand,x,y+h+.023,-.483,.091,.021,'y')
     rod(0xdbc79b,x,y+.163,-.483,.09,.071,'y')
   }
 }
 for(let i=0;i<2;i++){
   const x=i?.84:-.59
   rod(iron,x,1.89,-.105,.113,.09,'y')
   rod(brass,x,1.844,-.105,.086,.033,'y')
 }
 const lights=[lamp(-.59,1.791,-.105,.88),lamp(.84,1.791,-.105,.65)]
 // Pressure regulator, steam-line unions and flywheel.
 for(let s of [-1,1]){
   let x=s*1.41
   rod(iron,x,1.13,-.22,.083,.5)
   rod(brass,x,1.13,.044,.054,.048)
   part(new T.TorusGeometry(.183,.017,7,28),red,x,1.13,.044)
   for(let i=0;i<3;i++)box(red,x,1.13,.044,.355,.021,.028,PI*i/3)
   for(let j=0;j<3;j++){
     const z=-.1-j*.108
     rod(steel,x,1.13,z,.13,.046)
     for(let k=0;k<6;k++)rod(brass,x+.105*sin(k*PI/3),1.13+.105*cos(k*PI/3),z+.027,.014,.018,'z',6)
   }
 }
 for(let x of [-1.23,-.42])for(let y of [.66,1.49])rod(sand,x,y,-.23,.017,.033,'z',6)
 for(let x of [-.59,.84]){
   for(let a=0;a<4;a++)rod(brass,x+.08*cos(a*PI/2),1.784,-.105+.08*sin(a*PI/2),.006,.105,'y')
   rod(brass,x,1.733,-.105,.082,.014,'y')
 }
 // Floating warm dust catches the lamps.
 const sparks=[]
 for(let i=0;i<56;i++){
   const x=(i%2?.82:-.63)+.74*(random()-.5), y=random(), z=random()*.41
   const scale=random()*.007+.002
   sparks.push({x,y,z,scale})
 }
 const dustGeo=new T.SphereGeometry(1,5,4), dust=new T.InstancedMesh(dustGeo,new T.MeshBasicMaterial({color:0xffdfa8,transparent:true,opacity:.57,depthWrite:false}),sparks.length)
 const transform=new T.Matrix4()
 dust.frustumCulled=false;hull.add(dust)
 // Curved hydraulic lines.
 for(let i=0;i<4;i++){
  const x=-1.1+.158*i
  const path=new T.CatmullRomCurve3([v(x,.623,-.42),v(x,.51,-.35),v(x+.06,.4,-.27),v(x+.18,.281,-.66)])
  part(new T.TubeGeometry(path,14,.019,7),i===1?red:iron,0,0,0)
 }
 // Ruddy earth in the trench under the tracks and cypress silhouettes beyond.
 box(0x755137,0,-1.304,0,20,1.95,20)
 for(let i=0;i<150;i++)part(new T.SphereGeometry(.02+random()*.15,6,5),[0x966744,0x735236,0x574432][i%3],random()*7-3.5,-.325,random()*7-2)
 box(0xbb834c,0,1,-6,20,2.1,1)
 for(let i=-7;i<=7;i++){
   const x=i*.65
   rod(0x805431,x,2.21,-5,.044,.84,'y')
   part(new T.SphereGeometry(1,8,10).scale(.35,1.2+random()*1.5,.35),0x48543c,x,2.53,-8)
 }
 for(let j=0;j<2;j++)box(0xbb8c56,0,2.2+j*.23,-5,14,.084,.04)
 const distance=texture(g=>{
   const sky=g.createLinearGradient(0,0,0,170)
   sky.addColorStop(0,'#8cb5d4');sky.addColorStop(1,'#fff1da')
   g.fillStyle=sky;g.fillRect(0,0,512,512)
   for(let i=0;i<320;i++){
     g.fillStyle='#fff9e628';g.beginPath()
     g.ellipse(random()*512,67+random()*91,random()*28,random()*7,0,0,PI*2);g.fill()
   }
   for(let j=0;j<3;j++){
     g.fillStyle=['#b4b5b6','#838e98','#756d52'][j]
     g.beginPath();g.moveTo(0,512)
     for(let i=0;i<512;i++)g.lineTo(i,138+j*31+13*sin(i*.04+j)+6*sin(i*.07+j)+3*random())
     g.lineTo(512,512);g.fill()
   }
 },512)
 mesh(new T.PlaneGeometry(31,31),new T.MeshBasicMaterial({map:distance}),0,1,-31)
 const contact=texture(g=>{
   const fade=g.createRadialGradient(128,128,0,128,128,128)
   fade.addColorStop(0,'#100a0bff');fade.addColorStop(1,'#100a0b00')
   g.fillStyle=fade;g.fillRect(0,0,256,256)
 })
 mesh(new T.PlaneGeometry(.98,.58).rotateX(-PI/2),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false}),.09,.315,.26)
 const oxide=texture(g=>{
   g.fillStyle='#ededed';g.fillRect(0,0,512,512)
   for(let i=0;i<29000;i++){
    g.fillStyle=i<4000?'#51301d30':'#29292742'
    g.fillRect(512*random(),512*random(),1+random()*2,i<4000?random()*14:2)
   }
 },512)
 oxide.wrapS=oxide.wrapT=T.RepeatWrapping
 const fittings=mesh(mergeGeometries(parts),new T.MeshStandardMaterial({map:oxide,vertexColors:true,roughness:.62,metalness:.24}),0,0,0)
 fittings.receiveShadow=true
 const sky=new T.HemisphereLight(0xbfd5fb,0x785c64,1.14)
 const sun=new T.DirectionalLight(0xffdfab,3.2)
 sun.position.set(-4,6,4)
 scene.add(sky,sun)
 const sherman=armor(false);scene.add(sherman)
 const driver=soldier('beret',0);hull.add(driver);driver.position.set(.084,.197,.236)
 const tea=[]
 for(let [n,when] of [1.35,2.38,2.7].entries()){
  for(let i=0;i<(n?12:7);i++){
   const s=i%2?-1:1, r=.011+random()*.023
   const bead=mesh(new T.SphereGeometry(r,10,8),new T.MeshPhongMaterial({color:0xc46617,shininess:15,specular:0xffca7a}),0,0,0)
   const speed=.65+random()*1.35, up=1.4+random()*(n?2:1.3)
   tea.push(t=>{
     let a=t-when-i*.005
     const y=1.25+.136*cos(2.4*when)+up*a-5.8*a*a
     bead.visible=a>=0&&y>.31
     bead.position.set((n?.175:.131)+s*(.068+speed*a),y,.34+a*.23)
     bead.scale.y=1+.36*abs(up-11.6*a)
     bead.rotation.z=-Math.atan2(s*speed,up-11.6*a)
   })
  }
 }
 scene.userData.pose=(t,camera)=>{
   const u=min(1,max(0,(t-.38)/2.43)),pull=min(1,max(0,(t-3.05)/.95))
   const ease=u*u*(3-2*u)-.64*pull*pull*(3-2*pull)
   sparks.forEach(({x,y,z,scale},i)=>{
    transform.makeScale(scale,scale,scale)
    transform.setPosition(x+.076*sin(3*t+i),.46+1.25*((y+t*.185)%1),z)
    dust.setMatrixAt(i,transform)
   })
   dust.instanceMatrix.needsUpdate=true
   const rumble=.7+.6*sin(t*11)**2
   const impact=[1.35,2.38,2.7].reduce((a,x)=>a+exp(-abs(t-x)*14),0)
   hull.position.y=(.004*rumble+.011*impact)*sin(t*61)
   hull.rotation.z=.003*sin(t*42)
   sherman.position.set(-2.72+1.83*t,2.19+hull.position.y,-.73)
   sherman.userData.pose(1.83*t)
   camera.fov=42-20.7*ease;camera.aspect=9/16;camera.near=.08;camera.far=250
   camera.position.set(-1.24+1.63*ease+.35*pull,1.42-.31*ease,8.13)
   camera.lookAt(-.21+.28*ease+.26*pull+.011*rumble*sin(68*t),1.31-.182*ease+(.012+.049*impact)*sin(47*t),0)
   camera.updateProjectionMatrix()
   driver.position.y=.197+impact*.085+.009*sin(t*46)
   driver.position.x=.084+.014*sin(t*39)
   driver.userData.pose(t,t<1.33?'smug':t<2.38?'worried':t<3.3?'shock':'calm','tea',camera)
   needles.forEach((o,i)=>o.rotation.z=.15+i*1.1+sin(14*t+i)*.4+sin(t*45)*.17+impact*.74)
   lights.forEach((o,i)=>o.material.opacity=.87+.11*cos(40*t+i)-.31*impact)
   tea.forEach(move=>move(t))
 }
 return scene
}
