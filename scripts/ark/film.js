import * as T from 'three'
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
 for(let i=0;i<b.data.length;i+=4){let k=R()*255;b.data.set([k,k,k,13],i)}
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
 let c=crew[i];c.visible=true;c.position.set(x,y,z);c.userData.flip=flip;c.userData.pose(now+i*.18,mood,gesture,cam)
}
function hatch(mood='calm',gesture='idle',dip=0){
 driver.visible=dip<1;ark.userData.open(driver.visible)
 driver.userData.flip=gesture==='pull'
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
 orbit(-11, end?1.73:.99,6.1,end?7.44-u:6.9-2.4*u,.98+.82*u,end?.047:.43-.26*u,49)
 act(0,-11.96,.04,6,end?'happy':u<.38?'worried':'shock',end?'wave':'point')
 act(1,-10.88,.04,5.95,end?'smug':u>.42?'worried':'calm',end?'salute':'idle')
 act(2,-9.99,.04,6.22,end?'happy':'shock',end?'wave':'idle',true)
}
function lightSet(a,x,y,z,night){
 let {sun,hemi,scene}=a
 sun.target.position.set(x,y,z);sun.position.copy(sun.target.position).add(v(-32,22,9))
 sun.color.set(night?0x7683fd:0xffe0a3);sun.intensity=night?1.27:4.12
 hemi.color.set(night?0x7670bc:0xe4ebff);hemi.groundColor.set(night?0x673047:0x977f86);hemi.intensity=night?.94:1.15
 scene.fog.color.set(night?0x362044:0xbcb7c6)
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
 if(t<5.5){
 const {x,z,y,shake}=dive(t)
 focus=x;let u=frac(t,0,5.5)
 orbit(x+1.16-1.1*u,y+2.64,0,8.86+9.2*u,1.02-.35*sin(PI*u),.19+.68*u,49,shake,-.08*(1-u))
 hatch(t<2?'calm':t<3.9?'worried':'smug','idle')
 tanks.slice(0,3).forEach((m,i)=>drive(m,-19.7-i*10))
 }else if(t<10.5){
 let a=ease(t,5.5,7.94),b=ease(t,7.78,10.5)
 focus=-13
 tanks.forEach((m,i)=>drive(m,-13-9.7*i-1.7*(1-a)))
 view(v(-13-7*a+15*b,1,0),v(-7-2*a+11*b,4.4+20*a+10*b,5.6+5*a-3*b),49)
 if(t<7.35)puff(v(-17,0,0),t,0,22,true,.5)
 }else if(t<14.5){
 let u=frac(t,10.5,14.5);focus=-10
 tanks.forEach((m,i)=>drive(m,-13-9.7*i))
 if(t<12.44){
 orbit(-6.54,-.6,0,22.7-(t-10.5)*2.6,.21+.24*u,.98-.23*u,51)
 }else{
 view(v(-10.72,1.06,5.4),v(-8.5-.83*u,2.67,12.6-1.9*u),47)
 }
 act(0,-11.8,.03,5.95,'worried','point');act(1,-10.66,.03,6,'shock');act(2,-10,.03,5.24,'calm','salute')
 }else if(shop){
 const u=frac(t,14.5,21),night=t>=21,b=frac(t,21,24.5)
 drive(ark,0)
 let tilt=.045+.28*ease(t,18.7,20.6)
 ark.userData.pose(0,tilt,tilt)
 if(t<18.62)orbit(.44,2.75,0,15.8-8.4*ease(t,14.5,18.66),.4+1.18*u,.18+.29*u,47)
 else if(!night)orbit(.45,2.51,0,9+10*ease(t,18.62,21),.62-.35*u,.45+.42*u,50)
 else orbit(1.58,2.65,0,13-6*b,2.94-.39*b,1.35-.69*b,46)
 hatch(night?'worried':'happy',night?'tea':'idle')
 act(3,.31,2.26,night?-1.08:-.83,night?'calm':'happy',night?'idle':'point')
 act(4,-.98,2.25,.68,'smug',night?'salute':'idle',true)
 if(night)act(5,-2.22,2.24,-.35,'calm','wave')
 }else if(t<30){
 const local=(t-24.5)*.744
 const {x,y,z,shake}=dive(local,true);focus=x
 const u=frac(t,24.5,30)
 orbit(x+.37,y+2.37,z,16+2*sin(u*PI),3.37-.94*u,1.06-.44*u,48,shake)
 hatch('calm')
 tanks.forEach((m,i)=>drive(m,-16.9-10*i,1.12))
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
 if(t<35.97)orbit(1.65,.46,0,4.44-1.14*frac(t,34,36),1.27+frac(t,34,36)*.22,.43,45)
 else if(t<39){
 let u=frac(t,36,39)
 orbit(.1,.32,0,18.1+4.3*u,.41+.15*u,.83+.25*u,53,shake)
 }else if(t<40.74){
 view(v(x+2.19,1,0),v(x+7.7,3.1,4.88),47,.0018)
 }else{
 view(v(x+.53,1.13,.46),v(x+3,1.61,6.2-1.26*frac(t,40.7,42.5)),46,.004)
 }
 hatch(t<35.5?'calm':'smug',t>35.18&&t<35.79?'pull':'idle',ease(t,39,39.6))
 puff(v(7.48,0,0),a,0,38,false,1.72);puff(v(-7.48,0,0),b,38,38,false,1.72)
 if(t>=39)puff(v(x-3,.13,0),t,76,24,true,.44)
 }else{
 let u=frac(t,46.5,51.5)
 drive(ark,0,0,-2.2);ark.userData.pose(0,0,0)
 tanks.forEach((m,i)=>drive(m,10.2+3.5*(t-46.5)-10*i))
 orbit(0,0,0,25.4+17*u,2.47+.46*u,.86+.16*u,49)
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
 g.filter='grayscale(1) sepia(.27) contrast(1.26)'
 g.drawImage(r.domElement,53,165,974,1700)
 }else{
 g.filter='contrast(1.1) saturate(1.16)'
 g.drawImage(r.domElement,0,0,1080,1920)
 }
 g.filter='none'
 let d=g.createRadialGradient(540,875,340,540,890,1150)
 d.addColorStop(0,'#14152a00');d.addColorStop(.74,'#08091924');d.addColorStop(1,'#10081779')
 g.fillStyle=d;g.fillRect(0,0,1080,1920)
 g.fillStyle='#272142';g.globalCompositeOperation='screen';g.globalAlpha=.19;g.fillRect(0,0,1080,1920)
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
 label(word[2],(t>=51.5?1456:t>=21&&t<24.5?1475:1344)+8*(1-k),74+4*sin(k*PI))
 }
}
window.paint=(t,preview=false)=>{
 now=t
 let scene
 if(t>=42.5&&t<46.5){interior??=cabin();interior.userData.pose(t-42.5,cam);scene=interior}
 else{cam.near=.07;cam.far=365;scene=compose(t)}
 r.render(scene,cam)
 finish(t)
 if(preview)return out
 return out.toDataURL('image/jpeg',.965).split(',')[1]
}
