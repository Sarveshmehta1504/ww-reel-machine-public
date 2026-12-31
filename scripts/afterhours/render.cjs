/* Hand-drawn procedural cartoon, 540 design units, rendered at 2x. */
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas'),fs=require('fs'),path=require('path'),{spawn}=require('child_process'),{once}=require('events')
const root=path.resolve(__dirname,'../../runs/afterhours')
for(let w of ['Black','Bold','Medium'])GlobalFonts.registerFromPath(path.join(require('os').homedir(),'Library/Fonts/Inter-'+w+'.otf'),w+'Face')
const paper=createCanvas(1080,1920),bg=createCanvas(1080,1920)
let c=paper.getContext('2d'),t,id,beat,p,voice,accent,night,place,sky,wall,bottom
const {sin,cos,PI,abs,min,max}=Math,cl=x=>min(1,max(0,x)),ink='#20182d',iv='#fff5d9',red='#ef4c3a',gold='#ffd251',mint='#73ebca',blue='#3e86f5',leaf='#057970'
function layer(x,y,sc,ang,draw){c.save();c.translate(x,y);c.scale(sc,sc);c.rotate(ang);draw();c.restore()}
function finish(f,b,w=3.6){if(f){c.fillStyle=f;c.fill()}if(b){c.strokeStyle=b;c.lineWidth=w;c.stroke()}}
function rect(x,y,w,h,f,r=0,b=null,z){c.beginPath();c.roundRect(x,y,w,h,r);finish(f,b,z)}
function oval(x,y,a,b,f,s,z){c.beginPath();c.ellipse(x,y,a,b,0,0,2*PI);finish(f,s,z)}
function poly(f,b,...q){c.beginPath();c.moveTo(q[0],q[1]);for(let i=2;i<q.length;i+=2)c.lineTo(q[i],q[i+1]);c.closePath();finish(f,b)}
function line(b,w,...q){c.beginPath();c.moveTo(q[0],q[1]);for(let i=2;i<q.length;i+=2)c.lineTo(q[i],q[i+1]);finish(null,b,w)}
function curve(b,w,...q){c.beginPath();c.moveTo(q[0],q[1]);c.quadraticCurveTo(...q.slice(2));finish(null,b,w)}
function type(s,x,y,size,f=iv,w=480,font='Black'){c.font=size+'px '+font+'Face, sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillStyle=f;c.fillText(s,x,y,w)}
function grad(y,h,...stops){let g=c.createLinearGradient(0,y,0,y+h);stops.forEach((s,i)=>g.addColorStop(i/(stops.length-1),s));return g}
function shine(x,y,n,col=iv){poly(col,null,x,y-n,x+n*.22,y-3,x+n*.74,y,x+n*.22,y+3,x,y+n,x-n*.22,y+3,x-n*.74,y,x-n*.22,y-3)}
function scene(){
 c=bg.getContext('2d');c.setTransform(2,0,0,2,0,0);c.lineCap=c.lineJoin='round'
 let [a,b,l,d,e]=[
 ['kitchen','263462','fa9b67','376589','ffd353'],['office','232046','fd9767','564686','9affcd'],
 ['bus','130e37','dc5766','154569','ffc46c'],['track','228ccb','fff0b1','d4593e','ffdf3b'],
 ['lift','101025','136489','23374e','ff7056'],['kitchen','235771','ffea9c','409797','ffdd55'],
 ['orchard','68c7d8','fff5b3','189887','ffe968'],['office','366a93','ffce94','9d452e','ffd761'],
 ['school','ca6274','ffda80','625493','ffe391'],['wedding','6c1843','ffa751','8a3554','ffe78e'],
 ['cafe','de6334','ffe6ad','146659','ffd240'],['office','221639','8846b8','2c2546','7dffca'],
 ['snow','0d1332','3993ae','394671','7ff5ec'],['cafe','ff8f77','ffda97','218286','ffee93'],
 ['chai','198faa','ffdb81','b33732','ffe755']][id-1]
 place=a;sky='#'+b;wall='#'+l;bottom='#'+d;accent='#'+e;night=[2,3,5,12,13].includes(id)
 rect(0,0,540,960,grad(0,590,sky,wall))
 oval(403,216,70,70,night?'#cfe8ec':'#ffe6ac')
 if(night)for(let i=1;i<39;i++)shine((i*139)%540,40+(i*i*19)%260,i%4+1)
 for(let i=-1;i<12;i++){
  let x=i*49,y=246+(i*173)%108
  rect(x,y,52,430,night?'#192344':'#97536375');rect(x+7,y-9,15,12,night?'#192344':'#97536375')
  for(let j=0;j<18;j++)rect(x+7+(j%3)*13,y+10+Math.floor(j/3)*21,7,12,(j*i)%5?'#19173250':'#ffe095a0')
 }
 rect(0,568,540,400,bottom)
 if(['orchard','school','track','snow'].includes(a)){
  if(a==='snow')for(let j=0;j<3;j++)for(let i=0;i<5;i++){
   let x=i*194-88-j*20,y=200+j*115+sin(i*4)*78
   poly(['#a8c9e6','#6482a3','#345177'][j],null,x-330,640,x,y,x+360,640)
   poly('#e9ffff',null,x,y,x-66,y+98,x-18,y+74,x+26,y+104,x+19,y+65,x+92,y+116)
  }
  if(a==='track'){
   rect(0,285,540,240,'#243052')
   for(let j=0;j<9;j++)for(let i=0;i<37;i++)oval(i*16+j%2*8,300+j*22,6,8,[iv,red,gold,blue,'#536992'][(i*j+i+j)%5])
   rect(0,483,540,100,'#6eac5b');for(let i=-4;i<=4;i++)line(iv,4,270+i*56,580,270+i*240,960)
   for(let i=0;i<18;i++)for(let j=0;j<2;j++)rect(i*30,230+j*30,30,30,(i+j)%2?iv:ink)
  }else{
   poly(a==='snow'?'#b2d0ef':'#a5c96e',null,0,508,540,454,540,960,0,960)
   for(let x of [14,518,421,81]){
    line('#653937',23,x,590,x-5,300,x+62,220)
    for(let j=0;j<14;j++)oval(x+cos(j*2)*70,235+sin(j*1.8)*65,52,60,[leaf,'#125960','#51aa64'][j%3])
    if(a==='orchard')for(let i=0;i<8;i++)oval(x-105+i*31,278+sin(i)*51,10,14,gold,ink,2)
   }
   if(a==='school'){rect(80,213,380,355,'#bb5452',0,ink);rect(109,271,322,298,'#522c49');for(let i=0;i<16;i++)rect(116+20*i,270,6,300,ink);type('GALI NO. 9  •  SCHOOL',270,245,23,iv)}
  }
 }else if(a==='lift'){
  rect(58,138,424,608,ink,16);for(let x of [72,272])rect(x,153,196,580,grad(120,620,'#516881','#213049','#607894'),5)
  rect(203,100,134,70,ink,8);type('▼  02',270,138,30,accent)
  for(let j=0;j<5;j++)oval(502,340+j*32,10,10,j===4?red:gold,ink)
 }else{
  for(let x of [0,180,360,540])rect(x-8,0,16,606,ink)
  rect(0,445,540,340,bottom,0,ink)
  if(a==='bus'){
   rect(0,0,540,150,bottom);line(gold,10,0,164,540,164)
   for(let x of [56,196,336,476]){line(ink,7,x,164,x,214);oval(x,232,20,22,null,gold,7);rect(x-80,470,157,267,'#832e48',26,ink)}
  } else if(a==='office'||a==='kitchen'){
   for(let x of [6,374]){
    rect(x,300,160,361,night?'#382739':'#79544d',5,ink)
    for(let j=0;j<3;j++){
     for(let i=0;i<6;i++){let y=395+j*111;rect(x+10+i*23,y-37-i%3*10,19,37+i%3*10,[mint,red,iv,gold][(i+j)%4],4,ink,2);rect(x+12+i*23,y-24,15,7,iv)}
     rect(x,yFix(j),160,10,'#dda472',1,ink)
    }
   }
   function yFix(j){return 396+j*111}
   if(a==='kitchen'){rect(318,232,196,460,'#acdadb',24,ink);line(ink,6,321,366,512,366);line(iv,10,343,392,343,474);rect(404,270,70,62,iv,4);oval(436,272,8,8,red)}
   else{rect(186,313,170,133,ink,12);rect(195,322,152,108,'#345383',6);for(let i=0;i<6;i++)rect(204,331+i*13,40+i%3*26,4,i%2?mint:gold)}
  }else{
   for(let j=0;j<12;j++){rect(45*j,0,45,186,j%2?iv:red,12);oval(45*j+22.5,179,22.5,27,j%2?iv:red)}
   rect(90,225,360,64,bottom,9,ink);type(({chai:'CHAI  •  ₹10',cafe:'CAFÉ NINE',wedding:'MIRA  ×  RAJ'})[a],270,259,29,iv,318)
   for(let i=0;i<16;i++)rect(6+i*35,495,24,53,[gold,red,iv][i%3],6,ink)
  }
  if(a!=='bus')for(let x of [67,473]){line(ink,4,x,0,x,153);oval(x,160,17,23,'#ffebac');poly(ink,null,x-43,156,x-16,121,x+16,121,x+43,156)}
 }
 rect(0,0,540,960,grad(0,870,'#150e3688','#32143610','#24143149','#170e26'))
 c=paper.getContext('2d')
}
function actor(x,y,size,k,dir,talk,gesture,walk=0){
 let skin=['#d37a4e','#ffb17c','#ae5b42','#ed996b','#fba57a'][k%5],shirt=[red,blue,'#1aaf9c','#ffb52c','#af6bea','#fe677b'][k%6]
 let girl=[4,10].includes(id)||k%6===5, hair=k%7===0?'#49313a':'#241b30',ang=sin(t*2.7+k)*.032+(talk?.06*sin(t*9)*voice:0),m=talk?voice:0
 layer(x,y+sin(3*t+k)*3-walk*abs(sin(t*10))*9,size,ang*.3,()=>{
  c.scale(dir,1)
  for(let s of [-1,1]){
   let nx=32*s+s*walk*sin(t*10)*62
   line(ink,46,29*s,191,34*s+walk*cos(t*10)*22,257,nx,309)
   rect(nx-20,293,60,34,iv,12,ink);line(red,6,nx-13,309,nx+12,310)
  }
  if(girl)oval(-35,-1,98,135,hair,ink)
  rect(-79,56,158,158,shirt,46,ink,5)
  poly('#20163233',null,-75,102,-30,188,69,202,-66,202)
  rect(-26,32,60,65,skin,24,ink)
  curve(ink,5,-36,74,0,139,44,79)
  if(id===4){rect(-44,113,92,60,iv,6,ink);type(k%2?'11':'08',2,146,42,ink)}
  else{line(iv,4,40,127,58,127);line(iv,4,40,133,51,133)}
  for(let s of [-1,1]){
   let up=s===1&&gesture,el=s*98,ey=149+sin(t*4+s)*6
   let end=up?136:s*67+walk*s*65*cos(t*10),fy=up?78+sin(t*6)*13:181+cos(t*5)*5
   for(let [w,col] of [[43,ink],[34,skin]])line(col,w,el,ey,end,fy)
   line(ink,53,s*57,97,el,ey-8);line(shirt,44,s*57,97,el,ey-8)
   if(up){line(ink,20,end+4,fy,end+8,fy-39);line(skin,12,end+4,fy,end+8,fy-39)}
   oval(end,fy,21,19,skin,ink);oval(end+8,fy-10,10,7,skin)
  }
  layer(0,-22+sin(t*5)*m*5,1,ang,()=>{
   if(girl){oval(-89,-72,42,47,hair,ink);oval(-82,-99,21,11,'#ffffff21')}
   rect(-95,-114,200,204,skin,78,ink,5)
   oval(-88,12,25,29,skin,ink);curve('#994636',5,-98,14,-94,3,-83,13)
   if(girl)oval(-91,43,10,14,gold,ink)
   if(k%4===0&&!girl){
    rect(-97,-104,199,67,ink,24);rect(-103,-92,223,42,red,23,ink)
    line(iv,5,-72,-76,-26,-76)
   }else{
    oval(-65,-68,42,75,hair,ink)
    for(let j=0;j<5;j++)oval(-57+33*j,-96+sin(j*1.5+k)*10,48,32+j%3*6,hair)
    curve('#ffffff24',8,-76,-105,-51,-128,-25,-119)
    if(girl)oval(-77,-27,18,60,hair)
   }
   oval(-36,33,20,9,'#e6444560');oval(83,31,14,8,'#e6444560')
   let blink=sin(t*2.87+k)>.994
   for(let j of [-1,1]){
    let xx=20+j*42, yy=-7+j*2
    if(blink)line(ink,5,xx-22,yy,xx+20,yy)
    else{
     oval(xx,yy,29,32,iv,ink,3)
     let px=xx+8+sin(2.1*t)*4
     oval(px,yy+2,13,19,ink);oval(px-4,yy-6,4.6,6,'white')
     if(girl)line(ink,4,xx+j*22,yy-22,xx+j*30,yy-28)
    }
    curve(ink,7,xx-21,-45-j*(beat%2?6:-5),xx,-54-11*m,xx+18,-46+j*(beat%2?7:-3))
    if(k%3===1)oval(xx,yy,37,40,'#68ccff15',ink,6)
   }
   if(k%3===1){line(ink,6,14,-8,26,-8);line(ink,5,-59,-9,-92,-3)}
   curve('#8e4238',4,26,11,48,22,25,25)
   if(k%4===2&&!girl){oval(14,36,19,6,ink);oval(44,36,17,6,ink)}
   if(m>.11){oval(27,54,13+m*13,6+15*m,ink);oval(26,58+m*9,9+m*5,3+m*4,'#f27679')}
   else curve(ink,5,7,52,29,night||beat===0?40:73,51,50)
   if(id===8&&k%2===0)rect(-21,-141,81,18,iv,9,ink)
  })
 })
}
function prop(name,x,y,sc,ang){
 layer(x,y,sc,ang,()=>{
 let R=(x,y,w,h,f,r=8)=>rect(x,y,w,h,f,r,ink,4),O=(x,y,a,b,f)=>oval(x,y,a,b,f,ink,4)
 switch(name){
 case 'milk':R(-32,-53,64,122,iv,17);R(-23,-70,46,23,blue);R(-32,-16,64,55,blue,2);type('MILK',0,13,18,iv,58);break
 case 'lock':oval(0,-23,32,44,null,ink,21);oval(0,-23,32,44,null,iv,12);R(-54,-13,108,79,gold,15);oval(0,17,12,12,ink);line(ink,11,0,17,0,43);break
 case 'key':line(ink,27,-24,0,65,0);line(gold,19,-24,0,64,0);for(let i of [33,57])line(gold,14,i,3,i,20);O(-37,0,34,34,gold);O(-37,0,14,14,ink);break
 case 'cup':O(42,0,28,24,iv);O(42,0,16,13,ink);R(-47,-36,95,89,iv,26);oval(0,-31,47,14,'#753221',ink);type(id===15?'B':'9',0,15,34,red);for(let j=-1;j<2;j++)curve('#fff7daab',5,j*21,-55,j*21+12*sin(t*5),-73,j*21,-87);break
 case 'bot':line(ink,7,0,-35,0,-66);O(0,-68,9,9,red);R(-70,-42,140,101,iv,35);R(-57,-26,114,63,ink,26);for(let i of [-1,1])oval(26*i,2,8,14+4*sin(t*7),mint);break
 case 'phone':R(-41,-77,82,154,ink,16);rect(-35,-69,70,137,leaf,10);oval(0,-16,21,21,iv);oval(0,-19,9,10,blue);type('CALL',0,23,18);oval(0,49,11,11,red);break
 case 'file':case 'ticket':case 'mail':case 'photo':
 R(-65,-47,130,96,iv,5)
 if(name==='mail'){line(ink,4,-60,-40,0,6,60,-40);O(0,5,14,14,red)}
 else if(name==='photo'){rect(-55,-37,110,70,blue);for(let i of [-1,1]){oval(24*i,-11,17,18,gold);rect(24*i-20,7,40,25,red,12)}}
 else{type(name==='ticket'?'BUS 09':id===6?'ORDERS':id===15?'₹5 / CUP':'RECORD',0,-23,20,ink,115);for(let i=0;i<3;i++)line(ink,4,-47,14*i,44-i*13,14*i)}
 break
 case 'bus':R(-87,-49,174,93,gold,16);for(let i=0;i<4;i++)R(-77+i*40,-36,34,38,blue,5);for(let i of [-1,1])O(49*i,44,18,18,ink);line(red,9,-80,20,82,20);break
 case 'shoe':R(-68,-23,74,61,red,22);R(-66,6,138,45,red,17);R(-70,35,145,18,iv);for(let j=0;j<3;j++)line(iv,5,-24+j*14,4,-33+j*14,18);break
 case 'gate':case 'flag':for(let i of [-1,1])line(ink,7,70*i,-55,70*i,66);R(-75,-45,150,56,red,2);type(name==='flag'?'FINISH':id===10?'CLOSED':'SCHOOL',0,-15,27);break
 case 'lift':case 'mirror':R(-55,-79,110,158,name==='lift'?ink:gold);R(-45,-68,90,136,'#73aeca',3);if(name==='lift'){line(ink,4,0,-65,0,65);R(-32,-53,64,29,ink);type('−1',0,-38,23,red)}else{line(iv,8,-36,26,20,-53);line(iv,5,-19,42,37,-37)}break
 case 'seed':case 'mango':O(0,11,43,55,gold);O(25,-41,31,13,leaf);oval(-14,-4,9,16,iv);break
 case 'tree':line('#814839',17,0,65,0,-23);O(0,-19,58,54,leaf);for(let i=-1;i<2;i++)O(i*35,8-35*(i%2),12,16,gold);break
 case 'clock':O(0,0,60,60,iv);line(ink,7,-32,0,0,0,0,-43);line(red,4,0,0,45*sin(t*3),-45*cos(t*3));break
 case 'bike':for(let i of [-1,1])O(i*51,20,33,33,null);line(red,7,-51,20,-20,-23,0,20,41,-21,-20,-23,-28,-43);line(ink,6,51,20,37,-49,20,-49);break
 case 'ring':oval(0,14,44,44,null,ink,19);oval(0,14,44,44,null,gold,12);poly(mint,ink,-32,-50,-19,-65,20,-65,32,-50,0,-22);shine(19,-61,21);break
 case 'light':poly('#fff2a777',null,12,-31,211,-102,211,100,12,31);R(-76,-16,100,32,gold);R(0,-35,40,70,red);oval(37,0,11,31,iv);break
 case 'box':R(-51,-63,102,72,red,19);R(-53,-6,106,47,red,14);rect(-42,-12,84,19,ink,10);break
 case 'buds':for(let i of [-1,1]){R(i*31-10,-16,20,69,iv);O(i*31,-22,26,26,iv);oval(i*34,-24,10,14,ink)}break
 default:R(-83,-39,166,78,accent,14);type(name,0,3,39,ink,146)
 }
 })
}
function draw(E,f){
 t=f/24;beat=E.times.findLastIndex(a=>a<=t)
 let q=t-E.times[beat],len=(E.times[beat+1]||E.d)-E.times[beat]
 p=cl(q/len);voice=cl((E.env[f]||0)*7)
 let [,cap,item]=E.lines[beat],pop=1-Math.exp(-q*13)*cos(17*q),s=sin(t*3.4)
 c.setTransform(2,0,0,2,0,0);c.lineJoin=c.lineCap='round'
 let zoom=1.08+.08*p+.035*(1-pop)
 layer(270+sin(t*1.2)*12,435,zoom,0,()=>c.drawImage(bg,-270,-435,540,960))
 if(place==='snow'||place==='wedding')for(let i=0;i<67;i++)oval((i*331+20*sin(i+t))%540,(i*97+t*65)%960,i%4+1,i%4+1,iv+'b0')
 if(place==='lift')rect(0,0,540,960,'#ff0000'+Math.floor(20*(1+sin(t*6))).toString(16).padStart(2,'0'))
 let idx=id+1,k=(id===10?5:id===14?2:idx),l=(id===14?5:id===3?idx:idx+1)
 let pose=[0,1,2,3,1,2,0][beat]
 if(id%2===0&&beat>0&&beat<6)pose=[0,3,1,2,0,3,0][beat]
 if([3,5,13].includes(id)&&beat===0)pose=1
 if([6,11,12].includes(id)&&beat===0)pose=3
 let walk=[4,7,13].includes(id)?1:0
 if(pose===0){
  let kneel=id===14&&(beat===0||beat===6)
  actor(123-14*p,386+(kneel?86:0),1.05+.04*p,k,1,true,beat!==6,walk)
  actor(419+10*p,365+(id===4?54:0)+(kneel&&beat===6?95:0),id===4?.83:1.1,l,-1,false,beat===6,walk)
 }else if(pose===1||pose===2){
  let dir=pose===1?1:-1
  actor(270-dir*(64+p*18),416+12*p,1.53+.13*p,dir===1?k:l,dir,true,true,walk)
 }else{
  actor(76,390,.95,k,1,true,false);actor(463,382,.95,l,-1,false,false)
  rect(0,0,540,960,'#160e30a0')
  for(let j=0;j<22;j++)layer(265,417,1,PI*j/11+t*.05,()=>poly('#fff6d418',null,0,0,700,-48,700,48))
 }
 if(['chai','office','kitchen','cafe'].includes(place)){
  rect(-5,623,555,253,'#613b43',4,ink)
  rect(-5,610,555,47,'#d77e49',6,ink)
  line('#ffca86',6,0,616,540,616)
  for(let j=0;j<6;j++)line('#975141',3,105*j,648,95*j+82,615)
 }
 let xx=[270,385,145,265][pose],yy=[538,500,500,419][pose],scale=[1.05,1.28,1.28,2.12][pose]
 if(id===15&&beat===1)for(let row=0;row<4;row++)for(let col=0;col<5-row;col++)prop('cup',165+col*48+row*24,593-row*36-180*(1-cl(q*3-.35*row)),.4,0)
 if(id===13&&item==='light'&&beat===3)rect(0,0,540,960,'#fff6b5'+(sin(PI*10*p)>.68?'55':'00'))
 if(id===14&&beat===5){xx+=sin(t*6)*30;yy+=p*65}
 if(id===1&&beat===6){yy+=Math.min(1,p*2)**2*18;scale*=1.14}
 oval(xx,616,74*min(1,scale),12,'#1c11284d')
 prop(item,xx,yy+7*s+24*(1-pop),scale*(.88+.12*pop+.045*p),sin(t*2)*.08+(id===1&&beat===6?cl(p*2)*1.52:0))
 for(let i of [-1,1])shine(xx+i*(pose===3?171:93),yy-47+i*14,11+7*sin(7*t+i))
 if(beat===0||beat===6){
  let a=pose===1?82:pose===3?257:270,b=pose===3?206:233
  layer(a,b,1+.07*s,-.15,()=>{type(beat===0?'?!':'!',2,4,62,ink);type(beat===0?'?!':'!',0,0,62,accent)})
 }
 rect(0,600,540,360,grad(0,1,'#00000000','#00000000'))
 rect(0,608,540,352,grad(610,233,'#130c2400','#130c24ad','#130c24f5'))
 let words=cap.split(' '),rows=[''];c.font='32px BlackFace, sans-serif'
 for(let w of words){
  let v=(rows.at(-1)+' '+w).trim()
  if(c.measureText(v).width>408)rows.push(w);else rows[rows.length-1]=v
 }
 let n=0
 rows.forEach((r,j)=>{
  let y=712+(j-(rows.length-1)*.5)*42+7*(1-pop)
  let rw=c.measureText(r).width
  let x=255-rw/2
  for(let w of r.split(' ')){
   let z=c.measureText(w).width,hot=n===min(words.length-1,Math.floor(p*words.length))
   c.textAlign='left';c.strokeStyle='#20172d';c.lineWidth=7;c.strokeText(w,x,y)
   c.fillStyle=hot?accent:'#fffdf4';c.fillText(w,x,y);n++;x+=c.measureText(w+' ').width
  }
 })
 // A painted street sign doubles as a small series identifier.
 layer(119,117,1,-.04,()=>{rect(-79,-20,158,40,ink,7);rect(-79,-23,158,40,accent,7,ink,3);type('GALI 9    /    '+String(id).padStart(2,'0'),0,-2,18,ink,138)})
 for(let i=0;i<7;i++){rect(50+i*58,805,50,4,'#ffffff4a',2);if(i<=beat)rect(50+i*58,805,i<beat?50:50*p,4,accent,2)}
}
async function main(){
 for(let arg of process.argv.slice(2)){
 let dir=path.join(root,arg.padStart(2,'0')),E=JSON.parse(fs.readFileSync(path.join(dir,'edit.json')));id=E.i;scene()
 let preview=createCanvas(7*216,384)
 for(let j=0;j<7;j++){draw(E,Math.floor((E.times[j]+.53)*24));preview.getContext('2d').drawImage(paper,j*216,0,216,384)}
 fs.writeFileSync(path.join(dir,'shots.jpg'),preview.toBuffer('image/jpeg',92))
 if(process.env.STILLS)continue
 let ff=spawn('ffmpeg',['-y','-v','error','-threads','1','-f','image2pipe','-c:v','mjpeg','-framerate','12','-i','-','-i',path.join(dir,'mix.wav'),'-filter_threads','1','-r','24','-c:v',...(process.platform==='darwin'?['h264_videotoolbox','-b:v','7M','-profile:v','high']:['libx264','-threads','3','-preset','veryfast','-crf','17']),'-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',path.join(dir,'render.mp4')],{stdio:['pipe','ignore','inherit']})
 let end=once(ff,'close')
 for(let f=0;f<Math.round(E.d*24);f+=2){draw(E,f);if(!ff.stdin.write(paper.toBuffer('image/jpeg',94)))await once(ff.stdin,'drain')}
 ff.stdin.end();if((await end)[0])throw Error('encode failed')
 fs.renameSync(path.join(dir,'render.mp4'),path.join(dir,'final.mp4'));console.log('Rendered',id)
 }
}
main().catch(e=>{console.error(e);process.exit(1)})
