// All detail is evaluated in the cast's coordinate system, so material and
// inlays stay seated in the marble even during the extreme close-up.
export const carvings=`
uniform float unmask;
float stoneNoise(vec3 q){
  vec3 i=floor(q),r=fract(q);r=r*r*(3.-2.*r);
  
  // Discrete lattice values are generated in small coordinate ranges.
  vec4 m=vec4(h3(i),h3(i+vec3(1,0,0)),h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)));
  i.z+=1.;
  vec4 n=vec4(h3(i),h3(i+vec3(1,0,0)),h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)));
  m=mix(m,n,r.z);return mix(mix(m.x,m.y,r.x),mix(m.z,m.w,r.x),r.y);
}
float mineral(vec3 p){
  return .528*stoneNoise(p)+.258*stoneNoise(p*2.13+8.34)+.138*stoneNoise(p*4.62+9.8)+.076*stoneNoise(p*9.47+2.163);
}
vec3 perturb(vec3 N,vec3 P,float height){
  vec3 vx=dFdx(P),vy=dFdy(P),cx=cross(vy,N),cy=cross(N,vx);
  float det=dot(vx,cx);
  vec3 grad=sign(det)*(dFdx(height)*cx+dFdy(height)*cy);
  return normalize(max(1.e-14,abs(det))*N-grad);
}
float band(float d,float radius,float aa){
  return 1.-smoothstep(radius-aa,radius+aa,abs(d));
}
float vent(vec2 pos,float seed){
 return noise(vec2(pos.x+seed,1.86*pos.y))*.54+.29*noise(3.21*pos)+.17*noise(7.2*pos);
}
vec3 inlay(vec3 rock,vec3 P,vec3 viewP,vec3 baseN,vec3 View,float AO,float goldFactor,float rough){
  // The offset brow, upper rim and lower return run along the scanned lids.
  float sideEye=step(.07,P.x);
  vec3 eye=mix(vec3(-.052,.452,.46),vec3(.205,.427,.409),sideEye);
  vec3 e=P-eye;
  float east=2.*sideEye-1.;
  vec2 q=vec2(e.x*east,e.y+.099*e.x);
  float valid=ss(.27,.33,P.z);
  float px=max(.00008,length(fwidth(q))*.38);
  float sx=(q.x+.002)/.066;
  float dome=pow(max(.0,1.-sx*sx),.78);
  float upper=.023*dome+.003+.004*sx;
  float lower=-.0195*dome+.003+.004*sx;
  float lid=(max(q.y-upper,lower-q.y));
  lid=max(lid,abs(q.x+.002)-.066);
  float mask=(1.-ss(-px,.00064+px,lid))*valid;
  float arc=1.-ss(.058,.071,abs(q.x+.002));
  float fold=q.y-upper-.011*(.69+dome*.31);
  float vEye=arc*valid;
  float lip=bell(lid-.004,.0043)*vEye;
  float slit=bell(lid-.00031,.00098+px)*vEye;
  float cut=bell(fold,.0012+px)*vEye;
  float socket=sqrt(q.x*q.x+2.51*q.y*q.y);
  float theta=atan(e.y+.099*e.x,e.x);
  vec2 polar=vec2((e.x-.072*e.y)*.947,e.y+.008*e.x);
  float radius=length(polar);
  float a=theta;
  float rad=radius/.0225;
  float xWide=ss(.0,.016,-q.y);
  float gate=(1.-ss(.006,.08,abs(e.z+.205*e.x)))*valid;
  
  
  // A cut garnet with an etched iris. The reflected light moves with the stone.
  float pupil=.289;
  float hotRim=bell(rad-pupil,.049)+bell(rad-.39,.013)*.34;
  float outer=bell(rad-.949,.025)+.38*bell(rad-.796,.013);
  float veins=fbm(vec2(37.*a+rad*1.68,rad*7.3));
  float edge=ss(.75,1.04,rad);
  float engraving=pow(sat(veins*1.19),3.)*(.68+.32*sin(a*76.+rad*16.));
  vec3 iris=vec3(.09,.0018,.006)+vec3(1.68,.014,.018)*engraving;
  iris*=ss(pupil-.015,pupil+.063,rad);
  iris+=vec3(5.7,2.39,.92)*hotRim+vec3(1.54,.25,.025)*outer;
  iris+=vec3(.37,.002,.007)*exp(-abs(rad-.46)*3.);
  iris=mix(iris,vec3(.212,.002,.016)*(.13+.44*exp(-abs(rad-1.)*4.)+.22*xWide),edge);
  float refl=bell(length(polar-vec2(-.007,.0085)),.002);
  iris+=vec3(12.,10.,8.)*refl+vec3(.98,.68,.47)*bell(length(polar-vec2(.010,-.0063)),.00068);
  vec3 eyeLight=iris*min(eyes*1.3,1.8)+vec3(.011,.007,.009);
  eyeLight+=vec3(1.42,.012,.004)*exp(-sq(rad*1.16))*eyes*(1.-ss(.0,.4,.6-eyes));
  float soft=exp(-socket*25.)*valid;
  rock*=1.-.69*slit-.33*cut;
  rock+=lip*vec3(.26,.182,.113)*(.13+.31*xWide+.24*rough)*AO;
  rock*=1.-soft*.41;
  float lightWeight=ss(.008,.23,eyes)*gate;
  rock=mix(rock,eyeLight,mask*lightWeight);
  // A single fine edge of gold under the upper lid catches the eye.
  float trim=bell(q.y-upper-.0027,.00046+px*.31)*arc*valid;
  rock+=vec3(1.,.437,.072)*trim*(.35+1.06*rough)*(.5+.5*AO);
  rock+=vec3(1.32,.006,.01)*eyes*exp(-socket*29.)*(1.-.9*mask)*valid;
  rock+=vec3(4.6,.025,.026)*exp(-abs(radius-.010)*95.)*eyes*valid*.10+vec3(.55,.029,.017)*bell(e.y+.093*e.x,.00052+px)*exp(-abs(e.x)*13.)*eyes*valid;
  // A polished, raised ribbon of liquid collects at the end of a thinner track.
  float fall=-q.y;
  float head=(.282+.011*sideEye)*tear+.023;
  float path=q.x-.002+.0022*sin(28.*fall+sideEye*6.1)+.00084*sin(85.*fall+sideEye*3.)-.025*fall;
  float neck=.0027+.00112*rough+.0014*ss(.2,.047,fall);
  float pool=sqrt(sq(path*1.01)+sq((fall-head)*.62));
  float drip=min(max(abs(path)-neck,fall-head),pool-.0067);
  float run=ss(.004,.022,fall)*ss(.0,.17,tear)*ss(.317,.362,P.z);
  float liquid=(1.-ss(-.0002-px,.0002+px,drip))*run;
  float over=1.-ss(-.001,.0002+px,drip);
  float body=ss(-.008,.0,head-fall);
  float relief=sqrt(max(.0000000001,neck*neck-path*path))*body;
  relief=max(relief,.95*sqrt(max(.0000000001,.0067*.0067-pool*pool)));
  vec3 wet=perturb(baseN,viewP,relief*.91*run);
  float gleam=pow(sat(dot(wet,normalize(View+normalize(vec3(-.67,.7,.32))))),78.);
  float flash=pow(sat(dot(wet,normalize(View+vec3(.88,.04,.41)))),38.);
  float ww=sat(dot(wet,View));
  float thread=bell(path+.002*east,.00035+px*.26);
  vec3 lac=vec3(.13,.0006,.0024)*(.3+1.27*ww*ww+rough*.56);
  lac+=vec3(.74,.004,.014)*bell(drip,.00087)*(.32+.34*ww);
  lac+=vec3(1.52,.785,.33)*thread*.19*smoothstep(.04,.27,fall);
  lac+=vec3(1.7,.59,.37)*(gleam*1.68+.59*flash)+vec3(.68,.13,.048)*sq(1.-ww)*.61;
  rock*=1.-.63*bell(drip-.0008,.0018)*run;
  return mix(rock,lac,liquid);
}
`
export const finish=`
  vec3 P=lpos*vec3(1.,-1.,-1.);
  float aa=length(fwidth(P));
  // Carrara-like mineral layers and fine impact pits seen at grazing angles.
  vec3 P0=vec3(P.x+.49*P.y-.11*P.z,P.y+.27*P.z,P.z+.32*P.x);
  float band0=mineral(P0*4.1+1.53),band1=mineral(P0*13.1+band0*1.63);
  float band2=mineral(P0*45.7+band1*.85);
  float pigment=stoneNoise(P0*146.+band2*4.2);
  float speck=stoneNoise(P0*362.+.6);
  float chisel=stoneNoise(P0*748.+1.9);
  float fine=(1.-ss(.00059,.0028,aa));
  float med=1.-ss(.0022,.0056,aa);
  float pores=smoothstep(.729,.948,pigment*.78+.22*speck);
  float scatter=smoothstep(.743,.969,speck)*fine;
  float veins=(band0-.5)+.30*(band1-.5)+.15*(band2-.5)+.047*(pigment-.5);
  float seam=exp(-abs(veins-.083)*88.);
  float salts=bell(veins+.091,.004);
  float calcite=ss(.59,.879,pigment)*ss(.74,.93,speck);
  float needle=smoothstep(.19,.71,band1);
  vec3 petra=vec3(.858,.797,.777)*(.689+.33*band0+.194*band2+.11*pigment+.157*(speck-.51)*fine);
  petra*=1.-.31*seam*needle-.51*pores-.54*scatter;
  petra+=.18*salts*band2;
  petra+=vec3(.053,.037,.012)*exp(-sq(veins*9.));
  // The bevel sits in the stone, so it holds its screen position while the head turns.
  float hairline=P.x-.129+.203*(P.y-.68)+.0075*sin(68.*P.y)+.128*(band1-.51)+.031*(band2-.5)+.0056*(pigment-.5);
  float branch=hairline+.47*(P.y-.683)+.013*sin(28.*P.y)-.14*(band0-.48);
  float fracture=min(abs(hairline),abs(branch)+.065*ss(.69,.74,P.y)+.07*ss(.5,.462,P.y));
  float lace=ss(.453,.58,P.y)*ss(.26,.37,P.z);
  float inGold=band(fracture,.0008,min(.003,.00031+aa*.61))*lace;
  float bevel=bell(fracture,.0028)*lace;
  float rough=.32*band2+.59*pigment+.09*speck;
  float relief=.00048*(band2-.49)+.00015*(pigment-.5)*med+.000087*(speck-.5)*fine;
  relief+=.000053*(chisel-.5)*fine-.00036*pores*med-.00026*scatter-.00012*seam-.00058*bevel;
  vec3 B=perturb(N,p,relief);
  vec3 dir=normalize(vec3(-.86,.93,.47));
  vec3 kick=normalize(vec3(.91,.31,-.79));
  vec3 hair=normalize(vec3(-.51,.85,-.83));
  float ndl=dot(dir,B),diffuse=pow(sat((ndl+.088)/1.088),1.27);
  float topLight=pow(sat(dot(hair,B)),2.32);
  float fres=pow(1.-sat(dot(B,V)),3.);
  float edgeL=pow(sat(dot(B,kick)),2.3);
  float dist=dot(B,normalize(V+dir));
  float polish=pow(sat(dist),52.+rough*68.);
  float sheenB=pow(sat(dot(B,normalize(V+hair))),85.);
  float cold=pow(sat(dot(B,normalize(vec3(.67,.1,.34)))),2.);
  
  float space=pow(sat(occ*1.025),2.25);
  float fabricY=P.y-.443+.11*(P.x-.068);
  float castShadow=(1.-ss(.061,.138,abs(fabricY+.026)))*ss(.23,.36,P.z)*(1.-ss(.001,.37,unmask));
  vec3 diffusePart=petra*diffuse*light*vec3(1.063,1.017,.986);
  diffusePart+=petra*vec3(.04,.036,.046)*(.26+.61*max(0.,dot(B,vec3(0.,1.,0.))));
  diffusePart+=petra*vec3(.017,.027,.046)*(.36+.92*cold);
  vec3 quartz=vec3(1.,.976,.91)*(polish*.36+sheenB*.37+topLight*1.3);
  quartz+=vec3(.66,.778,.89)*(.083+.83*space)*fres*.53;
  quartz+=vec3(1.,.86,.58)*calcite*(.03+.93*polish+.6*diffuse)*1.93;
  vec3 ultrared=mix(vec3(.41,.442,.467),vec3(1.,.017,.009),red);
  quartz+=ultrared*(.49*edgeL+.49*pow(sat(dot(B,normalize(kick+V))),32.)+.081*fres);
  quartz+=vec3(1.,.6,.23)*pow(sat(dot(B,normalize(vec3(.13,1.,-.26)))),5.)*.28;
  vec3 marble=(diffusePart*(.081+.919*space)+quartz*(.155+.845*space))*(1.-.74*castShadow);
  marble*=1.-.56*bevel;
  marble=mix(marble,gold(.22+.7*diffuse+.48*rough+2.3*polish)*(.38+space),inGold);
  col=mix(marble,metal,k);
  if(abs(gild)<1.1)col+=vec3(2.,1.,.24)*bell(trans-lpos.y*.91,.008)*(.44+.73*wt);
  col=inlay(col,P,p,N,V,space,k,rough);
  col*=1.-.61*ss(1.4,1.99,time)*(1.-ss(2.04,2.44,time));
`
