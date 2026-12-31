import {api,status} from './client.mjs'
try{
 const s=await status()
 if(!s.signedIn||s.paused||s.busy)throw Error('unavailable')
 const x=await api.new_project({title:'Web Wizard • Ek Last Change'})
 console.log('New project',!!x)
 await status()
}catch(e){console.log('Unavailable',e.message.match(/(unavailable|timeout|captcha|credits|failed|sign in|could not|login)/i)?.[0]||e.name)}
