import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const {sin,cos,abs,max,min,PI}=Math,cl=x=>max(0,min(1,x)),ease=x=>.5-.5*cos(PI*cl(x))
export function studio(w){const id=10;
 const s=new T.Scene,r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}),camera=new T.PerspectiveCamera(42,9/16,.025,140)
 r.setSize(w,w*16/9)
 const dark=[1,2,12,13].includes(id),facets=id===12||id===2,night=id===13
 s.background=new T.Color(night?0x496382:dark?0x201931:0xffdbad)
 r.shadowMap.enabled=!night;r.shadowMap.type=T.PCFShadowMap
 const sun=new T.DirectionalLight(dark?0xffd49c:0xffedd4,night?1.6:dark?2.2:2.15)
 sun.position.set(-3.5,5,4);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024)
 Object.assign(sun.shadow.camera,{left:-3,right:3,bottom:-3,top:3,near:.1,far:16});sun.shadow.bias=-.0005;sun.shadow.normalBias=.008
 const back=new T.DirectionalLight(dark?0x9ccfff:0xffce82,2.25);back.position.set(3,4,-4)
 s.add(sun,back,new T.HemisphereLight(dark?0xcce3ff:0xfffaff,dark?0x976b9e:0xfed5aa,dark?1.02:1.95))
 const ink=0x201923,iv=0xfff0d5,red=0xba302b,gold=0xffad27,wood=0x9b5130,teal=0x137572,hair=0x221626
 const box=new T.BoxGeometry,ball=new T.SphereGeometry(1,20,14),cache=new Map
 function put(g,m,x=0,y=0,z=0){g.add(m);m.position.set(x,y,z);return m}
 const G=(g,...a)=>put(g,new T.Group,...a)
 function mesh(g,geo,col,...a){
 if(!col.isMaterial&&!cache.has(col))cache.set(col,new T.MeshStandardMaterial({color:col,roughness:.32,flatShading:facets}))
 let m=put(g,new T.Mesh(geo,col.isMaterial?col:cache.get(col)),...a);m.castShadow=m.receiveShadow=!col.isMaterial;return m}
 function B(g,col,x,y,z,a,b,d,h=0){let m=mesh(g,h?new RoundedBoxGeometry(a,b,d,2,h):box,col,x,y,z);if(!h)m.scale.set(a,b,d);return m}
 function O(g,col,x,y,z,a,b=a,d=a){let m=mesh(g,ball,col,x,y,z);m.scale.set(a,b,d);return m}
 function rod(g,col,a,b,R,end=R){let u=new T.Vector3(...a),v=new T.Vector3(...b).sub(u),m=mesh(g,new T.CylinderGeometry(end,R,v.length(),facets?7:18),col,...u.addScaledVector(v,.5).toArray());m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize());return m}
 const ring=(g,col,x,y,z,R,h)=>mesh(g,new T.TorusGeometry(R,h,8,40),col,x,y,z)
 const glow=color=>new T.MeshBasicMaterial({color})
 function label(g,x,y,z,W,H,lines,bg='#191731',fg='#ffe3a7',face='Arial'){
 let a=document.createElement('canvas');a.width=768;a.height=Math.round(H/W*768)
 let ctx=a.getContext('2d');ctx.fillStyle=bg;ctx.fillRect(0,0,768,a.height)
 lines.forEach((v,i)=>{let dy=a.height/lines.length
 ctx.font='bold '+min(145,dy*.6)+'px '+face;ctx.fillStyle=i===0?fg:fg;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(v,384,(i+.5)*dy,703)})
 let tx=new T.CanvasTexture(a);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4
 return mesh(g,new T.PlaneGeometry(W,H),new T.MeshBasicMaterial({map:tx}),x,y,z)}
 function light(x,y,z,col,intensity){return put(s,new T.PointLight(col,intensity,5),x,y,z)}
 function cup(g,x,y,z,col){rod(g,col,[x,y,z],[x,y+.17,z],.068,.091);ring(g,col,x+.086,y+.09,z,.057,.014);O(g,0x37191b,x,y+.17,z,.081,.006,.081)}
 function plant(g,x,y,z){rod(g,0xba5335,[x,y,z],[x,y+.23,z],.1,.15)
 for(let n=0;n<9;n++)O(g,[0x367c55,0x75ae4e,0x165e55][n%3],x+.115*cos(n*8),y+.35+.04*sin(n*5),z+.11*sin(n*8),.055,.223,.05).rotation.z=-.86*cos(n*8)}
 function look(x,y,z,a,b,d,f=40,roll=0){camera.position.set(x,y,z);camera.lookAt(a,b,d);camera.fov=f;camera.updateProjectionMatrix();camera.rotateZ(roll)}
 // Each puppet has independently articulated shoulders, elbows, neck, eyelids, gaze and brows.
 function actor(kind,x,z,turn,scale=1){
 let [skin,coat,locks,wide,tall,eye,female,glasses]={
 flatmate:[0xb36442,0x39667b,0x271824,.86,1,.82,0,0],chef:[0xd7905d,0x98314d,0x512926,.92,.94,.9,0,1],
 dev:[0xa95d37,0xeb6e26,0x241721,1,.96,.74,0,0],baker:[0xe8a56f,0x5e92bf,0x392323,1.27,1.12,1.26,1,1],
 boss:[0xca7d49,0x653584,0x211923,1.14,1.05,.78,0,0],clerk:[0xc47e50,0x309674,0x2d1c21,.86,1.05,.94,0,1],
 coder:[0xff9965,0x914432,0xbc3518,1.17,1.02,1.01,0,1],boy:[0x905335,0x2b424e,0x1b1420,.84,1,.9,0,0],
 woman:[0xffbf8d,0x057c90,0x25182c,.92,1,1,1,0],extra:[0xf3aa79,0x55765c,0x342030,.85,1,.85,0,0],
 trek:[0xac6246,0xcf461c,0x361f18,.87,.95,.71,0,0]}[kind]
 if(id===1){wide*=.92;tall*=.96;eye*=.8}
 if(id===14){wide*=1.1;tall*=1.026;eye*=1.23}
 let q=G(s,x,0,z);q.rotation.y=turn;q.scale.setScalar(scale)
 let body=G(q,0,.78,0),head=G(body,0,.91,0);head.scale.set(wide,tall,1)
 let eyes=[],arms=[],legs=[]
 let bald=kind==='boss',clay=kind==='baker',fancy=['woman','boy','extra'].includes(kind)
 for(let j of [-1,1]){
 let l=G(q,j*.119,.82,0);legs.push(l)
 rod(l,0x212636,[0,0,0],[0,-.73,0],.119,.086);B(l,ink,0,-.751,.047,.192,.14,.311,.05)
 let a=G(body,j*.244,.439,0),el=G(a,0,-.345,0);arms.push([a,el])
 O(a,coat,0,0,0,.11)
 rod(a,coat,[0,0,0],[0,-.355,0],.108,.078);O(el,coat,0,0,0,.079)
 rod(el,coat,[0,0,0],[0,-.285,0],.08,.068);rod(el,iv,[0,-.27,0],[0,-.295,0],.072)
 O(el,skin,0,-.371,0,.079,.104,.06);O(el,skin,-j*.058,-.362,.035,.034,.062,.036)
 for(let i=-1;i<=1;i++)O(el,skin,.039*i,-.445,.006,.025,.044,.037)
 O(head,skin,j*.301,-.015,0,.06,.088,.06)
 if(female)ring(head,gold,j*.32,-.109,.023,.037,.008)
 }
 rod(body,coat,[0,-.05,0],[0,.446,0],female?.189:.25,.282);O(body,coat,0,.428,0,.295,.111,.277)
 rod(body,skin,[0,.446,0],[0,.694,0],.107)
 if(fancy||bald||kind==='clerk'){
 for(let j of [-1,1])B(body,iv,j*.081,.451,.256,.129,.16,.033,.014).rotation.z=j*.45
 for(let i=0;i<4;i++)O(body,bald?gold:iv,0,.331-i*.085,.28-i*.006,.015)
 }else{O(body,coat,0,.502,-.038,.278,.102,.263)
 for(let j of [-1,1])rod(body,iv,[j*.101,.49,.244],[j*.101,.24,.286],.009)}
 if(true)B(head,skin,0,.018,0,.652,.67,.562,.133)
 else O(head,skin,0,.01,0,.316,.362,.294)
 O(head,skin,0,-.114,.045,.26,.229,.242)
 O(head,skin,0,-.053,.322,.048,.057,.056)
 for(let j of [-1,1]){
 let e=G(head,j*.117,.015,.286)
 O(e,0xfff6e5,0,0,0,.074*eye,.078*eye,.041)
 let pupil=G(e,0,0,.039)
 O(pupil,0x321b1a,0,0,0,.039*eye,.05*eye,.018)
 O(pupil,ink,0,0,.014,.024*eye,.039*eye,.011)
 O(pupil,glow(0xffffff),-.011,.016,.024,.009)
 let brow=O(head,locks,j*.116,.118,.295,.087,.022,.026);eyes.push({j,e,pupil,brow})
 if(glasses){
 if(kind==='coder'){for(let f of [-1,1]){B(head,ink,j*.118,.013+.088*f,.33,.207,.019,.023);B(head,ink,j*.118+.1*f,.013,.33,.018,.188,.02)}}
 else ring(head,kind==='chef'?gold:ink,j*.119,.013,.331,.108,.012)
 B(head,ink,0,.018,.331,.044,.016,.012)
 }
 if(['boss','chef'].includes(kind))O(head,locks,j*.07,-.108,.303,.088,.032,.033).rotation.z=-j*.25
 if(female)O(head,0xe77762,j*.181,-.081,.227,.043,.021,.012)
 }
 if(kind==='woman'){
 for(let sign of [-1,1]){
 for(let n=0;n<3;n++)rod(head,ink,[sign*(.155+n*.012),.069-n*.008,.303],[sign*(.189+n*.01),.091-n*.007,.303],.004)
 }
 for(let n=0;n<17;n++){let phase=n*.19;O(body,iv,.206*cos(phase),.526-.156*sin(phase),.216+.075*sin(phase),.018)}
 }
 if(kind==='boy'){for(let n of [-1,1])O(body,0x8b122a,.044*n,.483,.303,.062,.047,.023).rotation.z=n*.28;O(body,red,0,.48,.32,.03)}
 if(kind==='flatmate'){
 for(let n of [-1,1])for(let k=0;k<3;k++)rod(body,iv,[.19*n,.455,.188],[.235*n,.42-k*.022,.158],.005)
 for(let n=0;n<15;n++)O(head,0x1b1420,(n-7)*.035,.271+.027*sin(2*n),.191,.061,.072+.039*sin(n*8),.088)
 }
 let mouth=G(head,0,-.171,.287);O(mouth,0x4a1520,0,0,0,.073,.046,.018);O(mouth,0xed6468,0,-.02,.013,.051,.019,.009);O(mouth,iv,0,.02,.013,.061,.014,.009)
 B(head,locks,0,.255,-.061,.692,.363,.534,.095)
 if(kind==='trek'){O(head,0x802a1a,0,.27,0,.353,.227,.329);rod(head,0xff670e,[0,.172,0],[0,.26,0],.344)}
 else if(bald){for(let j of [-1,1])O(head,locks,j*.285,.086,-.09,.05,.154,.15)}
 else if(kind==='woman'){for(let j of [-1,1])for(let i=0;i<7;i++)O(head,locks,j*(.305+.033*sin(i)),.21-i*.108,-.043,.117,.15,.192)
 for(let i=0;i<11;i++)O(head,locks,(i-5)*.049,.286+.04*cos(i),.164,.112,.144,.098).rotation.z=.53}
 else if(kind==='clerk'){for(let i=0;i<7;i++)mesh(head,new T.ConeGeometry(.097,.224,6),locks,(i-3)*.068,.399+.035*sin(i),.066).rotation.z=.37}
 else if(kind==='dev'){B(head,0x25534f,0,.317,0,.704,.175,.619,.06);B(head,0x25534f,0,.25,.318,.64,.041,.283,.027)}
 else{for(let i=0;i<12;i++){let n=(i-5.5)*.047
 O(head,locks,n,.275+.047*cos(n*7)+.014*sin(i*3),.147,.088,.105+(kind==='coder'?.09:.017)*abs(sin(i)),.109).rotation.z=kind==='coder'?-1:.7}
 if(clay)O(head,locks,0,.455,-.091,.189,.186,.19)
 if(kind==='chef'){B(head,locks,0,.336,.216,.707,.172,.315,.073).rotation.z=.09
for(let j of [-1,1]){B(head,0xb69e8a,j*.313,.164,0,.065,.216,.372,.029)
B(body,0xffc742,j*.157,.26,.256,.057,.57,.028,.012).rotation.z=j*.129
for(let k=0;k<9;k++)B(body,ink,j*(.125+k*.008),.49-k*.057,.274,.031,.007,.01)}
}}
 if(kind==='flatmate'||kind==='boy')for(let j of [-1,1])O(head,locks,.252*j,.153,.026,.082,.176,.151)
 function act(t,vol,mood=0,gesture=0,glance=0,walk=0){
 body.position.y=.78+.009*sin(3*t+x)+walk*.038*abs(sin(8*t))
 head.rotation.set(.042*sin(t*4)+.064*vol-.086*mood,glance+.045*sin(2*t),.05*sin(3*t+x)+.112*mood)
 mouth.scale.set(1-.42*abs(mood),.13+vol+max(0,mood)*.33,1)
 eyes.forEach(({j,e,pupil,brow},n)=>{
 e.scale.y=(1+.23*mood)*(1-.967*Math.pow(max(0,cos(2.4*t+x)),95))
 pupil.position.x=.015*sin(t*2.5)+.022*glance
 brow.rotation.z=-j*(mood*.36+.08*sin(6*t));brow.position.y=.128+.04*mood+.009*sin(t*7)
 let [a,el]=arms[n],g=gesture*(j>0?1:.48)
 a.rotation.set(-.14-g*.76+j*walk*.64*sin(8*t),0,j*(.137+.33*g+.025*sin(3*t)))
 el.rotation.x=-.22-g*(1.43+.19*sin(5*t));legs[n].rotation.x=-j*walk*.61*sin(8*t)
 })
 }
 return {q,act,body,head,arms}
 }

 const A=actor('chef',-.447,0,.15,1.04),M=actor('woman',.455,0,-.18,1),C=actor('dev',0,0,0,1.05)
 for(const a of [A,M,C])a.head.scale.multiplyScalar(1.11)
 O(M.head,red,0,.147,.298,.019)
 for(let j of [-1,1])O(C.head,ink,j*.069,-.114,.305,.082,.026,.022).rotation.z=-j*.26
 const shop=G(s),tea=G(s),lab=G(s),notice=G(s)
 const mango=0xffac21,sea=0x066b6f,wine=0x932341,plum=0x311c3d,cream=0xffe5be
 function room(g,stall){
 B(g,stall?0xee9a4c:0x40988c,0,1.6,-1.04,8,5,.1)
 B(g,wood,0,-.07,0,8,.12,7)
 B(g,stall?wine:sea,0,2.365,-.921,3.34,.62,.105,.04)
 label(g,0,2.358,-.864,3.21,.505,[stall?'RAFIQ   •   CHAI':'KAKA   /   TAILORS'],stall?'#91213e':'#076665','#ffe6a7')
 for(let j of [-1,1]){
 B(g,mango,0,2.36+j*.31,-.843,3.4,.024,.038)
 for(let k=0;k<4;k++)B(g,wood,j*(1.33+.085*k),1.36,-.87,.044,2.55,.09)
 for(let k=0;k<3;k++){
 let y=.52+.491*k
 B(g,wood,j*1.04,y,-.71,.83,.051,.46,.014)
 for(let b=0;b<3;b++){
 let x=j*(.78+b*.223)
 if(stall){rod(g,[sea,0x961d2d,cream][b],[x,y,-.62],[x,y+.31,-.62],.094);rod(g,gold,[x,y+.31,-.62],[x,y+.35,-.62],.1)}
 else{B(g,[cream,sea,mango,wine,plum][(k+b)%5],x,y+.199,-.642,.205,.359,.287,.043)
 B(g,0xffc968,x,y+.117,-.494,.184,.022,.014)}
 }}
 rod(g,ink,[j*.951,2.46,-.337],[j*.951,3.16,-.337],.012)
 rod(g,stall?sea:wine,[j*.951,2.36,-.337],[j*.951,2.574,-.337],.181,.062)
 O(g,glow(0xffefac),j*.951,2.356,-.337,.108,.062,.108)
 }
 B(g,0xc16c42,0,.545,.747,4,.97,.639,.063)
 B(g,0xf1ae67,0,1.035,.69,4,.079,.852,.028)
 for(let j=-16;j<=16;j++)B(g,wood,j*.12,.49,1.07,.019,.946,.014)
 B(g,gold,0,.971,1.08,4,.031,.04)
 }
 room(shop,false);room(tea,true)
 for(let j=0;j<3;j++){
 let x=-.798+j*.149;rod(shop,[wine,sea,mango][j],[x,1.08,.556],[x,1.26,.556],.062)
 for(let t of [1.087,1.257])rod(shop,iv,[x,t,.556],[x,t+.014,.556],.073)
 }
 for(let j=-2;j<=2;j++)cup(tea,j*.303,1.076,.669,j%2?cream:sea)
 plant(shop,1.01,1.08,.48)
 const mac=G(shop,0,1.075,.674)
 B(mac,ink,0,.018,0,.632,.029,.399,.012);B(mac,0x636278,0,.219,.15,.62,.42,.031,.026)
 O(mac,gold,0,.232,.168,.049,.049,.008)
 const slip=G(shop,-.397,1.197,.725)
 B(slip,wood,0,0,0,.505,.606,.053,.03)
 label(slip,0,0,.03,.45,.553,['RAFIQ CHAI','2 × CUTTING','1 × MASKA','CHEST : 42"'],'#fff5d9','#85203b')
 B(slip,gold,0,.299,.05,.189,.067,.031,.009)
 const phone=G(shop,.241,1.325,.571)
 B(phone,ink,0,0,0,.271,.517,.051,.031)
 label(phone,0,0,.028,.241,.468,['KAKA','TAILORS','•  47  •'],'#08634e','#fffccd')
 // The mail sorter lives behind the booking button.
 B(lab,0x3e2498,0,1.7,-1.33,7,6,.2)
 B(lab,0x6656cd,0,.05,0,7,.11,6)
 for(let j=-10;j<11;j++)B(lab,0x6a53cb,j*.325,1.67,-1.205,.012,5,.02)
 let sw=G(lab,0,1.794,0)
 B(sw,plum,0,0,0,1.34,.61,.206,.093)
 label(sw,0,0,.108,1.218,.49,['SEND SIZE','•••• 47'],'#087363','#fff3ce')
 label(sw,0,0,-.108,1.218,.49,['LINK INSIDE','•••• 74'],'#bd2040','#fff3ce').rotation.y=PI
 let env=G(lab)
 B(env,cream,0,0,0,.498,.32,.077,.024)
 for(let j of [-1,1])B(env,wood,j*.119,.079,.044,.269,.012,.009).rotation.z=j*.5
 label(env,0,-.055,.044,.353,.147,['NAAP  /  42"'],'#ffe5be','#3a1439')
 for(let j of [-1,1]){
 let k=G(lab,j*.506,.488,.07)
 B(k,j>0?wine:sea,0,0,0,.876,.687,.641,.072)
 B(k,ink,0,.197,.321,.603,.089,.016,.023)
 label(k,0,-.081,.332,.733,.316,j>0?['CHAI','74']:['TAILOR','47'],j>0?'#901c42':'#08675e','#fff7cb')
 rod(lab,iv,[0,1.369,-.046],[j*.506,.838,-.046],.048)
 }
 let key=G(notice,0,1.33,0)
 B(notice,0x302063,0,1.5,-1,6,6,.1)
 for(let j=0;j<6;j++)ring(notice,0x5742bd,0,1.3,-.64,.299+j*.247,.026)
 B(key,0xed9c22,0,0,0,1.3,.82,.35,.121)
 label(key,0,0,.18,1.157,.589,['47   →   74','?'],'#f5b32a','#31132a')
 return function draw(l,t,u,v,i,ep){
 const k=l.k,who=l.a,h=sin(PI*u),a=who==='A',b=who==='B',c=who==='C'
 let cut=['fork','chute','fork2','parcel'].includes(k),end=k==='tease'
 tea.visible=C.q.visible=c;shop.visible=A.q.visible=M.q.visible=!cut&&!end&&!c;lab.visible=cut;notice.visible=end
 mac.visible=['duo','laptop'].includes(k)
 phone.visible=['phone','ding','digits'].includes(k)
 phone.rotation.y=-.14+.17*sin(t*2);phone.rotation.z=k==='ding'?.12*sin(43*t):-.066
 slip.visible=k==='bill'||k==='mug'
 slip.position.y=1.367+.025*sin(5*t);slip.rotation.z=.047*cos(t*5)
 let mood=k==='ding'||k==='man'||k==='mug'||k==='duo'||k==='tea'?.86:-.52
 A.act(t,a?v:0,a?mood:.437*sin(t*4),a?.667+.37*sin(t*5):.113,a?.052:.344)
 M.act(t+.93,b?v:0,b?.388*cos(t*3):.482,b?.616+.434*sin(4*t):.139,b?-.043:-.362)
 C.act(t+.5,v,mood,.695+.43*sin(4.32*t),.118*sin(t*2))
 const tight=u>.60&&l.end-l.start>2.4
 if(c){look(.397-.81*u,tight?1.612:1.89, tight?2.43:3.07,0,tight?1.74:1.612,0,42,.031*sin(t*3))
 if(k==='chai'||k==='bill2'&&u<.32)look(.224,1.712,1.694+u*.24,0,1.187,.67,39)}
 else if(k==='duo'||k==='laptop'||k==='end'||k==='phone'&&u<.5){
 look(.277*cos(t*1.37),1.698+.215*h,4.712-.403*h,0,1.42,.14,42)
 }else if(k==='bill'||k==='mug'&&u<.38){
 look(-.411+.1*u,1.493,2.738-.18*h,-.397,1.334,.72,42,-.045)
 }else if(k==='ding'&&u<.47||k==='phone'){look(.027,1.67,1.779,.232,1.354,.558,37)}
 else{
 let x=a?-.447:.455,ang=(a?1:-1)*(tight?-.32:.252)+.172*sin(3*u)
 look(x+ang,tight?1.665:1.903+.166*sin(t),tight?2.37-.22*h:2.997-.491*u,x, tight?1.69:1.54,.064,42,(tight?.038:-.017)*sin(t*2))
 }
 if(cut){
 let p=k==='fork'?ease(u*.55):k==='parcel'?.58+.42*ease(u*1.4):ease((u-.28)/.676)
 sw.rotation.y=PI*(k==='chute'?ease(u*1.92):k==='fork2'?0:1)
 env.position.set((k==='fork2'?-.51:.51)*p,1.392-.774*p+.081*sin(PI*p),.51)
 env.rotation.z=.117*sin(t*6)
 look(.587*cos(PI*u),1.698,5.322-.456*h,0,1.087,.107,43)
 }
 if(k==='parcel')look(.765-.5*u,1.48,3.07+.33*u,.401,.674,.253,44)
 if(k==='fork')look(-.445+u,1.45,4.15+.93*u,0,1.287,.112,44)
 if(end){key.rotation.set(-.125,.384*sin(t*3),.095*sin(t*4));look(.2*sin(t),1.398,4.668-u,0,1.33,0,41)}
 r.render(s,camera);return r.domElement
 }
}
