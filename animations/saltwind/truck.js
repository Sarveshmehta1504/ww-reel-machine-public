import * as T from 'three'
import {noiseTex} from './desert.js'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
const V=T.Vector3,pi=Math.PI
function add(p,o,x=0,y=0,z=0){p.add(o);o.position.set(x,y,z);return o}
function mesh(p,m,g,...xyz){let o=add(p,new T.Mesh(g,m),...xyz);o.castShadow=o.receiveShadow=true;return o}
function box(p,m,x,y,z,a,b,c,r=.02){return mesh(p,m,r?new RoundedBoxGeometry(a,b,c,2,r):new T.BoxGeometry(a,b,c),x,y,z)}
function rod(p,m,a,b,r){
 let v=new V(...a),d=new V(...b).sub(v)
 let o=mesh(p,m,new T.CylinderGeometry(r,r,d.length(),12),...v.addScaledVector(d,.5).toArray())
 o.quaternion.setFromUnitVectors(new V(0,1,0),d.normalize());return o
}
function finish(p){
 const groups=new Map()
 for(let o of [...p.children]){
 if(!o.isMesh)continue
 o.updateMatrix()
 let g=o.geometry.index?o.geometry.toNonIndexed():o.geometry
 g.applyMatrix4(o.matrix)
 if(!groups.has(o.material))groups.set(o.material,[])
 groups.get(o.material).push(g);p.remove(o)
 }
 for(let [m,geos] of groups)mesh(p,m,mergeGeometries(geos))
}
function coat(color,metalness=.25,roughness=.36){
 return new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide})
}
function light(hex,n){let m=coat(hex);m.emissive.set(hex);m.emissiveIntensity=n;return m}
function label(p,txt,x,y,z,w,h,angle,color='#ffefd7',bg=null){
 let c=document.createElement('canvas');c.width=1024;c.height=256
 let ctx=c.getContext('2d')
 if(bg){ctx.fillStyle=bg;ctx.fillRect(0,0,1024,256)}
 ctx.font=txt==="41"?"italic 1000 218px Arial":"italic 1000 215px Arial";ctx.fillStyle=color;ctx.textAlign='center'
 if(txt==="41"){ctx.scale(2.8,1);ctx.fillText(txt,183,205)}else ctx.fillText(txt,512,205,970)
 let map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
 let m=coat(0xffffff,.06,.48);m.map=map;m.alphaTest=.45
 mesh(p,m,new T.PlaneGeometry(w,h),x,y,z).rotation.y=angle
}
// A tapered shell with shoulders and curved fender lips, in metres.
function panel(p,m,points){
 let g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(points.flat(),3))
 let ids=[];for(let i=2;i<points.length;i++)ids.push(0,i-1,i)
 g.setIndex(ids);g.computeVertexNormals()
 const uv=points.map(([x,y,z])=>[z,y]);g.setAttribute('uv',new T.Float32BufferAttribute(uv.flat(),2))
 return mesh(p,m,g)
}
export function truck(scene){
 const car=add(scene,new T.Group()),body=add(car,new T.Group())
 const red=coat(0xb1260a,.45,.235),gold=coat(0xffa413,.27,.29),cream=coat(0xffeed5,.3,.32)
 const black=coat(0x15171c,.52,.34),rubber=coat(0x171619,.03,.76),tread=coat(0x252324,.07,.72)
 const steel=coat(0x90949a,.8,.26),bronze=coat(0xbf7135,.76,.3),glass=coat(0x526679,.78,.095)
 const tail=light(0xff1703,3),amber=light(0xff6206,3),led=light(0xffeacd,4)
 let wheel=new T.Group()
 function disc(m,r,x,h){let o=mesh(wheel,m,new T.CylinderGeometry(r,r,h,56),x,0,0);o.rotation.z=pi/2}
 function ring(m,r,s,x){mesh(wheel,m,new T.TorusGeometry(r,s,12,64),x,0,0).rotation.y=pi/2}
 disc(rubber,.468,0,.33);ring(rubber,.365,.107,.102);ring(rubber,.365,.107,-.102)
 ring(tread,.353,.006,.211);ring(tread,.394,.004,.207)
 disc(black,.296,0,.392);ring(bronze,.272,.023,.205);disc(steel,.21,.196,.005)
 for(let i=0;i<48;i++){
 let a=2*pi*i/48
 for(let j=-1;j<=1;j++){
 let b=a+(j===0?.044:0)
 let o=box(wheel,tread,.129*j,.472*Math.cos(b),.472*Math.sin(b),.126,.044,.046,0)
 o.rotation.set(b,j*.26,0)
 }
 if(!(i%2))rod(wheel,steel,[.225,.276*Math.cos(a),.276*Math.sin(a)],[.236,.276*Math.cos(a),.276*Math.sin(a)],.009)
 if(!(i%6)){
 rod(wheel,black,[.234,0,0],[.211,.255*Math.cos(a),.255*Math.sin(a)],.039)
 rod(wheel,steel,[.243,.076*Math.cos(a),.076*Math.sin(a)],[.267,.076*Math.cos(a),.076*Math.sin(a)],.012)
 }}
 disc(black,.105,.227,.047);disc(bronze,.045,.254,.04)
 finish(wheel)
 const wheels=[]
 box(body,black,0,.605,0,1.52,.43,4.67,.09)
 box(body,red,0,.887,0,1.59,.46,4.81,.11)
 box(body,red,0,1.144,-1.54,1.93,.225,1.72,.09).rotation.x=-.075
 box(body,black,0,1.263,-1.47,1.0,.085,.94,.03).rotation.x=-.075
 for(let i=0;i<6;i++)box(body,steel,0,1.307-i*.008,-1.4-i*.082,.87,.012,.026,0)
 box(body,black,0,1.137,1.59,1.78,.13,1.62)
 box(body,black,0,1.3,0,1.64,.61,1.47,.12)
 box(body,cream,0,1.832,.199,1.746,.106,1.367,.052)
 box(body,red,0,1.899,.26,.73,.103,.64,.048)
 box(body,black,0,1.898,-.064,.64,.055,.012)
 panel(body,glass,[[-.937,1.24,-.986],[.937,1.24,-.986],[.809,1.805,-.459],[-.809,1.805,-.459]])
 panel(body,glass,[[-.915,1.21,.971],[.915,1.21,.971],[.818,1.82,.823],[-.818,1.82,.823]])
 for(let s of [-1,1]){
 for(let z of [-1.51,1.51]){
 let mount=add(car,new T.Group(),s*.985,.49,z)
 let roll=add(mount,wheel.clone());if(s<0)roll.rotation.y=pi
 wheels.push({mount,roll,s,z})
 rod(body,black,[0,.5,z],[s*.997,.5,z],.092)
 rod(body,amber,[s*.61,1.01,z],[s*.95,.44,z],.051)
 // Flared, faceted arch with wrapped leading edge
 function at(i,x){let a=pi*(i/32);return [s*x,.552+.6*Math.sin(a),z+.61*Math.cos(a)]}
 for(let i=0;i<32;i++){
 let a=at(i,1.205),b=at(i+1,1.205)
 panel(body,red,[a,b,[s*.985,1.258,b[2]],[s*.985,1.258,a[2]]])
 panel(body,black,[a,b,[s*1.057,b[1]-.035,b[2]],[s*1.057,a[1]-.035,a[2]]])
 rod(body,black,a,b,.021)
 }
 box(body,red,s*.909,1.22,z,.24,.09,1.292,.043)
 }
 box(body,red,s*.906,.901,0,.235,.72,1.847,.038)
 box(body,black,s*1.009,.533,0,.105,.12,1.77)
 rod(body,steel,[1.09*s,.474,-.88],[1.09*s,.474,.88],.045)
 for(let z of [-2.238,2.238])box(body,red,s*1.002,.92,z,.279,.66,.318,.04)
 box(body,gold,s*1.026,.657,0,.009,.102,1.8,0)
 box(body,cream,s*1.027,.745,0,.009,.048,1.8,0)
 label(body,'K E S A R',s*1.027,1.01,-.217,1.146,.214,s*pi/2)
 label(body,'41',s*1.028,1.006,.616,.419,.39,s*pi/2,'#191817','#ffefd7')
 box(body,black,s*1.042,1.179,.229,.035,.039,.181)
 box(body,black,s*1.03,.995,.363,.008,.49,.008,0)
 for(let [z0,z1] of [[-.969,-.445],[.889,.789],[.393,.382]]){
 rod(body,cream,[s*.955,1.226,z0],[s*.82,1.81,z1],.056)
 }
 panel(body,glass,[[s*.96,1.242,-.96],[s*.829,1.819,-.449],[s*.829,1.819,.795],[s*.96,1.242,.925]])
 rod(body,black,[s*.958,1.233,-.95],[s*.958,1.233,.924],.039)
 rod(body,black,[s*.9,1.302,-.651],[s*1.202,1.384,-.699],.03)
 box(body,black,s*1.218,1.417,-.703,.24,.16,.155,.04)
 box(body,steel,s*1.218,1.417,-.621,.203,.12,.012)
 rod(body,black,[s*.8,1.798,.771],[s*.829,1.14,2.294],.053)
 rod(body,black,[s*.714,1.181,.794],[-s*.714,1.759,.88],.032)
 box(body,red,s*.963,1.143,1.62,.147,.21,1.51)
 box(body,black,s*.963,1.257,1.64,.177,.046,1.506)
 box(body,black,s*.952,.96,2.404,.322,.386,.072,.032)
 for(let j=0;j<3;j++)box(body,j===2?amber:tail,s*.952,1.081-j*.101,2.446,.255,.055,.022,.011)
 box(body,black,s*.855,1.01,-2.399,.519,.276,.102,.034)
 for(let i=0;i<4;i++)box(body,led,s*(.7+.106*i),1.035,-2.456,.083,.106,.024)
 box(body,amber,s*.863,.923,-2.457,.39,.019,.025)
 box(body,rubber,s*.99,.422,2.186,.387,.44,.043).rotation.x=-.231
 rod(body,steel,[s*.671,.507,1.88],[s*.671,.529,2.467],.079)
 rod(body,black,[s*.671,.529,2.47],[s*.671,.53,2.477],.062)
 rod(body,red,[s*.544,.435,2.408],[s*.544,.642,2.418],.025)
 }
 box(body,red,0,.959,2.358,1.781,.491,.118,.027)
 box(body,black,0,.946,2.421,1.592,.288,.025)
 label(body,'K  E  S  A  R',0,.953,2.436,1.13,.194,0)
 box(body,gold,0,.755,2.421,1.613,.071,.021)
 box(body,black,0,.628,2.368,2.197,.17,.217,.057)
 box(body,black,0,.653,-2.36,2.176,.192,.228,.052)
 box(body,steel,0,.471,-2.344,1.18,.26,.096,.025).rotation.x=-.41
 box(body,black,0,.979,-2.391,1.316,.46,.14,.076)
 for(let j=0;j<8;j++)box(body,tread,0,.82+j*.046,-2.465,1.15,.021,.012,0)
 label(body,'K E S A R',0,.998,-2.48,.831,.161,pi)
 box(body,black,0,1.88,-.453,1.571,.129,.11)
 for(let i=-12;i<=12;i++)box(body,led,.059*i,1.886,-.515,.049,.052,.019,0)
 box(body,black,0,1.783,.93,1.451,.106,.102)
 for(let i=-7;i<=7;i++)box(body,Math.abs(i)>4?tail:amber,i*.091,1.782,.988,.075,.049,.021,0)
 let spare=add(body,wheel.clone(),0,1.401,1.71);spare.rotation.z=pi/2
 for(let s of [-1,1]){
 rod(body,gold,[s*.561,1.232,1.31],[s*.324,1.621,1.44],.031)
 rod(body,gold,[s*.324,1.621,1.44],[-s*.351,1.621,1.982],.031)
 rod(body,gold,[-s*.351,1.621,1.982],[-s*.54,1.21,2.12],.031)
 }
 rod(body,black,[-.81,1.232,1.804],[-.864,2.366,2.082],.009)
 // Hardware and seams at the tailgate and windscreen
 for(let s of [-1,1]){
 box(body,steel,s*.64,.711,2.445,.138,.033,.035,.008)
 for(let x of [.78,1.125])for(let y of [.811,1.136])rod(body,steel,[s*x,y,2.439],[s*x,y,2.451],.012)
 box(body,black,s*.955,1.116,-1.52,.021,.179,.39,.013)
 rod(body,black,[s*.781,1.252,-1.019],[s*.114,1.253,-1.019],.012)
 box(body,black,s*.922,1.78,-.381,.035,.082,.141)
 for(let j=0;j<3;j++)box(body,black,s*.62,.491-j*.05,-2.415,.13,.023,.03)
 }
 finish(body)
 // Sand abrasion stays in panel coordinates, including during body roll.
 const dirt=noiseTex()
 for(let m of [red,cream,black,gold,glass,steel]){
 m.onBeforeCompile=shader=>{
 shader.uniforms.dirt={value:dirt}
 shader.vertexShader='varying vec3 panelCoord;\n'+shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\npanelCoord=position;')
 shader.fragmentShader='varying vec3 panelCoord; uniform sampler2D dirt;\n'+shader.fragmentShader.replace('#include <color_fragment>', `
 vec2 atPanel=vec2(panelCoord.x+panelCoord.z,panelCoord.y);
 float dots=texture2D(dirt,atPanel*1.82).x;
 float streaks=texture2D(dirt,atPanel*vec2(.112,.375)).y;
 float film=texture2D(dirt,atPanel*.031).z;
 float dust=clamp(1.12-panelCoord.y+.25*(film-.5),0.,1.)*(.22*dots+.23*streaks+.17*film);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.434,.234,.117),dust)+max(0.,dots-.71)*.09;
 `).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+dust*.79+.054*(streaks-.5),.061,.94);')
 }
 }
 return {car,body,wheels}
}
