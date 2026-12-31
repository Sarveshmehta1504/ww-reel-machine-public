import {logoReady,logo,signature} from './branding.js'
import {studio} from './studio.js'
import bold from './bold.woff2'
import sans from './sans.woff2'
import cafe from './cafe.png'
const {min,max,sin,cos,PI}=Math,cl=x=>min(1,max(x,0)),ease=x=>.5-.5*cos(PI*cl(x))
let D,W,H,c,r,photo,screen
const ink='#1a1126',paper='#fffaed',gold='#ffcc38',green='#046758',red='#bf2140'
function box(x,y,w,h,f,b=0){c.fillStyle=f;c.beginPath();c.roundRect(x,y,w,h,b);c.fill()}
function txt(t,x,y,size,col=paper,font='B',mx=W*.9,stroke=0){
 c.textAlign='center';c.font=''+size+'px '+font;c.textBaseline='middle';c.lineJoin='round'
 if(stroke){c.strokeStyle='#1c101b';c.lineWidth=stroke;c.strokeText(t,x,y,mx)}
 c.fillStyle=col;c.fillText(t,x,y,mx)
}
function fill(a,b){let g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,a);g.addColorStop(1,b);box(0,0,W,H,g)}
function top(t){let m=t.split('|'),h=m.length*55+33
 box(68,150,944,h+9,ink,28);box(75,155,930,h-5,paper,24)
 m.forEach((s,j)=>txt(s,540,181+55*j,54,j===1?red:ink,'B',875))}
function phone(k,u,t){
 let code=['fix','code','publish','laptop'].includes(k),bad=k==='link'||k==='code',web=['web','web2'].includes(k),digits=k==='digits'
 fill('#381891','#9271fb')
 for(let j=0;j<12;j++)box(j*110+sin(t)*33,0,2,1920,'#ffffff1f')
 c.save();c.translate(540,927);c.rotate(.039*sin(t*1.64));let z=.96+.07*ease(2*u);c.scale(z,z)
 box(-370,-578,740,1180,'#261c52',72);box(-367,-591,734,1178,'#101221',73)
 box(-342,-566,684,1128,code?'#1e2132':paper,53)
 box(-108,-556,216,40,'#101221',27)
 let hl=bad?'74':'47'
 if(code){
 txt('BUTTON   /   EDIT LINK',0,-423,56,paper)
 txt('SEND SIZE',0,-236,105,gold)
 box(-321,-108,642,255,'#090b16',22)
 txt('https://wa.me/',0,-38,61,'#92bfff','S',605)
 txt('91 •••• •••• '+(k==='fix'&&u<.46?'74':hl),0,65,73,bad?'#ff7169':'#5ee4b5','B',596)
 box(-274,268,548,129,k==='publish'?green:'#6048e6',22)
 txt(k==='publish'&&u>.46?'PUBLISHED  ✓':k==='publish'?'PUBLISH':'EDIT BUTTON',0,337,57)
 }else if(web||digits){
 txt('KAKA   /   TAILORS',0,-428,65,green)
 for(let j of [-1,1]){c.save();c.translate(128*j,-192);c.rotate(-j*.32);box(-39,-89,78,259,red,22);c.restore()}
 box(-118,-296,236,346,'#93253b',28)
 box(-57,-315,114,56,'#700c24',12);box(-4,-299,8,345,gold,3)
 for(let q=0;q<6;q++)box(12,-244+q*48,14,14,gold,7)
 txt('SHAADI   /   SATURDAY',0,143,49,ink)
 box(-288,202,576,125,u>.66?ink:green,25)
 txt('SEND SIZE   →',0,269,68)
 txt('+91  ••••  ••••  47',0,427,digits?71:61,red)
 }else{
 box(-342,-485,684,160,bad?red:green)
 txt('••••  ••••  '+hl,0,-396,84)
 txt(bad?'RAFIQ CHAI':'KAKA TAILORS',0,-214,69,bad?red:green)
 let y=286-336*ease((u-.3)*3)
 box(-235,y,535,175,'#c0efcc',32)
 txt('MEERA   /   42"',35,y+56,50,ink);txt('Red  •  Saturday',35,y+119,46,ink,'S')
 txt(u>.54&&k==='send'?'SENT   ✓':'SEND   →',0,432,53,green)
 }
 if(web||k==='publish'||k==='send'){
 let y=k==='send'?425:k==='publish'?330:269
 c.globalAlpha=1-(u*2%1);let h=47+88*(u*2%1);box(162-h,y-h,h*2,h*2,'#ffbc40cc',h)
 }
 c.restore()
 top(({digits:'BOARD PAR   /   47',link:'CHAT KHULI   /   74',code:'BUTTON KE ANDAR',fix:'COUNTRY CODE + NUMBER',publish:'SAVE   /   PUBLISH',send:'03   /   SEND A TEST',web2:'03   /   DOOSRA PHONE',web:'KAKA   /   BOOKING',laptop:'02   /   EDIT LINK'})[k])
}
function captions(l,t,wide){
 let words=l.c.split(' '),q=cl((t-l.speech)/max(.1,l.stop-l.speech)),n=min(words.length-1,Math.floor(q*words.length)),len=wide?7:4
 let j=Math.floor(n/len)*len,part=words.slice(j,j+len)
 let sz=wide?57:73
 c.font=sz+'px B'
 let widths=part.map(w=>c.measureText(w.toUpperCase()).width),total=widths.reduce((a,b)=>a+b)+16*(part.length-1)
 let z=min(1,(wide?1550:894)/total)
 c.save();c.translate(W/2,wide?948:1479);c.scale(z,z)
 let x=-total/2
 part.forEach((w,b)=>{txt(w.toUpperCase(),x+widths[b]*.5,0,sz,n===j+b?gold:'white','B',1600,wide?9:14);x+=widths[b]+16})
 c.restore()
}
window.init=async(d,w)=>{
 await logoReady()
 D=d;let wide=d.ep===3;W=wide?1920:1080;H=wide?1080:1920
 for(let [n,f] of [['B',bold],['S',sans]])document.fonts.add(await new FontFace(n,'url('+f+')').load())
 screen=document.createElement('canvas');screen.width=w;screen.height=Math.round(w*H/W);c=screen.getContext('2d',{alpha:false});c.scale(w/W,w/W)
 if(wide){photo=new Image;photo.src=cafe;await photo.decode()}else r=studio(w)
}
window.paint=f=>{
 let t=f/30,i=max(0,D.lines.findLastIndex(l=>l.start<=t)),l=D.lines[i],u=cl((t-l.start)/(l.end-l.start)),k=l.k
 c.save()
 if(D.ep===3)ad(k,t,u)
 else{
 if(['digits','link','web','web2','code','fix','publish','send'].includes(k)||k==='laptop'&&u>.42)phone(k,u,t)
 else{
 c.drawImage(r(l,t,u,D.env[f]||0,i,D.ep),0,0,W,H)
 if(i===0)top(D.ep===1?'12 SHERWANIYAN BECH DI|EK CHAIWALE NE?':'BARAAT PAHUNCHI|CHAI KI TAPRI PAR!')
 else if(k==='tease')top('PART 2   /   BUTTON KA RAAZ')
 else if(k==='bill')top('CHAI KE BILL PE NAAP?')
 else if(k==='end')top('DM YOUR LINK')
 else if(['chute','fork2','fork','parcel'].includes(k))top(k==='fork2'?'SAHI PATA   /   47':'MESSAGE KIDHAR GAYA?')
 }
 let g=c.createLinearGradient(0,1250,0,1920);g.addColorStop(0,'#0d072000');g.addColorStop(1,'#100620cc');box(0,1250,W,670,g)
 signature(c,false,k==='end'||k==='tease')
 }
 if(k!=='brand')captions(l,t,D.ep===3)
 c.restore();return screen.toDataURL('image/jpeg',.933).split(',')[1]
}
function ad(k,t,u){
 let j=({call:1,desk:0,fingers:2,giant:3,laugh:1,shock:4,team:5,sketch:6,coffee:7,booking:7,happy:8,recoil:4,booked:8,brand:0})[k]
 function still(n,x=0,y=0,w=W,h=H){
 let a=photo.naturalWidth/3,b=photo.naturalHeight/3,sw=a-10,sh=b-9
 if(w/h>sw/sh)sh=sw*h/w;else sw=sh*w/h
 c.drawImage(photo,(n%3+.5)*a-sw/2,(Math.floor(n/3)+.5)*b-sh/2,sw,sh,x,y,w,h)
 }
 function label(s,x,y,z,width){c.save();c.shadowBlur=22;c.shadowColor='#140800b0';txt(s,x,y,z,'#fffced','S',width);c.restore()}
 function site(show){
 let g=ease(u*3)
 c.save();c.translate(1280+815*(1-g),473)
 c.rotate((1-g)*.08)
 box(-422,-391,843,804,'#110b0075',54);box(-422,-405,843,798,paper,51)
 txt('W   /   WESTEND CAFÉ',0,-309,57,ink,'B')
 box(-341,-212,682,2,'#ded7c3')
 txt('Reserve a table',0,-125,72,green,'S')
 txt((show?(u<.46?'2':'6'):'2')+' guests',-164,29,54,ink,'S')
 txt('7:00 PM',158,29,54,ink,'S')
 box(-316,151,632,145,u>.68?green:'#ea9827',74)
 txt(u>.68?'Reserved   ✓':'Book now   →',0,226,61,u>.68?paper:ink,'S')
 if(u>.49&&u<.75){let b=115*ease((u-.49)*4);c.strokeStyle='white';c.lineWidth=7;c.beginPath();c.arc(194,243,b,0,2*PI);c.stroke()}
 c.restore()
 }
 still(j)
 if(k==='call'||k==='desk'){
 box(100,101,404,70,'#181617cc',37)
 box(132,125,22,22,'#92fab2',11)
 if(k==='call')txt('WESTEND CAFÉ',319,139,37,paper,'S')
 else logo(c,326,136,234)
 for(let n=0;n<18;n++){let v=9+76*absSin(n,t);box(123+15*n,812-v/2,8,v,paper,5)}
 }
 if(k==='fingers'){box(0,0,W,H,'#16090860');txt('W',960,509,160+1020*ease(u),gold,'S')}
 if(k==='giant'&&u>.77)still(4)
 if(k==='laugh'&&u>.70)still(2)
 if(k==='shock'&&u>.36){
 still(6);box(0,0,W,H,'#210f02bb');let b=ease((u-.37)*6)
 box(654,560,612,135,green,70);txt('Book a table',960,628,64,paper,'S')
 c.save();c.translate(960,343+183*b);c.rotate(-.06);c.shadowBlur=55;c.shadowColor='black';txt('W',0,0,305+685*b,gold,'S');c.restore()
 }
 if(['team','sketch','coffee'].includes(k)){
 box(0,0,W,H,'#0f0a0154')
 let s={team:'Web Design',sketch:'User Experience',coffee:'Art Direction'}[k]
 label(s,960,619+92*(1-ease(4*u)),177,1650)
 box(801,766,318*ease(4*u),10,gold)
 }
 if(k==='booked'&&u>.28){still(7);site(true)}
 if(k==='booking')site(false)
 if(k==='giant'&&u>.15&&u<.77){
 let a=ease((u-.15)*3)
 c.strokeStyle='#ffffeb';c.lineWidth=8
 c.beginPath();c.arc(396,560,222,-1.5,-1.5+6.27*a);c.stroke()
 if(a>.88)label('Closed?',417,259,87,490)
 }
 if(k==='recoil'){box(0,0,W,H,'#13081240');label('Again?',1460,457+47*(1-ease(4*u)),160,728)}
 if(k==='brand'){
 if(u<.28){still(8);box(0,0,W,H,'#160d08ad');label('Table for six.',960,533,178,1700);signature(c,true,false)}
 else{
 fill('#10120f','#072e27')
 let g=ease((u-.28)*6)
 c.globalAlpha=.68+.32*g
 logo(c,960,444+40*(1-g),1080+56*g)
 box(722,625,476*ease((u-.39)*5),9,gold)
 if(u>.53){c.globalAlpha=ease((u-.53)*5);txt('DM  “TABLE”  FOR A WEBSITE REVIEW',960,740,51,paper,'S')}
 }
 }
 if(k!=='brand'&&k!=='desk')signature(c,true,false)
 if(k!=='brand'){let g=c.createLinearGradient(0,770,0,1080);g.addColorStop(0,'#08030300');g.addColorStop(1,'#090403dc');box(0,770,W,310,g)}
}
function absSin(n,t){return Math.abs(sin(n*74+t*15))*(.35+.65*Math.abs(cos(12*t)))}
