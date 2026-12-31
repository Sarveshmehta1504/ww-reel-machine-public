const {g,ink,navy,edge,cream,red,wine,pos,p,l,ell,box,line,grad,glow,orb,face,joint,vec,part,pop,rnd,clamp,mix,ease}=require('./ink.cjs')
const {sin,cos,PI,atan2,hypot,abs,max,min,pow,exp,sqrt}=Math
function glove(x,y,r,z=1,f=0){
 pos(x,y,r,z)
 p('M-18 -11 L-2 -18 Q7 -25 13 -18 L25 -12 Q32 -4 27 7 L19 16 Q8 21 -13 13 Z','#272231',ink,2)
 p('M-16 -4 L1 -10 L11 -6 L23 -12 L22 8 L13 14 L-8 12Z',ink)
 for(let i=0;i<4;i++){
 pos(12-i*5,-14+i*1.6,.13*i-f*(.38+i*.12))
 p('M-4 3 Q-3 -7 4 -4 L14 2 L18 13 L14 20 Q11 22 9 17 L10 10 L5 6Z',grad(1,1,10,17,'#43384a','#161628'),ink,1.4)
 l('M1 -4 L6 -3 L11 1 M14 6 L16 11','#b2886f',.95)
 pop()
 }
 p('M-10 3 Q-3 -6 4 -5 L19 0 Q20 5 16 6 L6 5 L0 11','#242132',ink,1.5)
 l('M-7 1 L4 -4 L12 -2','#97675c',1.2);pop()
}
function sleeve(a,b,fore,back=false){
 part(a,b,100,fore?.89:1)
 const base=back?'#921829':red,sh=back?'#47142c':wine
 p('M-22 4 Q-18 -15 2 -15 Q22 -12 22 11 L21 37 L24 52 L19 55 L22 63 L19 81 L21 94 Q18 108 2 113 L-16 108 L-21 98 L-19 83 L-24 79 L-19 72 L-23 61 L-20 50 Z',base,ink,2.6)
 p('M-22 11 L-10 36 L-11 71 L-4 77 L-11 78 L7 95 L-10 90 L-2 109 L-16 106 L-19 96 L-18 82 L-22 78 L-18 71 L-22 61 L-20 52Z',sh)
 p('M13 -8 Q21 -2 21 20 L23 50 L17 53 L21 61 L17 79 L20 94 Q16 89 4 81 L10 81 L2 73 L16 74 L11 37Z','#ff492c')
 for(let k of [-5,5]){
 pos(k,0)
 p('M-4 -10 Q-2 9 -4 34 L-2 49 L-4 59 L-1 74 L-4 80 L-1 103 L5 103 L2 80 L5 73 L2 57 L4 50 L2 36 Q5 8 2 -10 Z',back?'#b27659':cream)
 pop()
 }
 l('M-18 12 Q0 18 19 10 M-17 16 Q-1 21 17 14 M-17 64 L0 77 L-14 74 M19 45 L3 50 L17 50 M-18 88 L12 98 M5 86 L18 93','#581428',1)
 l('M-22 34 L-20 4 Q-17 -12 0 -14',edge,2)
 if(fore){box(-18,90,36,12,ink);line(-17,92,18,92,'#64484a',2);ell(9,96,2.7,2.6,edge)}
 pop()
}
function arm(s,e,w,r=0,back=false,spread=0){
 sleeve(s,e,false,back);sleeve(e,w,true,back);glove(...w,r,.92,spread)
}
function jacket(x,y,angle,t,flap=1){
 pos(x,y,angle)
 let f=sin(11*t)*7*flap
 p(`M-25 -170 L20 -165 L43 -137 Q61 -114 48 -89 L29 -48 L32 -22 L28 -15 L35 -3 Q-10 17 -50 0 L-59 -3 L-75 ${f-7} L-99 ${f+1} Q-51 -45 -51 -68 L-51 -129Z`,grad(-55,-98,51,-77,'#771531','#db271d','#fb4926'),ink,2.7)
 p(`M-44 -119 L-19 -73 L-39 -82 L-25 -57 L-34 -59 L-18 -41 L-46 -42 L-29 -28 L1 -17 L-12 -16 L20 3 L-48 0 L-68 -9 L-94 ${f-2} Q-46 -35 -44 -119Z`,wine)
 p('M36 -136 Q54 -120 52 -106 L35 -110 L45 -101 L30 -99 L16 -69 L20 -92Z','#ff6636')
 l('M27 -144 L41 -116 L31 -92 L22 -67 L18 -51 L24 -27 L22 0','#411625',5)
 l('M29 -139 L43 -116 L32 -91 L21 -56 L26 -29 L25 -1',cream,1.1)
 l('M-39 -143 L-47 -74 M-43 -143 L-50 -76 M-46 -33 L-9 -24 L-24 -34 M22 -59 L-1 -46 L20 -52 M-44 -17 L6 -9',ink,1.4)
 l('M-56 -53 Q-51 -76 -51 -114 L-32 -161',edge,2.8)
 p('M-40 -144 L-56 -177 L-43 -186 L8 -177 L30 -161 L24 -144 L12 -149 L-4 -139Z',red,ink,2.6)
 p('M-47 -179 L7 -169 L-2 -161 L-24 -163Z','#ffb36b')
 l('M-54 -175 L-29 -169 L19 -158 M-47 -168 L15 -154',wine,1.2)
 box(-45,-4,71,14,ink);box(-42,-3,67,3,'#744a48');box(2,-5,13,14,'#cc8239');box(4,-3,9,10,ink)
 pop()
}
function head(x,y,angle,t,opt={}){
 const {blink=1,gaze=0,mouth=.02,smile=0,wind=1,day=false}=opt
 pos(x,y,angle)
 p('M-33 2 L8 10 L15 64 L-8 82 L-31 69 L-22 39Z','#cd6543',ink,1.8)
 p('M-21 7 L11 24 L12 47 L-8 39 L-23 37Z','#6d2831')
 face(t,blink,gaze,mouth,smile,wind,day)
 pop()
}
function leg(h,k,a,rot,back){
 part(h,k,100)
 p('M-35 10 C-37 -16 -23 -32 -5 -32 Q29 -30 33 9 L23 63 L23 82 L19 90 L17 105 Q1 121 -18 108 L-25 58Z',back?'#191728':'#383140',ink,2.7)
 p('M-34 10 L-25 3 L-12 21 L-18 17 L-4 42 L-9 40 L-11 77 L13 100 L-16 105 L-24 64Z',ink)
 l('M15 -21 Q31 -11 29 17 L19 67 L19 89 M21 7 L25 32 L16 44','#926260',1.6)
 l('M-14 -15 L-1 -12 L-10 16 L-29 15 M-21 72 L8 79 L-13 78 M21 84 L9 90',ink,1.6);pop()
 part(k,a,100)
 p('M-19 -1 Q-15 -20 0 -18 Q16 -18 19 -1 L14 29 L17 51 L12 92 L-14 93 L-19 51 L-14 17Z',back?'#151425':'#2b2435',ink,2)
 p('M-21 25 L20 22 L14 58 L15 98 L-14 102Z','#151521',ink,2)
 p('M-10 36 L8 34 L3 67 L12 81 L-2 75 L3 89 L-9 87Z','#40313a')
 for(let v of [29,44,83]){line(-17,v,16,v-2,'#50333a',5);box(7,v-5,8,6,'#edaf5c');box(9,v-4,4,4,ink)}
 l('M15 25 L14 60 L13 81','#c77953',1.3);pop()
 pos(...a,rot)
 p('M-13 -12 L11 -14 Q16 -6 27 -3 L42 1 Q51 6 49 16 L20 18 L10 16 L5 17 L4 20 L-16 20 L-16 5Z','#231d2b',ink,2.2)
 p('M-15 10 L49 9 L49 16 L19 18 L5 15 L4 19 L-16 19Z',ink)
 l('M5 -11 L27 0 L41 3 L46 6 M-11 8 L42 10','#d99660',1.35)
 for(let i=0;i<4;i++)line(i*4+4,-9+i*2,i*4+1,-3+i*2,'#886155',1.8)
 pop()
}
function run(t,x,y,z,pace=1.92){
 let q=t*2*PI*pace, bob=12*cos(2*q),H=[0,-198+bob],S=[34,-337+bob],O=[76,-270+bob]
 pos(x,y,0,z)
 // Two-foot cycle. The foot on the ground travels backward at belt speed.
 function stride(f,b){
 let a=(f/(PI*2)%1+1)%1,X,Y,r
 if(a<.34){X=62-146*a/.34;Y=-20;r=-.14+1.08*ease((a-.15)/.19)}
 else{let h=(a-.34)/.66;X=-84-86*sin(h*2*PI)+146*h;Y=-20-102*sin(PI*h)**1.24;r=1.04+1.24*sin(PI*h)-1.19*h}
 let A=[X,Y],K=joint(H,A,107,109,-1)
 leg(H,K,A,r,b)
 }
 stride(q+PI,true)
 arm(S,[44,-251+bob],O,-.55,true)
 stride(q,false)
 jacket(...H,.24,t)
 head(71,-393+bob,.12+.12*cos(2*q+.9),t,{mouth:.44+.29*sin(q),wind:1.23,blink:.85})
 orb(...O,35,t);glove(O[0]-13,O[1]+20,-.42,.86)
 let e=vec(...S,88,1.88-.99*cos(q)),w=vec(...e,87,.34-1.21*cos(q))
 arm(S,e,w,-cos(q),false)
 pop()
}
module.exports={jacket,arm,glove,head,leg,run}
