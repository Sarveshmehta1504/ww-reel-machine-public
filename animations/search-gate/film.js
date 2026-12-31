import {logoReady,logo,signature} from './branding.js'
import {studio} from './studio.js'
import bold from './bold.woff2'
import sans from './sans.woff2'
import office from './office.png'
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
let black='900 1px Arial',ab='Heavy',font='S'
function text(s,x,y,z,col='white',maxw=1750,face='S'){
 c.save();c.shadowColor='#11070685';c.shadowBlur=14;c.shadowOffsetY=4;txt(s,x,y,z,col,face,maxw);c.restore()
}
function hero(k,t,u,l){
 // Original plates. Recut around the phone reactions, timed to the reference.
 const j=t<1.37?0:t<4.64?1:t<8.31?2:t<13.55?3:t<18.79?4:t<23.49?5:t<28.67?6:t<34.08?7:t<35.13?4:t<38.45?8:-1
 if(j<0){box(0,0,W,H,'#000');logo(c,960,540,925+45*ease((t-38.45)*3));return}
 const a=photo.naturalWidth/3,b=photo.naturalHeight/3
 c.drawImage(photo,j%3*a+4,Math.floor(j/3)*b+4,a-8,b-8,0,0,W,H)
 // Window light from the passing traffic, plus a screen reflection during calls.
 let beamX=1020+1160*sin(.96*t+j),gl=c.createLinearGradient(beamX-430,0,beamX+510,286)
 gl.addColorStop(0,'#fff6df00');gl.addColorStop(.46,'#fff6df17');gl.addColorStop(1,'#fff6df00');box(0,0,W,H,gl)
 if(j===1||j===4||j===8){
  let energy=D.env[Math.floor(t*30)]||0
  let g=c.createRadialGradient(960,980,5,950,951,945)
  g.addColorStop(0,'rgba(175,218,255,'+(.046+.103*energy)+')');g.addColorStop(1,'#693f3100');box(0,0,W,H,g)
 }
 let shadow=c.createLinearGradient(0,710,0,H);shadow.addColorStop(0,'#00000000');shadow.addColorStop(1,'#0000008c')
 if(j===2){
  let g=ease((t-4.77)*2.6)
  c.save();c.transform(.984,.078,-.117,1,767,85);c.globalAlpha=g
  box(0,0,414,398,'#eeeeefe8',11);box(0,0,414,53,'#252729',10)
  txt('Launch    /    46 versions',210,25,23,paper,'S',375)
  for(let v=0;v<6;v++){let y=76+53*v,b=Math.floor((t-4.64)*3)%6===v
   box(6,y-19,402,47,b?'#2766e3':'#f8fafc',5);box(23,y-7,31,23,b?'#dceeff':'#64b2ff',4)
   txt(['Final.html','Final_v2.html','FINAL_NEW.html','FINAL_NEW_2.html','Final_last.html','Final_actual_last.html'][v],222,y+5,22,b?'white':'#222','S',312)
  }c.restore()
 }
 if(j===3){
  for(let n=0;n<8;n++){
   let p=cl((t-8.31-.47*n)*.47);if(!p||p===1)continue
   let x=174+(n*187)%605+66*sin(5*p+n),y=192+p*p*926
   c.save();c.translate(x,y);c.rotate(.37*sin(7*p+n));c.scale(1,cos(9*p+n));c.shadowColor='#37240077';c.shadowBlur=11;box(-49,-43,98,86,'#efde8f');box(-49,-43,98,17,'#e3cf78');c.restore()
  }
 }
 if(j===5){
  c.save()
  for(let n=0;n<95;n++){
   let x=((n*501+34*t*(1+n%4))%2580)-320,y=929+175*sin(51*n)+24*sin(n+1.3*t),z=90+86*(1+sin(17*n))
   let g=c.createRadialGradient(x,y,0,x,y,z);g.addColorStop(0,'#f9fbff6a');g.addColorStop(1,'#f9fbff00');box(x-z,y-z,2*z,2*z,g)
  }c.restore()
 }
 if(j===6){
  c.save();c.globalCompositeOperation='screen'
  c.transform(1,-.116,.045,1,0,156);c.globalAlpha=.64+.05*cos(t*7)
  txt('3:0'+Math.floor((t-23.49)*1.4)+'  AM',940,550,293,'#1b8a60','S',1650)
  c.restore()
 }
 if(j===7){
  box(0,0,W,H,'#110b0b37')
  let label=t<30.42?'Web Design':t<31.58?'Development':'Growth Marketing'
  text(label,960,817,144,'white',1690)
 }
 if(j===8){
  box(0,0,W,H,'#00000039')
  text(t<36.7?'one last':'change.',960,542,222,'white',1600)
 }
 box(0,710,W,370,shadow)
 if(t<4.64)text('Har brief mein ek “final”.',960,952,77)
 else if(j!==7&&j!==8){
  let words=l.c.split(' '),len=8,start=Math.floor(min(words.length-1,Math.floor(words.length*cl((t-l.speech)/(l.stop-l.speech))))/len)*len
  let line=words.slice(start,start+len).join(' ')
  if(t<l.stop+.35)text(line,960,956,58,'white',1610)
 }
}
window.init=async(d,w)=>{
 await logoReady()
 D=d;let wide=D.ep===3;W=wide?1920:1080;H=wide?1080:1920
 for(let [n,f] of [['B',bold],['S',sans]])document.fonts.add(await new FontFace(n,'url('+f+')').load())
 document.fonts.add(await new FontFace(ab,'local("Arial Black")').load())
 screen=document.createElement('canvas');screen.width=w;screen.height=Math.round(w*H/W);c=screen.getContext('2d',{alpha:false});c.scale(w/W,w/W)
 if(wide){photo=new Image;photo.src=office;await photo.decode()}else r=studio(w)
}
window.paint=f=>{
 const t=f/30,i=max(0,D.lines.findLastIndex(l=>l.start<=t)),l=D.lines[i],u=cl((t-l.start)/(l.end-l.start))
 c.save()
 if(D.ep===3)hero(l.k,t,u,l)
 else portrait(l,t,u,i,f)
 c.restore()
 return screen.toDataURL('image/jpeg',.941).split(',')[1]
}
function title(s,y=137){
 let m=s.split('|'),h=m.length*60+31
 c.save()
 box(41,y,998,h+10,'#120c20',32);box(49,y+7,982,h-8,'#fff5df',25)
 m.forEach((v,n)=>txt(v,540,y+45+60*n,50,n===1?'#972032':'#251621',ab,924))
 c.restore()
}
function capwords(l,t){
 let words=l.c.toUpperCase().split(' '),index=min(words.length-1,Math.floor(cl((t-l.speech)/(l.stop-l.speech))*words.length))
 let start=0,end=1
 c.font='68px Heavy'
 while(start<words.length){
 end=start+1
 while(end<words.length&&end-start<3&&c.measureText(words.slice(start,end+1).join(' ')).width<834)end++
 if(end>index)break
 start=end
 }
 let part=words.slice(start,end),widths=part.map(x=>c.measureText(x).width),total=widths.reduce((a,b)=>a+b)+24*(part.length-1)
 c.save()
 c.translate(540,1476);let f=min(1,896/total);c.scale(f,f)
 c.shadowColor='#21121f7a';c.shadowBlur=10;c.shadowOffsetY=8
 let x=-total/2
 part.forEach((v,j)=>{txt(v,x+widths[j]*.5,0,68,j===index-start?'#ffd427':'#fff',ab,1100,15);x+=widths[j]+24})
 c.restore()
}
const modeAt=(a,t)=>a.findLast(([x])=>t>=x)[1]
const partOne=[[0,'letter'],[4.38,'pen'],[7.53,'pen'],[8.42,'point'],[12.72,'boy'],[15.89,'solo'],[17.19,'street'],[22.9,'solo'],[26.21,'close'],[30.22,'pair'],[33.9,'boy'],[36.45,'close'],[39.8,'pair'],[43.51,'boy'],[46.37,'pair'],[50.86,'pair'],[54.2,'close'],[55.62,'shock'],[57.44,'split'],[64.48,'ask'],[69.48,'dark']]
const partTwo=[[0,'board'],[3.77,'wave'],[7.92,'close'],[9.31,'point'],[12.83,'dark'],[17.39,'gate'],[22.16,'blocked'],[26,'console'],[31.51,'inspect'],[36.37,'test'],[39.78,'error'],[44.3,'code'],[54.11,'blocked'],[59.9,'blocked'],[65.67,'solo'],[68.79,'pair'],[71.1,'steps'],[74.65,'crawl'],[80.08,'index'],[85.85,'rank'],[91.85,'fold'],[98.2,'pair'],[101.2,'fix'],[108.93,'success'],[111.19,'pair'],[114.57,'robot'],[120.13,'finish']]
function portrait(l,t,u,i,f){
 let ep=D.ep,mode=modeAt(ep===1?partOne:partTwo,t)
 const draw=(k)=>r(l,t,u,D.env[f]||0,i,ep,k)
 if(mode==='split'){
 fill('#4028ed','#7762e7')
 let image=draw('shock'),x=301+14*sin(t*2)
 box(x-7,83,492,651,'#fbeada',21)
 c.drawImage(image,0,image.height*.115,image.width,image.height*.744,x,90,478,636)
 txt('KAUN ROK RAHA HAI?',540,805,53,'white',ab,934,11)
 let back=draw('dark')
 box(83,879,914,633,'#fbeada',22)
 c.drawImage(back,0,back.height*.11,back.width,back.height*.527,92,889,896,614)
 }else if(['console','inspect','test','error','code','steps','crawl','index','rank','fix','success','finish'].includes(mode))explain(mode,l,t,u,draw)
 else{
 c.drawImage(draw(mode),0,0,W,H)
 if(i===0||ep===1&&t<6.98)title(ep===1?'SETHI JI NE GOOGLE KO|SHIKAYAT BHEJ DI!':'WEBSITE KA CHOWKIDAR|GOOGLE KO KYUN ROKA?')
 if(ep===1&&mode==='ask'){
  txt('AAP PEHLE KYA',540,228,70,'white',ab,928,14)
  txt('CHECK KAROGE?',540,324,77,gold,ab,955,14)
  txt('?',540+42*sin(4*t),516+24*sin(5*t),212,gold,ab,275,19)
 }
 if(ep===1&&mode==='dark'){
  txt('PART 2',540,201,115,gold,ab,924,17)
  txt('GATE PAR KAUN HAI?',540,335,63,'white',ab,949,12)
 }
 if(ep===2&&mode==='dark')title('500 PRODUCTS|GOOGLE KYUN LAUTA?')
 if(mode==='blocked')title('500 PRODUCTS ANDAR')
 if(mode==='robot')title('KYA GOOGLE AAPKE|PAGES PADH SAKTA HAI?')
 }
 if(mode!=='finish'){
 c.save()
 if(mode==='split')c.translate(0,133)
 if(mode==='index'||mode==='crawl'||mode==='steps')c.translate(0,110)
 if(['letter','pen','fold'].includes(mode))c.translate(0,106)
 capwords(l,t);c.restore()
 c.save()
 c.shadowColor='black';c.shadowBlur=12
 box(808,1721,187,62,'#0d0925ac',15);logo(c,902,1752,156);c.restore()
 }
}
function explain(mode,l,t,u,draw){
 if(mode==='finish'){
 c.drawImage(draw('robot'),0,0,W,H)
 c.save();box(0,0,W,H,'#180c20bc')
 logo(c,540,716,786)
 box(222,970,636,124,gold,62)
 txt('DM YOUR LINK',540,1030,57,ink,ab,543)
 c.restore()
 return
 }
 if(['steps','crawl','index','rank'].includes(mode)){
  fill('#342387','#8965ea')
  let p=cl((t-71.1)/20.75)
  const img=draw('free')
  let active=mode==='steps'?-1:mode==='crawl'?0:mode==='index'?1:2
  let labels=['CRAWLING','INDEXING','RANKING']
  let subs=['PAGE KO PADHNA','INDEX MEIN RAKHNA','RESULT KA ORDER']
  title(active<0?'SEARCH KE 3 STEPS':labels[active]+'|'+subs[active])
  let y=369
  if(active>0)y=369-619*(active-1+ease(u*2.45))
  for(let j=0;j<3;j++){
   let cy=y+619*j+(active>0?85*ease(u*3):0)
   if(cy<-350||cy>1860)continue
   if(cy<293&&cy<369-619*.18&&active===j+1&&u>.30)continue
   c.save();c.translate(0,cy)
   c.globalAlpha=active===j||active<0?1:.52
   box(93,0,894,574,'#170d44',25);box(109,16,862,539,'#f2b463',17)
   c.save();c.beginPath();c.roundRect(111,21,857,531,12);c.clip()
   if(!j)c.drawImage(img,0,img.height*.295,img.width,img.height*.384,93,0,894,574)
   else if(j===1){
    for(let n=0;n<4;n++){
     box(84,158*n+113,560,19,'#7b321f')
     for(let m=0;m<7;m++)box(137+69*m,158*n+29,49,85,[ink,red,green][(n+m)%3],6)
    }
    c.drawImage(img,img.width*.025,img.height*.292,img.width*.373,img.height*.461,564,63,414,525)
   }else{
    box(153,102,776,423,paper,23)
    for(let n=0;n<3;n++){
     box(182,126+125*n,71,71,n===0?'#3c9e64':'#cbc9d4',12)
     txt(''+(n+1),218,164+125*n,39,'white',ab)
     txt(['Furniture stores','Green sofas','Shop sofas'][n],554,164+125*n,54,ink,'S')
    }
   }
   c.restore()
   box(206,-2,668,99,'#a33b18',9);box(212,-10,656,94,'#fa692b',9)
   txt(labels[j],540,36,58,'white',ab)
   c.restore()
  }
  if(active===2){
   txt('SEARCH RESULTS',540,1215,57,'white',ab,856,9)
   box(284,1286,512*ease(u*2.5),8,gold,4)
  }
  title(active<0?'SEARCH KE 3 STEPS':labels[active]+'|'+subs[active])
  return
 }
 if(mode==='code'){
  fill('#08070b','#090810')
  const page=t<46.1?'sethi.example/robots.txt':'Disallow: /products/'
  let count=Math.floor(cl((t-(t<46.1?44.3:46.1))/(t<46.1?1.42:3.47))*page.length),d=page.slice(0,count)
  if(t>=46.1)txt('User-agent: *',540,685,83,'#e8f3e7','monospace',947)
  let lines=t>=46.1?[d.slice(0,9),d.slice(9)]:[d]
  lines.forEach((q,j)=>txt(q+(j===lines.length-1&&sin(11*t)>0?'|':''),540,878+j*156,t>=46.1?131:75,t>=46.1?'#ff4465':paper,'monospace',1003))
  if(t>50.44){box(117,1177,846*ease((t-50.44)*2),7,'#ff5d6b');txt('SOFA   /   TABLE   /   CHAIR',540,1266,48,paper,ab,933)}
  return
 }
 let ok=mode==='success',editor=mode==='fix'||ok,hadError=mode==='error'
 fill('#2821ad','#8560f2')
 c.save()
 c.translate(540+9*sin(t*1.4),988+18*sin(t))
 c.rotate(-.026+.024*sin(1.79*t));let z=.975+.046*sin(PI*u);c.scale(z,z)
 box(-448,-672,896,1364,'#241441',72);box(-439,-687,878,1352,'#110e1c',77)
 box(-411,-659,822,1295,editor?'#1d1d23':'#fffdf8',53)
 box(-111,-649,222,47,'#090713',25)
 box(-411,-559,822,140,'#13121b')
 txt(editor?'robots.txt':'Search Console',-63,-491,65,'white','S',596)
 for(let j=0;j<3;j++)box(286,-516+j*22,59,7,paper)
 if(!editor){
  box(-376,-377,752,117,'#f3f2f6',48)
  txt(mode==='console'?'Inspect a URL':'sethi.example/products/sofa',0,-319,43,'#363347','S',681)
  txt('URL inspection',0,-152,77,ink,'S',688)
  if(!hadError){
   box(-316,45,632,109,'#295bb2',16)
   txt('TEST LIVE URL',0,98,53,'white',ab,554)
   if(mode==='test'){
    box(-288,232,576,14,'#c6c7d1',6);box(-288,232,576*ease(u*1.25),14,'#4566e5',6)
    txt('Testing live URL…',0,336,49,ink,'S')
   }
   c.save();c.translate(234-123*ease(u*2),350-247*ease(u*2))
   c.beginPath();c.moveTo(0,0);c.lineTo(31,151);c.lineTo(64,108);c.lineTo(138,108);c.closePath()
   c.fillStyle=ink;c.fill();c.strokeStyle=paper;c.lineWidth=7;c.stroke();c.restore()
  }else{
   box(-364,12,728,301,'#fae3dc',22)
   txt('Crawl allowed?',0,87,63,ink,'S')
   txt('NO',0,218,107,red,ab)
   txt('Blocked by robots.txt',0,383,54,red,'S',702)
  }
 }else{
  txt('sethi.example/robots.txt',0,-331,44,'#a2a3bb','monospace',691)
  txt('User-agent: *',0,-123,60,'#98d8ff','monospace',715)
  let dis='Disallow: /products/'
  if(t>105.55)dis=dis.slice(0,Math.max(0,Math.floor((1-ease((t-105.55)/2.55))*dis.length)))
  if(!ok){
   box(-396,-2,792,122,'#401f2c')
   txt(dis+(sin(t*9)>0?'|':''),0,64,65,'#ff8b94','monospace',752)
   txt('Disallow: /cart/',0,206,61,'#f2e6c6','monospace',702)
   txt('Disallow: /account/',0,335,61,'#f2e6c6','monospace',727)
  }else{
   box(-376,18,752,304,'#194b41',21)
   txt('Crawl allowed?',0,90,62,paper,'S')
   txt('YES',0,238,105,'#62ffb2',ab)
  }
 }
 c.restore()
 if(editor)title(ok?'LIVE TEST   /   PASS':'CHECK   /   ROBOTS.TXT')
 if(hadError)title('CRAWL BLOCK HO GAYA!')
}
