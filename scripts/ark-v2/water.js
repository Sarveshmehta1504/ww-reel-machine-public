import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'
export function flood(scene){
 const water=new Reflector(new T.PlaneGeometry(10.5,135),{textureWidth:288,textureHeight:512,clipBias:.002,multisample:0})
 water.rotation.x=-Math.PI/2;water.position.set(.55,-1.98,0)
 const m=water.material;m.uniforms.clock={value:0}
 m.vertexShader='varying vec2 local;\n'+m.vertexShader.replace('vUv =','local=position.xy; vUv =')
 m.fragmentShader='varying vec2 local;uniform float clock;\n'+m.fragmentShader.replace('vec4 base = texture2DProj( tDiffuse, vUv );',`
 vec2 p=local;
 float r=length(p-vec2(-3.,0.)), f=clock-3.8;
 float q=sin(p.x*15.+p.y*7.+clock*2.)*.002+sin(p.y*21.-clock*3.+sin(p.x*18.))*.002;
 q+=sin(p.y*13.+p.x*64.+sin(p.y*23.)-clock*1.4)*.0013;
 float wave=exp(-abs(r-f*3.)*2.)*step(0.,f);
 q+=wave*.018*sin(22.*r-clock*15.);
 vec4 base=texture2D(tDiffuse,clamp(vUv.xy/vUv.w+vec2(q,.65*q),vec2(0.),vec2(1.)));
 base.rgb=mix(vec3(.081,.054,.045)*(.83+.13*cos(p.y*2.1+sin(p.x*2.+p.y*2.73))+.10*sin(p.x*4.2+sin(p.y*12.+p.x*3.9)+clock))+vec3(.009)*sin(p.y*66.+sin(p.x*36.)+clock),base.rgb,.082)+vec3(.4,.37,.27)*pow(min(.86,abs(q)*87.),5.);
 `).replace('blendOverlay( base.rgb, color )','base.rgb')
 scene.add(water)
 return (t,on)=>{water.visible=on;m.uniforms.clock.value=t}
}
