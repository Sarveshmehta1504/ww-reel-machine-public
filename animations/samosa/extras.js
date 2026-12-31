import Two from 'two.js'
import Konva from 'konva'
import Zdog from 'zdog'
import lottie from 'lottie-web/build/player/lottie_light_canvas.js'
import {PerspectiveCamera,Vector3,Euler} from 'three'
import {eases} from 'animejs/easings/eases'
import {easeOutBack} from '@motion-canvas/core/lib/tweening/timingFunctions.js'
export const sat=t=>Math.min(1,Math.max(0,t)),pop=t=>easeOutBack(sat(t)),ease=t=>eases.inOutCubic(sat(t))
let sun,layer,bell,tick,icon
export function setup(){
 sun=new Two({type:Two.Types.canvas,width:1200,height:1200,ratio:1})
 for(let i=0;i<26;i++){
   let a=i*Math.PI/13
   let path=sun.makePath(600,600,600+610*Math.cos(a),600+610*Math.sin(a),600+610*Math.cos(a+.111),600+610*Math.sin(a+.111),false)
   path.fill='white';path.noStroke()
 }
 sun.update()
 layer=new Konva.Layer({listening:false})
 layer.getCanvas().setSize(660,950)
 bell=new Zdog.Illustration({element:document.createElement('canvas'),resize:false,zoom:1})
 bell.setSize(260,260)
 new Zdog.Hemisphere({addTo:bell,diameter:154,color:'#ffc431',stroke:7,backface:'#c54e20',rotate:{x:Math.PI/2}})
 new Zdog.Ellipse({addTo:bell,diameter:173,stroke:17,color:'#fff1ae',rotate:{x:Math.PI/2}})
 new Zdog.Shape({addTo:bell,translate:{y:-80},stroke:29,color:'#fb6339'})
 new Zdog.Shape({addTo:bell,translate:{y:13},stroke:45,color:'#fc6946'})
 icon=document.createElement('div');icon.style.cssText='width:180px;height:180px;position:absolute;left:-500px';document.body.appendChild(icon)
 tick=lottie.loadAnimation({container:icon,renderer:'canvas',loop:false,autoplay:false,animationData:{
 v:'5.9.0',fr:30,ip:0,op:32,w:180,h:180,assets:[],layers:[{ty:4,ind:1,sr:1,st:0,ip:0,op:32,
 ks:{o:{k:100},r:{k:0},p:{k:[0,0,0]},a:{k:[0,0,0]},s:{k:[100,100,100]}},
 shapes:[{ty:'sh',ks:{a:0,k:{c:false,v:[[32,91],[73,131],[149,49]],i:[[0,0],[0,0],[0,0]],o:[[0,0],[0,0],[0,0]]}}},
 {ty:'st',c:{k:[1,1,.94,1]},w:{k:23},lc:2,lj:2,o:{k:100}},
 {ty:'tm',s:{k:0},e:{a:1,k:[{t:0,s:[0],e:[100],i:{x:[.6],y:[1]},o:{x:[.3],y:[0]}},{t:11,s:[100]}]},o:{k:0},m:1}]}]}})
}
export function rays(c,t){c.save();c.translate(270,472);c.rotate(t*.12);c.globalAlpha=.14;c.drawImage(sun.renderer.domElement,-600,-600,1200,1200);c.restore()}
export function ding(c,t,x,y,d){
 bell.rotate.y=t;bell.rotate.x=.29;bell.rotate.z=.4*Math.sin(t*15);bell.updateRenderGraph()
 c.drawImage(bell.element,x-d/2,y-d/2,d,d)
}
export function check(c,t,x,y,d){
 tick.goToAndStop(Math.min(30,Math.max(0,t*30)),true)
 c.drawImage(icon.firstChild,x-d/2,y-d/2,d,d)
}
export function chat(c,t){
 layer.destroyChildren()
 function box(x,y,width,height,fill,cornerRadius=24){layer.add(new Konva.Rect({x,y,width,height,fill,cornerRadius}))}
 function label(x,y,text,fontSize,fill='#122f34',width=495,align='left'){
 layer.add(new Konva.Text({fontFamily:'DM',x,y,fontSize,text,fill,width,align}))}
 const mint='#c5ffcc',green='#046953',ink='#102f35'
 box(0,0,660,950,'#f1ebd9',52)
 for(let k=0;k<100;k++)box(28+k%10*66,(k/10|0)*90+50,6,6,'#ddcfb5',4)
 box(0,0,660,144,green,[52,52,0,0])
 label(108,38,'Raju Samosa',48,'#fff')
 label(110,91,'Business account',26,'#b3f2db')
 label(43,30,'‹',72,'#fff')
 let dy=65*(1-pop((t-17.3)/.34))
 if(t>=17.3){
 box(104,179+dy,516,100,mint)
 if(t<18.5)label(146,193+dy,'.'.repeat(1+Math.floor(4*t)%3),66)
 else label(127,206+dy,'100 samose milenge?',43)}
 if(t>=20){
 let y=303+65*(1-pop((t-20)/.32))
 box(35,y,564,263,'#fff')
 label(68,y+26,'MENU    /    AUTO-REPLY',27,green)
 label(68,y+76,'Aloo samosa',49,ink)
 label(68,y+142,'₹15 each   ×   100',36)
 label(68,y+197,'Total     ₹1,500',39,green)}
 if(t>=21.66){
 const y=590+65*(1-pop((t-21.66)/.36))
 box(35,y,586,183,'#fff');label(66,y+24,'Choose pickup time',36)
 for(let j=0;j<2;j++){
 const on=j===1&&t>=22.94
 box(59+j*273,y+82,258,77,on?green:'#cceee6',17)
 label(59+j*273,y+102,['1 PM','2 PM'][j],38,on?'white':green,258,'center')}
 if(t>22.94){box(245,799,374,101,mint);label(284,829,'Pickup at 2 PM',41)}
 }
 layer.drawScene()
 c.drawImage(layer.getCanvas()._canvas,-165,-237.5,330,475)
}
const camera=new PerspectiveCamera(55,9/16,.1,3000)
camera.position.z=900;camera.updateMatrixWorld()
export function confetti(c,t){
 if(t<0)return
 for(let i=0;i<65;i++){
 let a=i*7.5528,u=t-(i%7)*.03;if(u<0)continue
 const base=new Vector3(Math.sin(a)*u*560,-40+(340+210*Math.cos(a*4))*u-371*u*u,Math.cos(a)*u*250)
 const rot=new Euler(i+8*u,3*u+a,u*4+i)
 c.beginPath()
 for(let [x,y] of [[-6,-12],[6,-12],[6,12],[-6,12]]){
 let p=new Vector3(x,y,0).applyEuler(rot).add(base).project(camera)
 c.lineTo(270+270*p.x,480-480*p.y)}
 c.fillStyle=['#db4133','#ffe77a','#06ac98','#fff6df'][i%4];c.fill()
 }
}
