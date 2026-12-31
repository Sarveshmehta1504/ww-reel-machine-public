import {api} from './connect.mjs'
import os from 'node:os'
import path from 'node:path'
import fs from 'node:fs'
const {getFlowPage}=await import(path.join(os.homedir(),'flow-mcp/dist/chrome.js'))
try{
 let {id}=JSON.parse(fs.readFileSync('proof/created.json'))
 const p=await getFlowPage()
 let b=await p.locator('body').innerText({timeout:7500})
 console.log({project:p.url().includes(id),loading:b.includes('Loading'),account:await p.getByRole('button',{name:'Account details'}).count(),error:b.match(/Something went wrong|out of memory|try again|no internet|sign in|error|refresh|unavailable|reload/i)?.[0],percent:b.match(/[0-9]+%/g),warnings:b.match(/try again|failed|Generating|Generating video|Generating image|Add images|video model|Video generation|trouble/gi),num:b.length,buttons:await p.getByRole('button').count()})
}catch(e){console.log('Flow check',e.name)}
process.exit()
