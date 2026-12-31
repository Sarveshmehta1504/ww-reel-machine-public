import os from 'node:os'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const acc='acc2'
const addr=execFileSync('python3',['-c','from reelmachine.flow_pool import load_accounts;print(next(x["cdp_url"] for x in load_accounts() if x["id"]=="acc2"))'],{cwd:path.resolve('../..')}).toString().trim()
process.env.FLOW_MCP_HOME=path.join(os.homedir(),'.flow-mcp','accounts',acc)
process.env.FLOW_MCP_CDP_PORT=new URL(addr).port
const {getFlowState}=await import(path.join(os.homedir(),'flow-mcp/dist/flow.js'))
try{const f=await getFlowState(true);console.log(f.signedIn,f.inProject,f.credits_remaining)}catch{console.log('Not available')}
process.exit()
