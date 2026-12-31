import {sat,pop,ease,setup,chat,ding,check,rays,confetti} from './extras.js'
import arms from './arms.json'
import caps from './caps.json'
import title from '@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2'
import dm from '@fontsource/dm-sans/files/dm-sans-latin-800-normal.woff2'
import tall from '@fontsource/barlow-condensed/files/barlow-condensed-latin-900-normal.woff2'
const I='#281c2a',C='#fff3d2',G='#00675f',T='#29c4ac',R='#f24632',Y='#ffcf3a',S='#cd6643',F='#ffac70',H='#58313b', W='#fffdf4'
const {PI,sin,cos,abs}=Math
let canvas,c,t,w,dots,grain
const rand=i=>(sin(i*967.15+112)*4539%1+1)%1
function paint(f,b=0,o=I){if(f){c.fillStyle=f;c.fill()}if(b){c.strokeStyle=o;c.lineWidth=b;c.stroke()}}
function path(d,f,b,o){c.beginPath();let p=new Path2D(d);if(f){c.fillStyle=f;c.fill(p)}if(b){c.strokeStyle=o||I;c.lineWidth=b;c.stroke(p)}}
function line(d,b=4,o=I){path(d,null,b,o)}
function oval(x,y,a,b,f,s,o){c.beginPath();c.ellipse(x,y,a,b,0,0,2*PI);paint(f,s,o)}
function dot(x,y,a,f,b,o){oval(x,y,a,a,f,b,o)}
function box(x,y,l,h,f,r=0,b,o){c.beginPath();c.roundRect(x,y,l,h,r);paint(f,b,o)}
function at(x,y,s,a,draw,sy=s){c.save();c.translate(x,y);c.rotate(a);c.scale(s,sy);draw();c.restore()}
function txt(str,x,y,n,f,width=450,family='Pop',b=0,stroke=I){
 c.textAlign='center';c.textBaseline='middle';c.font=n+'px '+family
 if(b){c.strokeStyle=stroke;c.lineWidth=b;c.strokeText(str,x,y,width)}
 c.fillStyle=f;c.fillText(str,x,y,width)
}
function big(str,x,y,n,f=C,width=442,angle=0){
 at(x,y,1,angle,()=>{txt(str,3,6,n,I,width,'Pop',9);txt(str,0,0,n,f,width,'Pop',7)})
}
function star(x,y,s,f=C){at(x,y,s*(1+.16*sin(x+t*6)),.12*sin(y+t*3),()=>path('M0 -26 Q3 -3 20 0 Q3 3 0 26 Q-3 3 -20 0 Q-3 -3 0 -26',f))}
function bg(a,b,burst=true){
 let g=c.createLinearGradient(0,25,80,930);g.addColorStop(0,a);g.addColorStop(1,b);box(0,0,540,960,g)
 c.save();c.globalAlpha=.12;box(0,0,540,960,dots);c.restore();if(burst)rays(c,t)
}
window.init=async Wd=>{
 w=Wd;canvas=document.createElement('canvas');canvas.width=w;canvas.height=w*16/9;c=canvas.getContext('2d',{alpha:false,willReadFrequently:true})
 for(let [name,url] of [['Pop',title],['DM',dm],['Tall',tall]]){let face=new FontFace(name,'url('+url+')');document.fonts.add(await face.load())}
 let a=document.createElement('canvas');a.width=a.height=9;let g=a.getContext('2d');g.fillStyle=I;g.beginPath();g.arc(4,4,1.6,0,7);g.fill();dots=c.createPattern(a,'repeat')
 a=document.createElement('canvas');a.width=a.height=280;g=a.getContext('2d');let pix=g.createImageData(280,280)
 for(let j=0;j<pix.data.length;j+=4){let v=rand(j)*255;pix.data.set([v,v,v,16],j)}
 g.putImageData(pix,0,0);grain=c.createPattern(a,'repeat')
 setup()
}
function samosa(x,y,k,angle=0,mood=''){
 at(x,y,k,angle,()=>{
 let scared=mood==='oops',happy=mood==='yay',u=sin(9*t)
 if(mood){
 for(let i of [-1,1])at(0,0,i,0,()=>{
 let a=scared?-.6+u*.3:.45+.25*u
 at(25,48,1,a,()=>{line('M0 0 Q12 12 9 34',9);oval(20,34,21,10,R,4);line('M2 39 Q21 45 38 38',4,C)})
 let h=-25+u*13*i
 line('M59 21 Q94 24 103 '+h,8);dot(103,h,11,W,4);oval(95,h+3,5,6,W,2)
 },1)}
 path('M-72 45 Q-80 30 -59 6 L-21 -53 Q-6 -88 19 -57 L70 28 Q86 54 56 62 Q-27 76 -72 45Z','#df661c',5)
 path('M-68 36 Q-60 14 -48 1 L-12 -55 Q0 -71 13 -53 L58 31 Q21 60 -68 36',Y)
 path('M7 -57 Q-10 -10 27 43 L59 31Z','#f99123')
 line('M-60 23 Q-32 13 -18 -26 L-6 -50',6,'#fff294')
 line('M-61 45 Q0 64 61 41',4,'#a3421d')
 for(let i=0;i<8;i++)oval(-46+i*13,50+6*sin(i*.44),3.2,1.9,'#ffb02b')
 for(let [a,b] of [[-8,-37],[15,-18],[-43,19],[44,24],[-51,30],[6,-24],[34,4]])dot(a,b,2.7,'#c37221')
 if(mood){
 for(let i of [-1,1]){
 oval(i*32,27,9,5,'#ff7040')
 if(happy&&i===1&&sin(t*6)>.2)line('M12 13 Q20 3 28 13',5)
 else{oval(i*19,10,9,14,W,3);oval(i*18,12,5,9,I);dot(i*18-1,8,2,W)}
 }
 if(scared)oval(0,33,9,11,I)
 else{path('M-11 26 Q0 30 13 24 Q11 46 0 44 Q-10 43 -11 26',I,2);oval(1,38,6,3,'#ff7052')}
 }
 })
}
function phone(x,y,k,a,mode){
 at(x,y,k,a,()=>{
 box(-176,-252,359,520,I,55,6);box(-179,-258,354,513,'#658591',54,6)
 box(-172,-258,350,507,I,51);box(-165,-238,330,476,mode==='call'?'#ffdec3':'#fff3d8',39)
 box(-33,-253,65,7,'#718088',4)
 if(mode==='chat'){chat(c,t);return}
 if(mode==='back'){box(-165,-238,330,476,G,37);dot(-105,-181,34,I,5);dot(-110,-186,11,T);return}
 if(mode==='call'){
 txt('12:30',0,-184,40,I)
 dot(0,-7,101,'#fca481');dot(0,-7,81,R,5)
 path('M-50 6 C-58 -45 58 -45 50 6 Q50 16 30 16 Q20 15 21 -5 Q0 -15 -21 -5 Q-18 15 -30 16 Q-51 15 -50 6',C)
 txt('MISSED CALL',0,141,42,I,302,'Tall')
 }else{
 txt('ORDER',0,-180,41,I)
 txt('100 samose',0,-119,40,G)
 txt('Pickup at 2 PM',0,-67,28,I,300,'DM')
 let a=sat((t-24.66)*4);dot(0,67,74+6*sin(t*10),a>0?G:R,4)
 if(a>0)check(c,t-24.66,0,67,130)
 else txt('OK',0,69,45,W)
 txt(a>0?'Confirmed':'Tap to accept',0,186,30,I)
 }
 })
}
function marks(x,y,a=0){
 at(x,y,1,a,()=>{for(let i=0;i<3;i++){let v=i*.47-.42
 at(0,0,1,v,()=>line('M0 -34 L0 '+(-55-8*sin(20*t+i)),6,C))}})
}
function intro(){
 bg('#fd5436','#b91f33');let f=ease((t-1.06)/.34)
 for(let i=0;i<13;i++){let u=(rand(i+7)+t*.39)%1
 samosa(rand(2*i)*600-20,-80+u*1120,.27+rand(i+1)*.35,t*(i%2?2:-3)+i)}
 let a=sin(t*44)
 phone(270+5*a-118*f,494+65*f,.81-.33*f,-.14+.052*a-.2*f,'call')
 if(t<1.28){marks(85,409,-1.72);marks(449,490,1.55)}
 if(f>0)at(321,505,1.46*pop(f),-.11+.12*sin(7*t),()=>samosa(0,0,1,0,'oops'))
 big('1 MISSED CALL',266,201,68,C,439,-.062)
 if(f>0)at(264,287,pop(f),.052,()=>big('100 SAMOSE GAYE!',0,0,53,Y,447))
}
function shop(){
 bg('#ea995b','#feb042',false)
 box(-60,192,680,512,'#874538')
 for(let i=0;i<11;i++){
 let a=i*60-47
 box(a,237,55,452,'#a55237')
 line('M'+(a+4)+' 240v409',2,'#c56640')
 }
 for(let x of [-116,408]){
 box(x,312,230,188,'#ffc665',9,5);box(x+12,328,206,153,'#f5873e',4)
 for(let h of [392,467]){
 for(let i=0;i<5;i++){let a=x+i*40+13
 box(a,h-50,32,50,'#ffe09e',8,3);box(a+4,h-31,24,27,i%2?G:R,6);box(a+1,h-55,30,8,G,2,2)}
 box(x-5,h,241,13,H,3,3)}
 }
 for(let j=-1;j<11;j++){
 let x=j*60-30
 path('M'+x+' 96h60v126q-30 48 -60 0Z',j%2?'#ffe8bc':R,3)
 }
 box(57,120,426,103,H,14,6);box(57,110,426,103,G,14,6)
 box(66,119,408,85,null,10,2,Y)
 txt('RAJU  SAMOSA',270,161,54,C,345)
 star(91,160,.64,Y);star(449,160,.64,Y)
 for(let x of [37,502]){
 line('M'+x+' 246v55',4)
 dot(x,311,22,'#ffe988',3);dot(x-5,305,9,C)
 box(x-16,284,32,14,H,4,3)
 }
}
function face(worried,good){
 let blink=t%2.11<.117,eyeY=worried?-13:0,look=t<5.45?-4:t<6.94?7:t<12?-7:3
 oval(0,-52,106,91,I,3)
 for(let i of [-1,1]){dot(i*92,3,24,F,5);dot(i*96,4,11,S)}
 path('M-88 -71 Q-67 -105 0 -99 Q85 -103 89 -58 L91 21 Q91 86 6 91 Q-87 89 -91 21Z',S,5)
 path('M-86 -74 Q-55 -94 12 -89 Q72 -87 78 -52 L73 10 Q72 67 0 73 Q-80 70 -87 20Z',F)
 path('M-91 -2 Q-102 -72 -75 -80 Q-99 -117 -48 -139 C-3 -192 110 -127 95 -64 L90 -7 L73 -17 L66 -64 Q13 -46 -33 -72 Q-58 -76 -73 -61 L-76 -9Z',I,4)
 for(let i=0;i<4;i++)oval(i*42-62,-108+abs(1.4-i)*10,40,46,I)
 path('M-99 -105 Q-18 -142 103 -104 L103 -77 Q0 -110 -99 -72Z',R,5)
 line('M-92 -93 Q-5 -124 95 -93',5,Y)
 path('M80 -101 Q146 -159 141 -117 L103 -90 Q163 -95 145 -60 L87 -78Z',R,5)
 for(let i of [-1,1]){
 oval(i*57,15,18,10,'#f67e58')
 at(i*37,eyeY,1,0,()=>{
 if(blink||good)line('M-15 -8 Q-2 -27 15 -8',6)
 else{oval(0,-12,22,worried?30:24,W,3);oval(look,-11,10,16,I);dot(look-3,-17,4,W)}
 at(0,-44+eyeY*.2,1,(worried?.4:-.23)*i,()=>line('M-16 0 Q0 -5 16 0',8))
 })}
 if(good){oval(0,43,25,18,I);oval(0,52,15,6,'#fc8170')}
 else if(worried)oval(0,51,13,9+3*sin(14*t),I)
 else line('M-14 46 Q-2 56 16 46',4)
 for(let i of [-1,1])at(0,0,i,0,()=>path('M0 16 C24 -1 39 42 68 14 C63 54 20 49 0 31Z',I,3),1)
 oval(0,10,18,13,'#f98654',3);oval(-6,5,7,3,'#ffcb8a')
 if(worried){at(-91,1+16*sin(t*6),.9,.2,()=>path('M-12 -12 L-3 -37 Q26 4 0 6 Q-13 6 -12 -12','#91e6fc',3))}
}
function arm(i,handheld){
 let [[x,y],[u,v]]=arms[Math.min(959,Math.round(t*30))][i],d=i?1:-1
 let a='M'+(d*78)+' 66 L'+x+' '+y+' L'+u+' '+v
 line(a,43);line(a,34,S);line(a,25,F)
 line('M'+(d*78)+' 66 L'+(d*78*.45+.55*x)+' '+(66*.45+.55*y),54)
 line('M'+(d*78)+' 66 L'+(d*78*.45+.55*x)+' '+(66*.45+.55*y),44,'#fff4d5')
 if(handheld&&i)phone(u+1,v-5,.203,.14,'back')
 if(!handheld&&!i){
 line('M'+(u-13)+' '+(v-17)+' L-27 '+(v+87),15);line('M'+(u-13)+' '+(v-17)+' L-27 '+(v+87),8,'#a6b9be')
 oval(-27,v+87,53,14,'#becbd1',4)
 samosa(-25,v+62,.42,.09*sin(6*t))
 }
 if(!handheld&&i){line('M'+u+' '+v+' L108 195',14);line('M'+u+' '+v+' L108 195',7,'#b8b8bd')}
 dot(u,v+7,21,F,4);oval(u-d*13,v-2,10,8,F,2.5)
}
function cook(worried=false,call=false,good=false){
 path('M-104 221 L-110 96 C-123 0 123 0 110 96 L104 221Z',C,5)
 path('M-86 64 L-58 58 L-46 113 L46 113 L58 58 L86 64 L78 116 L97 239 H-97 L-78 116Z',G,4)
 for(let i of [-55,55])dot(i,125,5,Y)
 txt('RAJU',0,148,23,Y)
 if(!call)arm(1,false)
 at(0,-9+5*sin(6*t)+13*ease((t-9.32)/.42)*(call?1:0),1,call?.12:sin(t*4)*.05,()=>face(worried,good))
 if(call)arm(1,true)
 else arm(0,false)
}
function kitchen(){
 bg('#ea995b','#feb042',false)
 let q=t<6.94?t-2.76:t-15.85
 at(270,470,1.012+.019*q,0,()=>{
 c.translate(-270,-434);shop()
 box(-55,612,650,540,'#dd6631',0,6)
 for(let i=0;i<12;i++){let x=i*70-125;line('M'+x+' 612 l'+(x-270)*.6+' 370',3,'#ac482b')}
 at(242+6*sin(t*4),402,1.07,0,()=>cook(t>5.1&&t<6.94))
 oval(247,701,178,36,'#933d32')
 for(let i=0;i<14;i++){let x=131+i*17;oval(x,659,14,29+9*sin(12*t+i),Y,3,R)}
 box(99,673,297,30,H,7,4)
 for(let x of [76,408])oval(x,605,26,30,null,12)
 path('M74 594 C97 738 389 738 416 594Z','#383243',6)
 line('M106 630 Q155 676 232 676',7,'#625066')
 oval(245,595,171,26,'#bac9c1',6);oval(245,595,155,16,'#f99523',4)
 for(let i=0;i<4;i++)samosa(164+i*51,582+6*sin(8*t+i),.32,i*.62)
 for(let i=0;i<33;i++){let u=(rand(i)+t*1.4)%1;dot(123+rand(i+37)*220,598-u*u*92,(1-u)*5,C)}
 for(let i=0;i<3;i++)at(151+61*i,550+13*sin(i+t*4),1,0,()=>line('M0 0 Q-14 -14 0 -23 T1 -45',5,'#ffeed4a6'))
 phone(427+3*sin(50*t),630,.30,.23+.08*sin(44*t),'call')
 if(t>4.6&&t<6.94)marks(411,521,.35)
 })
}
function callback(){
 const ouch=t>=9.34,q=t-6.94
 bg(ouch?'#753258':'#357f85',ouch?'#321733':'#092f43')
 let s=1.5+.08*q+(ouch?.22:0)
 at(258,531+15*sin(t*4),s,-.06,()=>cook(ouch,true))
 box(-20,790,580,240,'#b95031',0,6);box(-20,790,580,39,'#ffae52',0,6)
 if(!ouch){big('CALLING BACK…',265,196,51,C,427,-.055)
 for(let i=0;i<3;i++)dot(233+34*i,270-9*sin(t*9-i),10,Y,3)}
 else{
 let a=pop((t-9.32)/.29)
 at(263,215,a,-.055,()=>{
 path('M-170 -66 H172 Q210 -66 210 -28 V31 Q210 67 172 67 H127 L142 107 L75 67 H-170 Q-210 67 -210 27 V-27 Q-210 -66 -170 -66Z',C,5)
 txt('ORDER DE DIYA',0,-20,43,I);txt('BAGAL WAALE KO!',0,27,42,R,370)
 })
 }
}
function shopfront(){
 let q=t-11.9,p=ease((q-.63)/.5)
 bg('#49cccf','#fff29b',false)
 dot(386,175,69,Y,5);for(let j=0;j<3;j++){let x=(j*236+q*34)%800-100;oval(x,192+j*57,76,16,W);dot(x-14,176+j*57,27,W)}
 for(let j=-1;j<6;j++){let y=302+74*sin(j*7),x=j*115-34-q*8
 box(x,y,122,399,'#db8760',0,4);box(x-4,y-16,131,19,'#ffd794',2,4)
 for(let m=0;m<3;m++)box(x+11+m*36,y+19,25,65,'#914d52',2,3)}
 box(0,680,540,280,'#b45944')
 at(270-119*p,317+40*p,.82+.056*q,0,()=>{
 box(-223,0,446,384,R,8,5);box(-198,79,396,248,H,3,5)
 at(0,216,.66,0,()=>cook(false,false,true))
 box(-214,306,428,75,G,5,5)
 for(let j=-4;j<4;j++){
 let x=j*60;path('M'+x+' 42h60v53q-30 41 -60 0Z',j%2?R:C,4)}
 box(-225,-34,450,90,G,11,6);txt('RAJU SAMOSA',0,11,58,C,409)
 for(let j=0;j<6;j++)samosa(-142+55*j,295,.41,-.15+rand(j)*.5)
 })
 if(p>0){
 at(365+165*(1-p),500,p,-.08,()=>{
 box(-126,-210,258,424,I,33,4);box(-128,-216,255,421,C,32,6);box(-34,-206,68,10,I,8)
 dot(0,-112,63,G,4)
 path('M-30 -78 L-24 -96 A39 39 0 1 1 -14 -78Z',W)
 at(0,-113,.45,.79,()=>path('M-50 6 C-58 -45 58 -45 50 6 Q50 16 30 16 Q20 15 21 -5 Q0 -15 -21 -5 Q-18 15 -30 16 Q-51 15 -50 6',G))
 txt('WhatsApp',0,-10,37,I)
 for(let i=0;i<2;i++){
 let on=q>1.55+i*.72
 txt(['Menu','Pickup'][i],-42,57+i*67,25,I,124,'DM')
 box(23,36+i*67,86,42,on?G:'#837b76',28,3);dot(45+41*ease((q-1.55-i*.72)/.21),57+67*i,16,W)}
 })
 big('WEB WIZARD',260,188,61,Y,433,-.05)
 }else big('AGLE DIN…',260,186,62,C,430,-.05)
}
function ordering(){
 bg('#014e54','#11aa89')
 for(let i=0;i<18;i++)star(rand(i)*532,44+(rand(i+29)*827+t*14)%852,.28+rand(i+10)*.63,'#a4f8c6')
 if(t<23.62){
 let a=ease((t-17.24)/.32)
 at(267,454+(1-a)*278,.91+.18*a,-.12*(1-a)+.025*sin(2.4*t),()=>phone(0,0,1,0,'chat'))
 if(t<18.67)ding(c,t,419,264,104)
 if(t<20)samosa(137,575+8*sin(6*t),1.07,.14*sin(4*t),'yay')
 if(t>22.1&&t<23.52){
 let f=ease((t-22.1)/.79)-ease((t-23.12)/.4)
 at(570-227*f,728-129*f,1,.01,()=>{
 line('M52 49 L237 166',69);line('M52 49 L237 166',60,F)
 path('M95 92 L18 66 Q2 55 11 45 L-10 13 Q-21 -3 -5 -10 Q3 -12 16 3 L34 22 Q39 7 52 18 Q62 7 73 23 Q88 23 98 41 L142 76',F,4)})
 }
 }else{
 let q=t-23.62
 at(175,411,1.35,.06,()=>cook(false,false,q>1.15))
 box(-10,635,560,365,'#9b3c32',0,6);box(-10,635,560,45,'#ffb866',0,6)
 for(let j=0;j<5;j++)samosa(16+51*j,619,.41,.12*sin(j))
 phone(348,498,.684+.032*sin(q*3.9),-.12,'ok')
 if(q<1.12)at(100+152*ease(q),660-96*ease(q),1,-.15,()=>{
 line('M-17 32 L-290 225',65);line('M-17 32 L-290 225',54,F)
 path('M-47 31 L-21 -11 Q-8 -22 12 -17 L94 -16 Q123 -9 96 6 H51 Q62 19 48 29 Q56 46 36 54 L-11 57 L-52 82',F,5)})
 if(q>1.04)confetti(c,q-1.04)
 }
}
function bowl(x,y,s){
 if(s<=0)return
 at(x,y,s,0,()=>{
 oval(0,43,85,19,'#653833');path('M-84 -6 Q-73 65 0 61 Q71 67 84 -6Z','#aed8cc',5)
 oval(0,-7,84,34,C,5);oval(0,-4,73,26,'#488e28',4)
 for(let i=0;i<8;i++)oval(rand(i+4)*102-51,-21+rand(i+5)*28,5,2,'#b9d947')
 line('M-62 23 Q-43 40 -19 42',5,W)
 })
}
function finale(){
 if(t<28.05){
 bg('#ffbd26','#f05a22')
 const a=t-25.98
 oval(265,623,231,64,'#95362a');oval(265,600,230,66,C,6);oval(265,597,196,51,'#edaa55',4)
 samosa(267,465-102*abs(sin(5*a)),1.8,.12*sin(a*9),'yay')
 bowl(167,586,pop((a-.57)/.23));bowl(368,585,pop((a-1.36)/.26))
 big(a<1.36?'HARI CHUTNEY…':'DOUBLE!',270,183,a<1.36?54:88,C,441,-.05)
 if(a>1.36)confetti(c,a-1.36)
 }else{
 let a=t-28.05
 bg('#006256','#023d43')
 for(let i=0;i<16;i++)star(rand(i+3)*540,(rand(i)*960+t*18)%960,.33+.57*rand(i+48),'#9ee7bd')
 at(258,345,1.20,0,()=>samosa(0,7*sin(7*t),1.45,.085*sin(t*5),'yay'))
 big('WEB WIZARD',264,171,59,C,429,-.036)
 at(267,551,1+.04*sin(4*a),-.045,()=>{box(-204,-50,413,114,I,23,5);box(-210,-57,414,114,Y,23,5);txt('DM “AUTO”',-2,5,75,I,370)})
 txt('@web_wizard.in',265,661,31,W,380,'DM')
 confetti(c,a-.11)
 }
}
function overlay(){
 let part=t<11.9?0:t<17.24?1:2
 if(t>=2.76&&t<28.05){
 let label=['01   /   MISSED CALL','02   /   SETUP','03   /   ORDER'][part]
 box(31,76,173,33,I,7);txt(label,118,93,17,C,150,'DM')
 txt('@web_wizard.in',388,94,16,C,163,'DM',4)
 }
 if(t>=2.76&&t<25.98 || t>=28.05&&t<30.34){
 let [a,str]=caps.findLast(([s])=>s<=t)
 c.font='29px DM';let l=Math.min(439,c.measureText(str).width+41)
 at(258,744+5*(1-ease((t-a)*10)),1,0,()=>{
 box(-l/2,-30,l,59,I,13)
 txt(str,0,0,29,C,l-35,'DM')
 })
 }
 if(t>=30.34)txt('WhatsApp automation',264,734,28,Y,429,'DM')
 for(let cut of [2.76,6.94,11.9,15.85,17.24,23.62,25.98,28.05]){
 let f=(t-cut+.125)/.25
 if(f>0&&f<1)at(-253+1090*f,480,1,.2,()=>{box(-130,-700,33,1400,I);box(-99,-700,175,1400,Y);box(76,-700,40,1400,C)})
 }
 c.save();c.setTransform(1,0,0,1,0,0);box(0,0,w,canvas.height,grain);c.restore()
}
window.paint=a=>{
 t=a;c.setTransform(w/540,0,0,w/540,0,0);c.lineCap=c.lineJoin='round'
 if(t<2.76)intro()
 else if(t<6.94)kitchen()
 else if(t<11.9)callback()
 else if(t<15.85)shopfront()
 else if(t<17.24)kitchen()
 else if(t<25.98)ordering()
 else finale()
 overlay()
 return canvas.toDataURL('image/jpeg',.941).split(',')[1]
}
