import * as T from 'three'
export function sky(scene){
 const mat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{time:{value:0},dusk:{value:0}},vertexShader:`
 varying vec3 d;
 void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
 fragmentShader:`
 varying vec3 d; uniform float time, dusk;
 float hash(vec2 p){vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
 float f(vec2 p){float k=0.,a=.54;for(int i=0;i<7;i++){k+=a*n(p);p=mat2(1.67,1.22,-1.22,1.67)*p+5.4;a*=.50;}return k;}
 void main(){
 vec3 v=normalize(d);float y=v.y+.055;
 vec3 sun=normalize(vec3(-.65,.18,-.83));
 float h=max(0.,dot(sun,v));
 vec3 col=mix(vec3(.56,.76,.92),vec3(.017,.20,.63),smoothstep(0.,.46,y));
 col=mix(col,vec3(.009,.048,.19),smoothstep(.30,1.,y));
 col=mix(col,vec3(1.,.52,.26),dusk*exp(-abs(y)*4.)*.75);
 vec2 p=v.xz/max(.025,abs(y))*.68+vec2(time*.24,0.);
 if(y<.0){
 float m=f(p),l=f(p+vec2(.064,.047));
 vec3 shadow=mix(vec3(.18,.39,.65),vec3(.4,.22,.34),dusk);
 vec3 heat=mix(vec3(1.),vec3(1.,.66,.34),dusk);
 vec3 cloud=mix(shadow,heat,clamp(.55+2.2*(m-.49)+3.12*(m-l),0.,1.));
 col=mix(col,mix(vec3(.028,.24,.46),cloud,smoothstep(.31,.49,m)),smoothstep(.0,.28,-y));
 }else{
 col+=vec3(.29,.29,.3)*smoothstep(.48,.81,f(p*vec2(1.,3.)))*smoothstep(.0,.18,y);
 }
 col+=vec3(1.,.69,.4)*(.15*pow(h,7.)+.71*pow(h,84.)+4.*pow(h,1100.));
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`})
 const dome=new T.Mesh(new T.SphereGeometry(300,48,30),mat)
 scene.add(dome)
 // Large bright cards in the environment produce grazing highlights on the acrylic.
 let cv=document.createElement('canvas');cv.width=1024;cv.height=512
 let g=cv.getContext('2d'),c=g.createLinearGradient(0,0,0,512)
 for(let [k,s] of [[0,'#174fa8'],[.42,'#84c4ff'],[.52,'#fff4e4'],[.59,'#66758c'],[1,'#172538']])c.addColorStop(k,s)
 g.fillStyle=c;g.fillRect(0,0,1024,512)
 g.fillStyle='white'
 for(let x of [55,260,790])g.fillRect(x,70,30,194)
 let tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;tex.mapping=T.EquirectangularReflectionMapping
 scene.environment=tex
 return (camera,t,u=0)=>{dome.position.copy(camera.position);mat.uniforms.time.value=t;mat.uniforms.dusk.value=u}
}
