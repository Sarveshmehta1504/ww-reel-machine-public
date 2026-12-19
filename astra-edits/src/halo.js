// The mechanism around the head uses the same geometry as the clock title.
import {T,PI,TAU,mesh,shader,glsl,hoop,solid,group,sin,cos} from './core.js'
export function orrery(halo){
 const body=group(halo)
 const backplate=mesh(body,new T.RingGeometry(.746,1.311,360),shader(`
 varying vec2 dial;
 void main(){
  dial=position.xy;
  gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
 }`,glsl+`
 varying vec2 dial;
 float line(float r,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(r));}
 void main(){
  float r=length(dial),a=atan(dial.y,dial.x);
  float aa=max(.00015,.53*fwidth(r));
  float c=cos(a*24.);
  float grain=noise(dial*vec2(130.,137.));
  float glint=pow(.52+.48*cos(a*3.-.7),13.);
  float engraving=line(r-.789-.011*cos(a*72.),.00121,aa)+line(r-.785+.011*cos(a*72.),.0007,aa);
  float ring=line(r-.759,.0017,aa)+line(r-.813,.0013,aa);
  float facets=cos(a*144.);
  float columns=line(r-.995,.0112,aa)*ss(.04,.16,facets)*(.19+.41*facets+.32*glint);
  float ticks=line(r-1.032,.022,aa)*ss(.897,.974,cos(a*144.));
  float stars=line(r-.913,.043,aa)*ss(.981,.995,cos(a*24.));
  float laurel=line(r-1.131-.011*cos(a*96.),.00081,aa);
  float needles=line(r-1.248,.016,aa)*ss(.953,.981,cos(240.*a));
  float band=ss(.747,.75,r)*ss(.824,.819,r);
  vec3 steel=vec3(.026,.0011,.004)*(.43+.66*grain)+gold(.108*(glint+.113*grain));
  float shines=engraving*.97+ring+ticks*.67+columns+stars*.33+laurel*.53+needles*.32;
  vec3 c0=steel+gold(shines*(.38+1.07*glint+.26*grain));
  float alpha=max(band,ss(.08,.41,shines)*.88);
  gl_FragColor=vec4(c0,alpha);
 }`,{},{transparent:true,depthWrite:false,side:T.DoubleSide}))
 backplate.position.z=-.025
 const rim=solid(1.12,.562,.106)
 for(let i=0;i<24;i++){
  const a=TAU*i/24
  const o=hoop(body,.013,.00184,rim)
  o.position.set(1.089*cos(a),1.089*sin(a),.007)
 }
 return body
}
