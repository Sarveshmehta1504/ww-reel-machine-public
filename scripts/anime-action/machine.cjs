const {g,ink,navy,edge,cream,red,wine,pos,p,l,ell,box,line,grad,glow,orb,face,joint,vec,part,pop,rnd,clamp,mix,ease}=require('./ink.cjs')
const {jacket,arm,glove,head,leg}=require('./courier.cjs')
const {sin,cos,PI,atan2,hypot,abs,max,min,pow,exp,sqrt}=Math
function wheel(angle,r=1){
 pos(0,0,angle,r)
 ell(0,0,104,104,null,ink,32)
 for(let k of [90,94,108,116])ell(0,0,k,k,null,k==90?'#d49e74':'#393046',k==90?4:1)
 for(let i=0;i<28;i++){
  pos(0,0,i*PI/14)
  line(0,30,16,88,'#635565',1.5);line(0,28,-15,88,'#302833',2.5)
  line(0,108,7,117,'#302636',1.7)
  if(i%4==0)p('M-5 16 L-8 86 L-2 89 L9 16Z','#191626',ink,1)
  pop()
 }
 ell(0,0,70,70,grad(-44,-55,51,67,'#d8b486','#564758','#998175','#493745'),ink,3)
 ell(0,0,53,53,ink,'#e19764',2)
 for(let i=0;i<22;i++){
 pos(0,0,i*PI/11);ell(0,61,2.7,2.7,ink);line(0,39,7,33,'#c78855',3);pop()
 }
 ell(0,0,30,30,navy,'#988576',4);pop()
}
function link(x,y,X,Y,w){
 line(x,y,X,Y,ink,w+5);line(x,y,X,Y,'#534958',w);line(x,y-3,X,Y-3,'#b58767',w*.16)
}
function motor(t,lean,pitchLoad=0,throttle=1){
 let f=sin(69*t)*1.4+pitchLoad*11
 for(let x of [-237,237]){pos(x,-119);wheel(t*(throttle*15+4));pop()}
 pos(0,f)
 p('M-331 -222 Q-310 -269 -233 -269 L-84 -253 L-47 -220 L-268 -212 L-351 -180Z',red,ink,4)
 l('M-339 -202 L-230 -256 L-127 -253',edge,4)
 p('M-228 -233 L-70 -218 L2 -85 L185 -222 L137 -55 L-90 -37Z',navy,ink,6)
 link(-240,-119-f,-61,-96,21)
 link(-242,-119-f,-166,-245,15)
 for(let i=0;i<11;i++){let X=-218+i*4.1;line(X-10,-155-7*i,X+12,-147-7*i,'#ebad57',3)}
 link(135,-296,237,-119-f,19)
 link(157,-259,237,-119-f,13)
 pos(233,-119-f)
 p('M-121 -30 Q-71 -174 69 -117 L94 -91 Q-50 -151 -121 -30Z',red,ink,3)
 l('M-98 -77 Q-50 -136 39 -125',edge,2);pop()
 for(let i of [-1,1]){
 pos(60+i*41,-153,i*.22);box(-36,-53,72,108,ink)
 for(let k=0;k<14;k++){box(-39,-48+k*6,78,2.5,'#605360');box(8,-47+k*6,29,1.4,'#cf9360')}
 box(-26,-61,48,17,'#897260');pop()
 }
 for(let i of [0,1]){
 let path=`M${84+i*27} -172 Q${180+i*26} -155 148 ${-71+i*19} Q133 ${-48+i*20} 75 ${-49+i*20} L-162 -68`
 l(path,ink,24);l(path,'#77554b',16);l(path,'#f9c27c',5)
 }
 ell(19,-94,57,57,grad(-28,-139,68,-45,'#aa8368','#2b2336','#645451'),ink,4)
 ell(19,-94,45,45,'#33293b','#c49060',2)
 for(let i=0;i<9;i++)ell(19+49*cos(i*.698),-94+49*sin(i*.698),3,3,cream,ink,1)
 p('M-223 -107 L-74 -76 L-79 -48 L-253 -77 L-248 -110Z',grad(-191,-111,-204,-75,cream,'#362d39','#8a7467'),ink,3)
 p('M-262 -269 Q-272 -291 -246 -295 L-192 -294 Q-186 -276 -104 -278 L-41 -277 L-65 -252 Q-179 -245 -261 -258Z','#2b202b',ink,4)
 l('M-259 -283 Q-247 -294 -204 -289 M-202 -282 Q-164 -267 -87 -274','#c88753',2.4)
 p('M-93 -272 Q-46 -333 55 -334 Q132 -339 146 -272 Q151 -214 107 -213 L-35 -217 Q-72 -221 -93 -272Z',grad(0,-323,0,-209,'#ff5825','#b31423','#4b1528'),ink,5)
 p('M-54 -302 Q-12 -331 63 -328 L12 -310Z','#ff8651')
 for(let k of [0,22]){pos(k,0);p('M30 -331 Q55 -294 45 -215 L58 -215 Q69 -284 43 -333Z','#f8c98a');pop()}
 l('M-81 -267 Q-41 -316 8 -323',cream,2.7)
 orb(51,-347,26,t)
 link(102,-291,151,-348,11)
 line(95,-345,170,-345,ink,15)
 p('M171 -321 Q131 -313 148 -258 Q164 -236 211 -240 L219 -333Z',navy,ink,4)
 ell(213,-286,20,47,'#ffbd4b',ink,6);ell(218,-286,14,41,'#fff9b2','#ffed7b',3)
 glow(229,-285,111,78,'#ffaa36');glow(249,-287,264,9,'#ffd484',.83)
 glow(-321,-235,80,45,'#ff1634',.93)
 // Shoulder, wrists and foot pegs use different frames of reference.
 const H=[-145,-309-22*pitchLoad],ang=.26+.88*lean,S=vec(...H,139,ang-PI/2),W=[118,-349]
 const Ne=vec(...H,170,ang-PI/2),A=[-79,-115],K=joint(H,A,133,137,-1)
 leg(H,K,A,-.18+.24*pitchLoad,false)
 jacket(...H,ang,t)
 head(Ne[0]+23+20*lean,Ne[1]-47+13*lean,.2+.28*lean+.04*sin(t*7),t,{mouth:.1,wind:1.3,blink:1-.4*lean})
 arm(S,joint(S,W,108,107,1),W,-.19)
 pop()
}
module.exports={motor,wheel}
