"""Collect public reel grid links and visible play counts only. Stop on login/rate checks."""
import json, re, time, random, datetime, pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[2]
out=root/'runs/afterhours/grid.json'
out.parent.mkdir(parents=True,exist_ok=True)
data={'at':datetime.datetime.now().astimezone().isoformat(),'profiles':{}}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel="chrome")
    path=root/'.ig_session.json'
    ctx=browser.new_context(storage_state=str(path) if path.exists() else None)
    page=ctx.new_page()
    stop=[]
    page.on('response',lambda r:stop.append('rate limit') if r.status==429 else None)
    def blocked():
        if re.search('challenge|checkpoint|accounts/login|two_factor|suspended',page.url) or re.search(r"log in to continue|confirm it.s you|enter the code|try again later|please wait a few minutes|security check|captcha|we restrict|unusual activity|sign up to see",page.locator('body').inner_text(),re.I) or page.locator('input[type=password]').count():stop.append('login or verification')
        return bool(stop)
    for a in json.loads((root/'research/watchlist.json').read_text())['accounts']:
        h=a['handle']
        if stop:break
        try:
            r=page.goto(a['reels_url'],wait_until='domcontentloaded',timeout=30000)
            if r.status in [401,403,429]:stop.append('access restricted')
            tiles={}
            for n in range(12):
                time.sleep(random.uniform(2.8,5.4))
                if blocked():break
                if page.get_by_text('This account is private',exact=False).count():break
                before=len(tiles)
                for node in page.locator('main a[href*="/reel/"]').all():
                    m=re.fullmatch(r'/(?:'+re.escape(h)+r'/)?reel/([\w-]+)/',node.get_attribute('href') or '')
                    if not m:continue
                    val=node.inner_text().strip()
                    tiles[m[1]]=val if re.fullmatch(r'[0-9,.]+[KMB]?',val,re.I) else tiles.get(m[1])
                if before==len(tiles):break
                page.mouse.wheel(0,1750)
            data['profiles'][h]=tiles
            print(h,len(tiles),flush=True)
        except Exception as exc:
            print(h,type(exc).__name__,flush=True)
            stop.append('read interrupted')
        if stop:data['stopped']=stop[0]
        out.write_text(json.dumps(data,indent=2))
    browser.close()
    print('done',stop[:1])
