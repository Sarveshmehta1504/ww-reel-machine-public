import {T,pt,lit,mat,group,put,mesh,rod,tube,box,cyl,ball,shadow,label,batch,glow,beam,fixture,flight,truss,dust,snow,mint,gold,coal,iron,steel,hot,blue,violet,rand,ease,cl,sin,cos,abs,PI,tau} from './world.js'
function actor(p,star=false){
 const a=group(p),chest=group(a,0,1.33),neck=group(chest,0,.46),face=group(neck),eyes=[],pupils=[],feet=[]
 const skin='#b46141',lip='#702a39',dark='#1a0f1d',jacket=star?'#c4d0de':'#f05a23',blouse=star?'#bd2b47':coal
 ball(chest,0,-.105,0,.366,.491,.231,jacket)
 for(let i of [-1,1]){
 let limb=group(a,.142*i,.96);feet.push(limb)
 rod(limb,[0,0,0],[.055*i,-.82,.04],.123,coal)
 ball(limb,.055*i,-.855,.115,.128,.098,.22,iron)
 box(limb,.055*i,-.927,.122,.256,.046,.411,snow,.023)
 ball(chest,i*.355,.041,-.008,.16,.232,.174,jacket)
 rod(chest,[i*.36,.09,0],[i*.445,-.34,.013],.132,jacket)
 let hand=[i*.39,-.62,.16]
 if(star&&i===1)hand=[.115,.285,.529]
 rod(chest,[i*.445,-.34,.013],hand,.113,jacket)
 ball(chest,...hand,.084,.119,.104,skin)
 if(i===1&&star){rod(chest,[.185,.19,.58],[.05,.412,.484],.039,coal);ball(chest,.05,.412,.484,.066,.066,.066,steel)}
 }
 ball(chest,0,-.108,.112,.224,.406,.152,blouse)
 for(let i of [-1,1]){
 let lapel=box(chest,i*.172,.011,.219,.084,.38,.046,jacket,.025);lapel.rotation.z=-i*.32
 }
 if(!star){
 tube(chest,[[-.141,.267,.105],[-.102,.105,.266],[0,-.191,.272],[.114,.1,.259],[.143,.276,.104]],.014,'#132438')
 box(chest,0,-.25,.288,.136,.16,.02,snow,.015);label(chest,'CREW',0,-.257,.300,.133,.066,coal,gold)
 }
 cyl(chest,0,.359,0,.14,.329,skin)
 ball(face,0,.242,0,.407,.517,.366,skin,38)
 ball(face,0,.102,.067,.345,.369,.33,skin,38)
 ball(face,0,.377,-.108,.475,.519,.432,dark)
 ball(face,.019,.26,-.26,.448,.535,.394,dark)
 if(!star)ball(face,.046,.733,-.281,.331,.273,.292,dark)
 for(let j=0;j<24;j++){
 let r=j/23
 tube(face,[[-.14+.16*r,.752,-.32],[-.195+.57*r,.824-.09*r,.031],[-.416+.77*r,.531+.201*sin(PI*r),.221],[-.427+.797*r,.227+.32*sin(PI*r*.79),.117+.213*sin(PI*r)]],.041,j%4?'#24141e':'#3c202a')
 }
 for(let j=0;j<7;j++){
 let r=j/6
 ball(face,-.33+.66*r,.506+.12*sin(r*2.3),.229+.074*sin(r*PI),.133,.146,.118,'#231320').rotation.z=.46
 }
 for(let i of [-1,1]){
 ball(face,.384*i,.171,0,.084,.124,.081,skin)
 if(star){
 ball(face,.39*i,.05,-.111,.139,.661,.162,dark)
 ball(face,.384*i,.036,.081,.034,.072,.034,lit(gold))
 }else{
 cyl(face,i*.416,.204,-.018,.184,.128,coal,'x')
 cyl(face,i*.484,.204,-.018,.151,.037,iron,'x')
 cyl(face,i*.507,.204,-.018,.118,.02,'#d9572c','x')
 cyl(face,i*.521,.204,-.018,.091,.02,coal,'x')
 }
 let eye=group(neck,i*.154,.196,.352)
 eye.rotation.y=i*.42;eyes.push(eye)
 ball(eye,0,0,0,.104,.084,.037,snow)
 let iris=group(eye,0,0,.023);pupils.push(iris)
 ball(iris,0,0,0,.059,.073,.022,'#472221')
 ball(iris,0,0,.016,.04,.054,.021,dark)
 ball(iris,-.017,.021,.036,.016,.016,.008,lit(snow),9)
 tube(eye,[[-.108,0,0],[-.052,.076,.014],[.031,.086,.016],[.109,.006,0]],.012,dark)
 tube(face,[[i*.067,.333,.355],[i*.165,.365,.337],[i*.258,.351,.277]],.022,dark)
 }
 ball(face,0,.11,.382,.052,.041,.046,skin)
 tube(face,[[-.09,.014,.35],[-.028,-.001,.376],[.033,-.002,.376],[.09,.014,.35]],.015,lip)
 if(!star){
 tube(face,[[-.47,.22,0],[-.446,.648,-.018],[0,.926,-.067],[.446,.648,-.018],[.47,.22,0]],.044,coal)
 tube(face,[[-.44,.126,.022],[-.397,.018,.243],[-.21,-.004,.432],[-.102,-.018,.442]],.012,coal)
 ball(face,-.098,-.018,.442,.058,.034,.034,coal)
 }
 batch(face)
 const mouth=ball(neck,0,-.009,.37,.071,.031,.012,'#351526')
 const teeth=ball(neck,0,.001,.38,.051,.014,.006,'#fff3ec')
 return {a,act:(t,turn=0,gaze=0,walk=0)=>{
    let lips=star?.28+.66*abs(sin(t*9.3)*cos(t*4.88)):.25+.52*abs(sin(t*12.1)*sin(t*5.93))
    mouth.scale.y=.04*lips;teeth.scale.y=.011*lips;teeth.visible=lips>.41
    neck.rotation.y=turn+.055*sin(t*2.1);neck.rotation.z=.035*sin(t*2.8)
    neck.rotation.x=.025+.031*sin(t*3.6)+.06*gaze
    chest.rotation.z=.013*sin(t*2);chest.position.y=1.33+.014*sin(3*t)+walk*.023*abs(sin(5*t))
    for(let e of eyes)e.scale.y=.065+.935*ease(abs((t+.13)%2.83-1.4)/.078)
    for(let e of pupils){e.position.x=.019*sin(t*1.98);e.position.y=-.023*gaze}
    feet.forEach((f,i)=>f.rotation.x=walk*sin(5*t+i*PI)*.41)
 }}
}
function room(venue=false,top=false){
 let a=new T.Scene(),geo=group(a)
 a.background=new T.Color(venue?'#070922':'#101c30')
 a.fog=new T.FogExp2(venue?'#1e163c':'#1e3149',venue?.067:.063)
 const fill=put(a,new T.HemisphereLight(0xdff0ff,0x766783,1.29))
 const sun=put(a,new T.DirectionalLight(0xffe3c7,2.99),-4,5,4)
 const rim=put(a,new T.DirectionalLight(0x62caff,3.25),4,3,-3)
 const floor=box(geo,0,-.111,0,48,.22,54,'#172234')
 for(let i=-13;i<=13;i++){
 box(geo,i*1.75,0,0,.012,.006,50,iron)
 box(geo,0,0,i*1.75,46,.006,.012,iron)
 }
 for(let x of [-1,1])for(let i=0;i<5;i++){
 let z=-3.8*i+3
 box(geo,5.9*x,3.2,z,.35,6.6,.35,iron)
 box(geo,4.2*x,5.6,z,1.94,.086,.12,lit(i%2?gold:mint))
 box(geo,2.28*x,.005,z,.054,.01,3.45,i%2?gold:snow)
 if(!top)box(geo,0,6,z,12,.25,.17,iron)
 }
 if(!venue){
 for(let k=-4;k<5;k++){
 box(geo,k*1.6,3,-7,1.57,7,.18,coal)
 for(let i=0;i<8;i++)box(geo,k*1.6,1.2+i*.63,-6.83,1.54,.027,.14,iron)
 box(geo,k*1.6,4.85,-6.87,1.45,.42,.15,lit(k%2?'#367089':'#eb8544'))
 }
 for(let i of [-1,1]){
 for(let j=0;j<6;j++){
 let z=2-j*1.37
 box(geo,3.9*i,2.31,z,.134,4.62,.11,'#b3471c')
 for(let h=0;h<4;h++){
 box(geo,4.56*i,.24+h*1.09,z,1.4,.118,1.37,iron)
 box(geo,4.61*i,.72+h*1.09,z+.55,1.16,.87,1.14,j%3?coal:'#955a31')
 box(geo,3.99*i,.79+h*1.09,z+.67,.01,.227,.485,rand(j+h)>.55?gold:steel)
 }}
 }
 }
 batch(geo);let motes=dust(a)
 return {a,sun,fill,rim,motes}
}
export function makeSet(name){
 let theatre=['gig','entrance','singer','empty'].includes(name)
 let room1=room(theatre,true),{a,sun,fill,rim,motes}=room1
 let run=()=>{}
 if(name==='hero'||name==='serial'||name==='pair'){
 const rear=group(a);truss(rear,0,3,-3);batch(rear)
 for(let i=-3;i<=3;i++){box(a,i,1.41,-3,.03,2.6,.1,lit(i%2?gold:mint));glow(a,i,1.8,-2.9,.55,4,i%2?gold:mint,.44)}
 let objects=name==='pair'?[fixture(a,-1,0,0,gold,'07'),fixture(a,1,0,.03,mint,'08')]:[fixture(a,0,0,0,name==='serial'?gold:mint)]
 shadow(a,0,.8,4,3,.011,.38,mint)
 run=(t,u)=>{objects.forEach((o,j)=>{
 o.head.rotation.x=-.21+.25*cos(2.87*t+j)
 o.rig.rotation.y=(name==='serial'?.075:.55)*sin(t*1.78+j*3)
 o.halo.material.opacity=.52+.24*cos(t*3);o.cone.material.opacity=.135
 })}
 }
 if(name==='crew'||name==='console'){
 let tara=actor(a);tara.a.position.z=.18
 for(let j of [-1,1]){
 let b=flight(a,1.79*j,0,-2.18,'CREW',steel);b.k.rotation.y=-j*.31
 truss(a,2.63*j,2,-2.49,5,true)
 glow(a,j*1.31,2.49,-1.76,3.61,4.27,j<0?hot:blue,.88)
 }
 let desk=group(a,0,1,.99);desk.rotation.x=-.24
 box(desk,0,0,0,2.42,.16,.95,iron,.049)
 for(let j=0;j<19;j++)for(let k=0;k<5;k++)
 box(desk,j*.118-1.06,.09,.15*k-.342,.085,.045,.104,lit([gold,iron,hot,mint,blue][(k+j*4)%5]))
 batch(desk)
 run=(t,u)=>tara.act(t,-.46+.74*ease(u*1.55),1-ease(u*1.7))
 }
 if(name==='store'||name==='fleet'||name==='gap'||name==='return'){
 let f=[]
 for(let j=0;j<(name==='store'?4:12);j++){
 let x=(j%4-1.5)*2.04,z=1.8-Math.floor(j/4)*2.25
 if(name==='gap'&&j===1){
 for(let i of [-1,1]){
 box(a,x+i*.78,.023,z,.055,.03,1.5,lit(hot))
 box(a,x,.023,z+i*.75,1.6,.03,.056,lit(hot))}
 let l=label(a,'08',x,.037,z,.88,.7,hot);l.rotation.x=-PI/2
 continue}
 let o=fixture(a,x,0,z,name==='store'?gold:j<8?mint:gold,String(name==='store'?j+9:j===1?8:j===7?2:j+1).padStart(2,'0'),false)
 o.rig.scale.setScalar(.82);o.cone.visible=false;o.streak.visible=false;o.halo.scale.setScalar(1.68)
 f.push(o)
 }
 run=(t,u)=>{f.forEach((o,i)=>{o.head.rotation.x=-.56-.19*sin(t*2+i*.6);o.optic.visible=name==='gap'?false:u>.016*i})}
 }
 if(name==='case'||name==='find'||name==='van'){
 const centre=flight(a,0,0,0,name==='find'?'AUDIO':'LX  /  08',name==='find'?snow:gold)
 for(let i of [-1,1]){
 let k=flight(a,i*2.59,0,-1.4,'TOUR',iron).k;k.rotation.y=-i*.25
 flight(a,i*2.6,1.77,-1.4,'LX',gold).k.rotation.y=-i*.25
 }
 if(name==='find'){
 let light=fixture(a,0,1.39,.01);light.rig.scale.setScalar(.59);light.optic.visible=false
 let dark=box(a,0,1.416,.01,2.14,.12,1.47,'#080c12')
 run=(t,u)=>{let k=ease((u-.12)*2.2);centre.lid.rotation.x=-k*1.91;light.rig.position.y=.12+1.41*ease((u-.31)*2.28);light.head.rotation.x=-.36;light.optic.visible=u>.75;light.cone.visible=false}
 }else if(name==='van'){
 const truck=group(a,0,0,-1.24)
 box(truck,0,1.98,-2,4.1,3.64,4.35,'#d0d8de',.12)
 box(truck,0,2,.22,3.77,3.12,.08,coal)
 for(let i=0;i<13;i++)box(truck,0,.53+i*.239,.27,3.62,.218,.05,iron)
 label(truck,'TOUR   /   02',0,2.47,.311,2.48,.49,snow)
 for(let i of [-1,1]){
 box(truck,1.74*i,.712,.336,.29,.187,.08,lit(hot));glow(truck,1.74*i,.708,.42,2,1,hot)
 cyl(truck,1.44*i,.365,-.6,.4,.48,coal,'x')
 }
 batch(truck);shadow(truck,0,0,7,4)
 run=(t,u)=>{truck.position.z=-3.7+ease(u)*2.45;centre.k.position.set(-2.2+ease(u)*.62,0,1)}
 }else run=(t,u)=>{centre.k.position.z=-.45+u;centre.k.rotation.y=.22*sin(t*1.8)}
 }
 if(theatre){
 let metal=group(a),lamps=[],fans=[],leds=[]
 for(let x of [-4.6,4.6])truss(metal,x,2.74,-2.41,5.48,true)
 for(let y of [4.63,5.3])truss(metal,0,y,-2.44,10)
 for(let i=0;i<9;i++){
 let x=(i-4)*1.05,y=4.28,z=-2.44,col=[blue,violet,gold][i%3]
 cyl(metal,x,y,z,.204,.29,coal)
 let head=group(a,x,y-.101,z)
 let fl=glow(head,0,0,.04,1.66,1.66,col,.91)
 beam(head,0,0,0,col,10,1.17,.09)
 lamps.push(head)
 }
 for(let i=-14;i<=14;i++){
 let o=box(a,i*.283,1.64,-3.6,.186,3.21,.06,lit(i%4===0?gold:i%3?blue:violet));leds.push(o)
 }
 for(let i of [-1,1]){
 let o=fixture(a,1.7*i,.027,-.64,gold,i===1?'08':'07')
 o.rig.scale.setScalar(.55);o.cone.scale.z=1.8;o.rig.rotation.y=-i*.91
 o.head.rotation.x=-.324;fans.push(o)
 shadow(a,i*1.49,1,1.21,5,.02,.32,gold)
 }
 batch(metal)
 let singer=actor(a,true)
 let phones=group(a)
 for(let i=0;i<145;i++){
 let x=(rand(i+3)-.5)*14,y=rand(i+122)*1.8+.4
 if(abs(x)>1.36)ball(phones,x,y,-1.2-rand(i)*1.4,.025,.048,.022,lit(i%2?gold:blue),6)
 }
 batch(phones);phones.visible=name!=='empty' 
 singer.a.position.z=.31
 let crowd=group(a)
 for(let i=0;i<155;i++){
 let x=rand(i)*12-6,z=1+rand(i+999)*6,h=.72+.54*rand(22+i)
 if(abs(x)<1.27)continue
 let col=i%3?coal:iron
 cyl(crowd,x,.47,z,.238,h,col,'y',7,.318)
 ball(crowd,x,.579+h/2,z,.182,.229,.196,col,9)
 if(i%3){
 let to=[x+.38*sin(i),h+.98,z-.32];rod(crowd,[x,.31+h/2,z],to,.068,col,6)
 box(crowd,...to,.127,.241,.046,lit([gold,mint,snow][i%3]))}
 }
 batch(crowd);crowd.visible=name!=='empty'
 singer.a.visible=name!=='empty'
 if(name==='entrance'){
 label(a,'GATE   03',0,3.48,-2.46,3.5,.72,coal,gold)
 for(let i of [-1,1])box(a,i*1.97,1.63,-2.57,.094,3.27,.13,lit(gold))
 }
 run=(t,u)=>{
 phones.position.y=.058*sin(t*4.5);let gate=name==='entrance',on=!gate||t>30.21
 const dark=gate&&!on
 sun.intensity=dark?.14:2.05;fill.intensity=dark?.18:1.16;rim.intensity=dark?.24:3
 lamps.forEach((o,i)=>{o.rotation.set(.534+.254*cos(i+.84*t),sin(t*1.4+i*.81)*.88,0);o.visible=!gate&&name!=='empty'})
 leds.forEach((o,i)=>{o.visible=!gate&&name!=='empty';o.scale.y=.12+.76*abs(sin(t*2.55+i*.22));o.position.y=o.scale.y*1.61})
 fans.forEach((o,i)=>{o.optic.visible=on;o.halo.material.opacity=on?.98:0;o.rig.rotation.y=(i? -1:1)*(.54+.45*ease((t-30.21)/.72));o.head.rotation.x=-.34+.138*sin(t*2.1+i)})
 singer.a.position.z=gate?-.45+1.9*ease((t-29.7)/4.6):.31
 singer.act(t,.32*sin(1.68*t),0,gate&&on?1:0)
 crowd.position.y=.059*cos(6*t)
 }}
 return {a,update(t,u){motes.rotation.y=t*.042;run(t,u)}}
}
