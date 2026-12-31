const {sin,cos,PI,abs,min,max,floor}=Math,cl=x=>max(0,min(1,x)),ease=x=>.5-.5*cos(PI*cl(x))
export function illustrate(id){
let c,t,j,p,v,u
const K='#231a2a',W='#fff6dc',Y='#ffc93b',R='#c93929',B='#3674b2',G='#167261',D='#101827'
function L(x,y,z,a,draw){c.save();c.translate(x,y);c.scale(z,z);c.rotate(a);draw();c.restore()}
function F(f,b,w=2){if(f){c.fillStyle=f;c.fill()}if(b){c.lineWidth=w;c.strokeStyle=b;c.stroke()}}
function box(x,y,w,h,f,r=0,b,z){c.beginPath();c.roundRect(x,y,w,h,r);F(f,b,z)}
function o(x,y,r,h,f,b,z){c.beginPath();c.ellipse(x,y,r,h,0,0,2*PI);F(f,b,z)}
function poly(f,b,...a){c.beginPath();c.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)c.lineTo(a[i],a[i+1]);c.closePath();F(f,b)}
function line(b,w,...a){c.beginPath();c.moveTo(...a.slice(0,2));for(let i=2;i<a.length;i+=2)c.lineTo(a[i],a[i+1]);F(null,b,w)}
function arc(b,w,...a){c.beginPath();c.moveTo(...a.slice(0,2));c.quadraticCurveTo(...a.slice(2));F(null,b,w)}
function text(s,x,y,size,col=W,w=450,font='Arial'){c.font='bold '+size+'px '+font;c.textAlign='center';c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y,w)}
function grad(y,h,...a){let g=c.createLinearGradient(0,y,0,y+h);a.forEach((col,i)=>g.addColorStop(i/(a.length-1),col));return g}
function halo(x,y,r,col){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');box(x-r,y-r,2*r,2*r,g)}
function star(x,y,n){poly(W,null,x,y-n,x+2,y-2,x+n*.6,y,x+2,y+2,x,y+n,x-2,y+2,x-n*.6,y,x-2,y-2)}
function base(...colors){box(-100,-100,800,1300,grad(0,790,...colors))}
function clouds(){for(let i=0;i<6;i++)for(let n=-2;n<3;n++)o((i*217+t*9)%840-150+n*36,110+i%3*70,42,13+11*(2-abs(n)),'#ffffff86')}
function skyline(y,col){for(let i=-1;i<=12;i++){let h=69+42*cos(i*17)
 box(i*48,y-h,50,h+8,col);for(let j=0;j<9;j++)box(6+i*48+j%3*12,y-h+9+floor(j/3)*12,5,6,'#ffffff30')}}
function mouth(x,y,r,m,talk=0){
 if(talk>.26||m>1){o(x,y,r*.91,r*(.27+talk*.64),K);o(x,y+r*.23,r*.48,r*.18,'#df7167')}
 else arc(K,r*.253,x-r,y,x,y+r*m,x+r,y)
}
function ticket(){
 base('#131e3b','#4965a4','#ca8577')
 let shift=(t*105)%110
 for(let i=-1;i<8;i++){
 let x=i*110-shift,y=224+36*sin(i*5)
 box(x,y,112,400,'#172747')
 for(let k=0;k<24;k++)box(x+8+k%4*25,y+15+floor(k/4)*36,13,22,(i*k)%3?'#2f4672':'#fac775')
 }
 for(let i=0;i<83;i++){let x=(i*31+30*t)%562,y=(i*77+t*516)%950;line('#d5faff69',1,x,y,x-5,y+28)}
 function guy(x,y,s,guard=false){
 L(x,y,s,.024*sin(t*4),()=>{
 let jacket=guard?'#756952':'#e46728'
 for(let d of [-1,1]){line(K,34,d*19,96,d*28,192,d*38,222);line(guard?'#494943':'#414558',27,d*19,96,d*28,192,d*38,222);box(d*39-22,217,47,17,K,9)}
 poly(jacket,K,-42,9,33,9,46,114,-37,114)
 poly('#00000033',null,-34,66,9,103,41,73,42,109,-35,109)
 for(let d of [-1,1]){let yy=d>0&&guard?-12:99;line(K,23,d*32,27,d*56,61,d*70,yy);line(jacket,18,d*32,27,d*56,61,d*70,yy);o(d*70,yy,11,13,W,K)}
 line(K,3,0,24,4,112);if(guard)line(K,12,-37,16,28,111)
 o(0,-21,52,53,'#f8f2dd',K,4)
 poly('#19284b21',null,-47,-4,-18,13,17,19,44,5,26,23,0,33,-27,24)
 for(let n of [-1,1]){o(17*n,-21,3.7,6*(1-.94*max(0,cos(4*t))**86),K);line(K,3,24*n,-31,11*n,guard?-25:-38)}
 mouth(3,-1,8,-.61,guard?v:0)
 if(guard){poly('#495043',K,-53,-59,-45,-85,49,-83,55,-58,66,-44,-45,-49);o(0,-66,9,9,Y,K)}
 else{for(let r=0;r<4;r++)line(K,4,-52,-49+r*6,-4,-59+r*6,47,-54+r*6)}
 })}
 if(j===6){box(0,496,540,490,'#344360');line(Y,6,0,727,540,727);line(K,13,121,182,121,653)
 box(52,174,149,81,'#efb551',3,K);text('STOP  09',126,214,26,K)
 guy(318,396,1.21+.35*p)
 for(let x of [0,475])line(D,39,x,0,x,960)
 box(0,0,540,81,D);box(0,818,540,180,D)
 }else{
 poly('#1d2338',K,0,0,540,0,540,109,337,346,203,346,0,109)
 poly('#535163',K,0,960,208,453,332,453,540,960)
 for(let side of [-1,1])for(let n=0;n<5;n++){
 let k=1.63**n,x=270+side*56*k
 line('#121f36',7*k,x,331-39*k,x,441+63*k)
 line('#dfb34c',2.2*k,x,331-39*k,x,441+63*k)
 let y=456+34*k
 box(x-k*27,y-59*k,55*k,59*k,'#283858',6*k,K,3)
 box(x-k*24,y-55*k,48*k,46*k,'#47678a',4*k)
 line('#84a2b5',2*k,x-18*k,y-45*k,x+16*k,y-45*k)
 box(270-18*k,353-44*k,36*k,7*k,'#fffbd1')
 }
 line('#cab26e',4,20,124,520,124)
 for(let x=35;x<540;x+=87)L(x,124,1,sin(4*t)*.1,()=>{line(K,5,0,0,0,39);o(0,55,21,17,null,Y,6)})
 if(j===3)guy(263,398,2.28+.19*p,true)
 if(j===0){guy(117+38*p,499,1.65);box(300,483,163,172,'#4177a5',18,K,5);box(333,585,95,53,W,4,K);text('09',381,610,33,K)}
 if([1,2,4,5].includes(j)){
 let flip=j===4?cos(PI*ease(2.1*p)):1
 L(272,461+8*sin(t*5),(j===2||j===5?1.3:1)+.12*p,-.15+.084*sin(t*2),()=>{
 c.scale(max(.01,abs(flip)),1)
 box(-164,-104,328,209,'#fff2ce',8,K,4)
 for(let k=-6;k<=6;k++)line(K,1,k*24,49,k*24+11,49)
 if(j===5||flip<0){text('GET OFF',0,-39,45,'#92362b',284,'Georgia');text('NEXT STOP',0,9,41,'#92362b',287,'Georgia')}
 else{text('NIGHT LINE    /    09',0,-70,24,K);text('AARAV',0,-7,58,K);text('01   PASSENGER     •     23:58',0,76,18,K)}
 for(let n of [-1,1]){line(K,66,n*216,269,n*158,91);line('#e56e24',60,n*216,269,n*158,91);o(n*151,82,33,56,'#f7e9d2',K);o(n*131,57,16,31,'#f7e9d2',K)}
 })}
 }
}
function sports(){
 base('#140e2e','#e25432','#bd361a')
 let y=327
 for(let light of [62,478]){halo(light,176,173,'#fff39fb0');for(let n=0;n<15;n++)o(light-39+n%5*19,146+floor(n/5)*18,7,7,W)}
 for(let k=0;k<7;k++){box(0,y+k*28,540,28,k%2?'#7b2537':'#481d38')
 for(let i=0;i<44;i++)o(i*13,337+k*28+sin(t*4+i)*4,5,7,[Y,R,'#d48154','#efbb93'][abs(i*k+7)%4])}
 box(0,511,540,440,'#23765a');box(0,564,540,297,'#b34b32')
 for(let k=0;k<4;k++)line('#fed49e',3,0,578+k*84,540,578+k*84)
 for(let k=0;k<8;k++)line('#ffffff55',2,(k*126-t*(j===4?152:24))%750,663,(k*126-t*(j===4?152:24))%750+50,663)
 function runner(x,y,size,small,run,lean=0){
 L(x,y,size,lean,()=>{
 let skin=small?'#df9163':'#a95e39',shirt=small?'#178aca':'#f34235',hair='#28172b'
 o(0,254,85,9,'#230a1740')
 for(let d of [-1,1]){
 let k=d*run*sin(t*12),a=d*13+42*k
 line(K,29,13*d,99,a,167,a-48*k-15*run,238-42*abs(k));line(skin,25,13*d,99,a,167,a-48*k-15*run,238-42*abs(k))
 line(K,33,13*d,99,a*.9,140)
 box(a-48*k-23-15*run,228-42*abs(k),49,22,small?Y:ivory,9,K)
 line(skin,16,d*26,14,d*55-20*k,67,d*57-34*k,87-27*abs(k))
 }
 poly(shirt,null,-35,3,25,3,35,110,-34,110)
 box(-24,41,51,40,W);text(small?'3':'11',0,61,32,K)
 o(-45,-91,28,35,hair);o(-57,-34+run*13*sin(t*12),19,49,hair)
 o(0,-52,49,59,hair);o(6,-43,44,48,skin)
 arc(hair,18,-35,-78,0,-67,31,-97)
 for(let d of [-1,1]){o(11+d*16,-43,5,7,W);o(13+d*16,-43,3,5,K);line(K,4,12+d*23,-57,11+d*11,-55)}
 mouth(18,-23,9,j===6?1:-.55,run*.45)
 })}
 const ivory='#e4d2b2'
 if(j===1||j===3){
 L(265,490,1.24,-.058,()=>{
 box(-37,-291,103,279,'#b97859',21);box(-46,-161,123,136,ivory,7)
 poly(j===1?R:Y,K,-71,-57,63,-51,161,16,170,62,-79,62)
 box(-82,48,256,26,W,6,K)
 for(let n=0;n<4;n++)line(W,8,11+n*20,-41+n*14,57+n*20,-58+n*14)
 arc(W,6,49,-26,182,75,-51+sin(t*4)*26,126)
 arc(W,6,49,-26,35,98,141,144)
 if(j===1)poly('#42243c',null,-50,-12,-6,-27,-22,4,-8,17,-43,12)
 })
 }else{
 if(j>=5){for(let n=0;n<13;n++)for(let k=0;k<2;k++)box(44*n,279+k*43,44,43,(k+n)%2?W:K);line(W,8,433,307,433,725)}
 if(j===2)for(let k=0;k<3;k++)runner(126*k+700*p,453,.72,true,1)
 if(j>=4)runner(j===4?245+p*146:389,494,.75,true,j===4?1:0)
 runner(j===0?254:j===4?100+139*p:169,437,j===0?1.24:1.02,false,j===4||j===5?.93:0,j===2?.12:0)
 }
 if(j===0||j===5)L(269,213,1,-.049,()=>{box(-189,-35,378,70,Y);text(j?'LAST. AGAIN.':'10 RACES. 10 LOSSES.',0,1,38,K,349,'Impact')})
 if(j===6)for(let i=0;i<58;i++)box((i*79)%540,(i*129+t*141)%940,5,11,i%2?Y:W)
}
function orchard(){
 let rain=j===5,nite=j===2||j===3
 base(...(nite?['#14213d','#8e7188']:rain?['#607c92','#cddfc2']:['#86bdcf','#ffe8aa']))
 o(400,235,46,46,nite?W:Y);halo(400,235,158,'#ffd7725a')
 for(let i=0;i<6;i++)o(i*136,592,196,139+58*cos(i*8),nite?'#263445':'#84924d')
 box(-40,575,650,460,nite?'#584536':'#b18252')
 function tree(x,y,k){L(x,y,k,0,()=>{
 poly('#754128',W,-21,0,-14,-217,-71,-316,-49,-327,0,-264,38,-346,54,-324,18,-217,27,0)
 for(let n=0;n<8;n++)o(77*cos(n*2.8),-314+49*sin(n*2.8),75,77,nite?'#1d473f':['#517632','#64883f','#426530'][n%3],W,2)
 for(let n=0;n<7;n++)o(-112+36*n,-278+41*sin(n*5+t*.32),13,19,Y,W,2)})}
 tree(124,610,1.09);if(j===0)o(205,496+115*p*p,17,25,Y,W,2)
 if(j===1||nite){box(87,376,90,52,K,8,W);o(158,402,18,18,B,W);o(99,390,5,5,R)}
 if(j>=5)for(let n=0;n<8;n++)tree(34+n*77,654+16*sin(n),.04+.23*(rain?ease(p):1))
 if(j<5){
 let old=j>=2
 L(357-(old?65*p:0),523,1,.08*sin(t*4),()=>{
 for(let d of [-1,1]){line(W,29,d*20,35,d*(26+13*sin(t*6)),105);line('#3a4b55',23,d*20,35,d*(26+13*sin(t*6)),105)}
 box(-39,-54,78,118,old?'#996548':'#ffad28',26,W,4)
 for(let d of [-1,1]){let h=d<0?j===4?103:-15+19*sin(t*3):42;line(W,23,d*29,-28,d*67,h);line('#a8623e',18,d*29,-28,d*67,h)}
 o(0,-95,54,55,old?'#d2c8ae':K,W,4);o(-5,-88,47,43,'#ad6540',W,3)
 if(old)o(-8,-64,37,28,'#d2c8ae')
 for(let d of [-1,1])o(-10+16*d,-91,4,6,K)
 mouth(-12,-72,8,j===1?-.9:.8)
 if(j===3||j===4)o(-76,j===4?105:-8,14,21,j===3?Y:'#82451c',W)
 })
 }
 if(nite){text('●  REC     00 : 0'+floor(u),309,137,17,W);for(let x of [42,498])line(W,3,x,148,x,104,x===42?96:444,104)}
 if(rain)for(let i=0;i<98;i++){let x=(i*51)%540,y=(i*77+780*t)%960;line('#ccebf688',2,x,y,x-6,y+18)}
 if(j===6)L(323,452,1+.08*p,.037,()=>{line('#6c3525',23,0,0,0,192);box(-155,-77,310,154,W,5,K);text('TAKE A MANGO',0,-26,28,K);text('RETURN THE SEED',0,26,26,G)})
}

function lift(){
 base('#040610','#203244','#070a15')
 for(let i=0;i<6;i++)box(i*98-26,0,94,905,grad(40,824,'#07101e','#495264','#0a1424'))
 line('#6c7989',3,270,0,270,960)
 for(let n=0;n<2;n++)for(let k=0;k<19;k++)line('#02051448',1,n*314+13*k,168,n*314+13*k,846)
 box(153,101,234,66,'#091225',8,'#59657c');text('02:00  ▼  '+(j>=4?'−1':'12'),270,136,30,'#f44a38',206,'monospace')
 function mask(x,y,s,m){
 L(x,y,s,.034*sin(t*4),()=>{
 poly('#222936',K,-170,304,-146,75,-36,36,54,36,132,84,183,304)
 poly('#394352',K,-80,69,-12,234,8,132,65,55,125,81,63,165,99,163,19,296,-107,128,-77,119)
 o(0,-28,104,112,grad(-144,210,'#fbfbff','#bac9d8','#647182'),D,6)
 for(let i=0;i<21;i++)line('#263344a0',1,-85+i*1.73,24+i*2,-65+i*1.75,9+i*2)
 for(let d of [-1,1]){
 let x=d*39
 o(x,-40,24,20,'#fefeff',K,3);o(x+sin(t*6)*7,-40,8,12,D)
 line(K,7,d*66,-74,d*19,-64-m*17)
 arc(D,2,d*66,-28,d*51,-5,d*21,-19)
 }
 mouth(-1,18,22,-.83,v*.5)
 }) }
 if(j===0||j===1||j===6){
 L(270,433,1+.15*p,0,()=>{
 box(-142,-218,284,452,grad(-200,436,'#7a8691','#1a2437'),23,'#101623',5)
 for(let k=0;k<6;k++){
 let x=(k%2)*115-57,y=-144+130*floor(k/2),active=k===4
 o(x,y,49,49,D,'#97aabb',4)
 if(active)halo(x,y,100+sin(t*5)*15,'#ff2517c0')
 o(x,y,40,40,'#101420',active?'#ff5941':'#4a5b72',4)
 text(['10','11','12','G','−1','!'][k],x,y,33,active?'#ff4934':W)
 }
 if(j===1)line('#ab735b',34,20,272,-57,151-19*p)
 })
 if(j===6)for(let k=0;k<2;k++){box(52+k*224,596,207,66,D,8,k?R:G,4);text(k?'B   ALARM':'A   OPEN',156+224*k,630,23,k?'#ff746e':'#81f6c2')}
 }else if(j===5)mask(273,438,1.45+.21*p,1)
 else L(270,433,1+.067*sin(t*1.4),.044*cos(t*1.7),()=>{
 box(-176,-302,352,607,'#060815',46,'#8792ab',5);box(-157,-279,314,561,grad(-265,551,'#13233b','#000414'),33)
 box(-53,-266,106,22,'black',20)
 text('NIGHT GUARD',0,-188,27,W)
 text(j===2?'INCOMING CALL':'PHOTO  /  02:00',0,-147,14,'#91a8c4')
 if(j===2){mask(0,-3,.64,0);for(let a of [-1,1]){o(81*a,178,33,33,a>0?G:R);text(a>0?'YES':'NO',81*a,179,16)}}
 else{box(-146,-96,292,239,'#62534b')
 mask(-66,-9,.471,-1);mask(67,6,.435,1)
 text('DO NOT COME DOWN.',0,194,22,'#f15754',282)}
 })
 for(let n=0;n<225;n++)box(0,n*5,540,1,'#12141c26')
}
function timeTravel(){
 base('#2a5c96','#315b97')
 function person(x,y,h,dad){
 L(x,y,h,.02*sin(3*t+x),()=>{
 let skin=dad?'#d5956a':'#edb180',shirt=dad?'#ffe4a3':'#569ce7',locks=dad?'#412f25':'#51342c'
 for(let d of [-1,1]){
 line('#243863',31,19*d,115,22*d,264);box(23*d-26,253,53,23,dad?K:R,9);box(23*d-26,272,53,6,W,3)
 line(skin,19,d*40,39,d*62,114,d*64,147+10*sin(t*4));o(d*64,148+10*sin(t*4),12,14,skin)
 line(shirt,35,d*36,29,d*51,65)}
 box(-44,8,88,124,shirt,18);line(skin,27,0,-26,0,15)
 box(-52,-109,104,119,skin,44)
 for(let d of [-1,1]){o(51*d,-52,9,15,skin);o(21*d,-55,10,10,W);o(21*d+2,-55,5,6,K)
 arc(locks,3,21*d-10,-74,21*d,-80+4*cos(t*3),21*d+10,-74)}
 poly(locks,null,-53,-51,-65,-99,-42,-131,16,-139,49,-120,55,-66,39,-96,-12,-89,-33,-75,-39,-91)
 arc('#9c6141',2,0,-49,8,-36,-3,-37)
 mouth(1,-20,11,dad?.9:j===6?1.3:-.32,dad?v:0)
 if(dad){box(-19,-35,39,8,locks,5);line('#875239',3,0,23,0,126)}
 else{for(let k=0;k<3;k++)box(-18+k*12,46,10,11,W);box(-6,56,10,11,W)}
 })}
 if(j===0){
 for(let n=0;n<20;n++)L(270,497,1,n*PI*.1-t*.72,()=>box(-10,-207,43,4,'#c3e4ff98'))
 text(p>.48?"01 JAN 2027":"31 DEC 2026",270,211,80,Y)
 person(270,398,1.12,false)
 }else if(j<=2){
 L(270,459,1.04+.057*p,.08-.18*p,()=>{
 box(-134,-242,268,497,'#17213b',49,'#c5c9da',11);box(-102,-165,204,184,'#bcce96',9)
 text('SMS    1/1',0,-140,19,K,182,'monospace')
 text(j===1?'NEW MESSAGE':'SCHOOL GATE',0,-80,23,K,189,'monospace')
 text('PAPA',0,-33,18,K);box(-38,-209,76,10,'#94969f',5)
 for(let i=0;i<12;i++){box(i%3*69-98,53+43*floor(i/3),57,33,'#536277',13);text('123456789*0#'[i],i%3*69-69,70+43*floor(i/3),19)}
 })
 }else{
 base('#9bc7e4','#ffedb2');clouds()
 box(0,336,540,346,'#b65a3c')
 for(let i=0;i<9;i++)box(16+i*64,351,36,99,'#533b40')
 box(99,321,344,305,'#32445a');for(let k=0;k<16;k++)box(100+22*k,327,7,296,'#233040')
 box(80,239,380,91,'#f7edcc',4);text('CENTRAL SCHOOL',270,284,33,'#733123')
 box(0,627,540,340,'#b59777')
 if(j===4){
 L(260,476,1+.12*p,-.11,()=>{line(D,30,-311,37,311,37);o(0,0,112,112,'#929fa1',W,7);o(0,0,84,84,'#bbccce');line(K,6,0,-106,-12,-51,39,-30,2,18);line(K,13,86,67,143,89)})
 }else{
 L(226,541,1.05,0,()=>{for(let x of [-113,114]){o(x,36,72,72,null,D,8);for(let n=0;n<12;n++)line('#eee2cc',1,x,36,x+70*cos(n*.524),36+70*sin(n*.524))}
 line(R,10,-113,36,-55,-47,0,36,-113,36,0,36,74,-61,-55,-47,-61,-82)
 line(K,8,114,36,66,-93,91,-105);line(K,16,-92,-84,-44,-84)})
 if(j===5)person(409,384,.92,true)
 if(j===6){box(0,0,267,960,'#172750');person(133,429,1.54,false);person(403,465,1.25,true);line(W,5,270,0,270,960)}
 }}
 box(40,109,460,36,'#172640',8);text(j<3?'31 DEC 2026     /     11:59 PM':'THEN      /      1998         •        PUNE',270,128,18,W)
}
function wedding(){
 let past=j===2||j===3
 base(past?'#47465b':'#38182c',past?'#867461':'#953341')
 for(let x=0;x<560;x+=54)box(x,0,26,960,'#120b271f')
 for(let k=0;k<21;k++){
 let x=k*27,y=177+sin(k*.324)*45
 if(!past){halo(x,y,44,'#ffb84490');o(x,y,6,9,Y)}
 }
 box(53,259,440,335,'#e5af6b',10,K);box(68,275,410,294,'#292238')
 o(380,342,42,42,'#fff1b6')
 for(let k=0;k<12;k++)box(69+k*34,497-33*sin(k),33,124,'#17132a')
 if(past){box(117,120,306,52,'#514353',5,W);text('TWO YEARS AGO',270,146,25)}
 function woman(x,y,r,which){
 let bride=which===1,maid=which===2
 L(x,y,r,.03*sin(4*t),()=>{
 let skin=maid?'#b57552':'#dc9365',dress=bride?'#cf2643':maid?'#735181':'#108b86'
 o(0,183,164,166,dress,K,4)
 if(bride){poly('#a92739',Y,-159,118,-126,-106,0,-167,111,-97,156,147);arc(Y,9,-137,113,0,219,132,79)}
 o(0,-34,122,130,'#221329',K,5);o(0,-141,63,55,'#2a162f',K,4)
 o(0,-10,108,113,skin,K,5)
 for(let d of [-1,1]){
 o(d*104,14,16,24,skin,K);o(d*113,48,12,24,Y,K)
 let yy=ma(0)
 function ma(){return max(.03,1-max(0,cos(3*t+x))**75)}
 o(46*d,-6,26,26*yy,W,K,4)
 o(46*d+sin(t*3)*6,-6,13,17*yy,K);o(46*d+2,-12,4,4*yy,'white')
 line(K,8,23*d,bride?-54:-38,70*d,bride?-38:-52)
 if(bride||maid)o(d*57,29+22*p,5,11,'#a5d4ea')
 }
 poly('#2a162f',K,-109,-27,-111,-111,0,-135,102,-81,107,-31,27,-96,-55,-62)
 o(0,-61,7,9,R)
 arc(K,3,0,0,-9,23,5,22)
 if(bride){o(17,29,17,17,null,Y,4);line(Y,5,0,-135,0,-88);o(0,-84,11,16,Y,K)}
 mouth(0,59,19,maid?-.95:bride?-.8:1.3,v*.89)
 })}
 woman(270,421,j===5?1.45+.175*p:1.15,j===3?2:j>=4&&j<6?1:0)
 if(j===0||j===1){
 L(270,624-128*ease(j===0?p:1),1+.32*(j===1?p:0),-.14,()=>{
 poly('#edb994',K,-121,-58,0,-146,121,-58,121,84,-121,84)
 if(j===1){o(0,-59,41,41,null,Y,12);poly('#adf7fc',K,-24,-107,0,-125,24,-107,0,-89);star(22,-107,22+10*sin(t*7))}
 poly('#ffdfaf',K,-124,-65,0,2,124,-65,124,84,-124,84)
 o(0,13,27,27,R,Y,3);text('♥',0,15,24)
 })}
 if(j===6){
 box(120,466,301,204,'#201938',24,'#9b89c1',5)
 text('CALL FIRST',270,502,20,W)
 for(let n=0;n<2;n++){box(145+132*n,545,114,81,n?'#ce4f53':'#278173',12);text(n?'PAPA':'DIDI',202+132*n,586,26)}
 }
}

function ledger(){
 base('#acd2f4','#fff3c5');clouds();skyline(478,'#90a3a0')
 box(0,529,540,431,'#a69b89');for(let i=0;i<67;i++)line('#62595155',1,i*137%540,559+i*59%369,i*137%540+9,558+i*59%369)
 for(let k=0;k<3;k++){let x=28+k*201;line('#544339',9,x,377,x+21,607)
 for(let n=0;n<33;n++)o(x+55*cos(n*16),379+43*sin(n*8),32,33,['#628147','#819a4d','#46623a'][n%3])}
 for(let i=0;i<3;i++)arc('#423e48',1,-3,174+i*12,290,335+i*11,550,202+i*8)
 L(247,466,1.06,.002,()=>{
 for(let x of [-132,132]){box(x-4,-188,9,354,K);o(x,160,41,41,null,K,7);for(let i=0;i<12;i++)line(K,1,x,160,x+39*cos(i*.524),160+39*sin(i*.524))}
 box(-168,-203,336,64,'#f5e4aa',0,K);text('IRANI  CHAI     ₹10',0,-170,30,'#8f3928',300,'Georgia')
 for(let i=0;i<14;i++)box(-168+24*i,-139,24,26,i%2?G:W,6,K,1)
 box(-160,49,320,91,'#127074',0,K)
 for(let i=0;i<6;i++)line('#4c9a91',2,-158,62+i*12,156,62+i*12)
 box(-174,36,348,21,'#bc7340',2,K)
 for(let k=0;k<4;k++){box(18+k*26,-2,23,36,'#f7bc6c',5,K);box(17+k*26,-7,25,8,R,2,K)}
 o(-94,11,31,23,'#cdd8d9',K);arc(K,5,-121,8,-114,-58,-75,1);line('#aaaabd',11,-116,13,-144,-14)
 })
 function vendor(x,y){
 L(x,y,1.01,.027*sin(4*t),()=>{
 for(let d of [-1,1]){line(K,26,d*14,106,d*19,218);line('#c6a074',23,d*14,106,d*19,218);box(d*21-16,217,42,15,'#523c33',6,K)}
 box(-37,3,74,114,'#a1423c',11,K)
 for(let k=0;k<9;k++){line('#fff4d584',3,-34+8*k,9,-34+8*k,114);line('#fff4d584',3,-35,10+12*k,35,10+12*k)}
 line('#a1423c',25,27,24,45,63,66,34+sin(6*t)*16)
 line('#ac6441',14,49,60,83,23+sin(6*t)*16)
 box(-32,-60,68,74,'#c78552',24,K);o(-29,-22,8,12,'#cd855c',K)
 poly(K,null,-32,-20,-44,-58,-21,-85,32,-79,42,-56,-10,-56,-21,-21)
 for(let d of [-1,1]){o(8+d*16,-31,8,9,W,K);o(10+d*16,-31,4,6,K);line(K,4,8+d*22,-46,8+d*10,-42)}
 o(10,-12,18,5,K);mouth(10,-3,7,.4,v)
 })}
 vendor(87,436)
 let cash=[120,60,60,30,90,30,60][j]
 if(j===0||j===3){
 for(let i=0;i<12;i++){
 let move=i>=9&&j===3?ease(p*2):0,x=231+i%4*54+22*move,y=358+floor(i/4)*65+98*move-14*sin(cl(p*3-i*.13)*PI)
 L(x,y,.86,0,()=>{o(18,-1,14,12,W,K);box(-19,-19,42,43,move?Y:W,7,K);o(2,-17,20,6,'#944a2a',K)})
 }
 }
 let H=j===0||j===3?101:226
 L(265,104+H*.46+7*sin(t*2),1,-.026,()=>{
 box(-206,-H/2,412,H,'#fff9e5',9,'#35464b',2)
 for(let n=0;n<10;n++)o(-180+40*n,-H/2,5,5,K)
 text(['12 × ₹10','INGREDIENTS + GAS','SALES  −  COST','3 ON CREDIT','CASH IN TILL','CASH AFTER COST','PROFIT  vs  CASH'][j],0,29-H/2,21,K)
 if(H>110){
 line('#a59373',2,-186,-56,186,-56)
 text(['','Milk + tea + fuel','₹120 − ₹60','','₹120 − ₹30','₹90 − ₹60','₹60    /    ₹30'][j],0,-12,33,G)
 text(j===6?'₹30 still due':j===2&&p<.52?'?':'₹'+cash,0,58,j===6?28:52,R)
 }else text(j===0?'₹120':'₹30 DUE',0,18,34,G)
 })
 if([1,2,4,5,6].includes(j)){
 let n=j===1||j===2?6:j===6||j===4?9:3
 for(let i=0;i<n;i++)L(261+i%3*67,589-floor(i/3)*12-104*(1-ease(p*3-i*.14)),1,0,()=>{box(-27,0,54,12,'#da8837',5,K);o(0,0,27,8,Y,K);text('10',0,0,11,K)})
 }
}
function deposit(){
 base('#172455','#64738a');box(0,478,540,482,'#f5ecd4')
 for(let i=0;i<10;i++){line('#bbb3a1',1,i*61,478,i*61,889);line('#bbb3a1',1,0,478+i*53,540,478+i*53)}
 box(363,244,159,386,'#ab6a49',1,K,5)
 box(381,265,123,142,'#8f4f34',2,K);o(484,466,7,7,Y,K)
 box(25,221,263,142,W,6,K,4);text('CHAI  CORNER',157,252,28,K);text('CUP RETURN',157,294,25,R);text('₹5',157,332,38,G)
 box(305,222,43,73,Y,3,K);text('OPEN',326,258,13,K)
 for(let k=0;k<16;k++){
 let x=36*k,y=146+23*sin(k*.62)
 line(K,2,x,y,x+36,146+23*sin((k+1)*.62));halo(x,y,36,'#ffbb62cf');o(x,y+5,5,8,'#fff3c3')
 }
 function shop(x,y,size,kid){
 L(x,y,size,.035*sin(t*4),()=>{
 let col=kid?Y:'#d45743',skin=kid?'#d59461':'#aa6248'
 box(-64,39,128,123,col,32,K,4)
 if(!kid){box(-43,70,86,111,W,8,K);text('CHAI',0,100,19,R)}
 for(let d of [-1,1]){let h=d>0&&j%2===Number(kid)?38:129+10*sin(t*5);line(K,31,56*d,77,d*87,h);line(col,25,56*d,77,d*87,h);o(d*87,h,15,17,skin,K,3);o(73*d,0,14,15,skin,K)}
 box(-73,-85,146,152,skin,53,K,4)
 if(kid){poly(K,K,-73,-14,-86,-76,-67,-71,-69,-111,-27,-88,34,-111,72,-73,64,-30,40,-60,-24,-49,-60,-64)}
 else{box(-80,-96,160,43,'#1c8586',15,K,4);box(-86,-68,172,17,'#055460',6,K)}
 for(let d of [-1,1]){
 let z=max(.067,1-max(0,cos(3.2*t+x))**130)
 o(30*d,-9,15,19*z,W,K,3);o(30*d+(kid?-4:4),-7,6,10*z,K)
 line(K,6,d*17,-33,d*44,-37+7*sin(t*4))
 }
 if(!kid)for(let d of [-1,1])o(d*16,19,21,7,K)
 mouth(0,36,12,j===6?1:-.6,(j>=4)===kid?v:0)
 })}
 shop(139,486,1.08,false);if(j)shop(410,534,.808,true)
 box(-6,648,552,315,'#a37353',0,K,4);box(0,648,540,131,'#e0b480',1,K,4)
 function chai(x,y,s,a=0){L(x,y,s,a,()=>{
 poly('#fff9df',K,-28,-33,28,-33,19,29,-20,29)
 box(-30,-36,60,9,'#d6f7ef',4,K);o(0,0,16,16,'#14674e');text('B',0,0,22,W)
 })}
 if(j===1||j===2)for(let n=0;n<10;n++)for(let m=0;m<10;m++){
 let h=n*10+m
 if(j===2||p*135>=h)chai(211+m*16,645-15*n-25*(j===2?0:1-cl((135*p-h)/5)),.276)}
 if(j===2)for(let k=0;k<5;k++)L(73+k*9,650-k*7,1,-.32,()=>{box(-41,-24,82,48,'#97c383',3,K);text('100',0,0,18,K)})
 if(j===0||j===3||j===6)chai(266,606-j%2*98,j===3?3.39:1.43,j===3?PI*(1-ease(2*p)):.08*sin(t*4))
 if(j===4||j===5)L(264,273,1+.07*p,-.03,()=>{
 box(-173,-99,346,198,W,6,K,4);text('RETURN A CUP',0,-38,31,K);text('GET  ₹5',0,25,53,G)
 if(j===5)arc(R,6,-117,-9,0,7,119,-12)
 })
 if(j===6)for(let n=0;n<2;n++){box(42+236*n,348,209,47,n?G:R,8,K);text(n?'PARTNER':'PAY ₹500',147+236*n,369,24)}
}


return (ctx,time,b,progress,talk,seconds)=>{
 c=ctx;t=time;j=b;p=progress;v=talk;u=seconds
 let zoom=id===7?(j===3||j===4?.34:.09):id===4?(j===6?.24:.09):.068
 let z=1+zoom*ease(p)
 c.translate(270,512);c.scale(z,z);c.translate(-270,-512)
 ;({3:ticket,4:sports,7:orchard,5:lift,9:timeTravel,10:wedding,11:ledger,15:deposit})[id]()
}
}
