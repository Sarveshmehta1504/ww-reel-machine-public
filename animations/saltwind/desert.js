import * as T from 'three'
const {sin,cos,abs,pow,exp}=Math
export const sun=new T.Vector3(-.265,.178,-1).normalize()
export const line=s=>5.8*sin(s*.05)+2.1*sin(s*.081+.6)
export const turn=s=>Math.atan((line(s+.2)-line(s-.2))/.4)
export const distance=t=>t*18+.65*sin(2.4*t)
function smooth(a,b,t){let q=Math.min(1,Math.max(0,(t-a)/(b-a)));return q*q*(3-2*q)}
export function ground(x,s){
 let d=x-line(s),u=abs(d)
 let w=sin(.124*x+.054*s+1.4*sin(.051*s))+sin(.057*x-.084*s+.8*cos(x*.092))*.73
 let m=sin(.057*x+.032*s+2*cos(.03*s))
 let crest=1.9-Math.sqrt(w*w+.008)*1.4
 let dunes=(crest*3.4+5*m+1.6*cos(.168*x+.102*s))*smooth(4,37,u)
 return .98*sin(.079*s+.029*x)+.37*cos(.151*s-.108*x)+.164*cos(.37*s+.205*x)+.04*sin(.83*s-.718*x)+.024*cos(s*1.45+x*1.2)+dunes+smooth(42,132,u)*(11+8*m)+smooth(220,390,s)*(12+10*w)
}
export function random(seed=73){return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)}
export function noiseTex(){
 let r=random(),data=new Uint8Array(256*256*4)
 for(let i=0;i<data.length;i++)data[i]=r()*256
 let tex=new T.DataTexture(data,256,256)
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipMapLinearFilter;tex.generateMipmaps=true
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true;return tex
}
const noiseGL=`
uniform sampler2D grainMap;
float n(vec2 p){return texture2D(grainMap,p/256.).r;}
float fb(vec2 p){return .48*n(p)+.26*n(p*2.14)+.15*n(p*4.17)+.07*n(p*8.26)+.04*n(p*16.7);}
`
export function desert(scene,renderer){
 const uniforms={grainMap:{value:noiseTex()},sunDir:{value:sun},pos:{value:new T.Vector3()},axis:{value:new T.Vector2()}}
 let sky=new T.Mesh(new T.SphereGeometry(640,56,36),new T.ShaderMaterial({
 uniforms,side:T.BackSide,depthWrite:false,
 vertexShader:`varying vec3 vDir;void main(){vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:noiseGL+`
 varying vec3 vDir;uniform vec3 sunDir;
 void main(){
 vec3 d=normalize(vDir);float h=max(.001,d.y);
 float a=distance(d,sunDir);
 vec3 c=mix(vec3(1.38,.712,.345),vec3(.048,.115,.239),1.-exp(-h*5.5));
 vec2 st=d.xz/(h+.042)*vec2(1.8,4.);
 float cloud=smoothstep(.47,.725,fb(st+fb(st*1.8)*1.8))*.74;
 c=mix(c,mix(vec3(1.52,.83,.53),vec3(.41,.316,.32),smoothstep(.025,.56,h)),cloud*smoothstep(0.,.16,h));
 c+=vec3(1.,.567,.226)*(.23/(.064+a*a*4.)+16.*exp(-a*50.)+24.*(1.-smoothstep(.019,.021,a)));
 if(d.y<0.)c=mix(c,vec3(.57,.234,.096)*(.68+.54*fb(d.xz*33.)),smoothstep(.0,.12,-d.y));
 gl_FragColor=vec4(c,1.);
 }`}))
 sky.renderOrder=-1;scene.add(sky)
 let rt=new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType})
 let cube=new T.CubeCamera(.1,900,rt);cube.update(renderer,scene)
 scene.environment=rt.texture;scene.environmentIntensity=.54
 scene.fog=new T.FogExp2(0xe9ae83,.0092)
 let key=new T.DirectionalLight(0xffd6a6,5.8)
 key.shadow.mapSize.set(2048,2048)
 Object.assign(key.shadow.camera,{left:-13,right:13,top:13,bottom:-13,near:1,far:85})
 key.castShadow=true;key.shadow.normalBias=.018;key.shadow.bias=-.0002;key.shadow.radius=2
 scene.add(key,key.target)
 scene.add(new T.HemisphereLight(0xbbd3ff,0xf09452,.41))
 let mat=new T.MeshStandardMaterial({color:0xd6a373,roughness:.94})
 mat.onBeforeCompile=sh=>{
 Object.assign(sh.uniforms,uniforms)
 sh.vertexShader='varying vec3 sand;\n'+sh.vertexShader.replace('#include <begin_vertex>',`
 #include <begin_vertex>
 sand=position;
 `)
 sh.fragmentShader=noiseGL+`
 varying vec3 sand;uniform vec3 pos;uniform vec2 axis;
 float trail(float s){return 5.8*sin(s*.05)+2.1*sin(s*.081+.6);}
 `+sh.fragmentShader.replace('#include <color_fragment>',`
 vec2 p=sand.xz;float s=-p.y;
 float r=length(cameraPosition-sand);
 float dx=p.x-trail(s);
 float slope=.29*cos(s*.05)+.1701*cos(s*.081+.6);
 float edge=abs(dx)*inversesqrt(1.+slope*slope)-.99;
 vec2 local=mat2(axis.x,-axis.y,axis.y,axis.x)*(p-pos.xz);
 float marks=smoothstep(-1.55,-1.20,local.y);
 float t=abs(edge)+.027*(n(p*19.)-.5);
 float rut=(1.-smoothstep(.165,.24,t))*marks;
 float rim=exp(-pow(abs(t-.235)*23.,2.))*marks;
 float pat=sin(s*40.+abs(edge)*14.);
 float ao=exp(-.88*dot(local*vec2(.84,.48),local*vec2(.84,.48)));
 float contact=length(abs(local)-vec2(.989,1.51));
 float large=fb(p*.48),fine=fb(p*6.9);
 float phase=18.*p.y+9.*p.x+13.*large+2.*n(p*.88);
 phase+=6.*n(p*.42)+1.3*n(p*2.14);float ripple=sin(phase)+.38*sin(phase*2.+.9);
 float wind=(.019+.055*n(p*.15))*ripple*(1.-smoothstep(.4,3.2,fwidth(phase)))*(1.-rut);
 float grit=texture2D(grainMap,p*.299).b-.5;
 diffuseColor.rgb*=vec3(.73+(.44*large+.64*(fine-.5)+.55*grit+wind))*(1.-.52*rut+.199*rim+rut*.079*pat);
 diffuseColor.rgb*=1.-.78*ao;
 diffuseColor.rgb*=1.-.91*exp(-13.*contact*contact);
 diffuseColor.rgb*=mix(vec3(1.),vec3(.93,.80,.69),smoothstep(.46,.74,fb(p*.125)));
 `).replace('#include <normal_fragment_maps>',`
 vec3 grad=vec3(-.43*rim*sign(edge*dx)+.17*wind+.21*grit,0.,wind*1.14+.14*grit+pat*rut*.088);
 normal=normalize(normal+mat3(viewMatrix)*grad);
 `)
 }
 const geo=new T.PlaneGeometry(1,1,510,1080),v=geo.attributes.position
 for(let i=0;i<v.count;i++){
 let a=v.getX(i)*2,b=.5+v.getY(i)
 let x=23*a+236*a**5, s=-105+b*567
 v.setXYZ(i,x,ground(x,s),-s)
 }
 geo.computeVertexNormals()
 let land=new T.Mesh(geo,mat);land.receiveShadow=true;scene.add(land)
 decorate(scene)
 return (camera,car,angle)=>{
 sky.position.copy(camera.position);uniforms.pos.value.copy(car.position)
 uniforms.axis.value.set(cos(angle),sin(angle))
 key.target.position.copy(car.position);key.position.copy(car.position).addScaledVector(sun,45)
 }
}
function decorate(scene){
 const r=random(561),dummy=new T.Object3D()
 const batch=(g,n)=>new T.InstancedMesh(g,new T.MeshStandardMaterial({roughness:.92,flatShading:true,side:T.DoubleSide}),n)
 let rocks=batch(new T.DodecahedronGeometry(1,0),3500),bush=batch(new T.ConeGeometry(.055,1,3),18000)
 let crag=new T.CylinderGeometry(.56,1,1,32,18),vv=crag.attributes.position; for(let i=0;i<vv.count;i++){let x=vv.getX(i),y=vv.getY(i),z=vv.getZ(i),f=1+.12*sin(x*21+z*14)+.035*sin(62*y)+.078*sin(z*18-y*4)+.27*smooth(.03,.4,-y);vv.setXYZ(i,x*f,y+.047*sin(x*7+z*11),z*f)};crag.computeVertexNormals();let mesas=batch(crag,125)
 for(let m of [rocks,bush,mesas]){m.receiveShadow=m.castShadow=true;scene.add(m)}
 function set(m,i,x,y,z,a,b,c,color,lean=0){
 dummy.position.set(x,y,z);dummy.scale.set(a,b,c);dummy.rotation.set(lean*.4,r()*6.28,lean)
 dummy.updateMatrix();m.setMatrixAt(i,dummy.matrix);m.setColorAt(i,new T.Color(color).multiplyScalar(.54+.78*r()))
 }
 for(let i=0;i<3500;i++){
 let s=r()*308-52,x=line(s)+(r()<.5?-1:1)*(1.6+27*r()**2)
 let h=(.022+.37*r()**5)*Math.min(1,abs(x-line(s))*.11)
 set(rocks,i,x,ground(x,s),-s,h*1.24,h*.67,h,.0+0xb07950,r())
 }
 for(let i=0;i<720;i++){
 let s=r()*313-40,x=line(s)+(r()<.5?-1:1)*(3.75+37*r()**1.38),h=.26+r()*.48
 for(let j=0;j<25;j++){
 let a=r()*6.28,l=r()*.56*h,u=x+l*sin(a),w=s+l*cos(a),b=h*(.32+r()*.7)
 set(bush,i*25+j,u,ground(u,w)+b*.16,-w,b,b,b,j%3?0x706037:0x998248,(r()-.5)*2.24)
 }}
 for(let i=0;i<125;i++){
 let k=Math.floor(i/5),x=(k%2?1:-1)*(44+55*r()),s=-85+k*17
 if(i<20){x=-60+i*6;s=293+8*r()}
 let a=7+r()*17,h=6+13*r()+6*sin(i*.31)
 set(mesas,i,x,h*.39,-s,a,h,a*.72,0x995338,r()*.08)
 }
}
