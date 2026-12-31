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
 const j=t<4.64?1:t<8.31?2:t<13.55?3:t<18.79?4:t<22.77?5:t<28.73?6:t<34.44?7:t<35.13?4:t<38.45?8:-1
 if(j<0){box(0,0,W,H,'#000');logo(c,960,540,925+45*ease((t-38.45)*3));return}
 let shadow=c.createLinearGradient(0,710,0,H);shadow.addColorStop(0,'#00000000');shadow.addColorStop(1,'#0000009e')
 if(t>=22.83&&t<28.5){
  c.save();c.globalCompositeOperation='source-over';c.globalAlpha=.39*ease((t-22.83)*3)*ease((28.5-t)*3)
  c.transform(1,-.093,.065,1,-22,91)
  txt('3:0'+Math.floor((t-22.83)*1.73)+' AM',940,535,292,'#61d887','S',1650)
  c.restore()
 }
 if(j===7){
  box(0,0,W,H,'#110b0b37')
  let label=t<30.13?'Web Design':t<31.46?'Development':'Growth Marketing'
  text(label,960,898,165,'white',1690)
 }
 if(j===8){
  box(0,0,W,H,'#00000039')
  text(t<36.7?'one last':'change.',960,542,222,'white',1600)
 }
 box(0,710,W,370,shadow)
 if(t<4.8)text('Har client. Wahi sawaal.',960,925,89)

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
 while(end<words.length&&end-start<(start===0&&[1,2].includes(D.ep)&&l.k==='letter'?1:3)&&c.measureText(words.slice(start,end+1).join(' ')).width<834)end++
 if(end>index)break
 start=end
 }
 let part=words.slice(start,end),widths=part.map(x=>c.measureText(x).width),total=widths.reduce((a,b)=>a+b)+24*(part.length-1)
 c.save()
 c.translate(540,1675);let f=min(1,896/total);c.scale(f,f)
 c.shadowColor='#21121f7a';c.shadowBlur=10;c.shadowOffsetY=8
 let x=-total/2
 part.forEach((v,j)=>{txt(v,x+widths[j]*.5,0,68,j===index-start?'#ffd427':'#fff',ab,1100,15);x+=widths[j]+24})
 c.restore()
}
// Cut by the actor's recorded beats, including reverse shots on reactions.
function portrait(l,t,u,i,f){
 let ep=D.ep
 const near=(t>=28.16&&t<31.83)
 let mode=ep===1?(
 t<5?'letter':t<7.8?'pen':t<10.09?'point':t<12.35?'boy':t<14.48?'solo':t<15.72?'point':t<19.87?'street':
 t<21.3?'sofa':t<23.03?'close':t<25.76?'solo':t<27.8?'close':t<28.16?'pair':near?'close':
 t<33.1?'boy':t<36.7?'pair':t<41.65?'two':t<43.8?'boy':t<46.6?'close':t<51.44?'two':t<54.65?'pair':
 t<56.05?'close':t<57.46?'shock':t<63.91?'split':t<69.03?'ask':'dark'
 ):(
 t<4.18?'board':t<7.5?'wave':t<9.55?'close':t<11.48?'point':t<12.92?'board':
 t<17.45?'dark':t<20.85?'gate':t<22.5?'blocked':t<25.76?'gate':t<27.42?'solo':
 t<31.4?'console':t<35.4?'inspect':t<37.4?'pair':t<39.6?'inspect':t<41.74?'test':
 t<44.3?'error':t<54.6?'code':t<57.47?'blocked':t<59.7?'point':t<69.3?'blocked':
 t<71.8?'solo':t<74.94?'pair':t<77.2?'steps':t<81.2?'gate':t<85.95?'crawl':
 t<89.67?'index':t<94.8?'rank':t<98?'fold':t<102?'pair':t<110.32?'fix':t<114.75?'success':
 t<117?'pair':'robot'
 )
 if(t>=(ep===1?73:120.58)){
  box(0,0,W,H,'#000')
  logo(c,540,960,764+28*ease((t-(ep===1?73:120.58))*3.5))
  return
 }
 const voice=(.16*(D.env[f-1]||0)+.64*(D.env[f]||0)+.20*(D.env[f+1]||0))
 const draw=(k)=>r(l,t,u,voice,i,ep,k)
 if(mode==='split'){
 fill('#4028ed','#7762e7')
 let image=draw('solo'),x=353+11*sin(t*2)
 box(x-7,67,388,646,'#fbeada',21)
 c.drawImage(image,0,image.height*.115,image.width,image.height*.744,x,74,374,632)
 txt('CHOWKIDAR KAUN HAI?',540,791,53,'white',ab,934,11)
 let back=draw('dark')
 box(83,879,914,633,'#fbeada',22)
 c.drawImage(back,0,back.height*.11,back.width,back.height*.527,92,889,896,614)
 }else if(['console','inspect','test','error','code','steps','crawl','index','rank','fix','success','finish'].includes(mode))explain(mode,l,t,u,draw)
 else{
 c.drawImage(draw(mode),0,0,W,H)
 const vignette=c.createRadialGradient(531,843,385,528,915,1210)
 vignette.addColorStop(0,'#ffeab207');vignette.addColorStop(1,'#1d0c2854')
 box(0,0,W,H,vignette)
 if(mode==='dark'||mode==='blocked'||mode==='ask'){
  let glow=c.createRadialGradient(390,763,7,430,785,839)
  glow.addColorStop(0,mode==='ask'?'#fcceff50':'#ffbd6733');glow.addColorStop(1,'#ffffdf00')
  box(0,0,W,H,glow)
 }
 if(ep===1?t<5.25:t<4.17)title(ep===1?'SETHI JI GOOGLE KI|SHIKAYAT LIKH RAHE HAIN.':'WEBSITE KA CHOWKIDAR|JO GOOGLE KO ANDAR|NAHIN AANE DETA')
 if(ep===1&&mode==='ask'){
  txt('AAP HOTE TOH',540,210,70,'white',ab,928,14)
  txt('YE TAALA KAHAAN',540,312,72,gold,ab,955,14);txt('DHOONDHTE?',540,403,72,gold,ab,955,14)
  txt('?',540+21*sin(4*t),700+17*sin(5*t),391,gold,ab,354,25)
 }
 if(ep===1&&mode==='dark'){
  txt('PART 2',540,201,115,gold,ab,924,17)
  txt('WEBSITE KE GUARD SE',540,325,63,'white',ab,949,12);txt('MILIYE!',540,413,68,gold,ab,949,12)
 }
 if(ep===2&&mode==='dark'){txt('500 PRODUCTS',540,300,69,gold,ab,910,14);txt('GOOGLE SE CHHUPE KYUN?',540,382,61,paper,ab,993,12)}
 if(mode==='blocked')title('500 PRODUCTS ANDAR')
 if(mode==='sofa')title('YE WALA SOFA!')
 if(mode==='robot')title('KYA GOOGLE AAPKE|PAGES PADH SAKTA HAI?')
 }
 if(!(mode==='dark'&&ep===1)){
  c.save()
  if(['steps','index'].includes(mode))box(58,1610,964,123,'#1a103bdd',19)
  if(['fix','test','success','error','inspect','console'].includes(mode))c.translate(0,48)
  capwords(l,t)
  c.restore()
 }
}
function explain(mode,l,t,u,draw){
 if(['steps','crawl','index','rank'].includes(mode)){
  fill('#342387','#8965ea')
  if(mode==='crawl'){
   title('CRAWLING|PAGE KO PADHNA')
   let y=532-35*ease((t-81.2)*1.7)
   box(59,y,962,1056,'#261344',31);box(75,y+14,930,1024,'#ce8c57',22)
   c.save();c.beginPath();c.roundRect(78,y+18,924,1017,21);c.clip()
   const bot=draw('robot')
   box(77,y,926,1076,'#492c25');c.drawImage(bot,0,0,bot.width,bot.height,95,y+128,506,901)
   box(637,y+385,323,472,'#471f28',20);box(645,y+392,307,449,'#fff7e4',14)
   txt('SOFA',795,y+464,47,ink,ab,251)
   box(703,y+542,190,94,green,17);box(687,y+590,223,65,green,17)
   box(674,y+704,244,14,ink,6);box(674,y+746,180,14,ink,6)
   box(654,y+409+417*cl((t-81.25)/3.38),283,9,'#39c7ec',4)
   c.restore()
   for(let [v,cy] of [['CRAWLING',y-30],['INDEXING',1885]]){
    box(167,cy-87,746,159,'#812d17',12);box(178,cy-82,724,131,'#ed712b',10)
    txt(v,540,cy-11,80,'white',ab,676)
   }
   return
  }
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
  const page='Disallow: /products/'
  const n=Math.floor(cl((t-46.09)/3.22)*page.length)
  if(t<46.09)txt('sethi.example/robots.txt'.slice(0,Math.ceil(24*cl((t-44.3)/1.36)))+'|',540,955,78,paper,'monospace',1015)
  else{
   if(t>48.9)txt('User-agent: *',540,670,78,paper,'monospace',928)
   for(let j=0;j<2;j++){
    let line=page.slice(0,n).slice(j*10,j*10+10)
    c.font='bold 165px monospace';c.textAlign='left';c.fillStyle='#ff385d';c.textBaseline='middle'
    c.fillText(line+((n<10?0:1)===j&&sin(11*t)>0?'▏':''),48,1085+178*j,937)
   }
   if(t>51.6){box(123,1372,827*ease((t-51.6)*2),8,red);txt('SOFA    /    TABLE    /    CHAIR',540,1478,51,paper,ab,894)}
  }
  return
 }
 let ok=mode==='success',editor=mode==='fix'||ok,hadError=mode==='error'
 fill('#2821ad','#8560f2')
 c.save()
 c.translate(540+9*sin(t*1.4)-(mode==='fix'?120*ease((t-102.1)*.7):0),1136+18*sin(t)+(mode==='inspect'?119*ease(u*2):0))
 c.rotate(-.026+.024*sin(1.79*t));let z=1.03+.044*sin(PI*u)+(mode==='inspect'?.22*ease(u*2):hadError?.126*ease(3*u):0);c.scale(z,z)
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
  if(mode==='fix')dis=dis.slice(0,Math.ceil((1-ease((t-106.4)/1.87))*dis.length))
  if(!ok){
   box(-396,-2,792,122,'#401f2c')
   txt(dis+(sin(t*9)>0?'|':''),0,64,65,'#ff8b94','monospace',752)
   txt('Disallow: /cart/',0,206,61,'#f2e6c6','monospace',702)
   txt('Disallow: /account/',0,335,61,'#f2e6c6','monospace',727)
   for(let z=0;z<4;z++){box(-343,417+31*z,184+71*(z%3),11,z%2?'#e6807c':'#f1f1f4',5);box(-145+71*(z%3),417+31*z,115,11,'#9999ab',5)}
  }else{
   box(-376,18,752,304,'#194b41',21)
   txt('Crawl allowed?',0,90,62,paper,'S')
   txt('YES',0,238,105,'#62ffb2',ab)
  }
 }
 c.restore()
 if(editor)title(ok?'LIVE TEST   /   PASS':'✓  ROBOTS.TXT')
 if(hadError)title('CRAWL BLOCK HO GAYA!')
}
