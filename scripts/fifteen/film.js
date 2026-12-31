import {studio} from './studio.js'
import {illustrate} from './cel.js'
const {sin,cos,min,max,PI}=Math
window.start=(d,w)=>{
 let id=d.i,screen=document.createElement('canvas'),c=screen.getContext('2d',{alpha:false})
 screen.width=w;screen.height=w*16/9
 let scene=[1,2,6,8,12,13,14].includes(id)?studio(id,w):illustrate(id)
 let noise=document.createElement('canvas');noise.width=noise.height=512
 let ng=noise.getContext('2d'),pixels=ng.createImageData(512,512)
 let seed=78
 for(let i=0;i<pixels.data.length;i+=4){seed=seed*16807%2147483647;pixels.data.fill(seed%256,i,i+3);pixels.data[i+3]=255}
 ng.putImageData(pixels,0,0)
 let texture=c.createPattern(noise,'repeat')
 window.draw=f=>{
 let t=f/24,j=d.times.findLastIndex(a=>t>=a),u=t-d.times[j],p=u/((d.times[j+1]||d.d)-d.times[j]),v=min(1,d.env[f]*9)
 c.setTransform(w/540,0,0,w/540,0,0);c.lineJoin=c.lineCap='round'
 c.save();scene(c,t,j,p,v,u);c.restore()
 const vign=c.createRadialGradient(270,450,145,270,450,595)
 vign.addColorStop(0,'#140a2000');vign.addColorStop(1,[4,5,10,13,2,12].includes(id)?'#0c0019c9':'#1e101947')
 c.fillStyle=vign;c.fillRect(0,0,540,960)
 c.save();c.translate(-f%27,-f%13);c.fillStyle=texture;c.globalCompositeOperation='overlay';c.globalAlpha=[3,4,7,13].includes(id)?.19:.055;c.fillRect(0,0,600,1024);c.restore()
 let caption=d.lines[j][1]
 if(id===8)caption=['आज सबको हाफ डे!','ऑफ़िस खाली।','सिर्फ़ अकाउंटेंट बचा।','घर नहीं जाओगे?','चौबीस का आधा कितना?','सुबह नौ से रात नौ।','कल से एच आर तुम संभालो।'][j]
 let words=caption.split(' '),chunk=[4,5,7,10].includes(id)
 if(chunk){let a=min(Math.floor(p*Math.ceil(words.length/3)),Math.floor((words.length-1)/3));caption=words.slice(a*3,a*3+3).join(' ').toUpperCase()}
 let y=[0,707,743,755,724,712,145,749,738,745,711,744,159,781,738,141][id]
 const size=[0,23,24,23,35,30,26,28,28,23,33,22,23,21,21,22][id]
 c.font=(id===2||id===13?'bold '+size+'px Georgia':(chunk?'1000 ':'bold ')+size+'px '+(chunk?'Impact, ':'')+'Arial, sans-serif')
 c.textBaseline='middle';c.textAlign='center';c.shadowColor='#120713';c.shadowBlur=6
 const width=min(424,c.measureText(caption).width)
 if([4,7].includes(id)){
 c.translate(262,y);c.rotate(id===4?-.03:.013)
 c.fillStyle='#fff8e5';c.beginPath()
 for(let z of [1,-1])for(let k=0;k<=50;k++)c.lineTo(z*(k/50-.5)*(width+27),z*(size*.77+2*sin(k*78)))
 c.fill();c.shadowBlur=0
 let ts=c.measureText(caption).width;c.scale(min(1,424/ts),1)
 c.textAlign='left';c.fillStyle='#201522';c.fillText(caption,-ts/2,2)
 let last=caption.split(' ').at(-1);c.fillStyle='#cb3824';c.fillText(last,ts/2-c.measureText(last).width,2)
 }else{
 if(id===8){c.fillStyle='#ffca4e';c.fillRect(204,y-54,110,24);c.fillStyle='#27132f';c.save();c.font='bold 14px Arial';c.fillText(['BOSS','OFFICE','STAFF','BOSS','ACCOUNTS','ACCOUNTS','BOSS'][j],259,y-42);c.restore()}
 let rows=[caption];if(c.measureText(caption).width>437&&words.length>2&&!chunk)rows=[words.slice(0,Math.ceil(words.length/2)).join(' '),words.slice(Math.ceil(words.length/2)).join(' ')]
 rows.forEach((a,k)=>{let yy=y+(k-(rows.length-1)/2)*size*1.17
 c.lineWidth=chunk?6:3;c.strokeStyle='#100b1bc9';c.strokeText(a,262,yy,425)
 c.fillStyle=({2:'#ffdc98',5:j===6?'#63ffc0':'#fafafa',9:'#e7ffed',10:'#ffd539',13:'#fff6dc'})[id]||'#fff';c.fillText(a,262,yy,425)})
 }
 c.shadowBlur=0
 return screen.toDataURL('image/jpeg',.963).split(',')[1]
 }
}
