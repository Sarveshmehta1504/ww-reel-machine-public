// Silk faille with a stitched gold selvage and a small filigree clasp.
export const silkVert=`
varying vec2 st;varying vec3 eyePos;uniform float fly;
void main(){
 st=uv;
 vec3 p=position;float u=p.x;
 float moving=ss(.066,.32,abs(u));
 p.x+=.084;
 float edge=abs(uv.y-.5)*2.;
 float drape=.223*ss(.02,.447,abs(u))+.187*u;
 float ripple=sin(u*18.+time*11.+p.y*27.)+.49*sin(u*29.-time*13.+p.y*8.);
 p.z=.598-drape+(.002+.013*moving)*ripple;
 p.z+=.008*cos(23.*p.y)*cos(14.*u-time*3.);
 p.z+=.003*sin(p.y*82.+u*7.+time*5.)+.0043*edge*edge;
 p.y+=.44-.095*u+.066*sin(u*5.-time*4.)*ss(.178,.682,abs(u));
 p.y+=.0028*cos(u*19.-time*4.)*moving;
 p.z+=fly*(.395+.217*cos(9.*u+time*6.));
 p.y+=fly*(.68+.267*sin(u*4.-1.)+.19*u);
 p.x-=fly*.64;
 vec4 loc=modelViewMatrix*vec4(p,1.);
 eyePos=loc.xyz;
 gl_Position=projectionMatrix*loc;
}
`
export const silkFrag=`
varying vec2 st;varying vec3 eyePos;
float thread(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(d));}
float diskEdge(float r,float d,float w,float aa){return thread(r-d,w,aa);}
vec3 brass(float f){return vec3(1.,.526,.114)*f+vec3(.88,.98,.7)*max(f-.822,0.);}
void main(){
 vec3 N=normalize(cross(dFdx(eyePos),dFdy(eyePos)));
 if(N.z<0.)N=-N;
 vec3 V=normalize(-eyePos),L=normalize(vec3(-.57,.82,.61));
 vec2 xy=(st-.5)*vec2(3.8,.166);
 float u=xy.x,b=xy.y;
 float aa=clamp(length(fwidth(xy))*.42,.000142,.0027);
 vec2 silk=vec2(u/.088,b/.079);
 float fine=1.-ss(.00055,.0021,aa);
 float threadA=cos(2747.*b+sin(u*173.))*.21+sin(b*1213.+u*34.)*.48;
 float grain=noise(vec2(148.*u,1160.*b))-.50;
 float light=pow(sat(dot(N,L)*.4+.6),1.8);
 float stripe=pow(sat(dot(N,normalize(L+V))),26.);
 float sheen=pow(1.-sat(dot(V,N)),1.75);
 float reflect=pow(sat(.41+.59*sin(10.*u-2.84*time+16.*b+.44*sin(98.*b+2.*time))),4.);
 float tuft=noise(vec2(31.*u,189.*b)+vec2(sin(time*2.35+9.*u),.33*sin(119.*b)));
 float knit=1.+.094*threadA*fine+.146*grain+.19*(tuft-.47);
 float mid=.29+.068*sin(b*141.+3.*u)+.094*sin(b*246.+u*13.);
 float f=.047+.485*light+.34*reflect+.58*stripe+.215*mid;
 vec3 ruby=vec3(.684,.0021,.018)*knit*f;
 ruby+=vec3(.183,.027,.025)*(stripe+.55*sheen)*knit;
 // Scrolling tonal pattern with a relief on its lit side.
 vec2 leaf=vec2((fract((u+.076)/.152)-.5)*2.,b/.075);
 float petal=length(leaf)-.602-.166*cos(4.*atan(leaf.y,leaf.x));
 ruby*=1.-.088*thread(petal,.076,aa/.099);
 ruby+=vec3(.046,.0014,.003)*thread(petal-.05,.023,aa/.078);
 float edge=abs(b);
 float piping=diskEdge(edge,.078,.00156,aa)+diskEdge(edge,.069,.00043,aa);
 float zig=diskEdge(edge,.0741+.00173*cos(640.*u+4.*b),.00066,aa);
 float stitch=diskEdge(edge,.0615,.00074,aa)*ss(-.23,.2,cos(u*427.));
 float book=ss(.131,.201,abs(u));
 float lobe=fract(u/.067+.50)-.50;
 float knot=thread(abs(lobe*.068)+abs(b)*.77-.0125,.00055,aa)*book;
 knot+=thread(length(vec2(lobe*.073,b))-.0031,.0014,aa)*book;
 float br=knit*(.36+light*.64+1.27*reflect+.32*grain+.18*sin(u*1487.)*fine+stripe);
 float fil=clamp(piping+zig*.8+stitch*.46+.52*knot,0.,1.);
 vec3 col=mix(ruby,brass(br),fil);
 float r=length(xy),a=atan(b,u);
 float medallion=.039+.011*cos(8.*a);
 float ring=diskEdge(r,.0598,.0019,aa)+diskEdge(r,.054,.00075,aa);
 float pet=diskEdge(r,medallion,.0016,aa)+diskEdge(r,.019+ .020*abs(cos(4.*a)),.00091,aa);
 float studs=thread(r-.0567,.00078,aa)*ss(.14,.73,cos(64.*a));
 float bevel=diskEdge(r,.0151,.00172,aa)+diskEdge(r,.0101,.00085,aa);
 float root=ring+pet+studs+bevel;
 float relief=diskEdge(r,.0606,.0044,aa)+diskEdge(r,medallion,.0041,aa);
 vec3 goldEmblem=brass(knit*(.66+.41*sin(a*3.1+u*201.+b*311.)+1.55*pow(sat(.5+.5*cos(a*2.08+time*4.4)),3.)+.45*light));
 col*=1.-.48*clamp(relief,0.,1.);
 col=mix(col,goldEmblem,clamp(root,0.,1.));
 float cap=ss(.0104,.0091,r);
 float j=pow(max(0.,1.-r/.008),2.);
 col=mix(col,vec3(.82,.009,.019)*(.25+sin(a*8.)*.12+.52*r/.01)+gold(7.*j)+brass(.88)*bell(length(xy-vec2(-.004,.004)),.0016),cap);
 col+=vec3(1.,.791,.51)*bell(length(xy-vec2(-.046,.038)),.0045)*(.81+.44*cos(time*16.));
 gl_FragColor=vec4(col,1.);
}
`
