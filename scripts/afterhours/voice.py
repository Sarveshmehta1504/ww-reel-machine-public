"""ElevenLabs only. Reuse the matching take across edits and stop on any failed generation."""
from pathlib import Path
import hashlib,sys,subprocess,os
here=Path(__file__).resolve().parent
root=here.parents[1]
out=root/'runs/afterhours'
sys.path.insert(0,str(root))
def read():
    for i,section in enumerate((here/'stories.txt').read_text().strip().split('# ')[1:],1):
        title,*rows=section.strip().splitlines()
        lines=[r.split('|') for r in rows]
        assert len(lines)==7 and all(len(l)==3 for l in lines),title
        text=' '.join(r[0] for r in lines)
        path=out/f'{i:02d}'
        yield i,title,lines,text,path,path/('ayush-'+hashlib.sha256(text.encode()).hexdigest()[:10]+'.mp3')
if __name__=='__main__':
    import eleven_web
    pending=[r for r in read() if not r[-1].exists() and (len(sys.argv)==1 or str(r[0]) in sys.argv)]
    print('new',len(pending),'characters',sum(len(r[3]) for r in pending),flush=True)
    if not pending:quit()
    # Open a new tab if this dedicated project profile already has an active editor.
    import re
    account=int(os.getenv("GALI_ACCOUNT","2"))
    pw=None
    page=None
    try:
        profile=eleven_web._account_paths(account)[1]
        if (profile/'SingletonLock').is_symlink() and subprocess.run(['ps','-p',os.readlink(profile/'SingletonLock').rsplit('-',1)[1]],stdout=subprocess.DEVNULL).returncode==0:
            pid=os.readlink(profile/'SingletonLock').rsplit('-',1)[1]
            assert pid.isdecimal()
            cmd=subprocess.check_output(["ps","-p",pid,"-o","command="],text=True)
            if '--user-data-dir='+str(profile) not in cmd:raise RuntimeError('Profile busy')
            port=int(re.search(r'--remote-debugging-port=(\d+)',cmd)[1])
            from playwright.sync_api import sync_playwright
            pw=sync_playwright().start()
            browser=pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port}')
            s=eleven_web.ElevenSession.__new__(eleven_web.ElevenSession)
            s.ctx=browser.contexts[0]
            page=s.page=s.ctx.new_page()
            s.account=account
            s.ready_voice=None
            s.audio=[]
            s.page.on("response",s._on_resp)
        else:
            s=eleven_web.get_session(account=account)
        s.page.set_viewport_size({"width":1450,"height":950})
        if not s.page.url.startswith(eleven_web.TTS_URL):
            s.page.goto(eleven_web.TTS_URL,wait_until="domcontentloaded",timeout=260000)
        s.page.locator(eleven_web.EDITOR).first.wait_for(state="visible",timeout=260000)
        s.open_editor()
        print(re.findall(r'[0-9,]+ credits remaining',s.page.locator('body').inner_text(),re.I),flush=True)
        s.page.wait_for_timeout(5200)
        eleven_web.VOICE_BTN=['button:has-text("Ayush M"):visible','[role="button"]:has-text("Ayush M"):visible','button[aria-label="Select voice"]:visible','button[data-testid*="voice" i]:visible:not([aria-label*="Unpin"])']
        for _ in range(6):
            label=s.current_voice_label()[0] or ''
            if label:break
            s.page.wait_for_timeout(2200)
        if '@' not in label:print('Selected catalog label',label[:55],flush=True)
        if 'Ayush M' not in label:
            buttons=s.page.locator('button:visible').all_inner_texts()
            print('TTS controls',[b[:65] for b in buttons if b and '@' not in b and (' - ' in b or 'Voice' in b or 'Ayush' in b or 'Generate' in b)],flush=True)
            if not label:raise RuntimeError('Check selected')
        s.select_voice('Ayush M')
        if 'Ayush M' not in (s.current_voice_label()[0] or ''):raise RuntimeError('Check selected ElevenLabs voice')
        # Paste a complete paragraph so the editor receives a single undoable edit.
        def paste_paragraph(page,loc,paragraph):
            loc.focus()
            page.keyboard.insert_text(paragraph)
        eleven_web._human_type=paste_paragraph
        for i,title,lines,text,path,mp3 in pending:
            if mp3.exists():continue
            remaining=re.findall(r'([0-9,]+) credits remaining',s.page.locator('body').inner_text(),re.I)
            if remaining and int(remaining[0].replace(',',''))<len(text):raise RuntimeError('credits')
            path.mkdir(exist_ok=True,parents=True)
            tmp=mp3.with_suffix('.part.mp3')
            s.speak(text,tmp)
            duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(tmp)]))
            if not 7<duration<75:raise RuntimeError('check take')
            os.replace(tmp,mp3)
            print(i,title,round(duration,2),flush=True)
    except Exception as e:
        import traceback
        print([(f.name,f.lineno) for f in traceback.extract_tb(e.__traceback__)])
        print('Stopped',type(e).__name__,next((k for k in ['Check selected','No audio','not logged','NOT signed','Unusual activity','credits','check take','Timeout'] if k in str(e)),'check editor'),flush=True)
        sys.exit(1)
    finally:
        if page and not page.is_closed():page.close()
        if pw:pw.stop()
        else:eleven_web.close_session()
