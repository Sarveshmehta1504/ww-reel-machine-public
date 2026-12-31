import {api} from './connect.mjs'
import os from 'node:os'
import path from 'node:path'
import fs from 'node:fs'
const {getFlowPage,inEnglish}=await import(path.join(os.homedir(),'flow-mcp/dist/chrome.js'))
try{
 let {id}=JSON.parse(fs.readFileSync('proof/created.json'))
 if(!/^[0-9a-f-]{36}$/.test(id))throw Error()
 const p=await getFlowPage()
 if(!p.url().includes(id)){
  if(p.url().includes('/project/'))throw Error('other project')
  await p.goto(inEnglish('https://flow.google.com/project/'+id),{waitUntil:'domcontentloaded'})
 }
 await p.getByRole("textbox",{name:"Editable text"}).first().waitFor({state:'visible',timeout:45000})
 console.log('Project open')
 await import('./generate.mjs')
}catch(e){console.log('Resume issue',e.name);process.exit(1)}
