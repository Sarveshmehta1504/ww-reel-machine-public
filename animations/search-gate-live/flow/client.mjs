import os from 'node:os'
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const root=path.resolve('../..')
const accounts=JSON.parse(execFileSync('python3',['-c','from reelmachine.flow_pool import load_accounts;import json;print(json.dumps([(x["id"],x["studio_url"]) for x in load_accounts()]))'],{cwd:root}))
const acc=process.env.WW_FLOW_ACCOUNT||'acc3'
const addr=accounts.find(([id])=>id===acc)[1]
process.env.FLOW_MCP_HOME=path.join(os.homedir(),'.flow-mcp','accounts',acc)
process.env.FLOW_MCP_PORT=new URL(addr).port
const {RemoteCore}=await import(path.join(os.homedir(),'flow-mcp/dist/remote.js'))
export const api=new RemoteCore()
export async function status(){
 const s=await api.status({detailed:true})
 let f=s.flow
 const info={signedIn:f.signedIn,project:f.inProject,credits:f.credits_remaining,busy:s.jobs.some(x=>['running','queued'].includes(x.status)),paused:!!s.pacing}
 console.log(info)
 return info
}
if(process.argv[2]==='status')await status().catch(e=>console.log('Status unavailable',e.name, e.message.match(/(401|403|timeout|ENOENT|fetch failed|login)/i)?.[0]))
