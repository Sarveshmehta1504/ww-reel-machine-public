import fs from 'node:fs'
import {build} from 'esbuild'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>fs.readFileSync(p,'utf8')
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,minify:true,format:'iife'})).outputFiles[0].text
const sound=execFileSync('ffmpeg',['-v','error','-i','mix.wav','-b:a','192k','-f','mp3','-']).toString('base64')
const contents=read('viewer.html').replace('/*MEDIA*/',()=>code.replaceAll('</script','<\\/script')).replace('AUDIO_BYTES',sound)
fs.writeFileSync('saltwind-viewer.html',contents+'\n<!--\n'+read('node_modules/three/LICENSE')+'\n-->')
