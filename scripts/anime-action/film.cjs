'use strict'
const {g,out,load,imgs,ink,navy,edge,cream,red,wine,pos,p,l,ell,box,line,grad,glow,orb,face,joint,vec,part,pop,rnd,clamp,mix,ease}=require('./ink.cjs')
const {jacket,arm,glove,head,leg,run}=require('./courier.cjs'),{motor,wheel}=require('./machine.cjs')
const {createCanvas,loadImage}=require('@napi-rs/canvas'),fs=require('fs')
const cuts=require('./cuts.json'),boards=JSON.parse(fs.readFileSync('boards/Action.storyboarder')).boards
const {sin,cos,PI,atan2,hypot,abs,max,min,pow,exp,sqrt,floor,round}=Math,T=2*PI
const noise=fs.readFileSync('studio/atmosphere.raw'),fog=createCanvas(90,160),fg=fog.getContext('2d'),vapor=fg.createImageData(90,160)
const mod=(n,b)=>n-floor(n/b)*b, blink=(t,c,d=.12)=>ease(abs(t-c)/d)
async function ready(){
 await load()
 imgs.mask={};imgs.lift=[]
 for(let i=0;i<=28;i+=4)imgs.mask[i]=await loadImage('studio/mask-'+('0'+i).slice(-2)+'.png')
 for(let i=0;i<14;i++)imgs.lift.push(await loadImage('studio/control/lift/frame_'+('00'+i).slice(-3)+'.png'))
}
function air(n,warm){
 let a=vapor.data
 for(let j=0;j<14400;j++){let i=j*4;a[i]=warm?255:100;a[i+1]=warm?200:164;a[i+2]=warm?110:220;a[i+3]=max(0,noise[n*14400+j]-89)*.47}
 fg.putImageData(vapor,0,0)
 g.drawImage(fog,0,0,540,960)
}
function rain(t,slant=1,force=1){
 for(let i=0;i<135*force;i++){
 let [a,b,c,d]=rnd[i],y=mod(1200*b+(560+c*990)*t,1200)-120,x=mod(920*a-(560+c*990)*slant*t,920)-160
 line(x,y,x-(7+51*d*d)*slant,y+7+51*d*d,i%3?'#d5efff4a':'#88cfff64',.42+1.4*c*c*c)
 }
}
function spray(t,x,y,r=1,gold=false){
 for(let i=0;i<114;i++){
 let [a,b,c,d]=rnd[i],f=mod(a+t*(2+b*1.7),1),X=x-r*f*(40+340*c),Y=y-r*(sin(f*PI)*(20+d**3*175)-18*f)
 line(X,Y,X+(5+9*b)*r,Y+cos(f*PI)*d*r*9,gold?(i%3?'#ff8d23':'#fffba1'):(i%3?'#d6ebffb0':'#85d7ff'),r*(1+b*2.5)*(1-f*.9))
 }
}
function dust(t,amount=75){
 for(let i=0;i<amount;i++){
 let [a,b,c,d]=rnd[i],x=mod(a*690-(50+c*100)*t,690)-75,y=mod(1100*b-t*(65+85*d)+25*sin(a*45+t*2),1100)-70
 ell(x,y,1+2*c,.38+1.3*d,'#ffedbebb')
 if(i%6===0)glow(x,y,9,9,'#ffbc52',.7)
 }
}
function sea(t,x=270){
 g.drawImage(imgs.sea,-x,-42,1872,1054)
 for(let [a,b,c,d] of rnd.slice(0,56)){
 let u=a*540+11*sin(t*3+b*16),y=615+b*345
 line(u,y,u+2+c*30,y+1,d>.7?'#ffb05679':'#a0d8ff47',1.55)
 }
}
function column(x,y,h=520){
 pos(x,y,0,h/520)
 box(-25,-520,52,533,ink);box(-22,-520,7,516,'#354661');box(16,-520,4,515,'#70413a')
 for(let i of [-120,-470,-435]){box(-31,i,62,10,'#333249');line(-32,i,31,i,'#a17860',2)}
 box(-12,-409,24,65,'#ffde7b');box(-7,-402,15,49,'#ffffdc');glow(0,-377,138,163,'#ff8d20');glow(0,-377,240,6,'#ffdf78',.69);pop()
}
function road(t,x,h=760,corridor=false){
 if(corridor)g.drawImage(imgs.gallery,0,0,540,960)
 else sea(t,90+mod(x*.031,1080))
 box(0,h-65,540,1090-h,grad(0,h-65,0,990,'#151523','#394155','#161726','#0c0b18'))
 for(let i=0;i<5;i++){
 let X=mod(240*i-x*.67,1200)-320
 box(X,h-195,13,135,navy);box(X+3,h-195,3,128,'#8599a9')
 if(i%2===0)column(X,h-67,corridor?1050:632)
 }
 for(let j of [-195,-132,-78]){box(0,h+j,540,13,ink);box(0,h+j,540,2,'#839aa9')}
 box(0,h-69,540,7,'#7c5860')
 for(let [a,b,c,d] of rnd.slice(0,120)){
 let X=mod(a*1050-x*(.83+b*.39),1050)-260,Y=h-60+b*430
 line(X,Y,X+c*181,Y,d>.87?'#ffaf4485':d>.45?'#879abb54':'#060f2477',1+3*d)
 }
 for(let k=0;k<3;k++)box(mod(k*475-x*1.13,1425)-366,h+85,312,13,'#ffb050cb')
}
function panel(key,u,t){
 let i=round((imgs[key].length-1)*u),a=imgs[key][i]
 if(key==='bank'){
 function lay(im){g.drawImage(im,55,89,370,654,0,0,540,960)}
 lay(a)
 for(let [b,c,d,e] of rnd.slice(0,50)){
 let r=mod(b+t*2,1),x=270+(c-.5)*980*r,y=483+(d-.5)*1600*r
 line(x,y,x+(x-270)*.32,y+(y-483)*.32,'#9ae4ff60',e*2)
 }
 if(imgs.mask[i])lay(imgs.mask[i])
 spray(t,275,920,.74)
 }else g.drawImage(a,0,0,540,960)
 if(key==='skid')spray(t,172,897,.93-.69*u)
 rain(t,.38,.73)
}
function portrait(t,u,key){
 const day=key==='sigh',d=key==='dash',alarm=key==='alarm'
 if(day)g.drawImage(imgs.bay,-77,0,677,1015)
 else if(d)road(t,1300*t,913)
 else sea(t,920)
 let k=ease((u-.14)/.57),a=day?.18-.41*k+.19*ease((u-.8)/.2):alarm?.43-.47*ease(u*2.6):d?.19+.34*sin(PI*u):.46-.54*k
 let y=day?405+18*sin(6*u):d?372+96*sin(PI*u)+6*sin(t*38):alarm?450-71*ease(u*2.5):433-75*k
 pos(day?269:234,y,0,alarm?4.7:d?3.05:3.42)
 const tilt=d?1:.12
 jacket(-203*sin(tilt),203*cos(tilt),tilt,t)
 head(0,0,a,t,{day,wind:d?1.48:day?.48:.94,gaze:alarm?.72-1.1*k:day?-.58:.63*k-.4,blink:day?1-ease((u-.24)*6)+ease((u-.72)*5):alarm?.64+.55*ease(5*u):d?.72+.12*sin(t*7):blink(u,.34,.095),mouth:alarm?.93*ease(u*3):day?.48*sin(k*PI):.16+.14*sin(t*6),smile:day?k:0})
 let s=[-25*sin(tilt)-20,56*cos(tilt)+11]
 arm(s,d?[5,132]:[-17+30*k,148],d?[108,118]:[36+65*k,192-57*k],-.32)
 pop()
 if(day){glow(500,260,480,510,'#ffad54',.59);dust(t)}
 else {rain(t,d?3:.37);glow(449,800,303,370,'#ff8e23',.38)}
}
function bridge(t,u){
 let hz=308
 g.drawImage(imgs.sea,-1074,-292,1672,941)
 for(let [a,b,c] of rnd.slice(0,138)){
 let x=a*550,y=hz+mod(b+u*.68,1)*315
 line(x,y,x+26*c,y,c>.76?'#fff4b584':'#c9ebfc9a',1.5)
 }
 const project=(x,z)=>[270+x*280/z,hz+270/z]
 function slab(x,X,z,Z,col){
 let pt=[project(x,z),project(X,z),project(X,Z),project(x,Z)]
 p('M'+pt.join('L')+'Z',col)
 }
 for(let j=89;j>=0;j--){
 let z=(j+1)*.45-u*6.2
 if(z<=.09||j>=15&&j<42)continue
 let Z=z+.46
 slab(-2,2,z,Z,j%2?'#272d42':'#22293b')
 if(j===14){
 for(let i=0;i<16;i++)slab(-1.0+i*.125,-.875+i*.125,Z-.13,Z,i%2?'#ffb834':ink)
 }
 slab(-.024,.024,z,Z,j%3?'#d78e38':'#1a2335')
 for(let s of [-1,1]){
 slab(s*.92,s*.95,z,Z,'#fff2c7')
 let [x,y]=project(s,z),[X,Y]=project(s,Z)
 line(x,y,x,y-110/z,navy,15/z);line(x,y-110/z,X,Y-110/Z,'#615360',13/z)
 if(j===14||j===42){
 line(x,y,x,y-76/z,ink,20/z)
 glow(x,y-66/z,94/z,99/z,'#ff2d12')
 ell(x,y-66/z,9/z,14/z,cream)
 }
 if(j%5==0){line(x,y,x,y-325/z,ink,19/z);glow(x,y-325/z,140/z,150/z,'#ff8b16');ell(x,y-325/z,12/z,23/z,cream)}
 }
 }
 pos(270+21*sin(t*6),872+sin(61*t)*6+17*cos(8*t),.077*sin(t*7))
 p('M-245 181 Q-142 -145 0 -110 Q162 -122 246 181Z',grad(0,-114,0,146,'#ff5524',red,wine),ink,6)
 for(let s of [-1,1]){pos(0,0,0,s,1);l('M0 -55 L103 -122 L255 -141',ink,26);l('M0 -62 L103 -129 L255 -148','#a48d73',5);arm([319,217],[249,26],[191,-131],-1.96);pop()}
 orb(0,-45,72,t);pop();rain(t,.22,1.5)
}

function travel(key,t,u){
 let x=261,y=711,z=.676,a=0,lean=.61,bend=.2,airborne=false
 if(key==='launch'){x=49+379*u*u;lean=.29+.66*ease(2*u);a=-.095*sin(PI*u);y=721+z*(237*sin(a)-119*(1-cos(a)))}
 if(key==='takeoff'){a=-.54*ease((u-.18)/.82);x=196+122*u;lean=.92-.78*u;bend=sin(T*u);y=721+z*(237*sin(a)-119*(1-cos(a)))}
 if(key==='leap'){
 airborne=true;z=.527;x=88+361*u;y=622-229*4*u*(1-u);a=-.47+.94*u;lean=.25+.66*ease(u);bend=-.8
 sea(t,935+u*315)
 for(let side of [-1,1]){
 let X=side<0?138-u*650:411+(1-u)*650
 pos(X,690,0,side,1);box(0,-10,520,330,ink);box(0,-10,520,20,'#54627f')
 for(let j=0;j<5;j++){box(j*94,-133,12,130,navy);box(j*94,-114,6,48,edge)}
 box(0,-134,490,12,ink);pop()
 }
 }
 if(key==='land'){x=168+177*u;z=.865;a=.32*(1-ease(u*3.6));y=722-z*237*sin(a)-96*(1-ease(u*3.6));lean=.52+.47*sin(u*PI);bend=2.2*exp(-((u-.31)**2)/.009)}
 if(!airborne){
 road(t,key==='launch'?t*150+u*u*1078:t*1120,721)
 ell(x,724,330*z,18,'#070a18af')
 if(key!=='land'||u>.22)spray(t,x-181*z,723,key==='launch'?u+.32:1.2)
 }
 pos(x,y,a,z);motor(t,lean,bend);pop()
 if(key==='land'&&u>.28){spray(t,x+189,727,1.22,true);spray(t,x+126,734,1.6)}
 rain(t,airborne?1.5:2,.86)
}
function lens(t,u){
 let f=ease(u/.7),R=1.28+f*4.6
 box(0,0,540,960,grad(0,0,530,860,ink,'#303042','#5c2831',ink))
 pos(270,463)
 for(let j=4;j>=0;j--){
 let r=134+j*62
 pos(0,0,(j%2?1:-1)*(t*.35+R))
 ell(0,0,r,r,null,'#0f101a',48)
 ell(0,0,r,r,null,grad(-r,0,r,0,'#ab4618','#ffe98d','#57202b','#ebab44'),29)
 for(let k=0;k<36;k++){
 pos(0,0,k*PI/18)
 box(-2,-r-10,4,k%3?7:20,ink)
 if(k%3===0)ell(0,-r,4,4,'#fff397')
 pop()
 }
 pop()
 }
 orb(0,0,105,t)
 for(let j=0;j<12;j++){
 pos(0,0,j*PI/6+R*.37);pos(0,-168,-1.2*f)
 p('M0 -10 Q47 37 8 154 L-37 113 Q-14 41 -66 -20Z',grad(-42,0,3,148,'#9e4c26','#261b25','#614236'),ink,2)
 l('M0 -10 Q47 37 8 154',edge,3.4);ell(0,-3,8,8,ink,cream);pop();pop()
 }
 for(let i=0;i<32;i++){
 pos(0,0,i*T/32+t*.55);g.globalAlpha=f*.56
 p('M-3 -22 L-30 -719 L24 -712 L4 -31Z',grad(0,-22,0,-650,'#fff6ad','#ff8d2040','#ff8d2000'));pop()
 }
 pop()
 for(let [a,b,c] of rnd.slice(0,130)){
 let d=mod(b+u*1.6,1)*680,ang=a*T+u
 line(270+d*cos(ang),463+d*sin(ang),270+(d+19*c)*cos(ang),463+(d+19*c)*sin(ang),cream,1.3)
 }
 glow(270,463,610,600,'#ffaa14',f);glow(270,463,877,65,'#ffdf66',f);glow(270,463,480,490,'#fffdb9',f)
 g.globalAlpha=ease((u-.82)/.18);box(0,0,540,960,'#fffcda');g.globalAlpha=1
}
function gull(t,x,y,z,a,q){
 pos(x,y,a,z)
 function wing(b){
 let f=sin(q+4.3*t+b*.5),h=-68*f,v=-43*cos(q+4.3*t+b*.5)
 pos(-4,0,b*.06,b?.78:1,1)
 p('M-10 1 Q-26 '+(h*.72)+' -54 '+h+' L-115 '+(h+v)+' L-81 '+(h+v*.72+9)+' L-90 '+(h+v*.71+12)+' L-62 '+(h+10)+' Q-31 '+(h+20)+' 10 6Z',b?'#995047':'#ffe9b7',ink,1.45)
 line(-55,h,-113,h+v,'#fff8d3',2.5);pop()
 }
 wing(1)
 p('M-47 -8 L-16 -3 Q7 -6 22 -11 Q37 -23 42 -9 L53 -6 L37 -4 Q-4 21 -30 5 L-51 7 L-37 0Z','#fff6cf',ink,1.55)
 p('M-46 4 L-15 -1 Q10 9 37 -4 Q8 16 -21 7Z','#be7353')
 ell(34,-10,1.9,1.8,ink);wing(0);pop()
}
function last(t,u,key){
 if(key==='sweep'){
 g.drawImage(imgs.tower,-310,0,966,966)
 pos(285,158)
 for(let d of [-1,1]){
 pos(0,0,0,d,1);let h=375*sin(T*u)
 p('M0 -9 L602 '+(h-79)+' L598 '+(h+113)+' L0 12Z',grad(0,0,540,0,'#fffadc','#ffcf3288','#fff7b426'));pop()
 }
 pop()
 glow(285,154,350,318,'#ffba25',.63+.28*sin(PI*u));glow(285,154,562,14,'#ffef94',.68)
 spray(t,168,871,.61)
 g.globalAlpha=1-ease(5*u);box(0,0,540,960,'#fffcda');g.globalAlpha=1
 }else g.drawImage(imgs.bay,-66,0,672,1008)
 if(key==='home'){
 box(0,863,540,97,grad(0,864,0,960,'#633442',ink))
 for(let j=0;j<6;j++){box(j*126,593,9,272,ink);box(j*126+1,593,1.8,272,edge)}
 for(let j of [590,710,849]){box(0,j,540,10,ink);box(0,j,540,1.8,edge)}
 let v=ease(u*3),s=.15*sin(t*3),k=ease((u-.43)*2.2)
 pos(175,849,0,.896)
 leg([0,-199],[35,-110],[44,-19],-.04,true)
 leg([0,-199],[-18,-105],[-37,-19],.01,false)
 arm([9,-327],[60,-253],[69,-183],1.4,true)
 jacket(0,-205,.03+s*.08,t)
 head(23,-413+4*sin(t*3),-.26-.22*v+.35*k,t,{day:true,smile:1,blink:blink(u,.66,.046),wind:.66+.24*sin(t*3)})
 let S=[-17,-342],e=vec(...S,94,1.43-1.9*v+2.18*k),W=vec(...e,99,.03-1.3*v+2.44*k)
 arm(S,e,W,.24-1.8*v+3*k,false,v-k)
 pop()
 glow(321,297,508,350,'#ffaf4e',.44)
 if(u>.43){
 g.save();g.globalAlpha=ease((u-.43)*4);box(0,0,540,354,grad(0,0,0,354,'#27101fc9','#27101f77','#27101f00'))
 g.font='italic bold 70px Georgia, serif';g.textAlign='center';g.fillStyle='#fff4d1';g.fillText('Sun Relay',270,155,453)
 line(112,187,244,187,cream,1);line(296,187,428,187,cream,1);orb(270,187,12,t);pop()
 }
 }
 for(let i=0;i<11;i++){
 let [a,b,c,d]=rnd[i],h=key==='home'?234:key==='sweep'?455:396
 gull(t,mod(a*1020+u*750,1020)-140,h+b*218-u*195+23*sin(t*2+a*27),.14+.23*d,.23*sin(t+a*16),d*12)
 }
 if(key==='gulls')gull(t,-60+904*u,678-312*u+25*sin(7*u),2.02,-.35+.25*sin(2*t),2)
 if(key==='home')gull(t,-190+1600*u,496-440*u+21*cos(16*u),.96,-.31,4)
 dust(t,39)
}

function grade(t){
 let night=t<31
 const r=g.createRadialGradient(281,413,140,260,461,590)
 r.addColorStop(0,'#1c163900');r.addColorStop(.68,'#140d261d');r.addColorStop(1,'#0e072373')
 box(0,0,540,960,r)
 if(night){
 box(0,0,540,960,grad(0,0,140,960,'#17184233','#18052005','#0607203b'))
 if(t>6.25&&t<13.5||t>16&&t<21||t>=24&&t<28){
 let x=860-mod(t*1040,2140)
 glow(x,174,465,578,'#ff9c27',.28)
 glow(x,263,480,23,'#ffcf66',.37)
 }
 }
}
function frame(n){
 const t=n/24,i=cuts.findLastIndex(c=>t>=c[0]),[start,key]=cuts[i],end=cuts[i+1]?.[0]||45,u=(n-24*start)/(24*(end-start)-1)
 g.save();g.scale(2,2);g.lineCap=g.lineJoin='round';g.imageSmoothingQuality='medium'
 box(0,0,540,960,ink)
 switch(key){
 case 'lock':panel('mount',u,t);glow(266,499,247,166,'#ff9d00',.42*ease((u-.51)*4));break
 case 'release':panel('lift',u,t);break
 case 'bank':case 'skid':panel(key,u,t);break
 case 'resolve':case 'dash':case 'alarm':case 'sigh':portrait(t,u,key);break
 case 'focus':{
 sea(t,840);pos(292,461,.06-.17*ease(u),13.4);head(-30,5,0,t,{blink:blink(u,.39,.13)*(.8+.2*sin(PI*u)),gaze:-.72+1.29*ease((u-.26)*4),wind:.85});pop()
 glow(373,429,228,46,'#ffae33',ease((u-.38)*5)*.49);rain(t,.54,.29);break}
 case 'twist':{
 sea(t,93);pos(313,521,.21,6)
 p('M-92 89 L-38 37 L50 24 L70 67Z',red,ink,2);line(-65,0,60,0,ink,16)
 for(let j=-20;j<57;j+=5)line(j,-7,j,7,'#765a4a',1.2)
 ell(42,0,14,17,ink,'#967059',2);l('M44 5 Q58 64 -46 43','#c3a589',4)
 l('M33 15 Q38 48 4 46 L-24 46','#f8c496',1.2)
 for(let i=0;i<12;i++){let [x,y]=rnd[i];ell(x*82-49,y*41+53,1.2,.75,'#ff9276')}
 let a=-.21+.85*ease((u-.19)*1.54)
 arm([-180,34],[-92*cos(a),-92*sin(a)],[-5,0],a,false,.65*(1-ease(u*3)));pop();rain(t,.72);break}
 case 'launch':case 'takeoff':case 'leap':case 'land':travel(key,t,u);break
 case 'rubber':road(t,2130*t,751);pos(896,734+sin(t*50)*6,.02,2.53);motor(t,.8,.48);pop();spray(t,356,741,1.59);rain(t,3);break
 case 'break':bridge(t,u);break
 case 'boots':case 'sprint':case 'carry':{
 const z=key==='boots'?3.3:key==='sprint'?1.275:2.86,Y=key==='boots'?723:key==='sprint'?813:1460,X=key==='sprint'?161+151*u:key==='boots'?282:90
 road(t,t*z*824-X,key==='carry'?909:Y,true)
 ell(X,Y,135*z,13,'#10111bbd')
 run(t,X,Y,z)
 if(key!=='carry')spray(t,X-34,Y,z*.24)
 if(key==='sprint')column(935-u*1720,990,1040)
 if(key==='carry')glow(337,719,301,340,'#ff8600',.31)
 break}
 case 'raise':{
 g.drawImage(imgs.gallery,0,0,540,960)
 let v=ease((u-.12)*1.77),k=ease((u-.7)*3.5)
 column(441,975,1010)
 pos(143,768,0,1.47)
 let x=196,y=-261
 for(let r of [112,88,58])ell(x,y,r,r,navy,edge,5)
 for(let j=0;j<16;j++)ell(x+72*cos(j*PI/8),y+72*sin(j*PI/8),5,5,'#faab32')
 leg([0,-5],[47,106],[25,210],0,false)
 jacket(0,0,.06+.19*v,t)
 head(23+33*v,-213+12*sin(PI*v),.39-.81*v,t,{mouth:.48*sin(PI*u),blink:blink(u,.2,.06)})
 let W=[65+126*v-81*k,-64-178*v+101*k]
 arm([23,-135],[14+78*v,-42-63*v],[73+92*v-77*k,-70-156*v+79*k],-.56,true)
 orb(90+106*v,-88-173*v,42,t)
 let S=[-11+38*v,-136];arm(S,joint(S,W,104,106),W,-.58-.45*v,false,k);pop()
 glow(438,391,478,433,'#ff9e17',.91*k);dust(t,68);break}
 case 'light':lens(t,u);break
 default:last(t,u,key)
 }
 air(n,t>=30);grade(t)
 if(t<24){let a=[3.77,5.42,12.29,14.62,18.73].reduce((v,c)=>v+exp(-abs(t-c)*17),0);g.globalAlpha=.38*a;box(0,0,540,960,'#d9f5ff')}
 pop()
}
async function main(){
 await ready()
 if(process.argv[2]==='proof'){
 let times=process.argv.slice(3).map(Number)
 if(!times.length)times=boards.map(b=>(b.time+.5*b.duration)/1000)
 const w=198,h=352,c=min(6,times.length),sheet=createCanvas(c*w,h*Math.ceil(times.length/c)),s=sheet.getContext('2d')
 fs.mkdirSync('proof',{recursive:true})
 for(let [i,t] of times.entries()){
 frame(min(1079,round(t*24)))
 s.drawImage(out,i%c*w,floor(i/c)*h,w,h)
 fs.writeFileSync('proof/'+t.toFixed(3)+'.jpg',out.encodeSync('jpeg',93))
 }
 fs.writeFileSync('proof/grid.jpg',sheet.encodeSync('jpeg',94))
 }else{
 let a=Number(process.argv[2]||0),b=Number(process.argv[3]||1080)
 for(let n=a;n<b;n++){
 if(n%48===0)console.error('Drawing frame',n)
 frame(n)
 const buf=out.data()
 await new Promise((ok,fail)=>process.stdout.write(buf,e=>e?fail(e):ok()))
 }
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
