from pathlib import Path
import urllib.request as u,json,sys
def api(i,method,**kw):
 token=(Path.home()/'.flow-mcp/accounts'/f'acc{i}'/'token').read_text().strip()
 req=u.Request('http://127.0.0.1:%s/api/%s'%(8786+i,method),json.dumps(kw).encode(),{'content-type':'application/json','x-flow-token':token})
 return json.load(u.build_opener(u.ProxyHandler({})).open(req,timeout=100))
if __name__=='__main__':
 r=api(int(sys.argv[1]),'status',detailed=True)
 print({k:v for k,v in r["flow"].items() if k not in ["url","email","name"]},[j["status"] for j in r["jobs"]][:5])
