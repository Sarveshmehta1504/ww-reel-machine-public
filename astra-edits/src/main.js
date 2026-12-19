import { edit } from '../edit.js'
import {coronation} from './crown.js'
import {cathedral} from './nave.js'
import {finale} from './wings.js'
import {universe} from './cosmos.js'
import {T,time,scene,cam,effects,render,s,mix,ramp,PI,pow,cos,sin,exp,abs,group,paper,sheet,color,mesh,solid} from './core.js'
import {face} from './sculpture.js'
const N=1186
const label=sheet(scene,paper(1750,840,(c,w,h)=>{
 c.textAlign='center';c.fillStyle='#fff5e6';c.shadowBlur=37;c.shadowColor='black';c.shadowOffsetY=9
 c.font='448px Didot, "Bodoni 72", serif';c.fillText(edit.name,875,440,1638)
 c.font='264px Didot, "Bodoni 72", serif';c.fillText(edit.edition,875,732,426)
 c.fillRect(296,636,340,5);c.fillRect(1114,636,340,5)
}),1,.48)
label.material.color.setRGB(6.7,6.5,6.3);label.material.depthTest=false;label.renderOrder=55
// Frame cues drive camera, simulation and photographic transitions separately.
const cues=[
[0,0],[10,.166],[51,.76],[68,1.16],[79,1.53],[85,1.72],[95,1.87],[120,2.14],[122,2.33],[149,2.68],[159,2.84],
[167,2.937],[186,3.22],[199,3.36],[236,3.98],[293,4.926],[311,5.09],[319,5.34],[354,5.79],
[405,6.569],[450,7.35],[458,7.4],[529,8.45],[607,9.85],[644,10.59],[681,11.25],[751,12.67],[829,14.018],[887,15.29],[903,15.47],[941,15.98],[977,16.56],[1014,16.921],[1051,17.56],[1100,18.36],[1125,19],[1186,20.0167]]
function mapFrame(n){for(let i=1;i<cues.length;i++){const [b,x]=cues[i];if(n<=b){const [a,y]=cues[i-1];return mix(y,x,(n-a)/(b-a))}}return 0}
const peak=(n,k,w)=>exp(-(((n-k)/w)**2))
const fast=[[11,23],[43,61],[67,86],[114,125],[145,158],[162,172],[194,198],[200,218],[229,235],[237,245],[268,277],[296,307],[312,330],[342,355],[446,452],[459,475],[491,500],[519,528],[530,538],[564,576],[592,606],[608,628],[633,657],[661,680],[682,700],[714,724],[738,750],[752,774],[784,799],[811,828],[830,839],[863,884],[904,946],[973,1003],[1012,1050],[1052,1064],[1074,1099],[1101,1107],[1119,1124],[1126,1141],[1158,1167]]
window.frameAt=(frame)=>{
 if((frame>=68&&frame<=85)||(frame>=678&&frame<=690)||(frame>=47&&frame<=53)){
  const samples=7
  for(let i=0;i<samples;i++)photograph(frame,(((i+4)%samples)-3)*.048,i===0?4:i===samples-1?6:5)
 }else if(fast.some(([lo,hi])=>frame>=lo&&frame<=hi)){
  photograph(frame,-.177,1);photograph(frame,.177,2);photograph(frame,0,3)
 }else photograph(frame,0,0)
}
function photograph(frame,shutter,exposure){
 const t=mapFrame(frame+shutter),fx=effects();time.value=t
 for(let g of scene.children)g.visible=false
 cam.position.set(0,0,3);cam.rotation.set(0,0,0)
 if(frame<120||frame>=1125){
  const a=frame>=1125?(frame+shutter-N)/60:t, push=s(1.163,1.73,a), z=s(1.185,1.702,a)
  const flashback=frame>=1125
  const start=s(-.453,-.05,a),out=s(.126,.37,a)
  let d=2.644+.17*sin(a*5.01)-.86*start+1.045*out-.377*s(.62,1.22,a)
  d=mix(d,.182,push)
  d+=.087*peak(frame,48,2.3)-.128*peak(frame,52,4.1)
  let turn=.973*(1-s(-1.08,-.05,a))-.122*start+.145*out-.54*s(.46,1.273,a)+.495*z+.064*peak(frame,46,5)-.165*peak(frame,55,7.9)
  const gaze=face({t:a,dist:d,rot:turn,tilt:.071*sin(a*3.8)-.025-.048*peak(frame,54,6.4),pitch:-.065+.098*sin(a*3),tear:.96-.46*s(.17,.57,a)+.45*s(.57,.94,a),shine:(.73+.25*s(.55,.86,a))*(1-s(1.568,1.86,a)),dy:.088+.037*cos(a*3),zoom:z,fly:1-s(.11,.221,a)+s(.59,.792,a),fx})
  if(a>1.503)universe(a,fx,gaze)
  fx.solar=frame>=10&&frame<14?.963:0
  fx.zoom=.001+.128*peak(frame,77,4.9)+.139*peak(frame,1131,5)+.074*peak(frame,1160,4)+.098*peak(frame,14,3.9)+.058*peak(frame,50,3.7)
  if(frame>=14&&frame<75){
   label.visible=true
   const release=pow(s(65,76,frame+.39*shutter),3)
   label.position.set(-.025*release,cam.position.y-.157-.193*release,cam.position.z-1.01+.186*release)
   label.scale.setScalar(.249+.018*s(16,71,frame)-.007*peak(frame,51,4.))
   label.material.opacity=s(14,22,frame)*pow(1-s(68,75,frame),1.5);fx.lower=label.material.opacity
  }
 }else if(frame<458){
  universe(t,fx)
  if(frame===122||frame===123)fx.flash=.54
  if(frame<175)fx.expo*=1.-.99*peak(frame,160,2.5)
  if(frame>=301&&frame<=314){
   fx.expo=1.-.98*peak(frame,305,2.53)
   if(frame===307||frame===308)fx.flash=1.02
   if(frame===309)fx.expo=.006
  }
  if(frame>447)fx.expo*=1.-.9999*s(447,453,frame)
 }else if(frame<607){
  cathedral(t,fx)
  if(frame<467)fx.spin+=.11*(1.-s(458,467,frame))
 }else if(frame<681){
  coronation(t,fx)
 }else if(frame<751){
  let u=t-11.25
  const lock=1.-s(-.024,.341,u), pullout=1.-pow(1.-s(-.065,.432,u),2.0)
  face({t,zoom:lock,dist:mix(.098,1.53+1.98*s(0,.79,u)-.175*s(.894,1.16,u)-.92*s(1.18,1.44,u),pullout),rot:1.12-1.12*s(.01,.78,u)+.18*s(.785,1.02,u)-.88*s(1.,1.43,u),tilt:.11-.142*u,pitch:-.12+.21*sin(u*3.),warm:s(.0,.59,u),gild:-1.32+2.68*s(.03,.74,u),tear:1-u,shine:.81+1.24*lock,light:1.22,fx})
  fx.flare=.49*peak(frame,680.5,2.4);fx.zoom=.223*(1-s(0,.23,u))+.22*s(1.21,1.43,u);fx.spin=.19*s(1.25,1.43,u)
 }else if(frame<903){
  cathedral(t,fx)
  if(frame>884)fx.expo*=1.-.999*s(884,892,frame)
 }else if(frame<1051||frame>=1100){
  finale(t,fx)
  fx.zoom+=.106*peak(frame,941,3.3)+.081*peak(frame,977,2.4)+.081*peak(frame,1014,3.8)
 }else{
  let u=(frame+shutter-1051)/49
  face({t,dist:1.74+1.31*s(0,.403,u)+.39*u,rot:.358-.67*u,tilt:-.39+.28*u,pitch:.066,split:.00001+.224*pow(s(.317,1.012,u),1.82),tear:.84,pale:1,showHalo:0,shine:.38*(1-s(.12,.49,u)),fx})
  fx.solar=frame>=1067&&frame<1070?.97:0;fx.zoom=.095*(1-s(0,.23,u));fx.bloom=.072;fx.expo=.86
 }
 fx.zoom*=.57;fx.spin*=.51;render(fx,frame,exposure)
}
window.ready=true
