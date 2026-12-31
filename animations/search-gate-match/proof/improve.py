p='studio.js';q=open(p).read()
q=q.replace("4.12-.107*ease(u*3),-.043,1.737","3.73-.096*ease(u*3),-.043,1.717").replace("if(outside){owner.root.scale.setScalar(.635);owner.root.position.set(.4,-.22,.934);look(-.125,1.78,6.14-.33*h,.05,1.939,.311,40)","if(outside){owner.root.scale.setScalar(.845);owner.root.position.set(.33,-.095,1.408);look(-.125,1.78,5.816-.33*h,.05,1.82,.311,40)")
q=q.replace("else if(mode==='close'||mode==='shock')look(-.807+.227*u,1.953,3.157-.174*h,0,1.742,.15,42,.012*cos(2*t))","""else if(mode==='close'||mode==='shock')look(-.625+.214*u,1.947,2.826-.163*h,.006,1.825,.15,42,.018*cos(2*t))
 else if(mode==='point')look(-.024,1.8,3.489-.25*h,.092,1.647,.015,43)""")
q=q.replace("if(mode==='point'){let a=owner.arms[1];a.shoulder.rotation.set(-1.17,0,.54);a.el.rotation.x=-1.99+.08*sin(t*7);a.hand.rotation.x=-.06}","""if(mode==='point'){
 let a=owner.arms[1];a.shoulder.rotation.set(.16,0,1.97+.29*ease(4*u));a.el.rotation.set(.055,0,1.09);a.hand.rotation.x=-.066
 }""")
q=q.replace("board.visible=mode==='board'","board.visible=mode==='board'||mode==='wave'").replace("board.rotation.y=.08*sin(t*3);board.position.y=1.174;board.scale.setScalar(.893)","board.rotation.y=.08*sin(t*3);board.position.set(mode==='wave'?-.5:0,mode==='wave'?.754:1.205,.556);board.scale.setScalar(mode==='wave'?.98:1.01)")
q=q.replace("a.shoulder.rotation.set(-1.24,0,-.541);a.el.rotation.x=-1.68+.158*sin(t*6)","a.shoulder.rotation.set(-.41,0,-1.168);a.el.rotation.z=-1.595+.204*sin(6*t);a.el.rotation.x=-.227")
q=q.replace("son.root.position.x=.27","son.root.position.x=.269").replace("look(.09,1.76,4.013-.173*h,0,1.584,.061,42)","look(.22,1.76,3.458-.17*h,0,1.60,.061,42)").replace("4.375-.208*h,.043,1.699","4.022-.181*h,.043,1.715")
q=q.replace("laptop.scale.setScalar(write?.84:1)","laptop.scale.setScalar(write?.84:1);if(mode==='close'||mode==='two')laptop.position.y-=.144")
q=q.replace("else if(mode==='board'||mode==='fold')look(.16*sin(t*.8),1.78+.14*h,5.41-.49*h,0,1.548,.04,41)","else if(mode==='board'||mode==='fold')look(.16*sin(t*.8),1.88+.14*h,mode==='fold'?4.34-.13*h:5.276-.23*h,0,mode==='board'?1.733:1.548,.04,41)")
q=q.replace("0,2.075,0,42","0,2.202,0,42")
q=q.replace("5.165-.514*h,0,1.268","6.110-.321*h,0,1.58").replace("1.46,5.80-.381*u,0,1.632","1.46,6.435-.381*u,0,1.742")
q=q.replace("botOnly?-.18+.297*sin(t*2)","botOnly?.64+.23*sin(t*2)")
q=q.replace('3.995-.268*h,0,.935','4.228-.248*h,0,1.072')
q=q.replace('guard.root.visible=!botOnly','guard.root.visible=!botOnly').replace("const point=mode", "const point=mode")
q=q.replace("if(mode==='ask'){\n pad.position", "if(mode==='ask'){\n pad.position")
q=q.replace(" r.render(s,camera)",""" if(!gateShot&&mode!=='ask'&&mode!=='street'&&mode!=='sofa'){
 let punch=mode==='two'?.037:.022
 camera.zoom=1+punch*ease((t-l.start)*5)*ease((l.end-t)*4)
 }else camera.zoom=1
 camera.updateProjectionMatrix()
 r.render(s,camera)""")
open(p,'w').write(q)
p='film.js';q=open(p).read().replace("t<27.8?'close':near?'close':","t<27.8?'close':t<28.16?'pair':near?'close':").replace("t>=28.45","t>=28.16").replace("txt('500 PRODUCTS',540,505","txt('500 PRODUCTS',540,300").replace("txt('GOOGLE SE CHHUPE KYUN?',540,580","txt('GOOGLE SE CHHUPE KYUN?',540,382")
q=q.replace("if(['steps','crawl','index'].includes(mode))box","if(['steps','index'].includes(mode))box")
q=q.replace("  let p=u\n  const img", """  if(mode==='crawl'){
   title('CRAWLING|PAGE KO PADHNA')
   let y=532-35*ease((t-81.2)*1.7)
   box(59,y,962,1056,'#261344',31);box(75,y+14,930,1024,'#ce8c57',22)
   c.save();c.beginPath();c.roundRect(78,y+18,924,1017,21);c.clip()
   const bot=draw('robot')
   c.drawImage(bot,0,bot.height*.064,bot.width,bot.height*.83,81,y+8,860,1049)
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
  const img""")
q=q.replace("t<46.09", "t<46.09").replace("c.font='148px monospace'","c.font='bold 165px monospace'").replace(",86,900+177*j",",48,1085+178*j")
q=q.replace("txt('SOFA    /    TABLE    /    CHAIR',540,1331","txt('SOFA    /    TABLE    /    CHAIR',540,1478").replace("box(123,1203","box(123,1372")
q=q.replace("mode==='fix'?121:0","mode==='fix'?120*ease((t-102.1)*.7):0")
q=q.replace("txt('Disallow: /account/',0,335,61,'#f2e6c6','monospace',727)","""txt('Disallow: /account/',0,335,61,'#f2e6c6','monospace',727)
   for(let z=0;z<4;z++){box(-343,417+31*z,184+71*(z%3),11,z%2?'#e6807c':'#f1f1f4',5);box(-145+71*(z%3),417+31*z,115,11,'#9999ab',5)}""")
q=q.replace(" let ep=D.ep"," let ep=D.ep").replace(" c.drawImage(draw(mode),0,0,W,H)",""" c.drawImage(draw(mode),0,0,W,H)
 const vignette=c.createRadialGradient(531,843,385,528,915,1210)
 vignette.addColorStop(0,'#ffeab207');vignette.addColorStop(1,'#1d0c2854')
 box(0,0,W,H,vignette)
 if(mode==='dark'||mode==='blocked'||mode==='ask'){
  let glow=c.createRadialGradient(390,763,7,430,785,839)
  glow.addColorStop(0,mode==='ask'?'#fcceff50':'#ffbd6733');glow.addColorStop(1,'#ffffdf00')
  box(0,0,W,H,glow)
 }""")
q=q.replace("if(mode==='blocked')title", "if(mode==='blocked')title")
open(p,'w').write(q)
