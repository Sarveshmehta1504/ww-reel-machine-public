p='film.js'
q=open(p).read().replace("if(t<4.8)text('Har brief mein ek “final”.',960,952,77)","if(t<4.8)text('Har client. Wahi sawaal.',960,925,89)").replace("else if(j!==7&&j!==8){","else if(false){")
q=q[:q.index(" else if(false)")]+q[q.index("\n}\nwindow.init"):]
q=q.replace("t<31.16?6","t<28.72?6").replace("t<31.94?'Web Design':t<32.82","t<30.63?'Web Design':t<31.98")
q=q.replace('text(label,960,817,144','text(label,960,898,165').replace('text(t<36.7?', 'text(t<36.7?')
q=q.replace('let start=0,end=1','let start=0,end=1').replace("c.translate(540,1476)","c.translate(540,1675)").replace("while(end<words.length&&end-start<3","while(end<words.length&&end-start<(start===0&&[1,2].includes(D.ep)&&l.k==='letter'?1:3)")
a=q.index(' let mode=(ep===1?')
b=q.index(' const voice=',a)
q=q[:a]+""" const near=(t>=28.45&&t<31.83)
 let mode=ep===1?(
 t<5?'letter':t<7.8?'pen':t<10.09?'point':t<12.35?'boy':t<14.48?'solo':t<15.72?'point':t<19.87?'street':
 t<21.3?'sofa':t<23.03?'close':t<25.76?'solo':t<27.8?'close':near?'close':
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
"""+q[b:]
q=q.replace("let image=draw('shock'),x=301+14*sin(t*2)","let image=draw('solo'),x=353+11*sin(t*2)").replace('x-7,83,492,651','x-7,67,388,646').replace('x,90,478,636','x,74,374,632').replace("txt('KAUN ROK RAHA HAI?',540,805","txt('CHOWKIDAR KAUN HAI?',540,791")
q=q.replace(" if(i===0||ep===1&&i===1)title(ep===1?'SETHI JI GOOGLE KI|SHIKAYAT LIKH RAHE HAIN!':'WEBSITE KA CHOWKIDAR|GOOGLE KO KYUN ROKA?')"," if(ep===1?t<5.25:t<4.17)title(ep===1?'SETHI JI GOOGLE KI|SHIKAYAT LIKH RAHE HAIN.':'WEBSITE KA CHOWKIDAR|JO GOOGLE KO ANDAR|NAHIN AANE DETA')")
q=q.replace("txt('AAP PEHLE KYA',540,228,70","txt('AAP HOTE TOH',540,210,70").replace("txt('CHECK KAROGE?',540,324,77,gold,ab,955,14)","txt('YE TAALA KAHAAN',540,312,72,gold,ab,955,14);txt('DHOONDHTE?',540,403,72,gold,ab,955,14)").replace("txt('?',540+42*sin(4*t),477+24*sin(5*t),187,gold,ab,275,19)","txt('?',540+21*sin(4*t),670+17*sin(5*t),384,gold,ab,354,25)")
q=q.replace("if(ep===2&&mode==='dark')title('500 PRODUCTS|GOOGLE KYUN LAUTA?')","if(ep===2&&mode==='dark'){txt('500 PRODUCTS',540,505,69,gold,ab,910,14);txt('GOOGLE SE CHHUPE KYUN?',540,580,61,paper,ab,993,12)}")
q=q.replace("txt('GATE PAR KAUN HAI?',540,335,63,'white',ab,949,12)","txt('WEBSITE KE GUARD SE',540,325,63,'white',ab,949,12);txt('MILIYE!',540,413,68,gold,ab,949,12)")
a=q.index(" if(mode!=='finish'){")
b=q.index(" if(['steps','crawl'",a)
q=q[:a]+""" if(!(mode==='dark'&&ep===1)){
  c.save()
  if(['steps','crawl','index'].includes(mode))box(58,1610,964,123,'#1a103bdd',19)
  if(['fix','test','success','error','inspect','console'].includes(mode))c.translate(0,48)
  capwords(l,t)
  c.restore()
 }
}
function explain(mode,l,t,u,draw){
"""+q[b:]
a=q.index("  const page=t") if '  const page=t' in q else q.index("  const page=l")
b=q.index("  return",a)
q=q[:a]+"""  const page='Disallow: /products/'
  const n=Math.floor(cl((t-46.09)/3.22)*page.length)
  if(t<46.09)txt('sethi.example/robots.txt'.slice(0,Math.ceil(24*cl((t-44.3)/1.36)))+'|',540,955,78,paper,'monospace',1015)
  else{
   if(t>48.9)txt('User-agent: *',540,670,78,paper,'monospace',928)
   for(let j=0;j<2;j++){
    let line=page.slice(0,n).slice(j*10,j*10+10)
    c.font='148px monospace';c.textAlign='left';c.fillStyle='#ff385d';c.textBaseline='middle'
    c.fillText(line+((n<10?0:1)===j&&sin(11*t)>0?'▏':''),86,900+177*j,937)
   }
   if(t>51.6){box(123,1203,827*ease((t-51.6)*2),8,red);txt('SOFA    /    TABLE    /    CHAIR',540,1331,51,paper,ab,894)}
  }
"""+q[b:]
q=q.replace("if(mode==='fix')dis=dis.slice(0,Math.max(0,Math.ceil((1-ease((u-.49)/.438))*dis.length)))","if(mode==='fix')dis=dis.slice(0,Math.ceil((1-ease((t-106.4)/1.87))*dis.length))")
q=q.replace("txt('TEST LIVE URL'","txt('TEST LIVE URL'").replace("if(editor)title(ok?'LIVE TEST   /   PASS':'CHECK   /   ROBOTS.TXT')","if(editor)title(ok?'LIVE TEST   /   PASS':'✓  ROBOTS.TXT')")
q=q.replace("c.translate(540+9*sin(t*1.4),988+18*sin(t)+(mode==='inspect'?188*ease(u*2):0))","c.translate(540+9*sin(t*1.4)-(mode==='fix'?121:0),1136+18*sin(t)+(mode==='inspect'?119*ease(u*2):0))").replace('let z=.975+.046*sin(PI*u)','let z=1.03+.044*sin(PI*u)').replace("if(mode==='fix')dis=","if(mode==='fix')dis=")
open(p,'w').write(q)
p='studio.js'
q=open(p).read().replace("let pair=mode==='pair'||","let pair=mode==='pair'||mode==='two'||").replace("laptop.visible=reverse||","laptop.visible=mode==='two'||reverse||").replace("if(mode==='pair'||reverse)","if(mode==='pair'||mode==='two'||reverse)")
q=q.replace("let paper=mode==='letter'", "let paper=mode==='ask'||mode==='letter'").replace("let write=mode==='letter'", "let write=mode==='ask'||mode==='letter'").replace("pen.visible=paper&&mode!=='fold'","pen.visible=paper&&mode!=='fold'&&mode!=='ask'")
q=q.replace("if(outside){owner.root.scale.setScalar(.728);look(.218,1.737,5.539-.295*h,-.226,1.657,.311,40)}","""if(mode==='ask'){
 pad.position.set(0,1.24,.012);pad.scale.setScalar(.86)
 owner.root.position.y=-.06
 }
 if(outside){owner.root.scale.setScalar(.635);owner.root.position.set(.4,-.22,.934);look(-.125,1.78,6.14-.33*h,.05,1.939,.311,40)}""")
q=q.replace("else if(write&&!pair)look(.122*sin(t*2),1.874,3.91-.276*ease(u*3),-.056,1.582,.105,42)","else if(write&&!pair&&mode!=='ask')look(.084*sin(t*2),1.88,4.12-.107*ease(u*3),-.043,1.737,.105,42)").replace("look(.11,1.581,5.481-.378*h,0,1.496,0,41)","look(.11,1.581,7.405-.29*h,0,2.075,0,42)")
q=q.replace("else if(pair)look","else if(mode==='two')look(.42*sin(t*.71),1.922,4.375-.208*h,.043,1.699,.105,40)\n else if(pair)look")
q=q.replace("else if(mode==='close'||mode==='shock')look(.626*cos(u*PI),1.988,2.84-.264*h,0,1.822,.15,42,.025*cos(2*t))","else if(mode==='close'||mode==='shock')look(-.807+.227*u,1.953,3.157-.174*h,0,1.742,.15,42,.012*cos(2*t))")
q=q.replace('owner.root.rotation.y=outside?.306','owner.root.rotation.y=outside?-.14').replace("son.root.rotation.y=pair?-.237:reverse?-.25:.103","son.root.rotation.y=pair?-.237:reverse?(mode==='close'?.245:-.25):.103")
q=q.replace("let gateShot=", "let gateShot=").replace('if(sil)look(.49*cos(t),1.315,6.317-.609*u,0,1.491,0,40)','if(sil)look(.24*cos(t),1.46,5.80-.381*u,0,1.632,0,40)')
q=q.replace('store.visible=!outside', 'store.visible=!outside').replace("if(write){\n pen.rotation", "if(mode==='point'){let a=owner.arms[1];a.shoulder.rotation.set(-1.17,0,.54);a.el.rotation.x=-1.99+.08*sin(t*7);a.hand.rotation.x=-.06}\n if(write){\n pen.rotation")
q=q.replace("if(mode==='wave'){let a=son.arms[0];a.shoulder.rotation.set(-1.24,0,-.848);a.el.rotation.x=-1.77+.158*sin(t*6)}","if(mode==='wave'){let a=son.arms[0];son.root.position.x=.27;son.root.rotation.y=-.52;a.shoulder.rotation.set(-1.24,0,-.541);a.el.rotation.x=-1.68+.158*sin(t*6);laptop.visible=false}")
q=q.replace("if(mode==='board'){owner.arms", "if(mode==='board'){owner.arms")
q=q.replace("else if(reverse)look", "else if(mode==='wave')look(.09,1.76,4.013-.173*h,0,1.584,.061,42)\n else if(reverse)look")
q=q.replace('O(eye,0xfff8ed,0,0,0,.076,.101,.053)','O(eye,0xfff8ed,0,0,0,.066,.089,.048)').replace('B(head,skin,0,0,0,.752,.77,.633,.139)','B(head,skin,0,0,0,.733,.788,.638,.125)').replace('0x221a26,roughness:.22','0x251c24,roughness:.29')
open(p,'w').write(q)
