// A seated traveller. +Z is her gaze axis. Head centre is at the group origin.
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

export function passenger(){
 const {PI,sin,cos,exp,sqrt,max,abs}=Math
 const root=new T.Group(), head=new T.Group(),body=new T.Group()
 root.add(head,body);root.name='Window seat'; head.name='Face'; body.name='Merino'
 const v=(...a)=>new T.Vector3(...a)
 const mat=(color,roughness=.65,metalness=0)=>new T.MeshStandardMaterial({color,roughness,metalness})
 const skin=mat(0xd98b61),nose=mat(0xdd8361),blush=mat(0xb95b41),freckle=mat(0xa4573c)
 const hair=mat(0x241921,.43),locks=mat(0x38212a,.46),shine=mat(0x57303a,.54)
 const iris=mat(0x824722,.35),lash=mat(0x21161f,.5),pupil=mat(0x140e17,.18)
 const enamel=mat(0xfff8eb,.45),glint=mat(0xffffff);glint.emissive.setHex(0xffffff)
 const wool=mat(0xf3a22b,.89),knit=mat(0xfab63d,.87),hem=mat(0xd77819,.86)
 const teal=mat(0x1caaa9,.32,.07),sea=mat(0x135961,.4),pad=mat(0x16313b,.72),gold=mat(0xeab25e,.27,.54)
 function mesh(g,m,x=0,y=0,z=0,parent=head){
   const o=new T.Mesh(g,m);parent.add(o);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o
 }
 function egg(m,x,y,z,a,b,c,p=head,n=24){
   return mesh(new T.SphereGeometry(1,n,n*.7|0).scale(a,b,c),m,x,y,z,p)
 }
 function tube(m,points,r,p=head,n=18){
   const curve=new T.CatmullRomCurve3(points.map(a=>v(...a)))
   return mesh(new T.TubeGeometry(curve,n,r,8,false),m,0,0,0,p)
 }
 function ring(m,x,y,z,r,b,p=head){
   return mesh(new T.TorusGeometry(r,b,10,40),m,x,y,z,p)
 }
 // Round cheeks, narrower temples and tapered jaw. Skin tone painted on vertices.
 function width(y){return .509*(1-.28*max(0,-y/.595)**2+.035*exp(-((y+.154)**2)/.006))}
 function zface(x,y){return .532*sqrt(max(0,1-(x/width(y))**2-(y/.595)**2))+.102*max(0,-y/.595)}
 const face=new T.SphereGeometry(1,80,60),pos=face.attributes.position,colors=[]
 for(let i=0;i<pos.count;i++){
   let y=pos.getY(i)*.595,x=pos.getX(i)*width(y),z=pos.getZ(i)*.532+.102*max(0,-y/.595)
   pos.setXYZ(i,x,y,z)
   const c=skin.color.clone().lerp(new T.Color(0xf0675c),z>0?.68*exp(-((abs(x)-.28)**2/.012+(y+.145)**2/.006)):0)
   colors.push(...c)
 }
 face.computeVertexNormals();face.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 const complexion=mat(0xffffff);complexion.vertexColors=true;mesh(face,complexion)
 egg(skin,0,-.092,.502,.066,.13,.059)
 egg(nose,0,-.148,.542,.081,.061,.073)
 // Hair swept back around a side part.
 egg(hair,0,.068,-.144,.556,.614,.518,head,40)
 egg(hair,0,.402,.037,.494,.27,.406,head,40)
 egg(locks,.052,.449,-.518,.333,.292,.335,head,34)
 for(let i=-2;i<=2;i++)egg(i%2?locks:hair,.045+.096*i,.483,-.515,.14,.28-.023*i*i,.315-.024*i*i).rotation.z=.22
 ring(teal,.045,.43,-.405,.253,.031)
 egg(locks,-.174,.368,.307,.366,.159,.152,head,38).rotation.z=.45
 egg(hair,.286,.343,.309,.25,.142,.161,head,38).rotation.z=-.74
 for(let j=0;j<4;j++){
   tube(j%2?hair:shine,[[.106,.5+.018*j,.345],[-.013,.394+.029*j,.458-.017*j],[-.235,.27+.035*j,.467-.015*j],[-.44,.195+.024*j,.298]],.007)
 }
 tube(locks,[[-.12,.339,.45],[-.275,.214,.457],[-.413,.172,.325],[-.438,.056,.273]],.017)
 const eyes=[]
 for(const s of [-1,1]){
   egg(blush,s*.046,-.18,.588,.021,.012,.014)
   for(let j=0;j<5;j++){
     const x=s*(.225+j*.03),y=-.134+.015*cos(j*4+s)
     egg(freckle,x,y,zface(x,y),.008,.007,.007,head,10)
   }
   egg(hair,s*.444,.21,.161,.088,.274,.161).rotation.z=s*.31
   egg(nose,s*.473,-.116,.018,.089,.149,.085)
   ring(gold,s*.474,-.304,.082,.062,.013).rotation.y=s*.43
   egg(gold,s*.478,-.249,.096,.025,.025,.024)
   // Headphone cushions, enamel outer shells, gold hardware.
   egg(pad,s*.516,-.029,-.008,.123,.229,.218)
   egg(sea,s*.592,-.018,-.01,.094,.206,.195)
   egg(teal,s*.64,-.018,-.01,.077,.183,.172)
   ring(gold,s*.687,-.018,-.01,.118,.009).rotation.y=PI/2
   egg(sea,s*.701,-.018,-.01,.024,.104,.104)
   for(let i=-2;i<=2;i++)egg(teal,s*.724,-.018,i*.025-.01,.005,.055-.014*abs(i),.006,head,10)
   egg(gold,s*.633,.113,.052,.042,.048,.031)
   const eye=new T.Group(),gaze=new T.Group(),brow=new T.Group()
   eye.position.set(s*.197,.002,.482)
   eye.rotation.y=s*.385
   head.add(eye,brow);eye.add(gaze)
   egg(enamel,0,0,0,.136,.123,.074,eye,32)
   egg(lash,0,0,.055,.082,.096,.027,gaze)
   egg(iris,0,-.003,.064,.073,.084,.025,gaze)
   egg(pupil,0,.008,.074,.056,.068,.022,gaze)
   egg(glint,-.023,.048,.095,.021,.021,.008,gaze,14)
   egg(glint,.024,-.022,.096,.009,.009,.006,gaze,10)
   tube(lash,[[-s*.131,.007,.009],[-s*.082,.094,.023],[0,.12,.021],[s*.09,.096,.024],[s*.138,.042,.018],[s*.159,.069,.012]],.012,eye)
   tube(locks,[[-s*.082,.111,.013],[0,.137,.015],[s*.079,.115,.02]],.004,eye)
   tube(lash,[[-s*.084,.008,0],[0,.025,-.007],[s*.073,.006,-.016],[s*.106,-.013,-.026]],.017,brow)
   brow.position.set(s*.198,.167,.485);brow.rotation.order='YXZ';brow.rotation.y=s*.42
   const lid=tube(lash,[[-s*.117,.006,.012],[0,-.021,.04],[s*.12,.006,.014],[s*.15,.029,.01]],.011)
   lid.position.copy(eye.position);lid.rotation.y=eye.rotation.y
   eyes.push({eye,gaze,brow,s,lid})
 }
 for(const [r,m,d] of [[.613,pad,.061],[.652,teal,.038]]){
  const path=Array.from({length:19},(_,i)=>[r*cos(i*PI/18),1.074*r*sin(i*PI/18),.006])
  tube(m,path,d,head,42)
 }
 // Garment, shoulder seams and ribbed collar.
 egg(skin,0,-.629,-.06,.226,.307,.226,body)
 egg(wool,0,-1.428,-.104,.786,.771,.434,body,36)
 for(let s of [-1,1]){
   egg(wool,.68*s,-1.54,-.084,.268,.73,.302,body).rotation.z=s*.212
   tube(hem,[[s*.46,-.878,.097],[s*.554,-.98,.151],[s*.594,-1.205,.169],[s*.594,-1.46,.19]],.013,body)
 }
 for(let i=0;i<3;i++){
   let collar=ring(i===1?knit:wool,0,-.714+.059*i,-.042,.32-.019*i,.068,body)
   collar.rotation.x=PI*.53
 }
 for(let j=0;j<35;j++){
   let a=2*PI*j/35
   tube(knit,[[.383*cos(a),-.724,.383*sin(a)-.04],[.359*cos(a),-.65,.36*sin(a)-.04],[.337*cos(a),-.589,.337*sin(a)-.04]],.011,body,4)
 }
 // Contoured mouth ribbons hug the jaw as the smile widens.
 const mouth=[0x8b3930,0x451822,0xfdf1dc,0xd85861].map(c=>{
   const matl=mat(c);matl.side=T.DoubleSide
   const o=mesh(new T.PlaneGeometry(1,1,28,1),matl);o.frustumCulled=false
   return o.geometry
 })
 function lips(t,happy){
   const w=happy?.168:.092+.019*sin(t*9),open=happy?.046+.011*sin(t*6):.042+.018*cos(t*7)
   mouth.forEach((geo,k)=>{
     const p=geo.attributes.position
     for(let i=0;i<=28;i++){
       const u=(i-14)/14, x=u*(w+[.018,0,-.011,-.029][k])
       const y=-.322+(happy?.074:-.012)*(x/w)**2
       const h=sqrt(max(0,1-u*u))*open
       const a=[h+.014*(1-u*u),h,h*.84,-h*.53][k], b=[-h-.023*(1-u*u),-h,h*(happy?.18:.61),-h*.981][k]
       for(const [id,f] of [[i,y+a],[i+29,y+b]])p.setXYZ(id,x,f,zface(x,f)+.013+k*.006)
     }
     p.needsUpdate=true;geo.computeVertexNormals()
   })
 }
 // Combine static components, keeping the face rig independent.
 function batch(parent){
   let byMat=new Map()
   for(let child of [...parent.children]){
     if(!child.isMesh||mouth.includes(child.geometry)||eyes.some(e=>e.lid===child))continue
     child.updateMatrix()
     const m=child.material
     if(!byMat.has(m))byMat.set(m,[])
     byMat.get(m).push(child.geometry.applyMatrix4(child.matrix));parent.remove(child)
   }
   for(let [m,list] of byMat)mesh(list.length===1?list[0]:mergeGeometries(list),m,0,0,0,parent)
 }
 batch(head);batch(body)
 root.userData.pose=(t,mood='worried')=>{
   let happy=mood==='happy',a=t-(happy?27.6:3),blink=exp(-(((a-(happy?.48:.8))/.064)**2))
   head.rotation.set((happy?.022:.075)+.045*sin(4*a),-.064*cos(3*a),.061*sin(3*a)+(happy?.039:-.062))
   head.position.y=.012*sin(t*4.8)
   body.position.y=.008*sin(t*3.8)
   for(const {eye,gaze,brow,s,lid} of eyes){
     lid.visible=blink>.65;eye.visible=!lid.visible
     eye.scale.y=max(.056,(1-blink)*(happy?.803:1.006))
     gaze.position.x=.016*sin(a*3.7)-s*.023
     gaze.position.y=happy?.001:-.005+.009*cos(4*a)
     brow.position.y=(happy?.162:.179)+.015*cos(6*a+s)
     brow.rotation.z=s*(happy?.055:-.375+.052*sin(4*a))
   }
   lips(t,happy)
 }
 root.userData.pose(3)
 return root
}
