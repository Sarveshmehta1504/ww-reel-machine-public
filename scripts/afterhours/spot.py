"""Spot-check public posts missing from the archive, without saving video or comments."""
from voice import *
import json,re,time,random
from playwright.sync_api import sync_playwright
links={'justmates.tv':'DhJx0J3hMc2','iamnamang':'DgbtUD_NdTN','jayantcreates.ai':'DgzzsH_J09g','lalajipromax':'DhKoIvgButW','backto2010story':'DfzhB2mJSan','steamedstartup':'Df6i_ZyT_eT'}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel="chrome")
    ctx=browser.new_context(storage_state=str(root/'.ig_session.json'))
    page=ctx.new_page()
    stop=[]
    page.on('response',lambda r:stop.append('rate limit') if r.status==429 else None)
    results={}
    for h,code in links.items():
        if stop:break
        try:
            r=page.goto('https://www.instagram.com/'+h+'/reel/'+code+'/',wait_until='domcontentloaded',timeout=30000)
            time.sleep(random.uniform(4,7))
            if stop or r.status in [401,403,429] or re.search('challenge|checkpoint|accounts/login|two_factor|suspended',page.url) or re.search(r"log in to continue|confirm it.s you|enter the code|try again later|please wait a few minutes|security check|captcha|we restrict|unusual activity|sign up to see",page.locator('body').inner_text(),re.I) or page.locator('input[type=password]').count():
                print('stopped for access');break
            el=page.locator('video').first
            if el.count():
                duration=el.evaluate('v=>v.duration')
                rec={'seconds':duration}
                if page.locator('time').count():rec['date']=page.locator('time').first.get_attribute('datetime')
                print(h,rec,flush=True)
                results[code]=rec
                (out/'spots.json').write_text(json.dumps(results,indent=2))
                el.evaluate('v=>{v.pause();v.muted=true}')
                for j,f in enumerate([.01,.08,.4,.8,.95]):
                    if not duration or stop:break
                    el.evaluate('(v,t)=>{v.currentTime=t}',duration*f)
                    time.sleep(random.uniform(.8,1.5))
                    el.screenshot(path=str(out/(code+'_'+str(j)+'.jpg')),timeout=8000)
            else:print(h,'no public video')
        except Exception as e:print(type(e).__name__)
    browser.close()
