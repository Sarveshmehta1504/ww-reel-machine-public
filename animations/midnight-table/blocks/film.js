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
const scene=new T.Scene(),cam=new T.PerspectiveCamera(36,9/16,.1,100),geo=new T.BoxGeometry(),list=[]
function group(p,x,y,z){let o=new T.Group();p.add(o);o.position.set(x,y,z);return o}
function block(p,x,y,z,w,h,d,col){let o=new T.Mesh(geo,new T.MeshStandardMaterial({color:col}));o.position.set(x,y,z);o.scale.set(w,h,d);p.add(o);list.push(o);return o}
function actor(k){
 const p=group(scene,k?1:-1,k?-.52:0,0),h=group(p,0,.48,0),shirt=k?'#fa4666':'#089994',arms=[],eyes=[]
 if(k)p.scale.setScalar(.82)
 block(p,0,-.85,0,1.19,1.28,.72,shirt)
 block(p,0,-.92,.38,1,.82,.06,k?'#bd2149':'#162644')
 block(p,0,-.6,.43,.77,.07,.03,gold)
 for(let i of [-1,1]){
 block(p,i*.29,-1.88,0,.54,.91,.64,'#262044')
 block(p,i*.29,-2.32,.08,.55,.28,.8,cream)
 let a=group(p,i*.79,-.43,0);arms.push(a)
 block(a,0,-.21,0,.38,.78,.59,shirt);block(a,0,-.6,0,.4,.11,.6,gold);block(a,0,-.84,0,.37,.37,.51,skin)
 block(h,i*.702,-.04,0,.13,.26,.29,skin)
 block(h,i*.63,.39,0,.17,.5,1.16,hair)
 if(k){block(h,i*.8,.23,-.4,.42,.48,.51,hair);block(h,i*.68,.36,-.27,.18,.38,.31,gold)}
 let e=group(h,i*.294,.012,.575);eyes.push(e)
 block(e,0,0,0,.133,.197,.034,'#1a1425');block(e,-.025,.047,.03,.047,.049,.01,cream)
 block(h,i*.29,.22,.577,.234,.056,.032,hair).rotation.z=-i*.13
 block(h,i*.427,-.145,.576,.157,.07,.018,'#f17751')
 if(!k)block(h,i*.11,-.192,.602,.234,.078,.048,hair).rotation.z=-i*.19
 }
 block(h,0,0,0,1.32,1.25,1.13,skin)
 block(h,0,.576,0,1.47,.365,1.29,hair)
 for(let i=0;i<5;i++)block(h,-.52+i*.26,.58+.085*sin(i*1.2),.62,.266,.38,.16,hair)
 if(k){for(let i=0;i<5;i++)block(h,0,.804+i*.119,0,.644-i*.124,.123,.62-i*.12,i%2?gold:shirt);block(h,0,1.43,0,.15,.16,.16,cream)}
 else block(h,-.19,.776,.08,.98,.17,1.02,hair)
 const mouth=block(h,0,-.32,.588,.29,.06,.038,'#50132c')
 const corners=[-1,1].map(i=>block(h,i*.168,-.3,.59,.054,.068,.035,'#50132c'))
 return t=>{
 let happy=ease((t-12.8)/1),jump=happy*max(0,sin((t-13)*5))
 p.position.y=(k?-.52:0)+.035*sin(4*t+k)+.265*jump
 p.position.x=(k?1:-1)*(1.03-.19*happy)
 h.rotation.y=(k?-1:1)*(.33+.07*sin(3*t)-.24*happy)
 h.rotation.x=(k?-.12:.1)+.06*cos(t*4)-happy*.14
 h.rotation.z=(k?.092:-.054)*sin(t*3)
 for(let e of eyes)e.scale.y=1-.94*max(0,(abs(sin(t*1.62+k))-.988)/.012)
 let talking=k?(t<2.25||t>=4.65&&t<7.2||t>16):t>=2.25&&t<4.65||t>13.55&&t<16
 mouth.scale.y=.043+(talking?.103*abs(sin(16*t)):0)
 corners.forEach(o=>o.position.y=-.35+happy*.085)
 arms.forEach((o,i)=>{o.rotation.z=(i?1:-1)*(.16+.13*sin(6*t)+happy*(i===+k?2.4:.1));o.rotation.x=-.18-(1-happy)*(i===+k?.1:1.07)})
 }}
const dad=actor(false),kid=actor(true)
const verts=Array.from({length:8},(_,i)=>new T.Vector3((i&1)-.5,((i>>1)&1)-.5,(i>>2)-.5))
function render3(t){
 dad(t);kid(t)
 const side=t<2.25||t>=4.65&&t<7.2?1:t<4.65?-1:0
 cam.position.set(.67*sin(1.6*t),.66+.16*sin(t*3),side?5.49+.31*cos(t*2):11.7+.46*cos(t*2));cam.lookAt(side*.976,side===1?-.13:side?.26:-.044,0);cam.updateMatrixWorld();scene.updateMatrixWorld()
 const faces=[]
 for(let o of list){
 let mat=new T.Matrix4().multiplyMatrices(cam.matrixWorldInverse,o.matrixWorld)
 let vs=verts.map(v=>v.clone().applyMatrix4(mat))
 let F=960/Math.tan(PI/10),pts=vs.map(v=>[540-v.x*F/v.z,960+v.y*F/v.z])
 for(let [face,light] of [[[4,5,7,6],1.15],[[1,0,2,3],.43],[[0,4,6,2],.72],[[5,1,3,7],.54],[[6,7,3,2],1.65],[[0,1,5,4],.36]]){
 let [a,b,d,e]=face.map(i=>pts[i])
 if((b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>=0)continue
 faces.push([face.reduce((s,i)=>s+vs[i].z,0)/4+(o.position.z>.55&&o.scale.z<.18?.54:o.parent.position.z>.55?.55:0),[a,b,d,e],'#'+o.material.color.clone().multiplyScalar(light).getHexString()])
 }}
 for(let [z,pts,col] of faces.sort((a,b)=>a[0]-b[0])){
 c.beginPath();pts.forEach(p=>c.lineTo(...p));c.closePath();c.fillStyle=col;c.fill();c.strokeStyle=col;c.lineWidth=1.2;c.stroke()
 }
}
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
 if(t<2.25)label('Papa, meri booking','CANCEL?')
 else if(t<4.65){label('Beta, baarah logon ki','BOOKING HAI!');let x=791+12*sin(t*22);c.save();c.translate(0,-105);rect(x,1010,194,322,30,'#655595');rect(x+6,1016,182,311,26,ink);dot(x+44,1058,26,'#414460');dot(x+44,1058,14,'#050612');dot(x+90,1199,30,mint);c.restore()}
 else label('Maine bhi toh','TIME BOOK KIYA!')
 }else if(t<16){let n=max(1,3-Math.floor((t-14)/.66));txt(String(min(3,n)),402,240+22*sin(9.52*t),gold);label('Teri booking','PAKKI HAI!')}
 else {txt('HAPPY NEW YEAR',258,71,cream);txt('2027',411,199,gold);label('Happy New Year,','PAPA!')}
 }else if(t<13.55){txt(t<11.4?'Web Wizard  /  WhatsApp':'12 seats confirmed!',266,55,gold);phone(t)}
 else{
 rect(0,0,W,H,0,'#100e2885')
 txt('HAPPY NEW YEAR',358,64,cream);txt('2027',544,220,gold)
 txt('WEB WIZARD',815,102,cream)
 txt('Family ke liye time.',977,61,cream,525,'Body')
 txt('Bookings WhatsApp pe.',1062,60,mint,525,'Body')
 let w=729+18*sin(t*6);rect(525-w/2,1204,w,156,78,gold);txt('DM “AUTO”',1277,87,ink)
 txt('@web_wizard.in',1448,56,cream,525,'Body')
 }
 if(t>=16)for(let i=0;i<88;i++){let x=(i*347+sin(t*3+i)*63)%1120,y=((t-16)*(249+i%8*51)+i*23)%2020-90;if(y>220&&x>99&&x<948)continue;line(x,y,x+14*cos(i+t*3),y+15*sin(i+t*3),8,[gold,mint,cream,'#ff4783'][i%4])}
 return canvas.toBuffer('image/jpeg',93)
}
