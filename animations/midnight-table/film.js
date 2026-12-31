import * as T from 'three'
import {createCanvas,GlobalFonts} from '@napi-rs/canvas'
GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Arial Black.ttf','Heavy')
GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Arial Bold.ttf','Body')
const W=1080,H=1920,canvas=createCanvas(W,H),c=canvas.getContext('2d'),{sin,cos,PI,abs,max,min}=Math
const gold='#ffce62',mint='#64ffcb',cream='#fff8e6',ink='#100e28',hair='#28182b',skin='#df8852'
const clamp=a=>max(0,min(1,a)),ease=a=>1-(1-clamp(a))**3
function rect(x,y,w,h,r,color){c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function dot(x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,7);c.fill()}
function txt(s,y,size,col=cream,x=525,font='Heavy',width=900){c.font=size+'px '+font;c.textAlign='center';c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y,width)}
function line(x,y,a,b,w,col){c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.stroke()}
let seed=17;const rand=()=>((seed=seed*16807%2147483647)/2147483647)
const bg=createCanvas(1400,H),b=bg.getContext('2d'),g=b.createLinearGradient(0,0,0,1850)
g.addColorStop(0,'#0e0d2d');g.addColorStop(.48,'#4d3076');g.addColorStop(.69,'#df6e68');g.addColorStop(1,ink);b.fillStyle=g;b.fillRect(0,0,1400,H)
for(let i=0;i<210;i++){b.fillStyle='#ffe7c477';b.fillRect(rand()*1400,rand()*1120,3,3)}
for(let k=0;k<2;k++)for(let i=0;i<19;i++){let x=i*81,y=800+k*220+rand()*370;b.fillStyle=k?'#161634':'#342355';b.fillRect(x,y,80,940);for(let j=0;j<35;j++)if(rand()>.45){b.fillStyle=rand()>.5?'#ffbe6f88':'#ed96a466';b.fillRect(x+10+j%3*22,y+17+Math.floor(j/3)*32,11,17)}}
const scene=new T.Scene(),cam=new T.PerspectiveCamera(36,9/16,.1,100),geo=new T.SphereGeometry(1,24,16),list=[]
function group(parent,x=0,y=0,z=0){let o=new T.Group();parent.add(o);o.position.set(x,y,z);return o}
function ball(p,x,y,z,w,h,d,col){let o=new T.Mesh(geo,new T.MeshStandardMaterial({color:col}));p.add(o);o.position.set(x,y,z);o.scale.set(w,h,d);list.push(o);return o}
function actor(k){
 let p=group(scene,k?.87:-.83,k?-.47:.06,0),body=k?'#fb5071':'#168983',head=group(p,0,.32,0),arms=[],eyes=[]
 ball(p,0,-1,0,.73,1.01,.52,body)
 ball(p,0,-.46,.02,.44,.24,.45,k?gold:'#f2e3bb')
 ball(p,0,-.31,.01,.28,.37,.29,skin)
 for(let i of [-1,1]){
 let a=group(p,i*.56,-.64,0);arms.push(a)
 ball(a,0,-.24,.02,.23,.5,.24,body);ball(a,0,-.67,.06,.185,.215,.18,skin)
 ball(head,i*.67,-.03,0,.175,.206,.14,skin)
 if(k){ball(head,i*.67,.33,-.31,.34,.37,.34,hair);ball(head,i*.595,.54,-.08,.19,.135,.13,gold)}
 }
 ball(head,0,0,0,.71,.73,.65,skin)
 ball(head,0,.27,-.17,.765,.65,.67,hair)
 for(let i=-2;i<=2;i++){let h=ball(head,i*.241,.57-.03*i*i,.34-.045*i*i,.287,.224+.025*i,.28,hair);h.rotation.z=.27}
 for(let i of [-1,1]){
 let e=group(head,i*.273,0,.602);eyes.push(e)
 ball(e,0,0,0,.089,.119,.062,'#231429');ball(e,-.024,.044,.055,.027,.031,.018,'#ffffff')
 ball(head,i*.405,-.158,.518,.109,.057,.033,'#ef7554')
 let brow=ball(head,i*.273,.209,.58,.129,.036,.035,hair);brow.rotation.z=-i*.08
 if(!k){let m=ball(head,i*.103,-.211,.628,.14,.056,.049,hair);m.rotation.z=-i*.27}
 }
 ball(head,0,-.096,.652,.091,.079,.081,'#d57842')
 let mouth=ball(head,0,-.311,.573,.118,.043,.042,'#682338')
 if(k){ball(head,0,.8,-.06,.278,.09,.27,gold);for(let j=0;j<14;j++)ball(head,0,.84+j*.04,-.06,.26-j*.017,.05,.26-j*.017,j%6<3?'#ff6686':gold);ball(head,0,1.42,-.06,.086,.086,.086,cream)}
 if(k)p.scale.setScalar(.84)
 return t=>{
 let happy=ease((t-12.9)/.85),jump=happy*max(0,sin((t-13)*5))
 p.position.y=(k?-.47:.06)+.033*sin(t*3+k)+jump*.23
 p.position.x=(k?.87:-.83)+(k?-1:1)*happy*.15
 head.rotation.y=(k?-1:1)*(.44-.28*happy+.08*sin(t*2))
 head.rotation.x=k?-.2+.09*sin(t*4):.15+.09*sin(t*3)-happy*.38
 head.rotation.z=(k?.13:-.09)+.05*cos(t*3)
 for(let e of eyes)e.scale.y=1-.94*max(0,(abs(sin(t*1.62+k))-.988)/.012)
 mouth.scale.y=.032+((k?(t<2.25||t>4.6&&t<7.2):t>2.25&&t<4.6)||t>13?.05*abs(sin(t*13)):0)
 mouth.scale.x=.095+.045*happy;mouth.position.z=.606;mouth.scale.y+=.031*happy
 arms.forEach((a,i)=>{a.rotation.z=(i?1:-1)*(.32+(k&&!i?.72:.05)+happy*(i===+k?2.27:.23)+.11*sin(5*t));a.rotation.x=-.47})
 }}
const dad=actor(false),kid=actor(true)
function render3(t){
 dad(t);kid(t);let close=t<2.25||t>=4.65&&t<7.2,side=close?1:t<4.65?-1:0
 let dist=side?5.05+.21*cos(2*t):9.65+.41*cos(t*1.4)
 cam.position.set(.63*sin(t*1.3)+side*.49,.47+.2*sin(t),dist);cam.lookAt(side*.79,side<0?.22:side?-.05:.02,0);cam.updateMatrixWorld();scene.updateMatrixWorld()
 let view=cam.matrixWorldInverse,F=H/2/Math.tan(PI/10)
 let items=list.map(o=>{
 let a=new T.Matrix4().multiplyMatrices(view,o.matrixWorld).elements,z=-a[14],s=F/z,X=a[12]/z,Y=a[13]/z
 let A=0,B=0,C=0;for(let i of [0,4,8]){let u=a[i]+X*a[i+2],v=-a[i+1]-Y*a[i+2];A+=u*u;B+=u*v;C+=v*v}
 let D=Math.hypot(A-C,2*B)
 return {x:540+X*F,y:960-Y*F,w:s*Math.sqrt((A+C+D)/2),h:s*Math.sqrt(max(.000001,(A+C-D)/2)),angle:.5*Math.atan2(2*B,A-C),z:z-.48*Math.hypot(a[2],a[6],a[10]),color:o.material.color}
 }).sort((a,b)=>b.z-a.z)
 for(let {x,y,w,h,angle,z,color} of items){
 c.save();c.translate(x,y);c.rotate(angle);c.scale(w,h)
 let q=cos(angle),r=sin(angle),grad=c.createRadialGradient(-.29*q-.41*r,.29*r-.41*q,.02,0,0,1.07)
 for(let [j,l] of [[0,1.54],[.52,1],[.9,.46],[1,.67]])grad.addColorStop(j,'#'+color.clone().multiplyScalar(l).getHexString())
 dot(0,0,1,grad);c.restore()
 }}
function sparks(t){
 for(let j=0;j<6;j++){
 let u=(t-15.84-j*.55)%3.3;if(u<0||u>1.75)continue
 let x=[230,813,550,100,920,500][j],y=[580,360,700,410,610,280][j]
 c.globalAlpha=clamp((1.75-u)*1.3)
 for(let i=0;i<68;i++){let a=i*2.4,r=(120+i%7*31)*ease(u/1.5),l=cos(a),m=sin(a),h=u*u*77;line(x+r*l,y+r*m+h,x+r*.88*l,y+r*.88*m+h-7,4,[gold,mint,'#ff86a7',cream][(j+i%2)%4])}c.globalAlpha=1
 }}
function bubble(t,start,y,tag,s,green){
 let u=ease((t-start)/.32);if(!u)return
 c.save();c.translate(green?571:478,y+75*(1-u));c.scale(u,u)
 rect(-377,-88,754,184,42,green?mint:cream)
 txt(tag,-35,32,green?'#106354':'#7547ab',0,'Heavy',690);txt(s,32,52,ink,0,'Body',693);c.restore()
}
function phone(t){
 c.save(); c.translate(522,977+11*sin(t*2));c.rotate(.022*sin(t*2))
 rect(-439,-617,878,1234,99,'#9588be');rect(-432,-610,864,1220,95,'#08091a');rect(-410,-585,820,1170,82,'#1b1a36')
 rect(-105,-568,210,39,21,'#050514')
 txt('DINNER CLUB',-455,42,cream,0);txt('WhatsApp  •  Reservations',-394,34,mint,0,'Body')
 line(-351,-345,351,-345,2,'#47445c')
 c.translate(-525,-15)
 bubble(t,6,-209,'GUEST     /     11:59 PM','Kal 12 log. Lunch milega?',false)
 bubble(t,7.32,10,'AUTO-REPLY     /     LIVE SLOTS','1 PM available. Book karein?',true)
 bubble(t,9.36,225,'GUEST','Haan, please!',false)
 if(t>=11.4){let u=ease((t-11.4)/.4);c.translate(525,445);c.scale(u,u);rect(-360,-76,720,152,35,gold);txt('BOOKING CONFIRMED',-23,43,ink,0);txt('01 JAN   /   1 PM   /   12 GUESTS',34,34,ink,0,'Body')}
 c.restore()
}
function label(a,b,y=1320){rect(84,y-68,876,227,50,'#0d0b24f5');txt(a,y,65,cream,522,'Heavy',795);txt(b,y+92,78,gold,522,'Heavy',803)}
export function frame(t){
 c.drawImage(bg,-160+72*sin(t*.9),0)
 for(let j=0;j<19;j++){let x=j*69-85+28*sin(t),y=115+95*sin(x*.006+1);line(x,y,x+69,115+95*sin((x+69)*.006+1),4,'#443246');c.shadowBlur=29;c.shadowColor=gold;dot(x,y+9,12+2*sin(j+t*4),cream);c.shadowBlur=0}
 sparks(t)
 if(t<7.2||t>=13.55&&t<20){
 render3(t)
 let v=c.createLinearGradient(0,1170,0,1670);v.addColorStop(0,'#100e2800');v.addColorStop(1,ink);c.fillStyle=v;c.fillRect(0,1170,W,750)
 if(t<7.2){
 rect(239,255,570,83,42,ink);txt('31 DEC   /   11:59 PM',295,43,mint)
 if(t<2.25)label('Papa, aaj bhi','PHONE?')
 else if(t<4.65){label('Beta, 12 logon ki','BOOKING HAI!');let x=765+12*sin(t*22);rect(x,1010,194,322,30,'#655595');rect(x+6,1016,182,311,26,ink);dot(x+44,1058,26,'#414460');dot(x+44,1058,14,'#050612');dot(x+90,1199,30,mint)}
 else label('Toh countdown','KAUN KAREGA?')
 }else if(t<16){let n=max(1,3-Math.floor((t-14)/.66));txt(String(min(3,n)),402,240+22*sin(9.52*t),gold);label('Countdown?','SAATH MEIN!')}
 else {txt('HAPPY NEW YEAR',258,71,cream);txt('2027',411,199,gold);label('Happy New Year,','PAPA!')}
 }else if(t<13.55){txt(t<11.4?'Web Wizard  /  WhatsApp':'12 seats. Done.',266,55,gold);phone(t)}
 else{
 rect(0,0,W,H,0,'#100e2885')
 txt('HAPPY NEW YEAR',358,64,cream);txt('2027',544,220,gold)
 txt('WEB WIZARD',815,102,cream)
 txt('Aap family ke saath.',977,61,cream,525,'Body')
 txt('Bookings WhatsApp pe.',1062,60,mint,525,'Body')
 let w=729+18*sin(t*6);rect(525-w/2,1204,w,156,78,gold);txt('DM “AUTO”',1277,87,ink)
 txt('@web_wizard.in',1448,56,cream,525,'Body')
 }
 if(t>=16)for(let i=0;i<88;i++){let x=(i*347+sin(t*3+i)*63)%1120,y=((t-16)*(249+i%8*51)+i*23)%2020-90;if(y>220&&x>99&&x<948)continue;line(x,y,x+14*cos(i+t*3),y+15*sin(i+t*3),8,[gold,mint,cream,'#ff4783'][i%4])}
 return canvas.toBuffer('image/jpeg',93)
}
