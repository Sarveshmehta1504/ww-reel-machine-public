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
  p.screenshot(path='flow.jpg',quality=60,timeout=60000)
  from PIL import Image
  im=Image.open('flow.jpg'); im.thumbnail((800,550)); im.save('flow-small.jpg')
  break
