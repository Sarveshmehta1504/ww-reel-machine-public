import {T,pt,rand,sin,cos,PI,tau,cl,ease} from './world.js'
import {mark,ready} from './brand.js'
import {set} from './sets.js'
import font from './sans.woff2'
import lines from './subs.json'
const ivory='#fff4d3',warm='#ffce78'
let c,r,out,cam,shade,vig,cache={}
const cuts=[
 [0,'mail',[-.52,.22,3.57],[.95,.69,8.79],[.03,.13,0],49,-.091],
 [2.85,'bakery',[-2.34,2.67,12.6],[.44,2.533,9.57],[0,2.45,.71],53,.03],
 [4.65,'bakery',[1.525,1.85,9.411],[.529,2.421,8.91],[.02,1.908,1.139],55,-.043],
 [6.54,'tailor',[-.137,3.005,5.68],[-1.12,3.29,5.413],[-.624,2.02,1.04],51,.03],
 [8.43,'tailor',[1.64,2.69,8.8],[-.46,2.399,8.432],[.124,2.074,1],53,.014],
 [11.11,'steps',[1.62,1.58,5.73],[2.21,3.28,6.389],[-1.32,1.111,0],51,.05],
 [13.49,'steps',[-.35,3.081,6.512],[1.62,3.91,5.66],[1.679,3.01,0],55,-.051],
 [15.52,'reveal',[-.51,.17,7.95],[.34,.5,6.731],[0,-.128,0],54,.013],
 [17.86,'clock',[-2.39,.726,7.37],[.04,-.115,9.09],[0,-.16,0],51,-.069],
 [20.97,'party',[-.94,1.86,7.67],[.91,2.404,9.39],[0,1.838,.136],55,-.041],
 [26.54,'final',[-.703,1.03,8.17],[1.201,.156,6.522],[0,-.21,0],55,0],
 [32]]
function label(str,x,y,face,color,max=936){
 c.fillStyle=color;c.textBaseline='middle';c.textAlign='center';c.font=face
 c.fillText(str,x,y,max)
}
function radial(x,y,size,col){
 let g=c.createRadialGradient(x,y,0,x,y,size);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00')
 c.fillStyle=g;c.fillRect(x-size,y-size,size*2,size*2)
}
function glitter(t){
 c.save();c.globalCompositeOperation='lighter'
 for(let i=0;i<136;i++){
 let d=rand(i+210),x=(rand(i+700)*1330+77*t*d)%1330-122,y=((rand(i+50)*2200+2210-t*(13+50*d))%2200+2200)%2200-110
 let k=(.64+.359*sin(t*(1+i%5)+i))*(.45+d*.55),w=(1.8+4*d)*k
 c.globalAlpha=k*.79
 if(i%4===0)radial(x,y,9+w*3,'#ffb04764')
 c.fillStyle=ivory;c.beginPath();c.arc(x,y,w*.64,0,tau);c.fill()
 if(i%8===0){
 c.beginPath();for(let j=0;j<8;j++){let a=j*PI/4,b=j%2?.48:2.89;c.lineTo(x+w*sin(a)*b,y+w*cos(a)*b*1.27)}c.closePath();c.fill()
 }
 }
 c.restore()
}
function firework(t,x,y,R,col,n){
 if(t<-.8||t>2.46)return
 c.save();c.globalCompositeOperation='lighter'
 if(t<0){
 let Y=y+1426*(t*t-.35*t),X=x-103*t
 let g=c.createLinearGradient(X,Y,X,Y+330);g.addColorStop(0,ivory);g.addColorStop(1,col+'00');c.fillStyle=g;c.fillRect(X,Y,5,340);radial(X,Y,55,col);c.restore();return
 }
 radial(x,y,91+R*t,col+Math.round(114*Math.exp(-t*3.8)).toString(16).padStart(2,'0'))
 if(t<.34)radial(x,y,234*(1-t/.34),ivory)
 c.lineCap='round'
 for(let i=0;i<152;i++){
 let a=i*2.4+.21*rand(i+n),v=R*Math.sqrt(1-Math.pow(rand(i+n*333),2))*(.75+.31*rand(i+73)),life=1.23+1.18*rand(i+33)
 if(t>life)continue
 let k=(1-t/life),dx=cos(a)*v,dy=sin(a)*v
 for(let j=0;j<4;j++){
 let b=Math.max(0,t-.054*j),e=Math.max(0,b-.056),B=1-Math.exp(-b*2.3),E=1-Math.exp(-e*2.3)
 c.strokeStyle=j===0&&i%3?ivory:col;c.lineWidth=(j?3.1:5.15)*(.48+.52*k)
 c.globalAlpha=Math.min(1,1.59*k)*(.84+.16*sin(26*t+i))*(1-.222*j)
 c.beginPath();c.moveTo(x+dx*B,y+dy*B+95*b*b);c.lineTo(x+dx*E,y+dy*E+95*e*e);c.stroke()
 }
 }
 c.restore()
}
function year(t,cover=false){
 let h=cover?9.97:t-20.97
 for(let [i,[at,x,y,R,col]] of [[0,473,382,493,'#ff912d'],[1.22,956,734,421,'#ff5961'],[2.34,30,745,344,'#53cbee'],[3.58,689,261,419,'#ffc254'],[5.35,252,448,412,'#ff5961'],[6.26,981,1006,451,'#ffae4a'],[7.48,566,304,481,'#79caff'],[8.85,159,656,439,'#ffb641'],[9.46,867,467,464,'#ff7e57'],[10,477,249,466,'#ffbf47']].entries())firework(h-at,x,y,R,col,i+1)
 radial(524,856,809,'#060b2dec')
 c.save();c.shadowColor='#160b2c';c.shadowBlur=16
 h=cover?7:t-26.54
 c.globalAlpha=ease(h*4)
 label('Happy',518,469+52*(1-ease(h*1.6)),'bold 166px "Snell Roundhand",Baskerville',ivory,756)
 label('New Year',520,683+31*(1-ease(h*1.6)),'bold 186px "Snell Roundhand",Baskerville',ivory,900)
 c.shadowBlur=0
 for(let i=0;i<4;i++){
 let u=ease((h-.135-i*.083)*1.98),x=208+i*211,y=994+97*(1-u)
 c.globalAlpha=u
 let g=c.createLinearGradient(0,y-149,0,y+111)
 for(let [k,v] of [[0,'#ffce69'],[.18,'#fffbcb'],[.44,'#f4b341'],[.54,'#ffeb9d'],[.61,'#fff6d5'],[1,'#f7b64c']])g.addColorStop(k,v)
 for(let d=15;d>=0;d-=3)label('2027'[i],x+d*.38,y+d,'bold 393px Baskerville',d?d>6?'#60221b':'#b06824':g,227)
 }
 c.globalAlpha=ease((h-.666)*1.51)
 c.shadowColor='#050212';c.shadowBlur=12
 label('W I T H   L O V E   F R O M',528,1222,'31px Sans',warm,690)
 mark(c,530,1346,571)
 c.restore()
}
window.init=async w=>{
 await ready;document.fonts.add(await new FontFace('Sans','url('+font+')').load())
 r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 r.setSize(w,Math.round(w*16/9))
 cam=new T.PerspectiveCamera(51,9/16,.035,90)
 out=document.createElement('canvas');out.width=w;out.height=Math.round(w*16/9)
 c=out.getContext('2d',{alpha:false});c.scale(w/1080,out.height/1920)
 shade=c.createLinearGradient(0,0,0,1920)
 for(let [x,a] of [[0,'86'],[.21,'06'],[.49,'00'],[.62,'00'],[.8,'c5'],[1,'ed']])shade.addColorStop(x,'#06051f'+a)
 vig=c.createRadialGradient(540,883,278,540,913,1172);vig.addColorStop(0,'#10032100');vig.addColorStop(1,'#0a031a92')
}
window.paint=(ep,f)=>{
 let cover=ep===0,t=cover?30.7:f/30,idx=cuts.findLastIndex(q=>q[0]<=t)
 const [start,id,from,to,aim,fov,bank]=cuts[idx],h=t-start,u=cl(h/(cuts[idx+1][0]-start),0,1),pos=.42*u+.58*ease(u)
 let o=cache[id]??=set(id)
 o.update(t)
 cam.position.copy(pt(...from).lerp(pt(...to),pos))
 let target=pt(...aim)
 if(idx===5){target.x+=2.23*u;target.y+=1.06*u;cam.position.x+=1.78*u}
 if(id==='final'){cam.position.x+=.365*sin(h*.8);target.y+=.146*sin(h*.501)}
 cam.fov=fov;cam.lookAt(target);cam.rotateZ(bank*(1-u)+.008*sin(t*1.211))
 cam.updateProjectionMatrix();r.render(o.s,cam)
 c.drawImage(r.domElement,0,0,1080,1920)
 for(let g of [vig,shade]){c.fillStyle=g;c.fillRect(0,0,1080,1920)}
 glitter(t)
 if(id==='party'){
 for(let [j,[a,x,y]] of [[0,235,543],[.59,819,347],[1.36,84,312],[2.12,642,214],[2.97,986,565],[3.91,285,373],[4.69,724,288]].entries())firework(h-a,x,y,361,j%2?'#ff9856':'#5fc2ff',j+4)
 radial(533,432,478,'#080830ef')
 c.save();c.shadowBlur=17;c.shadowColor='#140b2c'
 mark(c,530,438,644);c.restore()
 }
 else if(id==='final')year(t,cover)
 else{
 c.save();c.shadowBlur=17;c.shadowColor='#030312'
 if(idx===2)radial(529,198,220,'#06071ce0');mark(c,529,198,292)
 if(id==='mail'){
 label('31  DECEMBER',532,389,'40px Sans',warm)
 label('11:59 PM',532,490,'italic 104px Baskerville',ivory)
 }
 if(id==='clock'){
 let n=Math.max(1,3-Math.floor(t-17.93))
 if(t>=17.93){
 let q=(t-17.93)%1
 label(String(n),538,1180,'bold '+(206-45*ease(q*4))+'px Baskerville',warm)
 }
 }
 c.restore()
 }
 if(!cover){
 let words=lines[0].findLast(([x])=>t>=x)
 if(words&&words[1]&&t<29.59){
 c.save()
 let str=words[1];c.font='54px Sans'
 let w=Math.min(928,c.measureText(str).width+67)
 c.fillStyle='#080b23df';c.beginPath();c.roundRect(525-w/2,1468,w,109,32);c.fill()
 label(str,525,1520,'54px Sans',ivory,w-55);c.restore()
 }
 if(idx&&h<.134&&id!=='party'){c.globalAlpha=.26*(1-ease(h/.134));c.fillStyle='#ffe4af';c.fillRect(0,0,1080,1920);c.globalAlpha=1}
 if(id==='party'&&h<.46){c.globalAlpha=.75*(1-ease(h/.46));c.fillStyle='#ffeebe';c.fillRect(0,0,1080,1920);c.globalAlpha=1}
 }
 return out.toDataURL('image/jpeg',cover?.986:.946).split(',')[1]
}
