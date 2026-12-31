const {createCanvas,Path2D,loadImage}=require('@napi-rs/canvas'),fs=require('fs')
const {sin,cos,PI,atan2,hypot,abs,max,min,pow,exp,sqrt}=Math,TAU=2*PI
const clamp=x=>max(0,min(1,x)),ease=x=>clamp(x)**2*(3-2*clamp(x)),mix=(x,y,f)=>x+(y-x)*f
const out=createCanvas(1080,1920),g=out.getContext('2d')
const ink='#110f20',edge='#ffb450',cream='#fce1ac',red='#d72421',wine='#621426',navy='#1b2133'
const pos=(x,y,r=0,z=1,v=z)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(z,v)},pop=()=>g.restore()
function paint(d,f,s,w=1.4){if(f){g.fillStyle=f;g.fill(d)}if(s&&w>0){g.strokeStyle=s;g.lineWidth=w;g.stroke(d)}}
function p(d,f,s,w){paint(new Path2D(d),f,s,w)}
function l(d,c=ink,w=1.4){p(d,null,c,w)}
function ell(x,y,w,h,c,s,a=1){let d=new Path2D();d.ellipse(x,y,w,h,0,0,TAU);paint(d,c,s,a)}
function box(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function line(x,y,a,b,c,w){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.stroke()}
function grad(x,y,X,Y,...cols){let q=g.createLinearGradient(x,y,X,Y);cols.forEach((c,i)=>q.addColorStop(i/(cols.length-1),c));return q}
function glow(x,y,w,h,c,k=1){
 pos(x,y,0,w,h);g.globalCompositeOperation='screen';g.globalAlpha*=clamp(k)
 let r=g.createRadialGradient(0,0,0,0,0,1);r.addColorStop(0,c);r.addColorStop(.23,c+'98');r.addColorStop(1,c+'00');box(-1,-1,2,2,r);pop()
}
let seed=277
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const rnd=Array.from({length:500},()=>[rand(),rand(),rand(),rand(),rand()])
const imgs={}
async function load(){
 for(const [n,src] of Object.entries({sea:'art/road.png',bay:'art/city.png',gallery:'studio/gallery.png',tower:'studio/beacon.png'}))if(fs.existsSync(src))imgs[n]=await loadImage(src)
 for(const key of ['bank','mount','skid']){
 imgs[key]=[]
 for(let i=0;i<29;i++){let f='studio/'+key+'-'+String(i).padStart(2,'0')+'.jpg';if(fs.existsSync(f))imgs[key].push(await loadImage(f))}
 }
}
function joint(a,b,r,s,d=1){
 let dx=b[0]-a[0],dy=b[1]-a[1],h=max(.01,hypot(dx,dy)),u=clamp((h*h+r*r-s*s)/(2*h*r))*r
 let v=sqrt(max(0,r*r-u*u))*d
 return [a[0]+(u*dx-v*dy)/h,a[1]+(u*dy+v*dx)/h]
}
function vec(x,y,r,a){return [x+r*cos(a),y+r*sin(a)]}
function part(a,b,h,w=1){let dx=b[0]-a[0],dy=b[1]-a[1];pos(...a,atan2(dy,dx)-PI/2,w,hypot(dx,dy)/h)}
function orb(x,y,r,t){
 pos(x,y,t*.46,r/50)
 ell(0,0,52,52,grad(-30,-30,37,45,cream,'#a23b0d','#451423','#ec943b'),ink,2)
 ell(0,0,46,46,'#521823','#ffdb85',1.7)
 for(let k=0;k<6;k++){pos(0,0,k*PI/3);box(-6,-54,12,11,grad(-6,0,6,0,'#783113','#ffe7a3','#b26520'));ell(0,-49,2,2,ink);pop()}
 glow(0,0,59,59,'#ff4300')
 for(let i=0;i<13;i++){
  pos(0,0,i*2.4+t*(1+(i%3)*.4))
  let h=27+11*sin(t*5+i*7.4)
  l('M-12 -8 Q-14 -'+h+' 10 -'+h+' Q26 -19 15 -6',i%3?'#ff9628':'#fff888',i%3?.7:1.6);pop()
 }
 ell(0,0,18+2*sin(t*15),18,'#ffae16','#fff794',1.6)
 glow(0,0,31,31,'#fff57e');l('M-37 -17 Q-27 -41 3 -40','#fff8cf',3);pop()
 glow(x,y,r*2.7,r*2.7,'#fd5a10',.64+.14*sin(t*18));glow(x,y,r*3,r*.11,'#ffad37',.68)
}
// Face in profile. The eyelids, brow, iris, jaw, lips, earring and locks all have independent tracks.
function face(t,open=1,gaze=0,mouth=0,smile=0,wind=1,day=false){
 const flesh=grad(5,-26,43,26,day?'#df6743':'#c05c44',day?'#ffb979':'#f39868',day?'#ffdfa5':'#ffc489'),tone=day?'#ffbd80':'#ef955b',shadow=day?'#c06342':'#a13d36',dark='#341324'
 const hair=grad(-22,-68,2,24,day?'#66352d':'#29243b',day?'#28141d':'#0d0c1b',day?'#3b1b1c':'#11101d'),hue=day?'#2c1922':'#10101d',shine=day?'#774031':'#303049'
 // The nape
 p('M-25 50 Q-65 40 -68 -6 Q-70 -70 -6 -77 Q32 -78 50 -40 L37 12 L4 32 L-8 58 L-12 39 Z',hair,ink,2)
 for(let i=0;i<15;i++){
 let y=-57+6.7*i,u=sin(t*8+i*.61),v=cos(t*5.8+i*.7)
 let X=-68-(12+wind*39)*(.59+.39*sin(i*4.25+.3*v)),Y=y+15*u+7*v+wind*6
 p(`M-25 ${y-11} Q-52 ${y-6+8*u} ${X+19} ${Y-4} Q${X} ${Y+3} ${X-7} ${Y-11} Q${X+3} ${Y+18} -29 ${y+13} Z`,i%3?hair:shine,ink,1)
 l(`M-41 ${y-6} C-68 ${y+10*u} ${X-12} ${Y+17} ${X-12} ${Y-14}`,i%4?hair:edge,i%4?.9:.6)
 }
 // jaw and nose
 let j=mouth*5
 p(`M-36 -39 Q-1 -74 38 -42 L46 -21 L44 -10 L56 6 Q58 8 50 10 L47 15 L49 18 L46 20 L47 ${23+j} L44 ${25+j} Q45 ${33+j} 40 ${36+j} Q35 ${40+j} 9 ${34+j} L-17 24 L-35 2Z`,flesh,ink,1.4)
 p(`M-30 -34 L33 -45 L41 -22 L36 -24 L40 -15 L31 -20 L34 -8 L21 -20 L17 -9 L9 -16 L-6 5 L-10 18 L12 ${34+j} L-18 25 L-38 -11Z`,shadow)
 p('M49 8 L56 7 L50 10 L44 9 Z M43 16 L48 15 L49 18 L44 18Z',shadow)
 l('M44 -10 L56 6 L51 7 M45 27 Q45 38 39 37',cream,1.1)
 l('M40 10 L42 9 M34 25 l4 0',shadow,.75)
 // Eye, bounded by two hand-inked dynamic arcs
 const h=14*open,w=18+3*open,upper=-5-h*.42,lower=-5+h*.58
 let eye=`M${39-w} -7 Q28 ${upper-4*open} 40 ${upper} Q40 ${lower+3*open} 29 ${lower}Z`
 if(open>.06){
 p(eye,'#fff3dc');g.save();g.clip(new Path2D(eye))
 const X=34+gaze*4,Y=-5+gaze*1.8
 ell(X,Y,5.7,9.3,grad(X,Y-5,X,Y+7,ink,'#ad340c','#ffae1b'),ink,1.2)
 ell(X,Y-1,2.7,5,ink);ell(X-2.5,Y-3,2.1,1.45,'#fff');ell(X+2,Y+4,1,.8,'#ffe275')
 box(10,-18,35,10,'#26162666');pop()
 l(`M25 ${lower-.6} Q34 ${lower+2} 39 ${lower-2}`,dark,.73)
 }
 p(`M13 -11 Q19 -9 24 ${upper-1.5} Q32 ${upper-3.2} 41 ${upper-1} L38 ${upper+1.1} Q29 ${upper-1.1} 18 -5 L13 -7 L18 -7Z`,ink)
 l(`M17 -6 L12 -9 M20 -7 L15 -12 M19 ${upper-2} Q28 ${upper-6} 36 ${upper-4}`,dark,.69)
 let brow=-15-5*smile-6*mouth-2*sin(2*t)
 p(`M9 ${brow-4} Q17 ${brow-10} 39 ${brow} L40 ${brow+2.7} Q19 ${brow-5} 9 ${brow-4}`,ink)
 for(let k=0;k<6;k++)line(15+k*2.2,5+k%3,13+k*2.2,8+k%3,'#91353b99',.47)
 l('M25 4 Q34 9 40 4','#ffdda2',.63)
 for(let i=0;i<8;i++){
 let a=i*1.15
 line(16+a,-1-a*.47,15+a,-1.7-a*.51,'#6f2833',.36)
 }
 let m=mouth*7
 p(`M${32-smile*4} ${20-smile*4} Q41 ${16+m*.08} 48 18 L46 ${19+m} Q40 ${19+m} ${32-smile*4} ${20-smile*4}`,m>.35?dark:shadow,dark,.72)
 if(m>1.4)p('M35 19 Q41 17 47 18 L46 20Z','#fff1c7')
 l(`M41 ${22+m} L45 ${21+m}`,'#ffc484',1.1)
 // Ear and hoop
 p('M-6 -4 C-27 -26 -32 4 -13 14 Q-8 16 -4 10',flesh,dark,1.2)
 p('M-19 0 Q-22 -14 -12 -5 L-9 1 L-13 0 Q-16 7 -10 8 L-15 9Z',shadow)
 pos(-11,12,.16*sin(9*t)*wind)
 ell(-1,7,5,7,null,ink,3);ell(-1,7,5,7,null,'#f6a52c',2);l('M-6 7 Q-6 13 -2 14','#fffe99',1.4);pop()
 p('M-59 10 Q-88 -64 -22 -74 Q22 -91 54 -45 Q37 -57 30 -54 L34 -48 Q6 -47 -13 -22 L-19 -9 Q-45 -10 -59 10Z',hair,ink,1)
 for(let i=0;i<13;i++){
 const b=i/12,X=33-49*b,Y=-54+26*b,q=sin(t*7-3*b)
 const T=X-12-43*b+q*6*wind,E=Y+47+sin(i*4.6)*12+7*sin(i+5*t)
 p(`M${X+4} ${Y-6} Q${X-11} ${Y+28} ${T} ${E} Q${X-30} ${Y+22} ${X-16} ${Y+1}Z`,i%4?hair:'#201d30',ink,.84)
 l(`M${X-5} ${Y+3} Q${X-14} ${Y+22} ${T-3} ${E-6}`,shine,.92)
 }
 for(let i=0;i<5;i++){
 let b=sin(t*7+i),X=45+i*4+wind*7*b,Y=-18-i*7+sin(t*6+i)*11
 p(`M16 -57 Q${X+8} -72 ${X} ${Y} Q${X-1} -65 14 -43 Z`,hair,ink,.8)
 l(`M20 -59 Q${X+11} -74 ${X+3} ${Y-3}`,i%2?edge:ink,.76)
 }
 p('M-64 -35 Q-40 -70 9 -67 L-12 -61 L-3 -61 L-25 -52 L-22 -56 L-44 -44 L-38 -51Z',shine)
 l('M-71 -39 Q-44 -86 11 -75 M-67 -30 Q-57 -55 -29 -63',edge,1.4)
 l('M-62 -39 Q-35 -76 11 -71 M-40 -53 L-24 -62 M-36 -40 L-26 -48',shine,.94)
 if(!day)for(let i=0;i<7;i++){
  let f=(rnd[i][0]+t*(.32+.1*i))%1
  let x=-5+rnd[i][2]*39-f*7,y=-49+f*71
  if(y>-14&&y<3&&x>16)continue
  line(x+1,y-3,x,y,'#ecf1ff99',.58);ell(x,y,1,1.4,'#ffe3b2ab')
 }
}
module.exports={g,out,load,imgs,ink,navy,edge,cream,red,wine,pos,p,l,ell,box,line,grad,glow,orb,face,joint,vec,part,pop,rnd,clamp,mix,ease}
