import {T,group,box,cyl,ball,mesh,texture,cl,ease} from './world.js'
export function evidence(s){
 const g=group(s,0,0,6), red=new T.MeshPhongMaterial({color:0xdb0c19,shininess:64}), dark='#15182a'
 box(g,0,1,-.65,8,8,.1,'#18344c')
 const dial=texture(1024,1024,c=>{
 c.fillStyle='#fff6dc';c.fillRect(0,0,1024,1024);c.translate(512,512)
 for(let j=0;j<60;j++){c.fillStyle='#201521';c.fillRect(-4,-486,8,j%5?17:39);c.rotate(Math.PI/30)}
 c.textAlign='center';c.textBaseline='middle';c.font='100px B'
 for(let j=1;j<=12;j++){c.fillStyle=j===12?'#cf1428':'#151525';c.fillText(j+'',389*Math.sin(j*Math.PI/6),-389*Math.cos(j*Math.PI/6))}
 c.font='55px B';c.fillText('31 DEC',0,195)
 })
 const hub=group(g,0,1.81,0)
 cyl(hub,0,0,0,.66,.19,red,'z',96)
 mesh(hub,new T.TorusGeometry(.706,.063,24,96),red,0,0,.099)
 mesh(hub,new T.CircleGeometry(.66,96),new T.MeshBasicMaterial({map:dial}),0,0,.102)
 box(hub,0,.167,.12,.047,.36,.02,dark,.01)
 hub.scale.setScalar(.89);const hand=group(hub,0,0,.15);box(hand,0,.22,0,.023,.56,.02,red,.009)
 ball(hub,0,0,.18,.055,.055,.037,dark)
 cyl(g,0,.61,.25,.79,.11,dark,'y',80)
 cyl(g,0,.66,.25,.76,.025,'#efad39','y',80)
 const piles=[]
 for(let j=0;j<10;j++){
 const p=group(g,0,.706+j*.063,.29);p.rotation.y=.12*Math.sin(j*2)
 for(let n=0;n<4;n++)box(p,0,n*.014,0,.85,.013,.43,n%2?'#c4e4a3':'#87a777',.002)
 box(p,0,.02,0,.154,.064,.443,'#ed7221',.006);piles.push(p)
 }
 return t=>{g.visible=t<2.97;hand.rotation.z=(1-cl(t/2.7))*1.56
 piles.forEach((p,i)=>{let u=ease((t-.42-(9-i)*.2)/.47);p.position.x=(i%2?1:-1)*u*1.7;p.rotation.z=u*1.5;p.position.y=.706+i*.063+u*.4;p.visible=u<1})}
}
