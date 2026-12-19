import { T,gl,glsl,scene,port,shader,set,time,render,effects,uvVert,asp } from './core.js'
import { lens } from './motion.js'

// Plate input is already display-referred. Undo the renderer's display curve
// so the same bloom, lens shutter and color pass work without clipping skin.
const layer=shader(uvVert,glsl+`
  varying vec2 st;
  uniform sampler2D plateA,plateB;
  uniform vec2 span,pivot;
  uniform float blend;
  void main(){
    vec2 q=clamp((st-.5)*span+pivot,vec2(.0001),vec2(.9999));
    vec3 first=texture2D(plateA,q).rgb,second=texture2D(plateB,q).rgb;
    // Keep fast edges crisp rather than superimposing two distant silhouettes.
    float motion=smoothstep(.08,.42,length(first-second));
    float shutter=mix(blend,step(.5,blend),motion);
    vec3 v=mix(first,second,shutter);
    vec3 y=pow(v,vec3(1./.465));
    vec3 a=2.51-2.43*y,b=.03-.59*y;
    gl_FragColor=vec4((sqrt(b*b+.56*a*y)-b)/(2.*a),1.);
  }`,{plateA:null,plateB:null,span:[1,1],pivot:[.5,.5],blend:0})
port(scene,layer)
const cache=new Map()
let shot

// Bound the roll and offset of the real lens track, including the shutter
// endpoints. Ease into the required overscan instead of reflecting the edges.
function framing(start,end,aspect,[x,y]){
  const w=Math.min(1,asp/aspect),h=Math.min(1,aspect/asp)
  const safe=(k)=>Math.min(1.6,1/Math.max(.001,2*Math.min(k,1-k)))
  const base=Math.max(1.035,safe(x)*w,safe(y)*h)
  const track=[]
  for(let i=start;i<end;i++){
    const {lA,lB,lC}=lens(i)
    let scale=base,dx=0,dy=0
    for(const [z,u,v,r] of [lA,lC,lB]){
      const s=Math.abs(Math.sin(r)),c=Math.abs(Math.cos(r)),a=1+2*Math.abs(u),b=1+2*Math.abs(v)
      dx=Math.max(dx,w*z*(a*c+b*s/asp)*.514)
      dy=Math.max(dy,h*z*(a*s*asp+b*c)*.514)
      scale=Math.max(scale,2*dx,2*dy)
    }
    track.push({dx,dy,scale})
  }
  // Suppress edge pumping on brief kicks. The zoom into a hit starts before it lands.
  return track.map(({dx,dy},i)=>{
    let zoom=base
    for(let j=Math.max(0,i-21);j<Math.min(track.length,i+22);j++){
      zoom=Math.max(zoom,base+(track[j].scale-base)*Math.cos((i-j)*Math.PI/44)**2)
    }
    const clamp=(k,d)=>Math.min(1-d/zoom,Math.max(d/zoom,k))
    return {span:[w/zoom,h/zoom],pivot:[clamp(x,dx),clamp(1-y,dy)]}
  })
}

window.remixFrame=async({frame,start,end,focus,a,b,blend,images})=>{
  for(const [id,tex] of cache)if(frame===start||(id!==a&&id!==b)){
    tex.dispose();tex.image.close();cache.delete(id)
  }
  for(const [id,src] of images){
    const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(src):Uint8Array.from(atob(src),s=>s.charCodeAt(0))
    const bitmap=await createImageBitmap(new Blob([bytes],{type:'image/jpeg'}),{imageOrientation:'flipY',colorSpaceConversion:'none'})
    const tex=new T.Texture(bitmap)
    tex.minFilter=T.LinearFilter;tex.generateMipmaps=false;tex.needsUpdate=true
    cache.set(id,tex)
  }
  const plateA=cache.get(a),plateB=cache.get(b)
  if(frame===start)shot=framing(start,end,plateA.image.width/plateA.image.height,focus)
  set(layer,{...shot[frame-start],plateA,plateB,blend})
  const hit=(n,w)=>Math.exp(-(((frame-n)/w)**2))
  const fx=effects()
  fx.grain=.012;fx.edge=.44;fx.chrom=.72;fx.bloom=.043;fx.accent=0
  fx.zoom=.088*hit(86,4)-.085*hit(162,3)+.12*hit(310,5)+.12*hit(456,4)
    -.1*hit(607,4)+.11*hit(680,4)+.12*hit(828,4)-.12*hit(941,3)+.09*hit(1050,5)
  fx.spin=.11*hit(311,5)-.10*hit(458,6)+.12*hit(751,4)+.08*hit(1125,4)
  fx.mono=.79*hit(453,15)+.55*hit(1068,6)
  fx.expo=1-.68*hit(455,2.6)-.87*hit(899,4.1)
  fx.flash=.097*hit(122,1.4)+.094*hit(529,1.5)+.13*hit(644,1.4)+.11*hit(829,2)+.12*hit(903,1.6)
  time.value=frame/60
  render(fx,frame)
  if(gl.getContext().isContextLost())throw Error('WebGL 2 context lost. Check Chrome graphics acceleration.')
  return gl.domElement.toDataURL('image/jpeg',.99).split(',')[1]
}
