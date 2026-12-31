import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const {sin,cos,abs,max,min,PI}=Math,cl=x=>max(0,min(1,x)),ease=x=>.5-.5*cos(PI*cl(x))
export function studio(w){const id=10;
 const s=new T.Scene,r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}),camera=new T.PerspectiveCamera(42,9/16,.025,140)
 r.setSize(w,w*16/9)
 const dark=[1,2,12,13].includes(id),facets=id===12||id===2,night=id===13
 s.background=new T.Color(night?0x496382:dark?0x201931:0x56aaa2)
 r.shadowMap.enabled=!night;r.shadowMap.type=T.PCFShadowMap
 const sun=new T.DirectionalLight(dark?0xffd49c:0xfff2e8,night?1.6:dark?2.2:2.15)
 sun.position.set(-3.5,5,4);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024)
 Object.assign(sun.shadow.camera,{left:-3,right:3,bottom:-3,top:3,near:.1,far:16});sun.shadow.bias=-.0005;sun.shadow.normalBias=.008
 const back=new T.DirectionalLight(dark?0x9ccfff:0xedd9ff,2.98);back.position.set(3,4,-4)
 s.add(sun,back,new T.HemisphereLight(dark?0xcce3ff:0xfffaff,dark?0x976b9e:0xffdfd4,dark?1.02:2.02))
 const ink=0x201923,iv=0xfff0d5,red=0xba302b,gold=0xffad27,wood=0x9b5130,teal=0x137572,hair=0x221626
 const box=new T.BoxGeometry,ball=new T.SphereGeometry(1,20,14),cache=new Map
 function put(g,m,x=0,y=0,z=0){g.add(m);m.position.set(x,y,z);return m}
 const G=(g,...a)=>put(g,new T.Group,...a)
 function mesh(g,geo,col,...a){
 if(!col.isMaterial&&!cache.has(col))cache.set(col,new T.MeshStandardMaterial({color:col,roughness:.275,flatShading:facets}))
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
 ctx.font='bold '+min(235,dy*.68)+'px '+face;ctx.fillStyle=i===0?fg:fg;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(v,384,(i+.5)*dy,703)})
 let tx=new T.CanvasTexture(a);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4
 return mesh(g,new T.PlaneGeometry(W,H),new T.MeshBasicMaterial({map:tx}),x,y,z)}
 function light(x,y,z,col,intensity){return put(s,new T.PointLight(col,intensity,5),x,y,z)}
 function cup(g,x,y,z,col){rod(g,col,[x,y,z],[x,y+.17,z],.068,.091);ring(g,col,x+.086,y+.09,z,.057,.014);O(g,0x37191b,x,y+.17,z,.081,.006,.081)}
 function plant(g,x,y,z){rod(g,0xba5335,[x,y,z],[x,y+.23,z],.1,.15)
 for(let n=0;n<9;n++)O(g,[0x367c55,0x75ae4e,0x165e55][n%3],x+.115*cos(n*8),y+.35+.04*sin(n*5),z+.11*sin(n*8),.055,.223,.05).rotation.z=-.86*cos(n*8)}
 function look(x,y,z,a,b,d,f=40,roll=0){camera.position.set(x,y,z);camera.lookAt(a,b,d);camera.fov=f;camera.updateProjectionMatrix();camera.rotateZ(roll)}
 const edge=new T.MeshBasicMaterial({color:0x1f1022,side:T.BackSide})
 const custard=0xffaf09,coat=0xaa1837,blue=0xbedef4,khaki=0xd39c55,navy=0x2a2640,boot=0x241827,white=0xfffaf0,butter=0xffdc99
 const bright=glow(white),hairCoat=new T.MeshStandardMaterial({color:0x251c24,roughness:.29})
 function outline(obj,p=.024){let m=new T.Mesh(obj.geometry,edge);obj.add(m);m.scale.setScalar(1+p);return obj}
 function figure(g,kind,x,y,z){
 let dad=kind===1,guard=kind===3,skin=guard?0xa45636:dad?0xe9995e:0xffaf68,sleeve=guard?khaki:dad?blue:custard
 let root=G(g,x,y,z),body=G(root,0,.77,0),head=G(body,0,1.155,0),eyes=[],arms=[],feet=[]
 let torso=outline(B(body,sleeve,0,.455,0,.585,.889,.444,.118))
 if(dad){
 for(let sign of [-1,1]){
 B(body,coat,.227*sign,.312,.035,.188,.597,.439,.05)
 B(body,coat,.225*sign,.686,.123,.15,.442,.237,.058).rotation.z=-.301*sign
 B(body,0x7a1230,.224*sign,.186,.26,.125,.098,.02,.011)
 B(body,white,.083*sign,.801,.235,.16,.103,.067,.015).rotation.z=.478*sign
 }
 for(let j=0;j<3;j++)O(body,gold,.142,.12+.163*j,.261,.017)
 B(body,creamColor(),.224,.553,.249,.098,.046,.031,.009)
 }else if(guard){
 B(body,boot,0,.127,.003,.618,.092,.455,.031);B(body,gold,0,.127,.234,.093,.077,.016)
 label(body,0,.549,.231,.512,.125,['robots.txt'],'#fff2be','#482115')
 for(let j=0;j<3;j++)O(body,wood,0,.237+j*.095,.234,.013)
 }else{
 O(body,custard,0,.768,-.067,.353,.17,.312)
 for(let j of [-1,1]){
 rod(body,white,[j*.106,.746,.218],[j*.094,.473,.239],.009)
 O(body,ink,.094*j,.474,.248,.013,.032,.012)
 }}
 for(let j of [-1,1]){
 let L=G(root,j*.146,.859,0)
 feet.push(L)
 B(L,navy,0,-.411,0,.25,.777,.283,.075)
 outline(B(L,guard?boot:0xfff0d7,0,-.756,.059,.258,.173,.408,.057))
 let shoulder=G(body,.281*j,.718,0),el=G(shoulder,0,-.412,0),hand=G(el,0,-.385,0)
 arms.push({shoulder,el,hand})
 outline(rod(shoulder,sleeve,[0,0,0],[0,-.413,0],.112,.098),.041)
 O(shoulder,sleeve,0,0,0,.111)
 O(el,sleeve,0,0,0,.099)
 outline(rod(el,sleeve,[0,0,0],[0,-.334,0],.1,.088),.044)
 outline(O(hand,skin,0,0,0,.124,.138,.119))
 O(hand,skin,-.085*j,.035,.02,.054,.076,.063)
 }
 outline(B(head,skin,0,0,0,.733,.788,.638,.125),.029)
 for(let j of [-1,1]){
 O(head,skin,.36*j,-.021,-.008,.058,.09,.067)
 let eye=G(head,j*.135,.005,.318),pupil=G(eye,0,-.003,.042)
 O(eye,0xfff8ed,0,0,0,.066,.089,.048)
 O(pupil,0x321e1b,0,0,.005,.029,.048,.021)
 O(pupil,bright,-.007,.017,.028,.009)
 let brow=B(head,0x281925,.139*j,.141,.336,.151,.043,.04,.019)
 eyes.push({eye,pupil,brow,j})
 }
 O(head,skin,0,-.108,.34,.078,.078,.079)
 const lip=G(head,0,-.251,.322)
 O(lip,0x36151c,0,0,0,.086,.047,.014)
 O(lip,0xf49b8d,0,-.024,.013,.055,.019,.008)
 O(lip,white,0,.024,.009,.059,.009,.008)
 if(!dad&&!guard)B(head,ink,0,-.205,.319,.166,.02,.022,.007)
 outline(B(head,hairCoat,0,.301,-.027,.798,.314,.686,.076))
 for(let j of [-1,1])B(head,hairCoat,.365*j,.161,-.012,.081,.338,.477,.04)
 if(!guard){
 let top=G(head,0,.34,.215)
 top.rotation.z=dad?.042:-.093
 outline(B(top,hairCoat,0,-.052,.051,.826,.229,.268,.077))
 outline(B(top,hairCoat,.012,.095,-.045,.689,.176,.401,.078)).rotation.z=-.073
 B(top,hairCoat,-.032,.115,.08,.395,.114,.266,.042).rotation.z=.159
 if(!dad){
 B(top,hairCoat,-.202,-.148,.166,.356,.121,.143,.047).rotation.z=.47
 B(top,hairCoat,.068,-.141,.163,.198,.112,.132,.041).rotation.z=.092
 }
 }else{
 let hat=G(head,0,.374,0)
 outline(B(hat,navy,0,.093,0,.99,.221,.783,.094))
 B(hat,coat,0,-.007,0,.897,.091,.757,.043)
 B(hat,navy,0,-.056,.358,.782,.051,.362,.025)
 O(hat,gold,0,.015,.396,.065,.08,.027)
 for(let j of [-1,1]){
 O(head,hairCoat,j*.14,-.163,.373,.172,.044,.057).rotation.z=j*.282
 O(head,hairCoat,j*.276,-.093,.364,.038,.094,.034).rotation.z=-j*.39
 }}
 let forefinger=G(arms[1].hand)
 O(forefinger,skin,0,-.148,0,.059,.129,.062)
 let fingers=G(arms[0].hand)
 for(let j=0;j<4;j++)O(fingers,skin,.054*(j-1.5),-.118,0,.027,.113,.043)
 function act(time,talk,emotion,lookAt,move,voice){
 body.position.y=.77+.02*sin(3*time+kind)+.018*talk
 head.rotation.set(.047*sin(3.5*time)+.107*talk-.058*emotion,lookAt+.087*sin(2.15*time),.061*sin(time*3+kind)+.117*emotion)
 lip.scale.set(1-.22*emotion-.14*talk+.095*sin(13*time)*talk,.11+talk*1.25+max(0,emotion)*.25,1)
 eyes.forEach(({eye,pupil,brow,j})=>{
 let blink=Math.pow(max(0,cos(time*2.39+kind*3.8+.82)),100)
 eye.scale.y=(1-blink*.962)*(1+.147*emotion)
 pupil.position.x=.024*Math.tanh(4*sin(3*time))+.046*lookAt
 pupil.position.y=.011*cos(4*time)-.014
 brow.rotation.z=-j*(emotion*.431+.078*sin(5*time))
 brow.position.y=.136+.041*emotion+.018*sin(4*time+j)+.026*talk
 })
 forefinger.visible=move==='point'
 fingers.visible=move==='stop'||move==='wave'
 arms.forEach(({shoulder:a,el,hand},n)=>{
 let j=n?1:-1,beat=.184*sin(time*5)+.175*voice
 a.rotation.set(-.344-beat,0,j*(.147+.052*sin(time*4)))
 el.rotation.set(-.471,0,0);hand.rotation.set(0,0,0)
 if(move==='talk'&&n===1){a.rotation.x=-.94-beat;a.rotation.z=.459;el.rotation.x=-1.32-beat}
 if(move==='desk'||move==='letter'){a.rotation.x=-.706;el.rotation.x=-.943-beat}
 if(move==='letter'&&!n){a.rotation.set(-1.057,0,-.216);el.rotation.x=-1.047-beat}
 if(move==='point'&&n){a.rotation.set(-1.08,0,.891);el.rotation.x=-1.967+beat;hand.rotation.x=-.19}
 if((move==='wave'||move==='stop')&&!n){
 a.rotation.set(-1.08,0,-.562);el.rotation.x=-1.92+beat;hand.rotation.z=.168*sin(7*time)
 }
 })
 }
 return {root,body,head,arms,feet,act}
 }
 function creamColor(){return 0xfff3e7}
 const showroom=G(s),store=G(showroom),gate=G(s)
 const owner=figure(showroom,1,0,0,0),son=figure(showroom,2,0,0,0)
 const emerald=0x278978,coral=0xf35f4d
 B(store,emerald,0,1.3,-1.891,10,6,.15)
 B(store,0x995130,0,-.03,0,12,.06,7)
 for(let j of [-1,1]){
 B(store,0xfcd980,0,2.461+j*.477,-1.719,3.85,.038,.021)
 B(store,0xfcd980,j*1.913,2.461,-1.719,.04,.956,.031)
 B(store,0x394e3c,2.167*j,1.744,-1.808,.026,3.46,.036)
 }
 B(store,0x1f655c,0,2.461,-1.784,3.894,1.012,.079,.026)
 label(store,0,2.47,-1.732,3.76,.89,['SETHI','FURNITURE'],'#257a67','#ffe4a4','Arial Black')
 function sofa(x,y,z,color){
 let m=G(store,x,y,z)
 B(m,color,0,.689,0,1.79,.726,.262,.103)
 B(m,color,0,.405,.246,1.961,.243,.751,.081)
 for(let j of [-1,1]){
 B(m,color,j*.86,.577,.233,.284,.49,.853,.112)
 B(m,wood,j*.719,.15,.346,.132,.322,.139)
 B(m,iv,j*.493,.748,.243,.432,.417,.139,.072).rotation.z=-j*.235
 B(m,color,j*.345,.533,.388,.669,.1,.555,.048)
 }
 return m}
 sofa(0,.372,-1.172,0x76a03b);sofa(-1.94,.355,-1.162,0x91be40);sofa(1.94,.36,-1.18,0xffae31)
 B(store,wood,0,.679,-.98,6,.11,1.22)
 for(let j of [-1,1])label(store,j*1.058,1.589,-1.443,.601,.204,['₹ 18,000'],'#ffdd65','#6f2c12')
 const desk=G(showroom)
 B(desk,0xcc7844,0,.784,.69,5,.203,.972,.054)
 B(desk,0x7a3321,0,.354,.736,5,.785,.769,.021)
 B(desk,gold,0,.688,1.139,5,.021,.023)
 const pad=G(showroom)
 B(pad,wood,0,0,0,.635,.712,.065,.024)
 label(pad,0,0,.036,.592,.684,['  ','SHIKAYAT','GOOGLE','KE NAAM'],'#fff4de','#802127','Arial Black')
 for(let j of [-1,1]){
 B(pad,coat,.281*j,0,.04,.007,.644,.003)
 B(pad,coat,0,.322*j,.04,.568,.006,.003)
 }
 B(pad,0x777080,0,.336,.051,.179,.052,.052,.012)
 B(pad,coat,0,-.008,.042,.443,.005,.009)
 let pen=G(owner.arms[0].hand)
 rod(pen,0x2530b0,[0,-.185,0],[0,.233,0],.019)
 rod(pen,gold,[0,-.235,0],[0,-.183,0],.001,.021)
 pen.rotation.z=.68;pen.rotation.x=1.29
 const laptop=G(showroom)
 B(laptop,0xd6cbcb,0,.018,-.117,.944,.041,.503,.021)
 B(laptop,0xc4bcca,0,.33,.113,.971,.607,.046,.035).rotation.x=-.086
 O(laptop,0xff6a21,0,.325,.149,.063,.063,.019)
 const shopWindow=G(showroom)
 B(shopWindow,0xf1cc9d,0,1.73,-.035,4.56,4.06,.091)
 B(shopWindow,0x5d515e,0,1.147,.025,3.25,2.22,.059)
 B(shopWindow,0x376ac7,0,2.661,.067,3.641,.814,.153,.045)
 label(shopWindow,0,2.657,.146,3.492,.739,['VERMA','FURNITURE'],'#3670c7','#ffdf81','Arial Black')
 for(let j=-5;j<=5;j++)B(shopWindow,j%2?iv:coral,j*.312,2.198,.236,.317,.258,.437,.023).rotation.x=.32
 for(let j of [-1,1]){
 B(shopWindow,iv,j*.829,1.022,.114,.047,2.025,.05)
 B(shopWindow,0x83ad46,j*.51,.769,.201,.986,.717,.258,.189)
 }
 B(shopWindow,0x76a03b,0,.464,.381,2.181,.407,.501,.103)
 B(shopWindow,0x8b8c92,0,0,.569,4,.182,1.9)
 // Choreographed cutaway. The guard and crawler have independent rigs.
 const guard=figure(gate,3,.023,0,-.113)
 const bot=G(gate,-.52,0,.199)
 const bothead=G(bot,0,1.171,0)
 outline(B(bothead,white,0,0,0,.803,.627,.681,.233))
 B(bothead,0x221b33,0,0,.259,.612,.403,.211,.095)
 rod(bothead,navy,[0,.233,0],[0,.55,0],.019)
 O(bothead,coral,0,.557,0,.061)
 O(bot,white,0,.616,0,.335,.439,.319)
 const botlegs=[]
 for(let j of [-1,1]){
 O(bothead,coral,.38*j,0,0,.063,.098,.098)
 for(let h=0;h<3;h++)B(bothead,glow(0x2beaff),j*.139,.063-h*.052,.37,.088,.028,.014)
 rod(bot,navy,[j*.263,.8,0],[.419*j,.533,.152],.054)
 rod(bot,navy,[j*.419,.533,.152],[j*.242,.551,.387],.05)
 O(bot,coral,j*.233,.561,.39,.089)
 let leg=G(bot,j*.133,.2,0)
 B(leg,coral,0,-.118,.054,.221,.168,.357,.058);botlegs.push(leg)
 }
 B(bot,wood,0,.602,.408,.37,.495,.046,.015)
 label(bot,0,.602,.433,.32,.45,['/products/','sofa','✓'],'#fff5de','#23162d')
 let gateRoom=G(gate),gateBars=G(gate)
 B(gateRoom,0x3b27a1,0,1.537,-2,10,9,.1)
 B(gateRoom,glow(0xffac57),0,1.485,-1.79,3.273,3.15,.171)
 for(let j of [-1,1])B(gateRoom,butter,j*1.67,1.544,-1.281,.126,3.15,.184)
 B(gateRoom,butter,0,3.074,-1.261,3.45,.137,.139)
 B(gateRoom,0x6653af,0,-.087,.456,9,.174,9)
 for(let n=-5;n<7;n++){
 B(gateRoom,0x433188,n*.659,.002,.373,.009,.004,7)
 B(gateRoom,0x433188,0,.002,n*.659,9,.004,.015)
 }
 const wings=[]
 for(let j of [-1,1]){
 let half=G(gateBars,1.578*j,0,-1.278)
 for(let n=0;n<=8;n++)B(half,0x221a33,-j*n*.197,1.474,0,.048,2.888,.059)
 for(let n of [.103,1.08,1.94,2.868])B(half,0x2b1d39,-j*.786,n,0,1.601,.061,.081)
 wings.push(half)
 }
 let sign=G(gate,.444,1.346,.272)
 rod(sign,wood,[0,-1.35,0],[0,.116,0],.037)
 B(sign,ink,0,0,0,1.021,.651,.073,.049)
 label(sign,0,0,.04,.958,.566,['Disallow:','/products/'],'#fff8e9','#ab1643')
 const pitch=glow(0x0c0821),silo=G(gate)
 let shade=G(gate)
 for(let j=0;j<42;j++)O(shade,glow(0xffedb3),1.73*sin(j*8),2.424+1.929*cos(j*17),-1.6,.009)
 const board=G(showroom,0,1.288,.556)
 B(board,ink,0,0,0,.857,.684,.042,.039)
 B(board,glow(0xffaa55),0,0,.024,.796,.631,.014)
 for(let j=-5;j<6;j++)B(board,navy,j*.074,0,.034,.014,.621,.014)
 B(board,navy,0,.014,.054,.205,.321,.066,.038)
 B(board,navy,0,.19,.053,.291,.076,.077,.017)
 label(board,0,-.208,.065,.568,.107,['WHO ?'],'#22192a','#fffaf1')
 const warm=put(gate,new T.PointLight(0xff7417,2.56,5),0,2.42,-1)
 const skyline=G(gate)
 B(skyline,0xe7a264,0,1.39,-1.01,7,5,.144)
 for(let j=-7;j<8;j++){
 B(skyline,0xa75637,.38*j,1.591,-.927,.011,4,.015)
 B(skyline,0xa75637,0,.382*j,-.927,6,.012,.011)
 O(skyline,0x98512e,j*.381,.386*(j%5)+.021,-.916,.024)
 }
 const cap=(u)=>Math.min(1,Math.max(0,u))
 return function draw(l,t,u,v,i,ep,mode){
 const k=l.k,dad=l.a==='A',speak=cl((v-.069)*1.56),h=sin(PI*u)
 let gateShot=['dark','gate','blocked','free','robot'].includes(mode)
 gate.visible=gateShot;showroom.visible=!gateShot
 if(gateShot){
 let sil=mode==='dark',botOnly=mode==='robot',open=mode==='free'||botOnly
 skyline.visible=botOnly;gateRoom.visible=gateBars.visible=!botOnly
 warm.intensity=botOnly?.7:2.15
 shade.visible=sil;guard.root.visible=!botOnly;bot.visible=!sil
 sign.visible=mode==='blocked';sign.rotation.y=.133*cos(t*2);sign.scale.setScalar(.94)
 guard.root.position.set(sil?.074:mode==='blocked'?-.133:.356,0,-.143)
 guard.root.rotation.y=sil?-.012:-.283
 guard.act(t,.07,-.49,-.193,open?'talk':'stop',.6)
 if(sil){
  guard.arms[0].shoulder.rotation.set(-.2,0,-1.35-.09*sin(t*3))
  guard.arms[0].el.rotation.set(-.15,0,-1.54)
 }
 gateRoom.children[1].material.color.setHex(sil?0xed9357:0xffac57)
 if(sil){
  guard.root.traverse(q=>{if(q.isMesh&&q.material!==pitch){q.userData.saved=q.material;q.material=pitch}})
 }else guard.root.traverse(q=>{if(q.userData.saved){q.material=q.userData.saved;delete q.userData.saved}})
 let step=sin(11*t),p=open?ease(u*1.6):ease(u*2)
 const recoil=mode==='blocked'?sin(PI*cl(u*2.2))*.22:0
 bot.position.set(botOnly?.085*sin(t*2):-.569+.105*p,.012+.039*abs(step)+recoil*.26,botOnly?.25*p:open?.489-1.315*p:.918-.684*p+recoil)
 bot.rotation.z=.045*step
 guard.root.rotation.y+=.14*sin(4*t)
 if(!sil&&!open)guard.arms[0].shoulder.rotation.z-=.27*sin(PI*cl(u*3))

 bot.rotation.y=botOnly?.64+.23*sin(t*2):open?2.657:1.3+.292*p
 bothead.rotation.set(-.137+.16*sin(6*t)-recoil,.273*cos(3*t),.123*sin(3*t))
 botlegs.forEach((a,n)=>a.rotation.x=(n?1:-1)*step*.397)
 wings.forEach((w,n)=>w.rotation.y=(n?1:-1)*1.178*(open?p:0))
 if(botOnly)look(.562*cos(t*1.62),1.16,4.228-.248*h,0,1.072,0,41)
 else if(sil)look(.24*cos(t),1.46,6.435-.381*u,0,1.742,0,40)
 else if(mode==='blocked')look(.327*cos(t),1.404,6.110-.321*h,0,1.58,.012,42)
 else look(.534*cos(2*t),1.621,5.068-.452*h,.03,1.244,.096,43)
 }else{
 let outside=mode==='street',alone=['solo','shock','point','ask'].includes(mode),reverse=['boy','wave','close'].includes(mode)
 let paper=mode==='ask'||mode==='letter'||mode==='pen'||mode==='point'||mode==='fold'
 shopWindow.visible=outside;store.visible=!outside&&mode!=='ask';s.background.setHex(mode==='ask'?0x5533d4:0x56aaa2);desk.visible=!outside&&mode!=='ask'
 board.visible=mode==='board'||mode==='wave'
 pad.visible=paper;pen.visible=paper&&mode!=='fold'&&mode!=='ask'
 let write=mode==='ask'||mode==='letter'||mode==='pen'||mode==='fold'
 let pair=mode==='pair'||mode==='two'||mode==='board'||mode==='fold'
 pad.scale.setScalar(write?.93:1)
 pad.position.set(mode==='fold'?-.414:.055,write?1.286+.02*sin(4*t):.953,write?.599:.789)
 pad.rotation.set(write?-.073:-1.28,0,write?.032*sin(t*3):.031)
 board.rotation.y=.08*sin(t*3);board.position.set(mode==='wave'?-.42:0,mode==='wave'?.944:1.205,.556);board.scale.setScalar(mode==='wave'?.98:1.01)
 owner.root.visible=!reverse;son.root.visible=!outside&&!alone
 let center=mode==='board'?-.51:mode==='fold'?-.392:pair?-.463:0
 owner.root.position.set(center,mode==='ask'?-.058:0,outside?.856:mode==='ask'?-.37:0)
 owner.root.rotation.y=outside?-.14:pair?.213:mode==='pen'?-.12:.047
 son.root.position.set(mode==='board'?.51:mode==='fold'?.493:pair?.47:reverse?0:-.793,mode==='fold'?0:write?-.267:0,mode==='fold'?-.048:write?-1.034:pair?.11:-.063)
 son.root.rotation.y=pair?-.237:reverse?(mode==='close'?.245:-.25):.103
 laptop.visible=mode==='two'||reverse||mode==='pair'||mode==='letter'||mode==='pen'
 laptop.position.set(write?-.787:pair?.17:0,write?.933:.904,write?-.519:.697)
 laptop.scale.setScalar(write?.84:1);if(mode==='close'||mode==='two')laptop.position.y-=.144
 const point=mode==='point'||outside
 let feeling=mode==='point'||mode==='solo'?-.962:mode==='shock'||mode==='ask'?.994:write?-.663:dad?.77*cos(4*t):.44*sin(3*t)
 owner.act(t,dad?speak:0,feeling,pair?.18+.115*h:0,point?'point':write?'letter':dad?'talk':'desk',speak)
 son.act(t,!dad?speak:0,mode==='wave'?.751:.72*sin(t*3),pair?-.236:0,mode==='wave'?'wave':reverse?'desk':'talk',speak)
 if(mode==='point'){
 let a=owner.arms[1];a.shoulder.rotation.set(.16,0,2.04+.135*ease(4*u));a.el.rotation.set(-.32,0,.86);a.hand.rotation.x=-.066
 }
 if(write){
 pen.rotation.z=.77+.112*sin(5*t)
 owner.head.rotation.x=.22+.117*sin(t*3)-.285*ease((u-.47)*3)
 owner.arms[0].shoulder.rotation.set(-1.38+.071*sin(7*t),0,-.124)
 owner.arms[0].el.rotation.x=-.61+.173*cos(5*t)
 owner.arms[1].shoulder.rotation.set(-.661,0,.086)
 owner.arms[1].el.rotation.x=-.694
 }
 if(mode==='board'){owner.arms[1].shoulder.rotation.set(-.4,0,.11);owner.arms[1].el.rotation.x=-.6}
 if(mode==='pair'||mode==='two'||reverse){
 for(const a of son.arms){a.shoulder.rotation.x=-.495;a.el.rotation.x=-.697}
 if(mode==='wave'){let a=son.arms[0];son.root.position.x=.192;son.root.rotation.y=-.52;a.shoulder.rotation.set(-.41,0,-1.168);a.el.rotation.z=-1.595+.204*sin(6*t);a.el.rotation.x=-.227;laptop.visible=false}
 if(mode==='pair'){owner.arms[1].shoulder.rotation.set(-.073,0,.024);owner.arms[1].el.rotation.x=-.263}

 if(mode==='two'){son.root.position.y=t>46?-.283*ease((t-46.61)*1.6):0;owner.root.rotation.y=.447;son.root.rotation.y=-.417}
 son.head.rotation.x=.158+.079*sin(t*3)-.174*ease(u*3)
 if(pair)owner.head.rotation.x=.086+.085*sin(t*2)
 }
 if(mode==='ask'){
 pad.position.set(0,1.24,.012);pad.scale.setScalar(.86)
 owner.root.position.y=-.06
 }
 if(outside){owner.root.scale.setScalar(.845);owner.root.position.set(.33,-.095,1.408);look(-.125,1.78,5.816-.33*h,.05,1.82,.311,40)}
 else owner.root.scale.setScalar(1)
 if(!outside){
 if(mode==='sofa'){
 owner.root.visible=son.root.visible=laptop.visible=desk.visible=false
 look(.43-.69*u,1.52,2.84-.38*h,0,1.109,-1.02,40)
 }
 else if(write&&!pair&&mode!=='ask')look(.084*sin(t*2),1.88,3.73-.096*ease(u*3),-.043,1.717,.105,42)
 else if(mode==='ask')look(.11,1.581,7.405-.29*h,0,2.288,0,42)
 else if(mode==='board'||mode==='fold')look(.16*sin(t*.8),1.88+.14*h,mode==='fold'?4.34-.13*h:5.276-.23*h,0,mode==='board'?1.733:1.548,.04,41)
 else if(mode==='two')look(.274*sin(t*.71),1.922,4.29-.153*h,.005,1.672,.105,40)
 else if(pair)look((dad?1:-1)*(.52-.64*u),1.78+.24*h,4.885-.344*h,(dad?-.095:.095)*h,1.53,.051,42)
 else if(mode==='close'||mode==='shock')look(-.625+.214*u,1.947,2.826-.163*h,.006,1.825,.15,42,.018*cos(2*t))
 else if(mode==='point')look(-.024,1.8,3.597-.194*h,.151,1.647,.015,43)
 else if(mode==='wave')look(.22,1.76,3.458-.17*h,0,1.60,.061,42)
 else if(reverse)look(-.52+.66*u,1.91,3.678-.468*h,-.064,1.621,.086,41)
 else look(.118+.318*sin(t),1.85+.118*h,3.786-.343*h,.04,1.594,0,42)
 }
 }
 if(!gateShot&&mode!=='ask'&&mode!=='street'&&mode!=='sofa'){
 let punch=mode==='two'?.037:.022
 camera.zoom=1+punch*ease((t-l.start)*5)*ease((l.end-t)*4)
 }else camera.zoom=1
 camera.updateProjectionMatrix()
 r.render(s,camera)
 return r.domElement
 }
}
