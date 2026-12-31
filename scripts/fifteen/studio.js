import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const {sin,cos,abs,max,min,PI}=Math,cl=x=>max(0,min(1,x)),ease=x=>.5-.5*cos(PI*cl(x))
export function studio(id,w){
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
 const box=new T.BoxGeometry,ball=new T.SphereGeometry(1,facets?9:24,facets?7:16),cache=new Map
 function put(g,m,x=0,y=0,z=0){g.add(m);m.position.set(x,y,z);return m}
 const G=(g,...a)=>put(g,new T.Group,...a)
 function mesh(g,geo,col,...a){
 if(!col.isMaterial&&!cache.has(col))cache.set(col,new T.MeshStandardMaterial({color:col,roughness:.69,flatShading:facets}))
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
 flatmate:[0xb36442,0x39667b,0x271824,.86,1,.82,0,0],chef:[0xd7905d,0x9c4431,0x512926,.92,.94,.9,0,1],
 dev:[0xa95d37,0x18726b,0x241721,1,.96,.74,0,0],baker:[0xe8a56f,0x5e92bf,0x392323,1.27,1.12,1.26,1,1],
 boss:[0xca7d49,0x653584,0x211923,1.14,1.05,.78,0,0],clerk:[0xc47e50,0x309674,0x2d1c21,.86,1.05,.94,0,1],
 coder:[0xff9965,0x914432,0xbc3518,1.17,1.02,1.01,0,1],boy:[0x905335,0x2b424e,0x1b1420,.84,1,.9,0,0],
 woman:[0xffbf8d,0xc5334b,0x743825,.92,1,1,1,0],extra:[0xf3aa79,0x55765c,0x342030,.85,1,.85,0,0],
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
 if(clay)B(head,skin,0,0,0,.613,.555,.488,.209)
 else O(head,skin,0,.01,0,.316,.362,.294)
 O(head,skin,0,-.114,.045,.26,.229,.242)
 O(head,skin,0,-.053,.301,.041,.049,.049)
 for(let j of [-1,1]){
 let e=G(head,j*.117,.015,clay?.252:.27)
 O(e,0xfff6e5,0,0,0,.074*eye,.078*eye,.041)
 let pupil=G(e,0,0,.039)
 O(pupil,0x321b1a,0,0,0,.039*eye,.05*eye,.018)
 O(pupil,ink,0,0,.014,.024*eye,.039*eye,.011)
 O(pupil,glow(0xffffff),-.011,.016,.024,.009)
 let brow=O(head,locks,j*.116,.118,.254,.079,.016,.02);eyes.push({j,e,pupil,brow})
 if(glasses){
 if(kind==='coder'){for(let f of [-1,1]){B(head,ink,j*.118,.013+.088*f,.33,.207,.019,.023);B(head,ink,j*.118+.1*f,.013,.33,.018,.188,.02)}}
 else ring(head,kind==='chef'?gold:ink,j*.119,.013,.331,.108,.012)
 B(head,ink,0,.018,.331,.044,.016,.012)
 }
 if(['boss','chef'].includes(kind))O(head,locks,j*.07,-.108,.275,.088,.032,.033).rotation.z=-j*.25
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
 let mouth=G(head,0,-.168,.268);O(mouth,0x4a1520,0,0,0,.073,.046,.018);O(mouth,0xed6468,0,-.02,.013,.051,.019,.009);O(mouth,iv,0,.02,.013,.061,.014,.009)
 if(!bald)O(head,locks,0,.173,-.077,.33,.265,.311)
 if(kind==='trek'){O(head,0x802a1a,0,.27,0,.353,.227,.329);rod(head,0xff670e,[0,.172,0],[0,.26,0],.344)}
 else if(bald){for(let j of [-1,1])O(head,locks,j*.285,.086,-.09,.05,.154,.15)}
 else if(kind==='woman'){for(let j of [-1,1])for(let i=0;i<7;i++)O(head,locks,j*(.305+.033*sin(i)),.21-i*.108,-.043,.117,.15,.192)
 for(let i=0;i<11;i++)O(head,locks,(i-5)*.049,.286+.04*cos(i),.164,.112,.144,.098).rotation.z=.53}
 else if(kind==='clerk'){for(let i=0;i<7;i++)mesh(head,new T.ConeGeometry(.097,.224,6),locks,(i-3)*.068,.399+.035*sin(i),.066).rotation.z=.37}
 else if(kind==='dev'){B(head,0x25534f,0,.317,0,.704,.175,.619,.06);B(head,0x25534f,0,.25,.318,.64,.041,.283,.027)}
 else{for(let i=0;i<12;i++){let n=(i-5.5)*.047
 O(head,locks,n,.275+.047*cos(n*7)+.014*sin(i*3),.147,.088,.105+(kind==='coder'?.09:.017)*abs(sin(i)),.109).rotation.z=kind==='coder'?-1:.7}
 if(clay)O(head,locks,0,.455,-.091,.189,.186,.19)
 if(kind==='chef')O(head,0xe7a538,0,.32,0,.335,.167,.303)}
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

 function room(wall,floor){
 B(s,floor,0,-.06,0,16,.12,16)
 B(s,wall,0,2,-2.5,16,7,.18)
 B(s,wall,-3.7,2,0,.1,7,7);B(s,wall,3.7,2,0,.1,7,7)
 for(let j=-10;j<=10;j++)B(s,wood,j*.4,.001,0,.005,.003,12)
 }
 function windowpane(x,W=2.2){B(s,iv,x,1.89,-2.31,W+.12,2.21,.111);B(s,glow(dark?0x273556:0xffe2b6),x,1.89,-2.231,W,2.08,.026)
 for(let i=0;i<18;i++){let X=x-W*.47+i*W/18,h=.24+.23*sin(i*12.36)
 B(s,dark?0x101c3a:0xd59871,X,.87+h,-2.19,W/18,h*2,.022)
 if(dark)for(let k=0;k<3;k++)O(s,glow(k%2?0xffc07b:0x7cc2ff),X,.93+k*.18,-2.164,.014)}
 for(let j of [-1,0,1])B(s,iv,x+j*W*.49,1.89,-2.13,.042,2.1,.044);B(s,iv,x,2,-2.13,W,.037,.045)}
 function pendant(x,y,z){
 rod(s,ink,[x,y,z],[x,4.6,z],.008);rod(s,0xa66b2d,[x,y,z],[x,y+.23,z],.249,.059);O(s,glow(0xffe4b5),x,y-.02,z,.119,.083,.115);light(x,y-.13,z,0xffa651,2.3)}
 function desk(y,color,z=.46){B(s,color,0,y,z,4,.096,.89,.027);for(let j of [-1,1])B(s,ink,j*1.57,y/2,z,.085,y,.36)}
 function display(g,x,y,z,width,bg,letters){
 let a=G(g,x,y,z);B(a,ink,0,0,0,width,width*.71,.064,.03)
 label(a,0,0,.034,width*.94,width*(z===1.13?.379:.63),letters,bg,'#ffffff')
 return a}
 function wallArt(x,y,col){
 B(s,wood,x,y,-2.32,.925,1.24,.075);B(s,iv,x,y,-2.27,.849,1.15,.018)
 O(s,col,x,y+.17,-2.23,.264,.261,.016)
 for(let i=0;i<4;i++)B(s,col,x,y-.16-i*.061,-2.23,.56,.034,.019)}
 let frame
 if(id===2||id===6||id===12){
 const kitchen=id===6,debug=id===12
 room(kitchen?0xf2d4b3:debug?0x24204c:0x663630,wood)
 if(kitchen){
 windowpane(-.71,3.2)
 for(let j=0;j<6;j++){B(s,teal,-3+j*1.13,.51,-1.77,1.09,1,.75,.035);B(s,gold,-3+j*1.13,.87,-1.366,.34,.032,.04)}
 B(s,iv,0,1.04,-1.77,7,.086,1)
 plant(s,-1.6,1.1,-1.6);plant(s,.9,1.1,-1.54);pendant(1.13,2.27,-.5)
 }else if(!debug){
 for(let i=0;i<43;i++)B(s,i%3?0x83432a:0xa9673c,(i-21)*.14,1.9,-2.27,.116,4,.15)
 light(.14,2,-1.74,0xff782b,6);pendant(-1.23,2.5,-1.42)
 label(s,0,2.45,-2.13,1.62,.31,['NIGHT   /   SHIFT'],'#2b1a19','#fabc73','Georgia')
 for(let x of [-1.32,1.32])display(s,x,1.58,-1.4,1.21,'#0e252e',['TEAM  /  02','▁ ▃ ▅ ▂ ▃ ▆ ▅ ▇','—    —    —'])
 }else{
 light(-1.15,1.5,.43,0xff6934,4);light(1.29,1.96,-.45,0x6772ff,5)
 for(let j of [-1,1]){display(s,j*1.15,1.744,-1.5,2.07,'#131029',['WORKSPACE    /    DEV','•  schedule.push()','•  last_draft.msg','  >  pending_']);B(s,glow(0xa281ff),j*1.15,1,-1.43,2,.024,.095)}
 }
 desk(1.025,kitchen?0xd49051:debug?0x362139:0x4a2824)
 for(let n=0;n<5;n++)B(s,kitchen?0xad6431:ink,0,.94-n*.155,.83,3.98,.14,.06)
 let a=actor(kitchen?'baker':debug?'coder':'dev',-.41,-.06,.34,kitchen?1.035:1)
 let bot=G(s,.45,1.63,.35),eyes=[]
 if(kitchen){
 B(bot,0xf87745,0,0,0,.49,.422,.425,.082)
 for(let j of [-1,1]){O(bot,0xf57840,j*.29,-.015,0,.062,.132,.06);B(bot,red,j*.105,-.23,0,.11,.101,.161,.044)}
 for(let j of [-1,0,1])O(bot,iv,j*.085,.237,0,.103,.117,.092)
 B(bot,iv,0,.17,0,.354,.08,.382,.03)
 }else if(debug){
 let diamond=mesh(bot,new T.OctahedronGeometry(.433),0xff6430);diamond.rotation.y=.785
 B(bot,0x291930,0,0,.296,.41,.235,.055)
 for(let j of [-1,1]){
 B(bot,0xee5229,j*.241,.008,0,.132,.149,.155);B(bot,red,j*.12,-.324,0,.09,.128,.13)
 B(bot,ink,j*.12,-.389,.035,.129,.065,.202)}
 }else{
 mesh(bot,new T.IcosahedronGeometry(.353,1),0xd66b33)
 O(bot,0x160f22,0,0,.205,.275,.265,.163)
 ring(bot,gold,0,0,.274,.261,.015)
 ring(bot,0xfbd384,0,0,0,.421,.008).rotation.x=1.3
 rod(bot,gold,[0,.26,0],[0,.45,0],.009);O(bot,glow(0xffbd4c),0,.46,0,.028)
 rod(s,ink,[-1.28,1.05,.5],[-1.17,2.25,.48],.017);rod(s,ink,[-1.17,2.25,.48],[-.715,1.54,.47],.019)
 O(s,ink,-.715,1.44,.47,.062,.112,.064)
 }
 let front=kitchen?.225:debug?.33:.365
 for(let j of [-1,1])eyes.push(B(bot,kitchen?ink:glow(debug?0x85edff:0xffd390),.091*j,.018,front,.043,.083,.023,.009))
 let lips=B(bot,kitchen?ink:glow(iv),0,-.078,front,.077,.023,.021)
 B(s,0x746d77,-.45,1.094,.527,.703,.035,.463,.015)
 B(s,kitchen?0xacb8c8:0x342f38,-.45,1.266,.707,.704,.424,.038,.017).rotation.x=.1
 O(s,iv,-.45,1.29,.738,.046,.05,.012)
 cup(s,.97,1.08,.621,kitchen?red:iv)
 let cards=(kitchen?[['27 ORDERS','KITCHEN   0'],['MESSAGES','27 unread'],['AUTO SORT','enabled'],['RIYA   ·   DOSA','12.30 PM   ✓'],['ARUN   ·   IDLI','TIME MISSING'],['KITCHEN QUEUE','26 ready    ✓'],['MY ORDER','time missing!']]:debug?[['MY CALENDAR','9 meetings'],['SCHEDULE CLEARED','0 meetings'],['OUTBOX','9 sent'],['LAST DRAFT','sent to all'],['INCOMING CALL','THE BOSS'],['RETURN LAPTOP','TODAY'],['JOB ALERTS','Enable?']]:[['APPLICATION','REJECTED'],['INTERVIEW','Founder'],['TEST MODE','Hiring AI'],['EXPERIENCE','minimum?'],['REQUIRED','5 YEARS'],['COMPANY AGE','2 YEARS'],['FROM   /   ME','5 years required']]).map((ls,i)=>display(s,0,1.58,1.13,1.17,kitchen?i===4||i===6?'#cf412c':'#077563':debug?'#151427':'#21303c',ls))
 cards.forEach((m,i)=>{
 if(debug){
 label(m,0,.32,.037,1.08,.09,['●    WORKSPACE     /     CALENDAR     •     09:41'],'#412461','#bdfded')
 for(let j=0;j<7;j++)B(m,i<2?0x51b3a2:0xaa5546,(j-3)*.143,-.286,.046,.128,.054,.012)
 }else if(kitchen){
 label(m,0,.297,.041,1.08,.133,['ORDER   #0'+(i+21)+'    /    CHECKLIST'],'#fff5db','#502417')
 label(m,0,-.296,.041,1.08,.132,[i===4||i===6?'!   REVIEW ORDER':'ORDER DESK   •   LIVE'],'#fff5db','#502417')
 }else{
 label(m,0,.294,.043,1.08,.145,['•  CANDIDATE  001     /     INTERNAL'],'#171821','#ed9c61')
 label(m,0,-.298,.043,1.08,.124,['━━━━━━━━   0'+(i+1)+' / 07'],'#171821','#77e3cf')
 }
 })
 frame=(t,j,p,v,u)=>{
 let talk=(j%2===1)!==debug
 a.act(t,talk?0:v,[.6,0,.05,.45,-.72,.6,1][j],.38+.32*sin(4*t),.19)
 bot.position.y=(kitchen?1.36:debug?1.5:1.706)+sin(t*3)*.047+.074*sin(p*PI)
 bot.rotation.set(.105*cos(t*3),-.38+.21*sin(3*t),sin(t*4)*.1)
 eyes.forEach((e,i)=>{e.scale.y=1-.96*max(0,cos(t*3))**70;e.rotation.z=(i?1:-1)*.32*sin(2*t)})
 lips.scale.y=.009+(talk?v*.047:0)
 let insert=(kitchen&&[0,3,4,5,6].includes(j)&&p<(j===0?.19:j===3?.65:.32))||(debug&&[0,1,3,4,5].includes(j)&&p<(j===1?.87:.31))||(!debug&&!kitchen&&[0,4,5,6].includes(j)&&p>.59)
 cards.forEach((m,i)=>{m.visible=insert&&i===j;m.rotation.y=.068*sin(t);m.position.y=1.57+.035*cos(t*4)})
 if(insert){look(.052*sin(t),1.66,4.11-p*.28,0,1.59,1.13,43);return}
 let shot=(kitchen?[1,0,2,0,1,2,1]:debug?[2,1,1,2,1,0,2]:[0,2,1,2,0,2,1])[j]
 if(debug&&p>.7)shot=3-shot
 if(shot===1)look(.36+.14*p,1.81+.09*cos(t),1.934-.22*p,-.385,1.635,0,42,debug?.08:0)
 else if(shot===2)look(-.47+.15*p,1.65,2.23-.294*p,.45,bot.position.y,.35,debug?44:48)
 else look(.28*sin(t*.56),1.84,4.16-.49*p,0,1.54,0,43)
 }
 }

 if(id===1){
 sun.intensity=1.42;back.intensity=1.51
 room(0x20524a,0x563427);windowpane(-1.27,1.96);pendant(-.68,2.46,-.97)
 for(let j=0;j<7;j++){let x=(j-3)*1.04
 B(s,0x643223,x,.5,-1.84,1.02,1,.84,.03);B(s,gold,x,.86,-1.4,.264,.035,.035)}
 B(s,0xddd6c5,0,1.005,-1.77,7,.087,1)
 plant(s,-1.76,1.075,-1.587);cup(s,-.44,1.062,-1.44,iv)
 for(let i=0;i<3;i++){let x=i*.39-.13;rod(s,ink,[x,2.65,-2],[x,2.12,-2],.014);O(s,i===1?0xaa5934:ink,x,2,-2,.159,.159,.04)}
 let fridge=G(s,1.02,0,-1.09)
 B(fridge,0xcacfb1,0,1.155,0,1.06,2.31,.85,.092)
 for(let [y,h] of [[.785,1.48],[1.904,.705]])B(fridge,0xf9dcb1,0,y,.465,1.044,h,.161,.061)
 for(let y of [1.74,1.337])B(fridge,0x8a6655,-.369,y,.627,.036,.25,.107,.016)
 label(fridge,.199,1.94,.549,.44,.232,['BUY MILK'],'#f9cd63','#532b25','Georgia').rotation.z=.13
 O(fridge,red,.2,2.057,.567,.034)
 ring(fridge,ink,-.37,1.558,.719,.074,.014)
 B(fridge,gold,-.37,1.457,.732,.221,.157,.069,.022)
 O(fridge,ink,-.37,1.46,.77,.021,.031,.009)
 for(let j of [-1,1]){
 for(let n=0;n<14;n++)B(s,0x774436,j*(.7+n*.054),.975,.633,.025,.001,.313).rotation.y=.3
 }
 let a=actor('flatmate',-.53,.261,.51),b=actor('chef',.531,.155,-.65,.979)
 desk(.911,wood,1.07)
 cup(s,-.38,.966,1.041,teal);cup(s,.34,.966,1.09,red)
 light(-1,1.43,.744,0xffab72,.91)
 frame=(t,j,p,v,u)=>{
 let lock=j===0&&u<.95||j===3&&p>.61||j===6&&p>.48
 a.q.visible=b.q.visible=!lock
 a.act(t,j%2===0?v:0,j===6?1:-.37,j<4?.65:.095,j===6?.76:.07)
 b.act(t,j%2?v:0,j===4?-.61:j===6?1:.12,j===1?.715:.12,j===6?-1:.01)
 if(lock)look(.44+.27*p,1.509+.174*sin(t),.864-.12*p,.666,1.558,-.4,38,j===6?.09:0)
 else if(j===2||j===5||j===6)look(-.265+.39*p,1.523,3.94-.25*p,0,1.397,.26,45)
 else if(j%2)look(-.51+.32*p,1.78,2.32,.533,1.57,.14,41)
 else look(.66-.27*p,1.59,2.324,-.52,1.55,.261,37)
 }
 }
 if(id===8){
 room(0xe8bb74,0xb69274);windowpane(.85,3.184)
 for(let j=0;j<15;j++)B(s,iv,.85,1.01+j*.13,-2.02,3.28,.058,.117).rotation.x=.35
 for(let x of [-2.5,-1.5,-.5,.5,1.5,2.5]){
 B(s,0x384153,x,1.34,-1.325,.685,.462,.056);B(s,ink,x,1.065,-1.325,.055,.264,.091)
 B(s,0x283b52,x,1,-.733,.584,.69,.14,.062)}
 desk(.964,0xc38755,-1.29);wallArt(-1.53,1.986,0x39689b)
 label(s,-1.583,1.854,-2.192,.891,.321,['TEAM FIRST'],'#fff7da','#173558')
 let a=actor('boss',-.594,.29,.64),b=actor('clerk',.57,.098,-.62,.962)
 let team=[0,1,2].map(i=>actor('extra',i-1,-.54,0,.9))
 desk(.887,0xf4ce9a,.98)
 let clock=G(s,.87,1.42,.87)
 O(clock,ink,0,0,0,.38,.38,.062);O(clock,iv,0,0,.03,.353,.353,.066)
 for(let j=0;j<12;j++){let ang=j*PI/6;B(clock,ink,.307*sin(ang),.307*cos(ang),.092,.017,.036,.01).rotation.z=-ang}
 let hand=G(clock);B(hand,red,0,.134,.124,.026,.283,.02);B(clock,ink,-.099,0,.11,.216,.026,.013)
 frame=(t,j,p,v)=>{
 let time=j===5||j===4&&p>.66
 clock.visible=time;hand.rotation.z=-12.57*p
 a.q.visible=b.q.visible=j!==1
 team.forEach((m,k)=>{m.q.visible=j===1;m.q.position.x=k-1+5.1*ease(1.4*p);m.q.rotation.y=1.54;m.act(t,0,.5,0,0,1)})
 a.act(t,[0,3,6].includes(j)?v:0,j===6?.69:j>2?-.5:.15,j===0?1:j===3?.77:.23,.17)
 b.act(t,j===4||j===5?v:0,j===6?.93:0,j===4?.807:.17,-.014)
 if(time)look(.746+.21*p,1.35,2.77,.87,1.42,.87,47,.11)
 else if(j===1)look(-.3+p,1.83,4.4,.08,1.39,-.64,48)
 else if(j===2||j===4||j===6&&p>.72)look(-.38+.14*p,1.83,2.11,.58,1.54,.05,41)
 else look(.65-.31*p,1.21+.3*p,2.35-.22*p,-.58,1.592,.23,41)
 }
 }
 if(id===14){
 sun.color.set(0xffe6d5);back.color.set(0xff98ba)
 room(0x9a4058,0xc77965);
 for(let i=-6;i<7;i++){
 B(s,0xffe3a4,i*.57,1.74,-2.402,.012,3.5,.015)
 for(let j=0;j<6;j++)B(s,0xe8ae74,i*.57+.285,.28+j*.6,-2.402,.071,.071,.021).rotation.z=.785
 }
 for(let j of [-1,1])for(let n=0;n<6;n++)O(s,n%2?0x7b0d32:0x9e2644,j*(1.137+n*.08),1.575,-1.99,.078,1.66,.118)
 windowpane(0,2.3);wallArt(-1.92,1.93,0xd13b53);wallArt(1.92,1.93,teal)
 for(let x of [-1.46,0,1.46])pendant(x,2.618,-1.253)
 for(let i=0;i<29;i++)O(s,glow(0xffe78d),.17*(i-14),2.318+.163*cos(i*.466),-1.41,.026)
 for(let j of [-1,1]){rod(s,wood,[j*1.59,0,-.44],[j*1.59,.787,-.44],.051)
 rod(s,iv,[j*1.59,.772,-.44],[j*1.59,.826,-.44],.482)
 cup(s,j*1.641,.83,-.188,teal);plant(s,j*1.32,.84,-.5)}
 let a=actor('boy',-.445,.34,.596),b=actor('woman',.481,.046,-.68,.965),extras=[-1,1].map(j=>actor('extra',j*1.25,-1.07,-j*.421,.95))
 let bx=G(s,-.143,.96,.581)
 B(bx,0x831334,0,0,0,.244,.113,.165,.034)
 B(bx,iv,0,.051,0,.212,.025,.135,.01)
 let lid=G(bx,0,.059,-.078);B(lid,0x861c33,0,0,.079,.244,.07,.16,.03)
 function ear(parent,x,y,z){let g=G(parent,x,y,z);O(g,0xffffff,0,0,0,.042,.04,.037);O(g,ink,0,0,.032,.021,.016,.007);B(g,iv,.03,-.035,0,.02,.095,.027,.007);return g}
 let bud=ear(bx,0,.088,0);let lost=ear(s,.064,.042,.678);lost.rotation.z=1.27
 for(let k=0;k<9;k++){let g=G(a.body,.196+k*.01,.468,.21);O(g,k%2?0xb51239:0xe0384b,.023*cos(k*4),.026*sin(k*4),.047,.021,.035,.035)}
 
 frame=(t,j,p,v)=>{
 let kneel=(j===0?ease(p*1.9):1)
 a.q.position.y=-.56*kneel
 a.body.rotation.x=j>=5?.58:.06
 b.q.position.y=j===6?-.67*ease(p*3):0
 b.body.rotation.x=j===6?.55:.04
 a.act(t,j===3?v:0,j>3?-.76:.53,j>=5?.29:1.16,.16)
 b.act(t,j===2?v:0,j===2?1:j>=4?-.78:.26,j===2?.82:.17,-.18)
 extras.forEach((m,k)=>{m.q.position.y=j===6?-.67*ease(p*2.7):0;m.act(t,0,.45,j===1?.84+.2*sin(16*t):.17);m.body.rotation.x=j===6?.74:.02})
 lost.visible=j>=5;bud.visible=j>=4;bx.visible=j<5;bx.position.y=.742+.56*(1-kneel);lid.rotation.x=-1.77*(j?1:ease(p*2));bud.position.y=.092+(j===4?.118*ease(p*2):0)
 if(j===4)look(-.148+.097*p,.92,1.24,-.143,.83,.58,42)
 else if(j===5)look(.23-.25*p,.13,.993+.49*p,.065,.053,.68,38)
 else if(j===2)look(-.41+.12*p,1.456,1.775,.48,1.62,.07,39)
 else if(j===3)look(.423,1.378,2.04-.33*p,-.444,1.18,.34,40)
 else look(.2*sin(t),j===6?.49:1.46,j===6?5.482+.5*p:4.15,0,j===6?.818:1.22,.11,46)
 }
 }
 if(night){
 s.fog=new T.FogExp2(0x557197,.037)
 B(s,0x849eb2,0,-.168,-4,100,.32,100)
 let seed=19;function random(){seed=seed*16807%2147483647;return seed/2147483647}
 for(let j=0;j<63;j++){
 let x=(random()-.5)*78,z=-8-random()*37,h=2+random()*15
 let geo=new T.ConeGeometry(h*.79,h,11,14)
 let attr=geo.attributes.position
 for(let n=0;n<attr.count;n++){let y=attr.getY(n);attr.setY(n,y+(random()-.5)*h*.16)}
 geo.computeVertexNormals()
 mesh(s,geo,new T.MeshStandardMaterial({color:j%2?0x99acc4:0x829dbd,flatShading:true}),x,h*.49,z)
 }
 for(let i=0;i<67;i++){
 let x=(i%2?1:-1)*(2+random()*17),z=-random()*12,h=1+random()*3
 for(let j=0;j<3;j++){mesh(s,new T.ConeGeometry(h*(.27-j*.047),h*.62,8),0x12293b,x,h*(.38+j*.213),z);mesh(s,new T.ConeGeometry(h*(.22-j*.047),h*.52,8),0xcddfeb,x,h*(.48+j*.213),z)}
 }
 let a=actor('trek',-.291,.04,.37,.976)
 B(a.body,0x40202a,0,.284,-.34,.489,.673,.348,.092)
 let lamp=G(a.arms[1][1],0,-.361,.019)
 rod(lamp,ink,[0,0,-.126],[0,0,.182],.054,.091)
 let bulb=O(lamp,glow(0xffebaa),0,0,.19,.081,.081,.012)
 let flash=light(.031,1.5,.714,0xff9f47,1)
 let mirror=G(s,.103,.94,-2.23);B(mirror,wood,0,0,0,1.127,1.91,.139,.063);B(mirror,0xa5d0eb,0,0,.079,.998,1.781,.024)
 for(let j of [-1,1])B(mirror,iv,.084*j,.2,.099,.049,1.36,.02).rotation.z=-.47
 let reflected=actor('trek',.091,-2.065,.165,.824)
 reflected.q.scale.z=.083
 for(let k=0;k<2;k++)B(mirror,glow(0xd5ebf6),.358+k*.063,.26,.263,.023,.74,.012).rotation.z=-.326
 for(let n=0;n<12;n++)O(s,0x4a6281,-.29+(n%2?.093:-.093),.002,.6+n*.33,.065,.006,.122)
 let mark=O(s,glow(0xfffac0),.056,3.19,-7.516,.12)
 let snow=new Float32Array(3200*3)
 for(let j=0;j<snow.length;j+=3){snow[j]=random()*19-9.5;snow[j+1]=random()*14;snow[j+2]=random()*18-13}
 let geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(snow,3))
 let flakes=new T.Points(geo,new T.PointsMaterial({color:0xeefaff,size:.025}));s.add(flakes)
 frame=(t,j,p,v)=>{
 let on=j===2?true:j===0?(p<.57||p>.71):cos(t*6)>.07
 reflected.q.visible=j===5;reflected.q.position.x=.066+.116*sin(t*1.4);reflected.act(t,0,.56);mirror.visible=j>=5;mark.visible=j<5;mark.scale.setScalar(on?.13:.025)
 bulb.visible=on;flash.intensity=on?1.5:.088
 lamp.visible=j===2;lamp.rotation.x=2.31
 a.act(t,0,j===6?1:-.11,j===2?.9:.18,.05,j===4?1:0)
 a.q.rotation.y=[3.1,.36,.14,2.97,2.86,2.99,.51][j]
 a.q.position.z=j===4?1.36-2.4*p:.04
 a.q.visible=j!==5
 s.fog.color.set(j>=4?0xd8e1f3:0x425b83);s.background.copy(s.fog.color)
 sun.intensity=j>=4?2.41:.77
 for(let i=1;i<snow.length;i+=3)snow[i]=(18+i*3.167-t*.76)%14-1
 geo.attributes.position.needsUpdate=true;flakes.position.x=sin(t)*.38
 if(j===0)look(1.65-1.4*p,3.64-p,5.52,.06,1.89,-1,47)
 if(j===1||j===6)look(.45+.28*p,1.63,1.62-.4*p,-.27,1.64,.042,36,j===6?.08:0)
 if(j===2)look(.58,1.44,1.96+.23*p,.02,1.28,.32,42)
 if(j===3)look(-.93+.4*p,1.75,1.5,.046,2.83,-7,40)
 if(j===4)look(1.79,2.917,4.88-1.4*p,-.16,.98,-.47,41)
 if(j===5)look(-.71+.76*p,1.362,1.77-.639*p,.107,.99,-2.23,46)
 }
 }

 return (c,t,j,p,v,u)=>{frame(t,j,p,v,u);r.render(s,camera);c.drawImage(r.domElement,0,0,540,960)}
}
