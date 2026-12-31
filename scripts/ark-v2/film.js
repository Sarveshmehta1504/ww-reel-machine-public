import * as T from 'three'
import {flood} from './water.js'
let water,cut,rim
import {armor} from './armor.js'
import {soldier} from './crew.js'
import {v,R,load,valley,shade,mist} from './valley.js'
import words from './captions.json'
const {sin,cos,PI,abs,exp,min,max,sqrt}=Math
const sat=x=>min(1,max(0,x)),mix=(a,b,u)=>a+(b-a)*u,frac=(t,a,b)=>sat((t-a)/(b-a))
function ease(t,a,b){let u=frac(t,a,b);return u*u*(3-2*u)}
let r,cam,field,town,interior,g,out,driver,crew,group,tanks,ark,dust,smoke,grain,world
function light(color,i,d,x,y,z){
 const l=new T.PointLight(color,i,d);l.position.set(x,y,z);town.scene.add(l)
 const sprite=new T.Sprite(new T.SpriteMaterial({map:mist(),color,opacity:.62,blending:T.AdditiveBlending,depthWrite:false}))
 sprite.scale.setScalar(2.6);sprite.position.copy(l.position);town.scene.add(sprite)
 return {l,sprite}
}
let lamps=[]
window.init=async W=>{
 await load()
 document.fonts.add(await new FontFace('Title','url(maps/inter-800.woff2)').load())
 r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 r.setSize(W,Math.round(W*16/9));r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap
 cam=new T.PerspectiveCamera(45,9/16,.07,365)
 out=document.createElement('canvas');out.width=W;out.height=r.domElement.height;g=out.getContext('2d',{alpha:false})
 g.scale(W/1080,out.height/1920)
 field=valley();town=valley(true)
 water=flood(field.scene)
 for(let set of [field,town]){
   set.rim=new T.DirectionalLight(0xffdcab,1.1)
   set.rim.position.set(6,5,-14);set.scene.add(set.rim)
   set.sun.shadow.mapSize.setScalar(3072)
   set.sun.shadow.normalBias=.032
 }
 cut=document.createElement('canvas');cut.width=W;cut.height=out.height
 group=new T.Group();field.scene.add(group)
 ark=armor();group.add(ark);shade(ark,10,5)
 tanks=Array.from({length:6},()=>{let m=armor(false);group.add(m);shade(m,8,4.3);return m})
 driver=soldier();ark.add(driver)
 crew=[soldier('helmet',1),soldier('helmet',2),soldier('helmet',3),soldier('mechanic',1),soldier('beret',2),soldier('beret',0)]
 crew.forEach(c=>{group.add(c);shade(c,1.1,.66)})
 lamps=[light(0xff7b23,85,12,-6.25,4.22,-2.7),light(0xff8d25,95,13,5.12,4.22,-2.7),light(0xff9138,18,6,.2,3,-.5)]
 smoke=mist()
 dust=Array.from({length:100},()=>{let a=new T.Sprite(new T.SpriteMaterial({map:smoke,transparent:true,depthWrite:false,color:0xe4c495}));group.add(a);return {a,u:R(),speed:R(.55,1.4),s:R(-1,1),rot:R(-PI,PI)}})
 let cv=document.createElement('canvas');cv.width=cv.height=336;let c=cv.getContext('2d'),b=c.createImageData(336,336)
 for(let i=0;i<b.data.length;i+=4){let k=R()*255;b.data.set([k,k,k,8],i)}
 c.putImageData(b,0,0);grain=g.createPattern(cv,'repeat')
}
function view(at,eye,fov=44,shake=0,roll=0){
 cam.position.copy(eye);cam.fov=fov;cam.lookAt(at);cam.rotateZ(roll)
 cam.rotateX(shake*sin(now*91));cam.rotateY(.8*shake*cos(now*69));cam.updateProjectionMatrix()
}
let now
function orbit(x,y,z,d,a,p,fov,shake,roll){
 const to=v(x,y,z)
 view(to,to.clone().add(v(d*cos(a)*cos(p),d*sin(p),d*sin(a)*cos(p))),fov,shake,roll)
}
function drive(m,x,z=0,h=0,tilt=0,yaw=0){
 m.visible=true;m.position.set(x,h,z);m.rotation.set(0,yaw,tilt,'YXZ')
 if(m!==ark)m.userData.pose(x)
}
function act(i,x,y,z,mood='calm',gesture='idle',flip=false){
 let c=crew[i];c.visible=true;c.position.set(x,y,z);c.userData.flip=flip;c.userData.gaze=i===1?-.6:i===0?.79:-.24;c.userData.pose(now+i*.18,mood,gesture,cam)
}
function hatch(mood='calm',gesture='idle',dip=0){
 driver.visible=dip<1;ark.userData.open(driver.visible)
 driver.userData.flip=now>=34&&now<36
 driver.userData.gaze=now>35&&now<36?.72:sin(now*3.4)*.57
 let cut=.66+dip*1.12
 driver.userData.crop=cut
 let up=v(0,1,0).applyQuaternion(cam.quaternion).applyQuaternion(ark.quaternion.clone().invert())
 driver.position.set(1.79,2.215,0).addScaledVector(up,-cut)
 driver.userData.pose(now,mood,gesture,cam)
}
function puff(origin,t,n=0,count=30,repeat=false,intensity=1){
 for(let i=n;i<n+count;i++){
 let {a,u,s,speed,rot}=dust[i],p=repeat?(u+t*.72)%1:(t-u*.2)*speed*.77
 if(p<0||p>=1)continue
 a.visible=true
 a.position.copy(origin).add(v(repeat?-p*4:cos(rot)*p*2.45,.14+p*speed*1.55,s*1.32+sin(rot)*p*1.38))
 a.material.opacity=(1-p)**1.65*intensity*.52;a.material.rotation=rot+p
 a.scale.setScalar((.64+3.1*p)*speed)
 }
}
function dive(time,fast=false){
 const x=min(0,-13.65+time*3.59),hit=time-3.8
 // The bow pivots over the lip, touches down first, and the stern follows.
 let angle=-.52*ease(x,-7.1,-5.78)+.205*ease(x,-5.78,-3.6)+.315*ease(x,-3.6,0)
 let y=x<-5.7?max(-2.2-3.47*sin(angle),min(0,(x+6.68)*Math.tan(angle))):-2.2-3.47*sin(angle)
 if(hit>=0){angle+=.031*exp(-7*hit)*sin(21*hit);y=-2.2+.125*exp(-5*hit)*abs(sin(19*hit))}
 let z=fast?-3.35*(1-ease(time,.73,2.34)):0
 drive(ark,x,z,y,angle,fast?-.48*(ease(time,.73,1.23)-ease(time,1.69,2.34)):0)
 ark.userData.pose(x)
 puff(v(x-3,y,z),time,0,24,true,.55)
 puff(v(x+3,-2.13,z),time-2.21,24,32,false,1.3)
 puff(v(-3,-1.96,z),hit,56,40,false,1.4)
 return {x,z,y,shake:.002+.022*exp(-9*abs(hit))+.014*exp(-10*abs(time-2.22))}
}
function observers(t,end=false){
 const u=end?frac(t,51.5,54.6):frac(t,30,34)
 orbit(-11, end?1.73:.99,6.1,end?7.94-u:8.4-3.26*ease(u,0,.96),end?1.47+.27*u:1.21+.56*u,end?.06:.89-.62*ease(u,0,1),49)
 act(0,-11.94+(end?0:.23)*ease(u,0,.4),.04,6.59,end?'happy':u<.38?'worried':'shock',end?'wave':u<.36?'walk':'point')
 act(1,-10.93,.04,end?5.79:5.22,end?'smug':u>.42?'worried':'calm',end?'salute':'idle')
 act(2,-10.06,.04,6.12,end?'happy':'shock',end?'wave':'idle',true)
}
function lightSet(a,x,y,z,night){
 let {sun,hemi,scene}=a
 sun.target.position.set(x,y,z);sun.position.copy(sun.target.position).add(night?v(-6,18,12):a===town?v(-15,20,29):v(-30,21,13))
 sun.color.set(night?0x756ae2:0xffdd9e);sun.intensity=night?1.06:a===town?3.35:4.72
 hemi.color.set(night?0x7365bb:0xb4caff);hemi.groundColor.set(night?0x673047:0x977f86);hemi.intensity=night?1.02:1.22
 scene.fog.color.set(night?0x362044:0xb2bad6)
 a.rim.color.set(night?0x7878ed:0xffddaa)
 a.rim.intensity=night?.48:a===town?.67:1.14
 scene.fog.density=night?.03:.0095
 lamps.forEach(({l,sprite})=>{l.visible=sprite.visible=night})
}
function compose(t){
 const shop=t>=14.5&&t<24.5
 world=shop?town:field
 if(group.parent!==world.scene)world.scene.add(group)
 for(let a of [...tanks,ark,...crew,driver])a.visible=false
 dust.forEach(e=>e.a.visible=false)
 ark.userData.open(false);ark.userData.release(ease(t,35.39,35.77))
 let focus=0
 water(t>=24.5&&t<30?(t-24.5)*.744:t,t<5.5||t>=5.5&&t<12.44||t>=24.5&&t<30||t>=34&&t<42.5||t>=46.5&&t<51.5)
 if(t<5.5){
 const {x,z,y,shake}=dive(t)
 focus=x;let u=frac(t,0,5.5)
 const zc=ease(t,.23,3.9)
 orbit(x+.02-.43*zc,y+2.32,0,18.95+3.3*zc,.755-.20*zc,.235+.56*zc,46,shake,-.075*(1-zc))
 hatch(t<2?'calm':t<3.9?'worried':'smug','idle')
 tanks.slice(0,3).forEach((m,i)=>drive(m,-19.7-i*10))
 }else if(t<10.5){
 let a=ease(t,5.5,7.94),b=ease(t,7.78,10.5)
 focus=-13
 tanks.forEach((m,i)=>drive(m,-13-9.7*i-1.7*(1-a)))
 view(v(-12-8*a+15*b,1,0),v(-4.9+12*a+11*b,3.65+15*a+6*b,5.5-3.5*a+2.2*b),48,.0007,.024*sin(t*2.5))
 for(let i=0;i<3;i++)puff(v(-17-9.7*i,0,0),t,25+i*22,22,true,.57)
 if(t<7.35)puff(v(-17,0,0),t,0,22,true,.5)
 }else if(t<14.5){
 let u=frac(t,10.5,14.5);focus=-10
 tanks.forEach((m,i)=>drive(m,-13-9.7*i))
 if(t<12.44){
 orbit(-5.94,-.4,0,26-(t-10.5)*4.7,.27+.42*u,1.08-.6*u,49)
 }else{
 view(v(-10.72,1.06,5.4),v(-7.8-2.28*u,6.83-3.4*u,13.1-1.46*u),48)
 }
 act(0,-11.8,.03,5.95,'worried','point');act(1,-10.66,.03,6,'shock');act(2,-10,.03,5.24,'calm','salute')
 }else if(shop){
 const u=frac(t,14.5,21),night=t>=21,b=frac(t,21,24.5)
 drive(ark,0)
 let tilt=.045+.28*ease(t,18.7,20.6)
 ark.userData.pose(0,tilt,tilt)
 if(t<18.62)orbit(.44,2.75,0,15.25-8.64*ease(t,14.5,18.66),.27+1.44*u,.16+.29*u,46)
 else if(!night)orbit(.45,2.51,0,9+10*ease(t,18.62,21),.62-.35*u,.45+.42*u,50)
 else orbit(1.58,2.65,0,18-9.3*ease(b,.04,1),3.04-.54*b,1.41-.71*b,46)
 hatch(night?'worried':'happy',night?'tea':'idle')
 act(3,.31,2.26,night?-1.08:-.83,night?'calm':'happy',night?'idle':'point')
 act(4,-.98,2.25,.68,'smug',night?'salute':'idle',true)
 if(night)act(5,-2.22,2.24,-.35,'calm','wave')
 }else if(t<30){
 const local=(t-24.5)*.744
 const {x,y,z,shake}=dive(local,true);focus=x
 const u=frac(t,24.5,30)
 orbit(x+.37,y+2.37,z,19.62-3.44*u,3.22-.47*u,.68+.18*sin(PI*u),47,shake)
 hatch('calm')
 tanks.forEach((m,i)=>drive(m,-16.9-10*i,1.12))
 puff(v(-18,0,1.12),t,57,24,true,.88)
 }else if(t<34||t>=51.5){
 focus=-11;drive(ark,0,0,-2.2);ark.userData.pose(0,t>51?0:1.36,t>51?0:1.36)
 tanks.forEach((m,i)=>drive(m,-15-10*i,0))
 observers(t,t>51)
 }else if(t<42.5){
 drive(ark,0,0,-2.2)
 const a=t-36.9,b=t-38.1
 function drop(x){return 1.36*(1-sat(1+x/1.04)**2)+.049*abs(sin(19*max(0,x)))*exp(-6*max(0,x))}
 ark.userData.pose(0,drop(a),drop(b))
 const shake=.027*exp(-11*min(abs(a),abs(b)))
 let x=-13+3.13*max(0,t-38.55)
 tanks.forEach((m,i)=>drive(m,x-10*i))
 if(t<35.97)orbit(1.65,.46,0,4.44-1.14*frac(t,34,36),1.04+ease(t,34,36)*.46,.43,45)
 else if(t<39){
 let u=frac(t,36,39)
 orbit(.1,.32,0,22.3+4.2*u,.29+.24*u,.67+.32*u,50,shake)
 }else if(t<40.74){
 view(v(x+2.19,1,0),v(x+8.1,3.2-.75*(t-39),5.16),47,.0018)
 }else{
 let k=ease(t,40.74,42.5)
 view(v(x+1.09-1.21*k,1.03-.44*k,.46),v(x+3.7-3.6*k,1.86-1.44*k,6.26-1.65*k),47,.003)
 }
 hatch(t<35.5?'calm':'smug',t>35.18&&t<35.79?'pull':'idle',ease(t,39,39.6))
 puff(v(7.48,0,0),a,0,38,false,1.72);puff(v(-7.48,0,0),b,38,38,false,1.72)
 if(t>=39)puff(v(x-3,.13,0),t,76,24,true,.44)
 }else{
 let u=frac(t,46.5,51.5)
 drive(ark,0,0,-2.2);ark.userData.pose(0,0,0)
 tanks.forEach((m,i)=>drive(m,10.2+3.5*(t-46.5)-10*i))
 orbit(0,0,0,26.4+19.4*u,2.34+.43*u,.91-.14*u,48)
 }
 lightSet(world,focus,0,0,shop&&t>=21)
 return world.scene
}
import {cabin} from './cabin.js'
function label(text,y,size,color='#fff',stroke=9,face='Title'){
 g.save();g.font=size+'px '+face;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=stroke;g.fillStyle=color
 if(stroke){
 g.shadowColor='#0c0810';g.shadowBlur=9*out.width/1080;g.shadowOffsetY=7*out.width/1080;g.strokeStyle='#16141e';g.strokeText(text,540,y,976)
 g.shadowBlur=g.shadowOffsetY=0}
 g.fillText(text,540,y,976);g.restore()
}
function finish(t){
 g.save()
 const vintage=t>47.17&&t<49.14
 if(vintage){
 g.fillStyle='#e4d5af';g.fillRect(0,0,1080,1920)
 label('C H U R C H I L L   A R K    /    I T A L Y    1 9 4 4',94,32,'#23170e',0,'monospace')
 g.filter='grayscale(1) sepia(.27) contrast(1.45)'
 g.drawImage(r.domElement,53,165,974,1700)
 }else{
 g.filter='contrast(1.12) saturate(1.12) brightness(1.04)'
 g.drawImage(r.domElement,0,0,1080,1920)
 }
 g.filter='none'
 if(t>=5.04&&t<5.5){
  const h=1920*(1-ease(t,5.04,5.5))
  g.drawImage(cut,0,h-1920,1080,1920)
 }
 if(t>29.36&&t<30){
   let p=ease(t,29.36,29.9),b=ease(t,29.86,30)
   let path=new Path2D();path.rect(0,0,1080,1920)
   let w=1100-560*p+950*b
   path.roundRect(540-w,940-w*.84,2*w,1.7*w,w*.67)
   g.fillStyle='#181512';g.fill(path,'evenodd')
 }
 let d=g.createRadialGradient(540,875,340,540,890,1150)
 d.addColorStop(0,'#14152a00');d.addColorStop(.74,'#08091924');d.addColorStop(1,'#10081779')
 g.fillStyle=d;g.fillRect(0,0,1080,1920)
 g.fillStyle='#272142';g.globalCompositeOperation='screen';g.globalAlpha=.22;g.fillRect(0,0,1080,1920)
 g.restore()
 g.save();g.translate(-Math.floor(117*t)%336,-Math.floor(211*t)%336);g.fillStyle=grain;g.fillRect(0,0,1520,2340);g.restore()
 if(t>=51.5){
 let u=ease(t,51.5,51.78)
 g.save();g.translate(0,90*(1-u));g.globalAlpha=u
 label('CHURCHILL',341,137,'white',15);label('ARK',548,310,'#ffbd51',18)
 g.restore()
 }
 // Accelerate the cut into the illustrated archive print.
 if(t>=47.17&&t<47.44){
  g.save();g.globalAlpha=.89*(1-frac(t,47.17,47.44))**2;g.fillStyle='#fff4cd';g.fillRect(0,0,1080,1920);g.restore()
 }
 let word=words.find(w=>w[0]<=t&&t<w[1])
 if(word&&!window.hideCaptions){
 let k=frac(t,word[0],word[0]+.133)
 label(word[2],(t>=51.5?1456:t>=21&&t<24.5?1475:1344)+8*(1-k),72+4*sin(k*PI))
 }
}
window.paint=(t,preview=false)=>{
 now=t
 let scene
 if(t>=42.5&&t<46.5){interior??=cabin();interior.userData.pose(t-42.5,cam);scene=interior}
 else{cam.near=.07;cam.far=365;scene=compose(t)}
 // Two moving stages share the screen briefly as the story hands off to the column.
 if(t>=5.04&&t<5.5){
  r.render(scene,cam);cut.getContext('2d').drawImage(r.domElement,0,0);now=5.5;scene=compose(now)
 }
 r.render(scene,cam)
 finish(t)
 if(preview)return out
 return out.toDataURL('image/jpeg',.934).split(',')[1]
}
