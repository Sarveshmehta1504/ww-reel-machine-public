// npm ci, then node render.mjs --preview or node render.mjs
import {build} from 'esbuild'
import {chromium} from 'playwright-core'
import {spawn, spawnSync} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath, pathToFileURL} from 'node:url'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import {parseArgs} from 'node:util'
import {unpack} from './decode.mjs'

const {values:args}=parseArgs({options:{
  preview:{type:'boolean'}, music:{type:'string'}, still:{type:'string'}, help:{type:'boolean'}
}})
if(args.help){
 console.log('node render.mjs [--preview] [--music ./track.mp3] [--still 956]')
 process.exit(0)
}
const base=path.dirname(fileURLToPath(import.meta.url))
const music=args.music && path.resolve(args.music)
if(music && !fs.statSync(music,{throwIfNoEntry:false})?.isFile()) throw Error('Cannot find local music file '+music)
const frameNumber = args.still === undefined ? null : Number(args.still)
if(frameNumber!==null && (!Number.isInteger(frameNumber)||frameNumber<0||frameNumber>1185))throw Error('--still accepts a frame from 0 to 1185')
const width=args.preview?432:1080
const height=width*16/9
const n=1186
const format=args.preview?'preview':'royalty'
const name=frameNumber===null?format+'.mp4':'frame-'+frameNumber+(args.preview?'-small':'')+'.png'
const outDir=path.join(base,'output')
const out=path.join(outDir,name)
fs.mkdirSync(outDir,{recursive:true})
if(frameNumber===null && spawnSync('ffmpeg',['-version'],{stdio:'ignore'}).status!==0)throw Error('FFmpeg needs to be available on the PATH.')
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'astra-film-'))
let browser,ff,problem
try{
  // The kit writes generated files only to a fresh temporary directory.
  await unpack(tmp)
  const redirect = {name:'cast',setup(build){
   build.onResolve({filter:/\.bin$/},args=>{
     const p=path.resolve(args.resolveDir,args.path)
     return {path:path.join(tmp,path.relative(base,p))}
   })
  }}
  const pack=await build({entryPoints:[path.join(base,'src','main.js')],plugins:[redirect],bundle:true,write:false,format:'iife',loader:{'.bin':'binary'},minify:true})
  const html=path.join(tmp,'index.html')
  fs.writeFileSync(html,'<!doctype html><meta charset="utf-8"><body style="margin:0"><script>'+pack.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script>')
  browser=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{channel:'chrome'})
  const page=await browser.newPage({viewport:{width,height}})
  page.on('pageerror',e=>{problem=e.message})
  page.on('console',m=>{if(m.type()==='error')problem=m.text()})
  await page.goto(pathToFileURL(html).href,{waitUntil:'domcontentloaded',timeout:90000})
  if(problem)throw Error(problem)
  await page.waitForFunction(()=>window.ready,null,{timeout:30000})
  async function capture(i,png=false){
    const data=await page.evaluate(({i,png})=>{
      window.frameAt(i)
      const c=document.querySelector('canvas')
      if(!c || c.getContext('webgl2').isContextLost())throw Error('WebGL 2 is unavailable. Check Chrome graphics acceleration.')
      return c.toDataURL(png?'image/png':'image/jpeg',.995).split(',')[1]
    },{i,png})
    if(problem)throw Error(problem)
    return Buffer.from(data,'base64')
  }
  const dest=path.join(tmp,name)
  if(frameNumber!==null){
    fs.writeFileSync(dest,await capture(frameNumber,true))
  }else{
    const cfg=['-v','error','-framerate','60','-f','image2pipe','-vcodec','mjpeg','-i','pipe:0','-i',path.join(base,'assets','effects.m4a')]
    if(music)cfg.push('-i',music,'-filter_complex','[2:a]aresample=48000,apad,atrim=end=19.766667,afade=t=out:st=19.58:d=0.186667,volume=0.68[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:latency=1[a]','-map','0:v:0','-map','[a]','-c:a','aac','-b:a','224k')
    else cfg.push('-map','0:v:0','-map','1:a:0','-c:a','copy')
    cfg.push('-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf',args.preview?'18':'15','-preset',args.preview?'veryfast':'fast','-maxrate',args.preview?'10M':'44M','-bufsize',args.preview?'18M':'72M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',dest)
    ff=spawn('ffmpeg',cfg,{stdio:['pipe','inherit','inherit']})
    ff.stdin.on('error',e=>{problem=e.message})
    const done=once(ff,'close')
    for(let i=0;i<n;i++){
      if(ff.exitCode!==null) throw Error('FFmpeg stopped at frame '+i)
      const data=await capture(i)
      if(!ff.stdin.write(data))await once(ff.stdin,'drain')
      if(i%120===0)console.log('Rendering '+i+' / '+n)
    }
    ff.stdin.end()
    const [code]=await done
    if(code!==0||problem)throw Error(problem||'FFmpeg exited with status '+code)
  }
  fs.copyFileSync(dest,out)
  console.log('Saved '+out)
}finally{
  if(ff && ff.exitCode===null)ff.kill()
  if(browser)await browser.close()
  fs.rmSync(tmp,{recursive:true,force:true})
}
