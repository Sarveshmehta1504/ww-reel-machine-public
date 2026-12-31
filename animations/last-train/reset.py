from studio import *
ids=json.loads(Path('ids.json').read_text())
r=api(2,'status',detailed=False)
jobs={j['id']:j for j in r['jobs']}
assert jobs[ids[1]]['status']=='queued'
print(api(2,'cancel',job_id=ids[1]).get('status'),flush=True)
from playwright.sync_api import sync_playwright
sys.path.insert(0,'../..')
from reelmachine.flow_pool import load_accounts
with sync_playwright() as pw:
 a=next(a for a in load_accounts() if a['id']=='acc2')
 b=pw.chromium.connect_over_cdp(a['cdp_url'],timeout=120000)
 for p in b.contexts[0].pages:
  if p.url!=r['flow']['url']:continue
  prompt=p.locator('flow-project-page flow-prompt-box .ProseMirror').first.inner_text(timeout=60000)
  print(len(prompt),flush=True)
  if prompt.startswith('Premium hand-animated') and len(prompt)<len(jobs[ids[0]]['prompt'])-150:
   new=p.context.new_page()
   url=p.url
   p.close()
   new.goto(url,wait_until='commit',timeout=120000)
   print('Reopened project')
  break
