import {T,pt,ease,cl,sin,cos,PI,tau,gold,mint,hot,blue,iron,coal,steel,rand,snow} from './world.js'
import {makeSet} from './locations.js'
import lines from './subs.json'
import bold from './bold.woff2'
import sans from './sans.woff2'
import {screen} from './screen.js'
// Each camera entry has a start time, physical set, start and end rail points,
// a focus target, vertical angle of view, insert and bank.
const plans=[
[[0,'gig',[0,2.5,10],[-1.45,1.53,6.35],[0,2,0],48,'cities'],
[1.83,'hero',[-1.82,1.02,4.9],[.97,2.03,3.49],[0,1.23,0],52,'dup',-.09],
[5.21,'crew',[-1.07,2.01,2.89],[.23,2.29,2.58],[0,1.99,.25],49,'tara'],
[6.72,'gig',[2.2,1.4,6.24],[.55,2.5,8.3],[0,2,0],52,''],
[8.8,'fleet',[1.3,13,11],[0,12.6,10.8],[0,1,0],57,'twelve'],
[10.27,'hero',[-1.76,2.1,5.34],[.27,1.69,4.1],[0,1.22,0],54,'amd'],
[12.32,'hero',[2.36,1.06,4.73],[.27,1.84,3.79],[0,1.3,0],54,'surat'],
[14.06,'paper',0,0,0,0,'diaries'],
[18.04,'van',[-1.6,1.64,7.79],[1,2.36,6.9],[-.6,1.7,0],57,'rent'],
[20.02,'gig',[.12,1.12,5.48],[.64,1.9,6.32],[0,2,0],58,'profit'],
[22.26,'console',[.72,2,2.84],[-.35,2.34,3.2],[0,1.7,.34],49,'build'],
[25.66,'ui',0,0,0,0,'booking'],
[30.54,'ui',0,0,0,0,'block'],
[33.74,'crew',[.85,2.29,2.61],[-.08,2.12,2.25],[0,1.92,.34],47,'resolved'],
[35.58,'end',0,0,0,0,'brand'],[38]],
[[0,'serial',[-.88,.58,2.81],[.26,.63,2.65],[-.15,.52,.3],53,'returned'],
[2.38,'gap',[-.14,7.26,7.64],[-.78,5,4.99],[-.94,.2,1.56],55,'gap'],
[5.38,'crew',[.98,2.29,3.21],[-.19,2.08,2.87],[0,2.04,.32],46,'tara'],
[7.15,'van',[1.5,1,7.26],[-.32,1.52,6.42],[0,1.6,-.63],61,'truck'],
[10.09,'paper',0,0,0,0,'sheet'],
[12.11,'case',[-2.31,1.06,5.66],[.16,2.19,4.98],[0,.87,0],55,'wrong'],
[14.54,'ui',0,0,0,0,'rule'],
[18.26,'serial',[.58,.47,2.91],[-.36,.32,2.22],[-.15,.32,.36],51,'barcode'],
[20.34,'ui',0,0,0,0,'scan'],
[23.06,'ui',0,0,0,0,'locator'],
[25.27,'find',[1.52,2.5,5.12],[-.52,3.2,4.79],[0,1.42,0],61,'found'],
[28.85,'case',[-1.96,1.12,5.08],[.55,1.64,4.71],[0,.91,.15],60,'open'],
[31.63,'ui',0,0,0,0,'closed'],
[34.05,'end',0,0,0,0,'brand'],[39]],
[[0,'gig',[0,3.6,11.3],[1.11,1.51,7.03],[0,2.05,0],50,'clock'],
[3.27,'singer',[.76,2.17,2.31],[-.64,2.03,2.7],[0,1.97,.39],48,''],
[5.75,'gig',[-.91,4.15,9.46],[.23,2.12,10.68],[0,1.33,2.2],56,'aisle'],
[7.49,'pair',[2.12,1.71,7.9],[-.78,2.09,6.8],[0,1.16,.44],57,'plus'],
[10.46,'store',[-2.3,5.4,12],[.2,5.65,12.3],[0,1.05,1.8],62,'store'],
[12.03,'ui',0,0,0,0,'route'],
[15.03,'console',[-.49,2.46,3.49],[.38,2.11,2.91],[0,1.76,.37],46,'build'],
[18.48,'empty',[2.08,1.52,9.22],[.51,1.32,5.23],[0,1.68,-.65],54,'vacant'],
[21.98,'ui',0,0,0,0,'release'],
[24.08,'ui',0,0,0,0,'send'],
[27.54,'entrance',[.61,2,7.46],[0,1.74,6.64],[0,1.94,.34],54,'blackout'],
[30.19,'entrance',[0,1.23,6.34],[-.47,1.58,5.22],[0,1.75,.72],56,'show'],
[32.94,'singer',[-.51,1.43,3.88],[.71,2.16,3.36],[0,1.72,.39],52,''],
[34.48,'end',0,0,0,0,'brand'],[40]]]
let renderer,cam,c,out,scenes={},shade,vig
const names=['DOUBLE BOOKED','THE MISSING LIGHT','GATE THREE']
import {ready,mark} from './brand.js'
window.init=async w=>{
 await ready
 for(let [n,url] of [['Cond',bold],['Sans',sans]])document.fonts.add(await new FontFace(n,'url('+url+')').load())
 renderer=new T.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'})
 renderer.setSize(w,Math.round(w*16/9))
 let gl=renderer.getContext(),ex=gl.getExtension('WEBGL_debug_renderer_info')
 if(ex)console.log(gl.getParameter(ex.UNMASKED_RENDERER_WEBGL))
 cam=new T.PerspectiveCamera(51,9/16,.055,80)
 out=document.createElement('canvas');out.width=w;out.height=Math.round(w*16/9)
 c=out.getContext('2d',{alpha:false});c.scale(w/1080,out.height/1920)
 shade=c.createLinearGradient(0,0,0,1920)
 for(let [x,a] of [[0,'ea'],[.24,'16'],[.52,'00'],[.63,'1e'],[.81,'d8'],[1,'ff']])shade.addColorStop(x,'#030819'+a)
 vig=c.createRadialGradient(540,890,194,540,903,1088);vig.addColorStop(0,'#00000000');vig.addColorStop(1,'#03031688')
}
window.paint=(ep,f)=>{
 const t=f/30,plan=plans[ep-1],idx=plan.findLastIndex(o=>o[0]<=t),[start,id,from,to,target,fov,mode,bank=0]=plan[idx],len=plan[idx+1][0]-start
 let h=t-start,u=cl(h/len),pos=u*.54+.46*ease(u)
 if(from){
 let obj=scenes[id]??=makeSet(id)
 obj.update(t,u)
 cam.position.copy(pt(...from).lerp(pt(...to),pos))
 cam.position.y+=.04*sin(t*1.05)
 cam.fov=fov;cam.lookAt(pt(...target));cam.rotateZ(bank*(1-u)+.009*sin(.88*t))
 cam.updateProjectionMatrix();renderer.render(obj.a,cam)
 c.drawImage(renderer.domElement,0,0,1080,1920);c.fillStyle=vig;c.fillRect(0,0,1080,1920)
 c.fillStyle=shade;c.fillRect(0,0,1080,1920)
 }
 let words=lines[ep-1].findLast(([at])=>t>=at)||lines[ep-1][0]
 screen(c,{ep,t,h,u,id,mode,words,name:names[ep-1],idx})
 return out.toDataURL('image/jpeg',.94).split(',')[1]
}

