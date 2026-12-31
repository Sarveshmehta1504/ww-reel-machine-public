import {api,check} from './connect.mjs'
import fs from 'node:fs'
try{
 if(!await check())throw Error('no credit reading')
 let x=await api.new_project({title:'Web Wizard • Ek Last Change'})
 console.log('Created',!!x.id)
 if(x.id)fs.writeFileSync('proof/created.json',JSON.stringify({id:x.id}))
 await check()
}catch(e){console.log('Setup:',e.message.replace(/https?:\S+/g,'').slice(0,150))}
process.exit()
