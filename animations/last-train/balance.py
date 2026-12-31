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
  print([x[:40] for x in p.locator('button').evaluate_all("bs=>bs.map(b=>b.ariaLabel||b.title||'').filter(x=>/account|credits|profile/i.test(x))")],flush=True)
  btn=p.get_by_role('button',name=re.compile('account details|Google Account',re.I)).first
  if btn.is_visible():
   btn.click(timeout=12000)
   p.wait_for_timeout(2000)
   print(re.findall(r'[\d,]+\s*(?:Google Flow |AI |Flow )?credits?',p.locator('body').inner_text(),re.I))
   p.keyboard.press('Escape')
  break
