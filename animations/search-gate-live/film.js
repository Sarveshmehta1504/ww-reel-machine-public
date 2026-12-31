import {logoReady,logo,signature} from './branding.js'
import {studio} from './studio.js'
import bold from './bold.woff2'
import sans from './sans.woff2'

const {min,max,sin,cos,PI}=Math,cl=x=>min(1,max(x,0)),ease=x=>.5-.5*cos(PI*cl(x))
let D,W,H,c,r,screen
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
 c.clearRect(0,0,W,H)
 const j=t<4.64?1:t<8.31?2:t<13.55?3:t<18.79?4:t<22.77?5:t<31.16?6:t<34.44?7:t<35.13?4:t<38.45?8:-1
 if(j<0){box(0,0,W,H,'#000');logo(c,960,540,925+45*ease((t-38.45)*3));return}
 let shadow=c.createLinearGradient(0,710,0,H);shadow.addColorStop(0,'#00000000');shadow.addColorStop(1,'#0000009e')
 if(t>=22.83&&t<26.88){
  c.save();c.globalCompositeOperation='source-over';c.globalAlpha=.39*ease((t-22.83)*3)*ease((26.88-t)*3)
  c.transform(1,-.093,.065,1,-22,91)
  txt('3:0'+Math.floor((t-22.83)*1.73)+' AM',940,535,292,'#61d887','S',1650)
  c.restore()
 }
 if(j===7){
  box(0,0,W,H,'#110b0b37')
  let label=t<31.94?'Web Design':t<32.82?'Development':'Growth Marketing'
  text(label,960,817,144,'white',1690)
 }
 if(j===8){
  box(0,0,W,H,'#00000039')
  text(t<36.7?'one last':'change.',960,542,222,'white',1600)
 }
 box(0,710,W,370,shadow)
 if(t<4.8)text('Har brief mein ek “final”.',960,952,77)
 else if(j!==7&&j!==8){
  let words=l.c.split(' '),len=words.length>8?5:8,start=Math.floor(min(words.length-1,Math.floor(words.length*cl((t-l.speech)/(l.stop-l.speech))))/len)*len
  let line=words.slice(start,start+len).join(' ')
  if(t>=l.speech-.08&&t<l.stop+.35)text(line,960,956,58,'white',1610)
 }
}
window.init=async(d,w)=>{
 await logoReady()
 D=d;let wide=D.ep===3;W=wide?1920:1080;H=wide?1080:1920
 for(let [n,f] of [['B',bold],['S',sans]])document.fonts.add(await new FontFace(n,'url('+f+')').load())
 document.fonts.add(await new FontFace(ab,'local("Arial Black")').load())
 screen=document.createElement('canvas');screen.width=w;screen.height=Math.round(w*H/W);c=screen.getContext('2d',{alpha:wide});c.scale(w/W,w/W)
 if(!wide)r=studio(w)
}
window.paint=f=>{
 const t=f/30,i=max(0,D.lines.findLastIndex(l=>l.start<=t)),l=D.lines[i],u=cl((t-l.start)/(l.end-l.start))
 c.save()
 if(D.ep===3)hero(l.k,t,u,l)
 else portrait(l,t,u,i,f)
 c.restore()
 return screen.toDataURL(D.ep===3?'image/png':'image/jpeg',.941).split(',')[1]
}
function title(s,y=137){
 let m=s.split('|'),h=m.length*60+31
 c.save()
 box(41,y,998,h+10,'#120c20',32);box(49,y+7,982,h-8,'#fff5df',25)
 m.forEach((v,n)=>txt(v,540,y+45+60*n,50,n===1?'#972032':'#251621',ab,924))
 c.restore()
}
function capwords(l,t){
 let words=l.c.toUpperCase().split(' '),index=max(0,l.words.findLastIndex(x=>x<=t+.032))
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
// Cut by the actor's recorded beats, including reverse shots on reactions.
function portrait(l,t,u,i,f){
 let ep=D.ep
 let mode=(ep===1?[
 'letter','boy','pen',u<.65?'point':'sofa','wave',u<.37?'solo':'street',u<.48?'street':'close',
 u<.55?'solo':'pair','close','pair','wave','pair',u<.48?'boy':'close','pair','boy','shock','split','ask','dark'
 ]:[
 'board','wave',u<.39?'shock':'point','dark','gate','blocked','console','inspect','test','error','code','code',
 u<.28?'solo':'blocked','blocked',u<.61?'solo':'pair','steps','crawl','index','rank','fold',u<.34?'pair':'fix','success',u<.46?'pair':'robot',u<.48?'robot':'finish'
 ])[i]
 const voice=(.16*(D.env[f-1]||0)+.64*(D.env[f]||0)+.20*(D.env[f+1]||0))
 const draw=(k)=>r(l,t,u,voice,i,ep,k)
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
 if(i===0||ep===1&&i===1)title(ep===1?'SETHI JI GOOGLE KI|SHIKAYAT LIKH RAHE HAIN!':'WEBSITE KA CHOWKIDAR|GOOGLE KO KYUN ROKA?')
 if(ep===1&&mode==='ask'){
  txt('AAP PEHLE KYA',540,228,70,'white',ab,928,14)
  txt('CHECK KAROGE?',540,324,77,gold,ab,955,14)
  txt('?',540+42*sin(4*t),477+24*sin(5*t),187,gold,ab,275,19)
 }
 if(ep===1&&mode==='dark'){
  txt('PART 2',540,201,115,gold,ab,924,17)
  txt('GATE PAR KAUN HAI?',540,335,63,'white',ab,949,12)
 }
 if(ep===2&&mode==='dark')title('500 PRODUCTS|GOOGLE KYUN LAUTA?')
 if(mode==='blocked')title('500 PRODUCTS ANDAR')
 if(mode==='sofa')title('YE WALA SOFA!')
 if(mode==='robot')title('KYA GOOGLE AAPKE|PAGES PADH SAKTA HAI?')
 }
 if(mode!=='finish'){
 c.save()
 if(mode==='split')c.translate(0,133)
 if(mode==='index'||mode==='crawl'||mode==='steps'){c.translate(0,97);box(47,1408,986,129,'#1a103bef',24)}
 if(['letter','pen','fold'].includes(mode))c.translate(0,135)
 if(['test','error','fix','success'].includes(mode))c.translate(0,98)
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
  let p=u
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
  const page=l.k==='file'?'sethi.example/robots.txt':'Disallow: /products/'
  let count=Math.floor(cl(u*1.43)*page.length),d=page.slice(0,count)
  if(l.k==='type')txt('User-agent: *',540,685,83,'#e8f3e7','monospace',947)
  let lines=l.k==='type'?[d.slice(0,9),d.slice(9)]:[d]
  lines.forEach((q,j)=>txt(q+(j===lines.length-1&&sin(11*t)>0?'|':''),540,878+j*156,l.k==='type'?131:75,l.k==='type'?'#ff4465':paper,'monospace',1003))
  if(l.k==="type"&&u>.69){box(117,1177,846*ease((u-.69)*6),7,'#ff5d6b');txt('SOFA   /   TABLE   /   CHAIR',540,1266,48,paper,ab,933)}
  return
 }
 let ok=mode==='success',editor=mode==='fix'||ok,hadError=mode==='error'
 fill('#2821ad','#8560f2')
 c.save()
 c.translate(540+9*sin(t*1.4),988+18*sin(t)+(mode==='inspect'?188*ease(u*2):0))
 c.rotate(-.026+.024*sin(1.79*t));let z=.975+.046*sin(PI*u)+(mode==='inspect'?.22*ease(u*2):hadError?.126*ease(3*u):0);c.scale(z,z)
 box(-448,-672,896,1364,'#241441',72);box(-439,-687,878,1352,'#110e1c',77)
 box(-411,-659,822,1295,editor?'#1d1d23':'#fffdf8',53)
 box(-111,-649,222,47,'#090713',25)
 box(-411,-559,822,140,'#13121b')
 txt(editor&&!ok?'robots.txt':'Search Console',-63,-491,65,'white','S',596)
 for(let j=0;j<3;j++)box(286,-516+j*22,59,7,paper)
 if(!editor){
  box(-376,-377,752,117,'#f3f2f6',48)
  txt(mode==='console'?'Inspect a URL':'sethi.example/products/sofa'.slice(0,mode==='inspect'?Math.floor(26*cl(u*1.58)):26),0,-319,43,'#363347','S',681)
  txt('URL inspection',0,-152,77,ink,'S',688)
  if(!hadError){
   box(-316,45,632,109,'#295bb2',16)
   txt('TEST LIVE URL',0,98,53,'white',ab,554)
   if(mode==='test'){
    c.save(); c.globalAlpha=1-ease(u*2);c.strokeStyle='#164bd6';c.lineWidth=10;c.beginPath();c.arc(110,102,20+150*u,0,PI*2);c.stroke();c.restore()
    box(-288,232,576,14,'#c6c7d1',6);box(-288,232,576*ease(u*1.25),14,'#4566e5',6)
    txt('Testing live URL…',0,336,49,ink,'S')
   }
   c.save();c.translate(234-123*ease(u*2),350-247*ease(u*2))
   c.beginPath();c.moveTo(0,0);c.lineTo(31,151);c.lineTo(64,108);c.lineTo(138,108);c.closePath()
   c.fillStyle=ink;c.fill();c.strokeStyle=paper;c.lineWidth=7;c.stroke();c.restore()
  }else{
   box(-364,12,728,301,'#fae3dc',22)
   txt('Crawl allowed?',0,87,63,ink,'S')
   txt('NO',0,218,107+32*sin(PI*cl((u-.22)*5)),red,ab)
   txt('Blocked by robots.txt',0,383,54,red,'S',702)
  }
 }else{
  txt(ok?'sethi.example/products/sofa':'sethi.example/robots.txt',0,-331,44,'#a2a3bb','monospace',691)
  txt(ok?'Live test':'User-agent: *',0,-123,60,'#98d8ff','monospace',715)
  let dis='Disallow: /products/'
  if(mode==='fix')dis=dis.slice(0,Math.max(0,Math.ceil((1-ease((u-.49)/.438))*dis.length)))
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
