import os from 'node:os'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const acc='acc2'
const addr=execFileSync('python3',['-c','from reelmachine.flow_pool import load_accounts;print(next(x["cdp_url"] for x in load_accounts() if x["id"]=="acc2"))'],{cwd:path.resolve('../..')}).toString().trim()
process.env.FLOW_MCP_HOME=path.join(os.homedir(),'.flow-mcp','accounts',acc)
process.env.FLOW_MCP_CDP_PORT=new URL(addr).port
const {LocalCore,shapes}=await import(path.join(os.homedir(),'flow-mcp/dist/core.js'))
export const api=new LocalCore()
export async function check(){
 let s=await api.status({detailed:true})
 console.log({signedIn:s.flow.signedIn,project:s.flow.inProject,credits:s.flow.credits_remaining,active:s.jobs.filter(j=>['running','queued'].includes(j.status)).length})
 if(s.pacing||s.jobs.some(j=>['running','queued'].includes(j.status))||!s.flow.signedIn||!s.flow.inProject)throw Error('not available')
 return s.flow.credits_remaining
}
