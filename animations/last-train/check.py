from playwright.sync_api import sync_playwright
import re,sys
sys.path.insert(0,'../..')
from reelmachine.flow_pool import load_accounts
with sync_playwright() as pw:
 a=next(a for a in load_accounts() if a['id']=='acc'+sys.argv[1])
 b=pw.chromium.connect_over_cdp(a['cdp_url'])
 for p in b.contexts[0].pages:
  if 'flow.google.com/project/' not in p.url:continue
  print('flow',flush=True)
  print([(i,x[:22]) for i,x in enumerate(p.locator("button").evaluate_all("bs=>bs.slice(0,22).map(b=>b.ariaLabel||b.title||b.innerText||b.querySelector('img')?.alt||'')")) if "@" not in x],flush=True)
  print(re.findall(r'[\d,]+\s*(?:Google Flow |AI |Flow )?credits?',p.locator('body').inner_text(),re.I))
  break
