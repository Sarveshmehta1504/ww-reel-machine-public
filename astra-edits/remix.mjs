// node remix.mjs "./my clips" [--preview] [--music "./track.mp3"]
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {parseArgs} from 'node:util'
import {spawn,spawnSync} from 'node:child_process'
import {once} from 'node:events'
import {build} from 'esbuild'
import {chromium} from 'playwright-core'
import {fps,frames,capacity,plan,playback} from './src/cuts.js'

const base=path.dirname(fileURLToPath(import.meta.url))
const movies={mp4:'mov',m4v:'mov',mov:'mov',mkv:'matroska',webm:'matroska',avi:'avi'}
const musicTypes={mp3:'mp3',wav:'wav',m4a:'mov',aac:'aac',flac:'flac',ogg:'ogg',opus:'ogg'}
const ext=file=>path.extname(file).slice(1).toLowerCase()
const quiet=['-v','error']
function command(tool,argv){
  const r=spawnSync(tool,[...quiet,...argv],{encoding:'utf8'})
  if(r.error)throw Error('Cannot run '+tool+' on PATH. '+r.error.message)
  if(r.status!==0)throw Error(r.stderr.trim()||tool+' failed')
  return r.stdout
}

// Force local, ordinary media containers. No playlists, network inputs or shell commands.
function inspect(file,audio=false){
  const types=audio?musicTypes:movies, type=Object.hasOwn(types,ext(file))&&types[ext(file)]
  if(!type||!fs.lstatSync(file,{throwIfNoEntry:false})?.isFile())throw Error('Expected a supported local file: '+file)
  const input=['-protocol_whitelist','file','-f',type,'-i',file]
  const data=JSON.parse(command('ffprobe',['-select_streams',audio?'a:0':'V:0','-show_entries',
    'stream=avg_frame_rate,duration:format=duration','-of','json',...input]))
  const stream=data.streams?.[0]
  if(!stream)throw Error('No '+(audio?'audio':'video')+' stream in '+file)
  const duration=Number(stream.duration)||Number(data.format?.duration)
  if(!(duration>0&&Number.isFinite(duration)))throw Error('No usable duration in '+file+'. Export a standard MP4 or audio track first.')
  const name=path.basename(file)
  const [num,den]=(stream.avg_frame_rate||'0/1').split('/').map(Number)
  const match=/@(\d{1,3})x(\d{1,3})(?=\.[^.]+$)/i.exec(name)
  const focus=match?match.slice(1).map(v=>Number(v)/100):[.5,.5]
  if(focus.some(v=>v>1))throw Error('Focus coordinates must be percentages between 0 and 100 in '+name)
  return {input,name,duration,rate:Math.max(1,Math.min(fps,num/den||30)),focus}
}
function list(folder){
  const collator=new Intl.Collator('en',{numeric:true,sensitivity:'base'})
  const files=[]
  for(const entry of fs.readdirSync(folder,{withFileTypes:true})){
    if(entry.isFile()&&Object.hasOwn(movies,ext(entry.name)))files.push(entry.name)
    else if(!entry.name.startsWith('.'))console.warn('Skipping non-video or subfolder:',entry.name)
  }
  if(!files.length||files.length>capacity)throw Error('Choose 1–'+capacity+' clips. Found '+files.length+' supported files in '+folder)
  return files.sort((a,b)=>collator.compare(a,b)||a.localeCompare(b)).map(name=>inspect(path.join(folder,name)))
}

// Decode only the part in use. Work one shot at a time, with two active GPU textures.
// Limit side padding on wide sources while preserving the requested focal point.
function extract({clip,from,span},dir,height){
  const [x,y]=clip.focus
  const layout=[
    "scale=w='max(2,trunc(iw*if(gt(sar,0),sar,1)/2)*2)':h=ih",'setsar=1',
    "crop=w='min(iw,trunc(ih*.6)*2)':h='min(ih,trunc(iw*1.1)*2)':x='(iw-ow)*"+x+"':y='(ih-oh)*"+y+"'",
    "scale=w=-2:h='min(ih,"+height*1.25+")':flags=lanczos:out_color_matrix=bt601:out_range=full",'format=yuvj444p'
  ]
  const read=(single=false)=>command('ffmpeg',['-nostdin','-threads','2',...(single?[]:['-ss',from.toFixed(7)]),
    ...clip.input,'-map','0:V:0','-an','-filter_threads','2',
    ...(single?['-frames:v','1']:['-t',span.toFixed(7)]),
    '-vf',single?layout.join(','):['fps='+clip.rate+':start_time=0:eof_action=pass',...layout].join(','),
    '-threads','2','-q:v','1',path.join(dir,'%04d.jpg')])
  read()
  if(!fs.readdirSync(dir).length){
    console.warn('Short shot in '+clip.name+'. Using the first frame as a moving still.')
    read(true)
  }
  const images=fs.readdirSync(dir).sort().map(name=>path.join(dir,name))
  if(!images.length)throw Error('Could not decode '+clip.name)
  return images
}

function encoder(dest,music,preview){
  const args=[...quiet,'-nostdin','-framerate',String(fps),'-f','image2pipe','-vcodec','mjpeg','-i','pipe:0',
    '-protocol_whitelist','file','-i',path.join(base,'assets','effects.m4a')]
  if(music){
    if(music.duration<frames/fps)console.warn('The supplied music is short and will loop to fill the cut.')
    args.push('-stream_loop','-1',...music.input,'-filter_complex',
      '[2:a:0]aresample=48000,atrim=end_sample=948800,afade=t=out:st=19.5:d=0.266667,volume=.68[m];'+
      '[1:a:0][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.87:latency=1,atrim=end_sample=948800[mix]',
      '-map','0:v:0','-map','[mix]','-c:a','aac','-b:a','256k')
  }else args.push('-map','0:v:0','-map','1:a:0','-c:a','copy')
  args.push('-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
    '-c:v','libx264','-threads','4','-crf',preview?'18':'15','-preset',preview?'veryfast':'fast','-maxrate',preview?'10M':'44M',
    '-bufsize',preview?'18M':'72M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-movflags','+faststart',dest)
  return spawn('ffmpeg',args,{stdio:['pipe','inherit','inherit']})
}

async function main(){
  const {values:args,positionals}=parseArgs({allowPositionals:true,options:{
    preview:{type:'boolean'},music:{type:'string'},help:{type:'boolean'}
  }})
  if(args.help||positionals.length!==1){
    console.log('node remix.mjs "./clips" [--preview] [--music "./track.mp3"]\n'+
      '1–32 MP4, MOV, M4V, WebM, MKV or AVI clips, ordered by filename. Trim to the action first.\n'+
      '16 base shots. Short sets repeat. Add @65x40 before the extension to aim at 65% across and 40% down.\n'+
      'Clip sound is muted. The kit adds its own effects and optional local music (MP3, WAV, M4A, AAC, FLAC, OGG, Opus).')
    if(!args.help)process.exitCode=1
    return
  }
  const folder=fs.realpathSync(positionals[0]),out=path.join(base,'output')
  const name=args.preview?'remix-preview.mp4':'remix.mp4'
  fs.mkdirSync(out,{recursive:true})
  if(folder===fs.realpathSync(out))throw Error('Choose a separate folder for your source videos.')
  command('ffmpeg',['-version'])
  const clips=list(folder),shots=plan(clips),music=args.music!==undefined?inspect(path.resolve(args.music),true):null
  const width=args.preview?432:1080,height=width*16/9
  const crop=clips.some(c=>c.focus.some(v=>v!==.5))?'Custom focus points':'Center crop'
  console.log(clips.length+' source clips → '+shots.length+' shots. '+crop+', clip audio off, kit effects'+(music?' + '+music.name:'.'))
  const tmp=fs.mkdtempSync(path.join(out,'.remix-'))
  const dest=path.join(tmp,name),dir=path.join(tmp,'frames')
  let browser,ff,problem
  try{
    const bundle=await build({entryPoints:[path.join(base,'src/footage.js')],bundle:true,write:false,format:'iife',minify:true})
    browser=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{channel:'chrome'})
    const page=await browser.newPage({viewport:{width,height},offline:true,serviceWorkers:'block'})
    page.on('pageerror',e=>{problem=e.message})
    page.on('console',m=>{if(m.type()==='error')problem=m.text()})
    await page.addScriptTag({content:bundle.outputFiles[0].text})
    if(problem)throw Error(problem)
    ff=encoder(dest,music,args.preview)
    ff.stdin.on('error',e=>{problem=e.message})
    const done=once(ff,'close')
    for(const shot of shots){
      const {clip,start,end,from,span}=shot
      console.log('Frames '+start+'–'+(end-1)+'  '+clip.name+'  '+from.toFixed(2)+'–'+(from+span).toFixed(2)+'s')
      fs.mkdirSync(dir)
      const files=extract(shot,dir,height),rates=playback(start,end)
      if(files.length<3)console.warn('Only '+files.length+' source frame(s) in this shot. Camera movement will carry the hold.')
      let known=[]
      for(let frame=start;frame<end;frame++){
        if(problem||ff.exitCode!==null)throw Error(problem||'Encoder stopped at frame '+frame)
        const t=rates[frame-start]*(files.length-1)
        const a=Math.floor(t),b=Math.ceil(t)
        const ids=a===b?[a]:[a,b]
        const images=ids.filter(i=>!known.includes(i)).map(i=>[i,fs.readFileSync(files[i],'base64')])
        known=ids
        const blend=(t-a)**2*(3-2*(t-a))
        const data=await page.evaluate(o=>window.remixFrame(o),{frame,start,end,focus:clip.focus,a,b,blend,images})
        if(!ff.stdin.write(Buffer.from(data,'base64')))await once(ff.stdin,'drain')
      }
      fs.rmSync(dir,{recursive:true})
    }
    ff.stdin.end()
    const [code]=await done
    if(problem||code!==0)throw Error(problem||'FFmpeg exited with status '+code)
    fs.renameSync(dest,path.join(out,name))
    console.log('Saved '+path.join(out,name))
  }finally{
    if(ff&&ff.exitCode===null)ff.kill()
    if(browser)await browser.close()
    fs.rmSync(tmp,{recursive:true,force:true})
  }
}
main().catch(e=>{console.error('Remix failed:',e.message);process.exitCode=1})
