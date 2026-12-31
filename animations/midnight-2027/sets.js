import {T,pt,group,put,box,cyl,rod,ball,mesh,glow,shadow,batch,lit,texture,panel,rand,sin,cos,PI,tau,ease,cl,tube} from './world.js'
const cream='#ffe9bd',red='#b71a38',teal='#096463',night='#0f1b37',honey='#f5aa45',light=lit('#fff2c0'),brass=new T.MeshPhongMaterial({color:0xe3993a,specular:0xffedbb,shininess:37}),wood='#814332',pink='#fe8091'
function ring(p,x,y,z,r,d,col=brass){return mesh(p,new T.TorusGeometry(r,d,10,84),col,x,y,z)}
function star(p,x,y,z,r,m=light,k=5){
 const sh=new T.Shape()
 for(let i=0;i<2*k;i++){let a=i*PI/k,d=i%2?r*.44:r;sh[i?'lineTo':'moveTo'](d*sin(a),d*cos(a))}
 sh.closePath()
 return mesh(p,new T.ExtrudeGeometry(sh,{depth:r*.09,bevelSegments:2,bevelSize:r*.048,bevelThickness:r*.04}),m,x,y,z)
}
function writing(p,x,y,z,w,h,text,col=cream,f='Baskerville'){
 return panel(p,x,y,z,w,h,texture(1024,Math.round(1024*h/w),(c,W,H)=>{
 c.font='bold '+H*.78+'px '+f;c.textAlign='center';c.textBaseline='middle';c.fillStyle=col;c.fillText(text,W*.5,H*.51,W*.98)
 }))
}
function lamps(p,x,y,z,w,d,n){
 let prev
 for(let i=0;i<=n;i++){
 let u=i/n,X=x+w*(u-.5),Y=y-d*4*u*(1-u),q=[X,Y,z]
 if(prev)rod(p,prev,q,.014,night)
 rod(p,q,[X,Y-.09,z],.023,brass);ball(p,X,Y-.118,z,.058,.08,.058,i%3?light:lit('#ff9b47'),9)
 glow(p,X,Y-.115,z,.74,.74,'#ff9f3c',.49)
 prev=q
 }
}
function sky(s){
 s.background=texture(1080,1920,(c,W,H)=>{
 let g=c.createLinearGradient(0,0,0,H);['#040921','#142557','#573970','#ec8277','#361e43'].forEach((v,i)=>g.addColorStop([0,.32,.59,.83,1][i],v));c.fillStyle=g;c.fillRect(0,0,W,H)
 for(let i=1;i<1300;i++){
 let a=rand(i)*W,b=rand(i+3000)*H,r=.6+rand(i+100)**7*2
 c.fillStyle='rgba(255,245,208,'+(.22+.7*rand(i+501))+')';c.beginPath();c.arc(a,b,r,0,tau);c.fill()
 }
 })
 s.fog=new T.FogExp2('#443465',.019)
 s.add(new T.HemisphereLight(0xfff4fe,0xe78985,1.45))
 put(s,new T.DirectionalLight(0xffdbab,2.05),4,7,6)
 put(s,new T.DirectionalLight(0x8bdfff,2.8),-5,4,-3)
}
function skyline(s,base=0){
 let p=group(s,0,base,0)
 for(let j=0;j<3;j++)for(let i=-11;i<=11;i++){
 let n=300+j*77+i,H=3+rand(n)*7+j*1.15,X=i*2.45+rand(n+4),Z=-6-j*6-rand(n+13),Y=H-9
 let col=['#141a37','#20305a','#2e3158','#1c244b'][n%4]
 box(p,X,Y-H/2,Z,2.14,H,2,col)
 box(p,X,Y,Z,2.24,.13,2.2,night)
 box(p,X+.24,Y+.3,Z,1.2,.56,1.1,col)
 if(n%4==0){cyl(p,X,Y+1,Z,.039,1.42,brass);ball(p,X,Y+1.74,Z,.08,.08,.08,lit('#ff4550'))}
 for(let k=0;k<4;k++)for(let l=0;l<H/.62-1;l++){
 let r=rand(n*135+k*25+l)
 if(r<.26)continue
 box(p,X-.73+k*.48,Y-l*.62-.47,Z+1.009,.28,.34,.018,lit(r>.83?'#fff4b1':r>.65?'#ffab50':r>.56?'#ff7066':r>.45?'#74b3df':'#353d70'))
 }
 }
 batch(p)
}
function pine(p,x,y,z,S){
 let g=group(p,x,y,z);g.scale.setScalar(S)
 for(let i=0;i<3;i++){
 cyl(g,0,.79+i*.58,0,.018,1.47,teal,'y',14,.84-i*.14)
 cyl(g,0,.31+i*.58,0,.57-i*.12,.16,brass,'y',14,.64-i*.12)
 for(let j=0;j<12;j++){
 let a=j*PI/6,r=.66-i*.105
 ball(g,r*sin(a),.4+i*.56,r*cos(a),.055,.066,.055,j%3?light:red,8)
 }}
 star(g,0,2.63,0,.19);glow(g,0,2.62,0,1,1,honey)
}
function figure(p,x,y,z,dress,hair,skin,cap=false){
 let b=group(p,x,y,z),g=group(b,0,.56,0),head=group(g,0,1,0),eyes=[],arms=[],legs=[]
 for(let a of [-1,1]){
 let leg=group(b,.156*a,.71,0);legs.push(leg)
 cyl(leg,0,-.285,0,.135,.59,night)
 box(leg,0,-.607,.057,.27,.2,.42,wood,.083)
 let arm=group(g,.325*a,.52,0);arms.push(arm)
 rod(arm,[0,0,0],[.14*a,-.42,.12],.127,dress,15)
 ball(arm,0,0,0,.129,.129,.129,dress)
 ball(arm,.16*a,-.48,.14,.12,.133,.123,skin)
 }
 cyl(g,0,.325,0,.401,.71,dress,'y',28,.32)
 cyl(g,0,.27,0,.404,.055,brass)
 for(let i=0;i<3;i++)ball(g,0,.36+.102*i,.37,.028,.028,.024,brass)
 ball(head,0,.03,0,.479,.51,.456,skin)
 ball(head,0,.21,-.096,.514,.457,.47,hair)
 for(let a of [-1,1]){
 ball(head,a*.447,0,0,.098,.117,.08,skin)
 ball(head,a*.449,-.079,.057,.034,.058,.037,brass)
 ball(head,a*.253,-.133,.36,.097,.054,.023,'#df755e').rotation.y=a*.54
 let eye=group(head,.18*a,.008,.414);eyes.push(eye)
 ball(eye,0,0,0,.061,.089,.037,'#28131c')
 ball(eye,-.013,.025,.039,.017,.017,.012,light)
 rod(head,[.127*a,.139,.427],[.22*a,.153,.386],.02,hair)
 }
 ball(head,0,-.079,.452,.056,.044,.05,skin)
 tube(head,[[-.104,-.178,.416],[0,-.213,.417],[.104,-.178,.416]],.015,'#71212d')
 for(let i=0;i<6;i++)ball(head,(i-2.5)*.141,.367+.06*sin(i),.223,.19,.155,.167,hair)
 if(cap){
 cyl(head,0,.315,0,.515,.18,dress)
 ball(head,0,.436,0,.49,.315,.46,dress)
 ball(head,0,.756,0,.105,.107,.109,cream)
 }else ball(head,.105,.6,-.146,.29,.28,.309,hair)
 return {b,g,head,arms,legs,pose(t){
 g.position.y=.56+.017*sin(t*3)
 head.rotation.y=.23*sin(1.95*t);head.rotation.z=.058*sin(2*t)
 for(let e of eyes)e.scale.y=1-.94*Math.pow(Math.max(0,cos(2.91*t)),108)
 }}
}
function letter(s){
 let p=group(s)
 box(p,0,0,0,3.34,2.04,.122,red,.067)
 for(let i of [-1,1]){
 rod(p,[1.57*i,.921,.075],[1.57*i,-.921,.075],.013,brass)
 rod(p,[1.57,.921*i,.075],[-1.57,.921*i,.075],.013,brass)
 rod(p,[1.63*i,-.98,.065],[0,.223,.065],.017,'#761332')
 }
 let sh=new T.Shape();sh.moveTo(-1.636,.983);sh.lineTo(1.636,.983);sh.lineTo(.098,-.087);sh.quadraticCurveTo(0,-.16,-.098,-.087);sh.closePath()
 mesh(p,new T.ExtrudeGeometry(sh,{depth:.049,bevelSize:.018,bevelThickness:.015}), '#e12240',0,0,.078)
 for(let i of [-1,1])rod(p,[i*1.554,.971,.152],[0,-.088,.152],.014,brass)
 cyl(p,0,-.074,.177,.347,.102,brass,'z',64)
 ring(p,0,-.074,.236,.296,.018,light);star(p,0,-.075,.244,.204,cream)
 let back=group(p,0,0,-.067);back.rotation.y=PI
 for(let i of [-1,1]){
 rod(back,[1.57*i,.921,0],[1.57*i,-.921,0],.013,brass)
 rod(back,[1.57,.921*i,0],[-1.57,.921*i,0],.013,brass)}
 writing(back,0,.012,.018,2.45,1.02,'For you',cream,'Snell Roundhand')
 for(let i of [-1,1])star(back,0,i*.663,.028,.108,light,4)
 glow(p,0,0,0,6,5,'#ff7046',.34)
 return p
}
function bakery(s){
 let p=group(s)
 box(p,0,-.22,0,19,.42,18,'#545073')
 box(p,0,.07,0,6.2,.18,3.6,'#c97550',.07)
 box(p,0,2.34,-1,5.8,4.6,1.4,teal,.1)
 box(p,0,2,.04,5.44,3.61,.08,brass)
 box(p,0,1.91,.095,5.23,3.41,.08,'#c75b39')
 for(let i=0;i<15;i++){
 let x=(i-7)*.391,col=i%2?cream:red
 box(p,x,3.58,.68,.39,.18,1.53,col,.039).rotation.x=.27
 box(p,x,3.17,1.389,.39,.484,.158,col,.071)
 ball(p,x,2.97,1.386,.193,.142,.08,col)
 }
 for(let x of [-2.665,2.665,.575]){
 box(p,x,1.7,1.1,.19,3.31,.27,teal,.023);box(p,x,.36,1.1,.32,.44,.37,brass)
 }
 for(let y of [1.28,2.18]){
 box(p,-1.04,y-.14,.58,2.94,.096,.8,wood)
 for(let i=-1;i<=1;i++){
 let x=-1.04+i*.94
 cyl(p,x,y+.027,.64,.369,.276,i===0?pink:wood)
 cyl(p,x,y+.193,.64,.378,.085,cream)
 for(let j=0;j<7;j++)ball(p,x+.274*cos(j*tau/7),y+.28,.64+.274*sin(j*tau/7),.065,.063,.064,red,10)
 }}
 box(p,-1.05,.59,1,3.13,.9,.77,teal,.04)
 box(p,-1.05,1.03,1,3.13,.14,.87,brass,.032)
 box(p,0,4.27,.031,5.05,.856,.39,brass,.19);box(p,0,4.27,.205,4.96,.751,.16,'#662134',.094)
 writing(p,0,4.267,.297,4.23,.68,'BAKERY')
 for(let i of [-1,1]){star(p,2.067*i,4.27,.32,.173);pine(p,i*3.41,.04,1.13,1.04)}
 lamps(p,0,3.15,1.52,5.7,.315,17)
 lamps(p,0,6.15,1.05,12,1.074,27)
 batch(p)
 let f=figure(s,1.403,.173,1.27,cream,'#39172d','#c67751');f.b.scale.setScalar(.99)
 shadow(s,1.51,1.35,1.7,1.02,.169)
 let sign=group(s,-1.07,2.75,1.56)
 for(let x of [-.69,.69])rod(sign,[x,-.712,0],[0,0,0],.021,brass)
 box(sign,0,-.82,0,1.91,.685,.123,'#113949',.06);writing(sign,0,-.818,.07,1.68,.57,'OPEN')
 put(s,new T.PointLight('#ffac56',5,4),-.4,2.27,1.56)
 return t=>{
 f.pose(t);f.head.rotation.y=-.21+.19*sin(4*t)
 f.arms[1].rotation.z=ease((t-3.45)*1.89)*(2.29+.41*sin(t*10))
 sign.rotation.z=.23*sin(6*t)*Math.exp(-.44*(t-3));sign.rotation.y=PI*(1-ease((t-3.45)*1.29))
 }
}

function tailor(s){
 let p=group(s)
 box(p,0,-.1,0,13,.2,9,wood)
 for(let i=-3;i<=3;i++){box(p,i*1.58,2.3,-2.09,.105,5.7,.12,wood);box(p,0,1.27*i,-2.09,13,.113,.12,wood)}
 ball(p,1.71,4.31,-4,.72,.72,.72,light);glow(p,1.71,4.31,-3.83,4,4,'#ffe486')
 lamps(p,0,4.44,-1.85,8,.68,23)
 let f=figure(s,-.71,.298,.461,teal,'#241931','#d69266');f.b.scale.setScalar(1.415)
 box(p,-1.38,1.003,1.28,3.37,.186,1.59,wood,.073)
 for(let x of [-2.82,-.124])box(p,x,.462,1.79,.173,1.003,.17,wood)
 // Cast iron sewing machine with a moving needle and flywheel.
 let g=group(p,-.838,1.103,1.504)
 box(g,0,.07,0,1.42,.13,.63,night,.056)
 box(g,-.409,.449,0,.368,.751,.433,night,.11)
 box(g,.015,.798,0,1.24,.355,.454,night,.133)
 box(g,.5,.655,0,.279,.485,.36,night,.082)
 box(g,-.023,.8,.233,1.029,.041,.016,brass)
 cyl(g,-.24,1.12,0,.097,.285,red);cyl(g,-.24,1.27,0,.12,.042,cream)
 let spool=group(s,-1.547,1.87,1.283)
 ring(spool,0,0,0,.238,.046,brass);for(let i=0;i<6;i++)rod(spool,[0,0,0],[.237*sin(i*PI/3),.237*cos(i*PI/3),0],.017,brass)
 let needle=rod(s,[-.338,1.24,1.5],[-.338,1.73,1.5],.021,brass)
 box(p,-.302,1.262,1.77,.781,.049,1.07,red)
 box(p,-.302,.79,2.278,.781,.961,.073,red,.026)
 for(let i=0;i<3;i++)star(p,-.29,.553+i*.25,2.321,.087,brass,4)
 for(let i=0;i<3;i++){
 cyl(p,-2.028-i*.3,1.326,1.75,.12,.423,[pink,honey,teal][i]);cyl(p,-2.028-i*.3,1.549,1.75,.156,.056,cream)}
 // Made-to-measure dress, beadwork, satin hem.
 let d=group(p,1.211,0,.613)
 shadow(d,0,0,2.53,1.53)
 cyl(d,0,.086,0,.6,.173,wood);cyl(d,0,1.32,0,.055,2.63,brass)
 ball(d,0,2.492,0,.428,.56,.275,cream)
 cyl(d,0,3.025,0,.136,.31,wood);ball(d,0,3.196,0,.119,.127,.119,brass)
 cyl(d,0,1.374,0,.31,1.655,red,'y',50,1.022)
 for(let i=0;i<24;i++){
 let a=i*PI/12
 rod(d,[.959*cos(a),.57,.959*sin(a)],[.297*cos(a),2.16,.297*sin(a)],.075,red)
 for(let j=0;j<3;j++){
 let r=1.043-.04*j
 ball(d,r*cos(a),.619+.097*j,r*sin(a),.044,.048,.044,j===1?light:brass,8)
 }}
 ball(d,0,2.41,0,.45,.406,.304,red)
 cyl(d,0,2.196,0,.39,.134,brass)
 for(let i of [-1,1])ball(d,i*.387,2.671,0,.201,.224,.267,red)
 for(let i=-2;i<=2;i++){
 let a=i*.412;star(d,.776*sin(a),1.25+.113*cos(6*a),.771*cos(a),.106,light)
 }
 for(let i=0;i<9;i++)ball(d,(i-4)*.065,2.658+.011*(i-4)**2,.265,.036,.036,.039,light)
 put(s,new T.PointLight('#ffb657',6,5),-.847,2.56,2.8);batch(p)
 return t=>{
 f.pose(t);f.head.rotation.x=.24+.065*sin(t*4);f.head.rotation.y=.264+.53*ease(t-9.37)
 f.arms.forEach((a,i)=>{a.rotation.x=-.76+.109*sin(t*21+i);a.rotation.z=i?-.27:.26})
 spool.rotation.z=t*6;needle.position.y=.065*cos(t*29)
 }
}
function ascent(s){
 let p=group(s),f=figure(s,-2,0,0,'#dc3a2d','#332131','#d58761',true)
 f.b.scale.setScalar(.76);f.b.rotation.y=.961
 for(let i=-4;i<=5;i++){
 let x=-1.84+i*.752,y=i*.392
 box(p,x,y-3,0,.751,6,1.87,'#273559',.036);box(p,x,y-.099,0,.746,.186,1.93,teal,.042)
 box(p,x,y-.12,.967,.742,.048,.024,brass)
 star(p,x,y-.385,.943,.067,light,4)
 }
 let prize=group(s,2.1,3.65,0)
 star(prize,0,0,0,.499,brass);star(prize,0,0,.091,.399,light);glow(prize,0,0,.03,3.3,3.3,honey)
 let halo=put(s,new T.PointLight('#ffbe61',6,4),2.01,4.314,.86)
 let sh=shadow(s,0,0,1.17,.94,.029)
 batch(p)
 return t=>{
 let n=cl((t-11.34)/3.43)*5,j=Math.floor(n),r=n-j,q=j+ease(r)
 f.pose(t);f.b.position.set(-1.84+q*.752,q*.392+.13*sin(r*PI),0)
 f.head.rotation.x=-.261;f.b.rotation.y=.98-.85*ease(t-14.34)
 f.g.rotation.z=.063*sin(PI*n)
 sh.position.set(f.b.position.x,.392*Math.round(q)+.023,0)
 f.legs.forEach((a,i)=>{let k=(i?1:-1)*cos(n*PI);a.rotation.x=.569*k*sin(PI*r);a.position.y=.71+.146*Math.max(0,k)*sin(r*PI)
 f.arms[i].rotation.x=-a.rotation.x-ease(t-14.2)*1.03;f.arms[i].rotation.z=(i?1:-1)*ease(t-14.2)*1.66})
 let u=ease((t-14.15)*1.4)
 prize.position.x=2.089-.175*u;prize.position.y=4.16+.146*u+.107*sin(5*t);prize.rotation.y=.46*cos(3*t)
 halo.intensity=2+2*u
 }
}
function clock(s){
 let g=group(s)
 cyl(g,0,0,0,2.021,.383,brass,'z',96);cyl(g,0,0,.206,1.941,.091,night,'z',96)
 for(let r of [2.037,1.939,1.866,1.311,1.264,.662])ring(g,0,0,.275,r,r>1.93?.052:.014,brass)
 for(let i=0;i<60;i++){
 let a=i*PI/30,q=group(g);q.rotation.z=-a
 box(q,0,1.759,.273,i%5?.019:.051,i%5?.079:.189,.046,i%5?brass:light)
 if(i%5==0)writing(g,1.497*sin(a),1.497*cos(a),.303,.493,.373,''+(i/5||12))
 if(i%5==0)star(q,0,1.133,.311,.066,brass,4)
 if(i%2==0){ball(q,0,2.057,.345,.048,.048,.048,light);glow(q,0,2.062,.37,.42,.42,'#ffaf54',.61)}
 }
 batch(g)
 let sec=group(s,0,0,.456),min=group(s,0,0,.343)
 box(min,0,.643,.002,.075,1.58,.073,brass,.03);star(min,0,1.37,.028,.097,light,4)
 box(min,0,.412,.046,.139,1.02,.039,brass,.019)
 box(sec,0,.715,.002,.034,2.021,.049,'#ff3935');ring(sec,0,-.316,0,.099,.022,red)
 cyl(s,0,0,.502,.118,.079,brass,'z',42)
 return t=>{let k=t-17.93,beat=Math.floor(k)+ease((k-Math.floor(k))*9)
 sec.rotation.z=(3-beat)*PI/30;min.rotation.z=.031*(1-ease(t-20))}
}
export function set(id){
 let s=new T.Scene();sky(s)
 let update=()=>{}
 if(id==='bakery')update=bakery(s)
 if(id==='tailor')update=tailor(s)
 if(id==='steps')update=ascent(s)
 if(id==='party')update=party(s)
 if(id==='clock')update=clock(s)
 if(id!=='tailor')skyline(s,id==='final'?-2.99:-1)
 if(id==='mail'||id==='reveal'){
 let p=letter(s)
 lamps(s,0,4.587,-2.11,10,1.14,22)
 update=t=>{
 if(id==='mail'){
 p.rotation.set(-.19+.16*sin(t*2),-.51+.447*t,.142*cos(3*t))
 p.position.set(.287*sin(2.9*t)+5.6*ease((t-2.38)*1.85),.157*sin(t*3)+.31,0)
 }else{
 let u=ease((t-15.77)*1.01)
 p.rotation.set(-.12+.189*u,PI*u+.19*(1-u),.24*(1-u)-.085)
 p.position.set(-3.4*(1-ease((t-15.49)*2.66)),.043+.063*sin(t*4),0)
 }}}
 if(id==='final'){
 lamps(s,0,5.077,-2.6,14,1.36,27)
 pine(s,-3.34,-5.02,.41,1.32);pine(s,3.49,-5.37,.22,1.62)
 }
 return {s,update}
}
function party(s){
 let p=group(s)
 cyl(p,0,-.28,0,4.17,.58,teal,'y',68)
 cyl(p,0,-.106,0,4.188,.103,brass,'y',68)
 cyl(p,0,-.011,0,4.179,.067,'#9e4d41','y',68)
 for(let a of [-1,1]){
 pine(p,a*2.23,.01,-1.5,1.268)
 for(let j=0;j<2;j++){
 let x=(1.69+j*.832)*a,y=4.29+j*.66
 rod(p,[x,7,-2],[x,y,-2],.012,brass)
 star(p,x,y,-2,.26,light);glow(p,x,y,-2,1.27,1.27,honey)
 }}
 lamps(p,0,6.27,-2.17,10,1.03,23)
 batch(p)
 let people=[figure(s,-1.126,.05,0,cream,'#39172d','#c67751'),figure(s,0,.05,.593,'#dc3a2d','#332131','#d58761',true),figure(s,1.124,.05,0,teal,'#241931','#d69266')]
 for(let [i,f] of people.entries()){
 f.b.scale.setScalar(i===1?.839:1.152)
 f.b.rotation.y=(1-i)*.209
 shadow(s,f.b.position.x,f.b.position.z,1.64,1.066,.028)
 }
 put(s,new T.PointLight('#ffab67',4,4),0,2.6,2.1)
 return t=>{for(let [i,f] of people.entries()){
 f.pose(t+.58*i)
 let v=Math.max(0,sin(5*t+1.115*i))
 f.b.position.y=.049+.17*v*v
 f.g.rotation.z=.052*sin(t*4+i)
 f.arms.forEach((a,j)=>{a.rotation.z=(j?1:-1)*((i===j*2||i===1)?2.14+.367*sin(t*8+i+j):.24)})
 }}
}
