import {mark} from './brand.js'
import {sin,cos,cl,ease,PI,tau,mint,hot,gold,snow,blue,steel,iron,coal,rand} from './world.js'
const ink='#070c19',pearl='#f5f4ed',muted='#aabbd3',line='#324259'
let c,q,ep,t,h,u,mode
function rect(x,y,w,H,f,r=0,s=0,b=2){c.beginPath();c.roundRect(x,y,w,H,r);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=b;c.stroke()}}
function path(pts,f,b=4,dash=[]){c.beginPath();for(let [x,y] of pts)c.lineTo(x,y);c.setLineDash(dash);c.lineWidth=b;c.strokeStyle=f;c.stroke();c.setLineDash([])}
function text(str,x,y,size,color=pearl,max=900,font='Cond',align='center'){
 c.fillStyle=color;c.textAlign=align;c.textBaseline='middle';c.font=size+'px '+font;c.fillText(str,x,y,max)}
function sm(s,x,y,n=36,f=pearl,max=900,a='center'){text(s,x,y,n,f,max,'Sans',a)}
function left(s,x,y,n,f,w){text(s,x,y,n,f,w,'Cond','left')}
function ring(x,y,r,f,b=0,end=1){c.beginPath();c.arc(x,y,r,-PI/2,tau*end-PI/2);if(b){c.strokeStyle=f;c.lineWidth=b;c.stroke()}else{c.fillStyle=f;c.fill()}}
function at(x,y,rot,k,fn){c.save();c.translate(x,y);c.rotate(rot);c.scale(k,k);fn();c.restore()}
function glow(x,y,r,f){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,f);g.addColorStop(1,f.slice(0,7)+'00');rect(x-r,y-r,2*r,2*r,g)}
function tag(x,y,w,s,f=mint){rect(x-w/2,y-32,w,64,f,10);sm(s,x,y,32,ink,w-35)}
function tick(x,y,f=mint,k=1){path([[x-22*k,y],[x-5*k,y+17*k],[x+25*k,y-20*k]],f,k*8)}
function barcode(y,x=541,w=448){
 for(let i=0;i<73;i++)rect(x-w/2+i*w/73,y,w/73*(rand(66+i)>.5?.95:.43),88,ink)
}
function plate(s,n=112,f=pearl,y=365){
 c.save();c.shadowBlur=22;c.shadowColor='#020719a8';text(s,521,y+24*(1-ease(h*4.5)),n,f,886);c.restore()
}
function studio(){
 rect(0,0,1080,1920,ink)
 glow(500+180*sin(t*.62),670,943,ep===2?'#194362a1':'#143c53bb')
 for(let i=-2;i<22;i++)path([[i*66+(t*12)%66,0],[i*66+(t*12)%66,1920]],'#c0f8ff0a',2)
 for(let j=0;j<34;j++)path([[0,j*66],[1080,j*66]],'#b1ffff0c',2)
}
function app(title,sub,body){
 studio()
 left(title,78,345,104,pearl,873)
 sm(sub,82,432,34,muted,850,'left')
 at(517,929,-.018*cos(h*1.3),.97+.03*ease(h*2),()=>{
 rect(-445,-403,892,850,'#01050e8a',52)
 rect(-447,-418,890,841,'#121f32',46,'#47647b',3)
 rect(-409,-373,53,53,mint,13)
 path([[-396,-350],[-385,-332],[-370,-361]],ink,7)
 sm('TARA   /   LIVE OPS',-328,-348,30,pearl,469,'left')
 ring(260,-347,8,mint);sm('LIVE',323,-346,27,mint)
 path([[-409,-290],[396,-290]],line,2)
 body()
 })
}
function row(y,l,val,f=pearl){
 sm(l,-370,y,38,muted,469,'left')
 text(val,366,y-4,54,f,322,'Cond','right')
}
function status(y,s,f=mint){rect(-380,y-55,760,110,f,18);text(s,0,y-4,59,ink,692)}
function nums(y,n,total,color=mint){
 for(let j=0;j<total;j++){
 let col=total===12?6:4,jj=j%col,w=746/col,x=-373+w*jj,Y=y+Math.floor(j/col)*114
 const on=j<n,f=on?color:line
 rect(x,Y,w-12,97,on?f:'#0b1422',12,on?0:'#506380')
 text(String(j+1).padStart(2,'0'),x+w/2-6,Y+44,49,on?ink:muted)
 }
}
function ui(){
 if(mode==='booking'||mode==='block'){
 let second=mode==='block',n=second?8:Math.round(8*ease((h-.11)/1.39)),blocked=second&&h>1.24
 app(second?'SURAT REQUEST':'LOCK THE DATE','SAT  18    /    SHOW NIGHT      •      LIGHTING',()=>{
 row(-211,'Ahmedabad',n+' BOOKED',mint)
 nums(-141,n,12)
 row(156,second?'Surat needs 8':'Available to rent',(12-n)+' FREE',gold)
 status(299,blocked?'4 SHORT  /  HOLD':second?'CHECKING  8  UNITS':'12  TOTAL    /    '+(12-n)+'  LEFT',blocked?hot:second?gold:mint)
 })
 if(blocked){glow(526,1226,479,'#ff524330')}
 }else if(mode==='rule'){
 let v=ease((h-.87)/.61)
 app('CHANGE THE RULE','RETURN POLICY    /    CUSTOM SOFTWARE',()=>{
 row(-203,'Close a return when…','',pearl)
 for(let j=0;j<2;j++){let y=-74+j*157,r=j?v:1-v
 rect(-380,y-66,760,130,'#091425',22,r>.5?mint:line)
 sm(j?'All units scanned':'Truck arrives',-350,y,42,r>.5?mint:muted,518,'left')
 rect(190,y-33,137,68,r>.5?mint:line,36);ring(225+69*r,y,26,pearl)}
 status(280,v<.92?'EDITING RULE':'RULE SAVED',v<.92?gold:mint)
 })
 }else if(mode==='scan'||mode==='closed'){
 let end=mode==='closed',n=end?(h>.44?8:7):Math.min(7,Math.floor(h*3.45))
 app(end?'CASE CLOSED?':'CHECK EACH LIGHT','WAREHOUSE    /    RETURN  018',()=>{
 row(-207,'Received',n+'  /  8',n===8?mint:gold)
 nums(-140,n,8)
 row(153,n===8?'All items returned':'Still out',n===8?'0 LEFT':(8-n)+' MISSING',n===8?mint:hot)
 status(299,n===8?'RETURN COMPLETE':n===7?'LX–08   /   STILL OUT':'SCANNING…',n===8?mint:gold)
 })
 }else if(mode==='locator'){
 app('LAST SCAN','ASSET HISTORY     /     LX–08',()=>{
 left('LX–08',-370,-186,94,gold)
 for(let j=0;j<2;j++){
 let y=-29+155*j
 if(!j)path([[-330,y],[-330,y+147]],line,5)
 ring(-330,y,14,j?gold:mint)
 sm(j?'Backstage':'Warehouse',-284,y,44,pearl,450,'left')
 sm(j?'22:14':'16:08',344,y,35,muted,148,'right')
 }
 status(293,h<1?'CHECKING HISTORY':'CHECK BACKSTAGE',gold)
 })
 }else if(mode==='route'){
 studio()
 let pts=[[225,1120],[323,978],[189,831],[419,639],[547,750],[718,563],[843,661]]
 for(let j=0;j<27;j++){
 let x=-200+rand(j)*1440,y=411+rand(j+232)*850
 path([[x,y],[x+550,y+501]],'#244055',6);path([[x,y],[x+480,y-502]],'#244055',6)}
 plate('20 MIN TO SHOW',107,pearl,370);path(pts,'#4c647b',15)
 c.save();c.lineDashOffset=-h*265;path(pts,gold,12,[53,24]);c.restore()
 for(let i of [0,6]){let [x,y]=pts[i];ring(x,y,22,pearl);ring(x,y,22+(h*65)%66,gold,3);tag(x+(i?-74:15),y-86,241,i?'STORE':'GATE 3')}
 rect(248,820,594,178,ink,26,hot,4);text('40 MIN AWAY',545,902,96,hot,535)
 }else{
 let send=mode==='send',done=send&&h>1.35
 app(send?'TRANSFER GEAR':'STAGE B IS FREE','SITE    /    LIVE CONCERT     •     CREW 02',()=>{
 row(-202,'From','STAGE B',pearl)
 row(-99,'To','GATE 3',gold)
 for(let i=0;i<2;i++){let x=-377+384*i
 let on=send&&h>.23+.62*i
 rect(x,3,361,167,'#081322',22,on?mint:line)
 text('LX–0'+(7+i),x+150,83,61,on?mint:pearl,219)
 if(on)tick(x+298,87)
 else ring(x+298,87,16,muted,4)}
 status(301,done?'GATE 3   /   ASSIGNED':send?'SCAN TO TRANSFER':h>.87?'2 LIGHTS RELEASED':'RELEASE LIGHTS',done||!send&&h>.87?mint:gold)
 })
 }
}
function paper(){
 studio()
 if(mode==='diaries'){
 plate('TWO DIARIES',111,pearl,346)
 for(let j=0;j<2;j++){
 let y=638+411*j,off=1-ease((h-j*.49)/.54)
 at(525+(j?1:-1)*1180*off,y,j?.057:-.07,1,()=>{
 rect(-402,-171,813,368,'#152039',23);rect(-412,-186,806,357,'#efe6ce',21)
 for(let k=-4;k<5;k++){ring(k*79,-144,11,ink);rect(k*79-5,-204,11,63,steel,5)}
 left(j?'SURAT':'AHMEDABAD',-349,-51,72,ink)
 sm('SAT 18    /    8 LIGHTS',-345,64,42,'#445365',548,'left')
 if(h>1.81+j*.53)at(225,20,-.19,1+.15*(1-ease((h-1.81-j*.53)*6)),()=>{
 rect(-127,-56,254,112,0,8,'#bc3629',7);text('BOOKED',0,-6,60,'#bc3629')})
 })
 }
 if(h>2.76)tag(532,1318,555,'16 BOOKED  /  12 OWNED',hot)
 }else{
 plate('ONE TICK.',116,gold,349)
 at(535,904,-.096+.059*u,1,()=>{
 rect(-391,-378,782,774,'#aa6841',30)
 rect(-354,-337,708,697,'#ece6d5',12)
 rect(-136,-406,272,104,steel,17);rect(-84,-370,168,34,iron,7)
 left('RETURN LOG',-293,-202,86,ink)
 for(let j=0;j<3;j++)path([[-290,-108+j*140],[288,-108+j*140]],'#66778b',3)
 sm('Truck 02',-286,-36,54,ink,361,'left')
 rect(181,-77,79,79,0,7,ink,6)
 if(h>.59)tick(230,-49,'#057454',2.22)
 sm('Full load',-286,104,52,ink,365,'left')
 if(h>1.07)text('8  /  8',217,109,76,'#a93324')
 barcode(216,0,535)
 })
 }
}
function brand(){
 studio()
 let warm=ep===2?gold:mint
 for(let j=0;j<15;j++){
 let x=539+(j-7)*88,y=1040+38*sin(t*3+j*.3)
 let g=c.createLinearGradient(x,500,x,1560);g.addColorStop(0,'#3bddff00');g.addColorStop(1,warm+'4f')
 path([[x-300+168*sin(.94*t+j/3),411],[x+210,1700]],g,51)}
 glow(523,941,570,warm+'28')
 mark(c,527,654,808+26*ease(h*2.3))
 sm('CUSTOM SOFTWARE',532,892,55,warm,844)
 let reveal=ease(h*2.74)
 at(521,1111+108*(1-reveal),0,.94+.06*reveal,()=>{rect(-342,-76,684,152,warm,24);text('DM  “BUILD”',0,-8,96,ink)})
 sm('@web_wizard.in',520,1303,46,pearl)
}
function insert(){
 switch(mode){
 case 'cities':plate('ONE NIGHT.',132,pearl,364);plate('TWO CITIES.',135,gold,496);break
 case 'dup':plate('ONE LIGHT.',130,pearl,359);if(h>.91)tag(522,1291,659,'BOOKED TWICE',hot);break
 case 'tara':tag(325,1336,467,'TARA    /    OWNER',gold);break
 case 'twelve':plate('12 LIGHTS',132,gold);break
 case 'amd':case 'surat':plate(mode==='amd'?'AHMEDABAD':'SURAT',117,pearl);tag(520,1265,533,mode==='amd'?'8 LIGHTS':'8 MORE LIGHTS',mode==='amd'?mint:hot);break
 case 'rent':plate('4 SHORT',144,hot);break
 case 'profit':plate(h<1.03?'SHOW SAVED.':'PROFIT GONE.',125,h<1.03?mint:hot);break
 case 'build':rect(223,1088,580,163,ink,22,'#486278',2);mark(c,513,1170,481);text('CUSTOM SOFTWARE',514,1321,88,pearl,882);break
 case 'resolved':tag(510,1255,628,'DOUBLE BOOKING STOPPED',mint);break
 case 'returned':plate('RETURNED?',125,gold);break
 case 'gap':plate('WHERE IS 08?',118,pearl);break
 case 'truck':tag(516,1271,536,'TRUCK 02   /   ARRIVED',gold);break
 case 'wrong':plate('ALL 8 BACK?',120,gold);tag(510,1270,620,'NO ITEM CHECK',hot);break
 case 'barcode':
 rect(270,788,493,197,pearl,12);barcode(812,515,422);sm('LX–08',516,942,36,ink)
 let y=788+193*(.5+.5*sin(t*6.8))
 rect(221,y,595,6,hot);glow(519,y,198,'#ff6f4954');plate('ONE CODE EACH',96);break
 case 'found':plate(h<1.25?'BACKSTAGE':'WRONG CASE.',104,pearl);if(h>2.3)tag(520,1200,459,'LX–08 FOUND',mint);break
 case 'open':plate('7 OF 8',139,pearl);tag(507,1235,434,'RETURN OPEN',gold);break
 case 'clock':plate('SHOW IN',76,gold,300);plate('19 : '+String(59-Math.floor(t)).padStart(2,'0'),189,pearl,450);break
 case 'aisle':tag(519,1218,527,'NEW ENTRY   /   GATE 3',gold);break
 case 'plus':plate('+2 LIGHTS',142,gold);break
 case 'store':plate('4 IN STORE',118,pearl);break
 case 'vacant':plate('STAGE B',123,pearl);tag(517,1240,426,'SHOW ENDED',mint);break
 case 'blackout':rect(0,0,1080,1920,'rgba(2,4,15,'+(.19+.68*ease(h*1.5))+')');sm('G A T E   0 3',530,396,39,gold);break
 case 'show':glow(530,970,1166,'#ffc960'+Math.round(190*(1-ease(h*2.3))).toString(16).padStart(2,'0'));break
 }
}
export function screen(ctx,data){
 c=ctx;q=data;({ep,t,h,u,mode}=q);c.lineJoin=c.lineCap='round'
 if(q.id==='ui')ui()
 else if(q.id==='paper')paper()
 else if(q.id==='end')brand()
 else insert()
 if(mode==='show'||(ep===3&&t>=32.94&&t<34.48)){
 for(let i=0;i<116;i++){
  let r=rand(i)*65,a=rand(i+104)*6.28,age=t-30.19
  let y=944+(-1040+510*rand(i+891))*age+352*age*age
  let x=540+age*654*sin(a)
  if(y>-48&&y<1900)at(x,y,a+age*5,.55+.46*cos(6*age+a),()=>rect(-9,-18,18,36,i%3?gold:mint))
 }
}
if(q.id!=='end'){
 rect(66,135,94,49,mint,6);sm('0'+ep+' / 3',113,159,24,ink,82)
 sm(q.name,184,160,29,pearl,491,'left')
 c.save();c.shadowColor=ink;c.shadowBlur=10;mark(c,831,157,248);c.restore()
 path([[69,208],[954,208]],'#ffffff32',3);path([[69,208],[69+885*t/(ep+37),208]],mint,4)
 }
 let [start,str]=q.words
 if(str){
 let k=ease((t-start+.12)*6)
 c.font='59px Sans'
 let w=Math.min(912,c.measureText(str).width+83)
 at(520,1491+10*(1-k),0,1,()=>{
 rect(-w/2,-58,w,116,'#050b18ed',20)
 sm(str,0,-2,59,pearl,w-60)
 rect(-w/2+32,51,(w-64)*Math.min(1,(t-start+.16)*2),4,mint,2)
 })
 }
 if(h<.13&&q.idx>0){c.globalAlpha=.32*(1-ease(h/.13));rect(0,0,1080,1920,mode==='blackout'?ink:'#98cfdf');c.globalAlpha=1}
}

