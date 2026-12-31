import fs from 'node:fs'
import {build} from 'esbuild'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>fs.readFileSync(p,'utf8'),data={}
for(let file of fs.readdirSync('maps')){
 const type=({jpg:'image/jpeg',glb:'model/gltf-binary',woff2:'font/woff2'})[file.split('.').pop()]
 if(type)data[file]='data:'+type+';base64,'+fs.readFileSync('maps/'+file).toString('base64')
}
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,minify:true,format:'iife',plugins:[{
 name:'inline-media',setup(plugin){
 plugin.onLoad({filter:/(valley|film)\.js$/},({path})=>({contents:read(path)
 .replace("'maps/'+name+n+'.jpg'","window.art[name+n+'.jpg']")
 .replace("'maps/orchard.glb'","window.art['orchard.glb']")
 .replace("'url(maps/inter-800.woff2)'","'url('+window.art['inter-800.woff2']+')'")}))
 }
}]})).outputFiles[0].text
const sound=execFileSync('ffmpeg',['-v','error','-i','mix.wav','-b:a','192k','-f','mp3','-'],{maxBuffer:4000000}).toString('base64')
const contents=read('viewer.html').replace('/*MEDIA*/',()=>`window.art=${JSON.stringify(data)};\n${code.replaceAll('</script','<\\/script')}`).replace('AUDIO_BYTES',sound)
fs.writeFileSync('web-wizard-new-year-2027-ad-viewer.html',contents+'\n<!--\n'+read('node_modules/three/LICENSE')+read('maps/Inter-LICENSE.txt')+'\n-->')
