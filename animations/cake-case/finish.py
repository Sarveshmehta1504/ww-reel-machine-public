"""Run from repo root. Composite episode titles, original animated graphics, sound and QC."""
from pathlib import Path
import json, os, subprocess as sp, sys, math
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from mix import mix
D=Path(__file__).resolve().parent
os.chdir(D)
sys.path.insert(0,str(D.parents[1]))
from reelmachine import config, quality
cv.setNumThreads(2)
Path('cache').mkdir(exist_ok=True)
beats=json.loads(Path('beats.json').read_text())
names=['Missing-Cake','Seven-Letters','Just-One-Post']
ink='#151427'; cream='#fff4e2'; yellow='#ffdb38'; coral='#e93443'
def canvas(w,h):
    im=Image.new('RGBA',(w,h))
    return im,ImageDraw.Draw(im)
def label(d,x,y,text,size,color,width,stroke=0,font='Arial Black'):
    while size>10:
        f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttf',size)
        if d.textlength(text,font=f)<=width:break
        size-=2
    d.text((x,y),text,font=f,fill=color,anchor='mm',stroke_fill='#100e1b',stroke_width=stroke)
def layer(im):
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGBA2BGRA)
import ctypes
engine=Path('cache/overlay.dylib')
if not engine.exists() or engine.stat().st_mtime < Path('overlay.cpp').stat().st_mtime:
    tmp=Path(f'cache/overlay-{os.getpid()}.dylib')
    sp.run(['clang++','-O3','-dynamiclib','overlay.cpp','-o',str(tmp)],check=True)
    tmp.replace(engine)
paste=ctypes.CDLL(str(D/'cache/overlay.dylib')).paste
paste.argtypes=[ctypes.c_void_p,ctypes.c_void_p]+[ctypes.c_int]*4
paste.restype=None
def place(dst,src,x,y,scale=1):
    if abs(scale-1)>.001:src=cv.resize(src,None,fx=scale,fy=scale,interpolation=cv.INTER_LINEAR)
    h,w=src.shape[:2];x=int(x-w/2);y=int(y-h/2)
    top=max(0,-y);left=max(0,-x);src=src[top:min(h,1920-y),left:min(w,1080-x)]
    if src.size==0:return
    a=dst[y+top:y+top+len(src),x+left:x+left+src.shape[1]]
    paste(a.ctypes.data,src.ctypes.data,len(src),src.shape[1],a.strides[0],src.strides[0])
def pop(t):
    return 1-.21*math.exp(-12*t)*math.cos(16*t)
logo=cv.imread('../../assets/tm_logo.png',cv.IMREAD_UNCHANGED)
def brand(size):
    return cv.resize(logo,(size,round(size*logo.shape[0]/logo.shape[1])),interpolation=cv.INTER_AREA)
mark=brand(304);endmark=brand(534)
def cap(text,on,w=930):
    im,d=canvas(w,118)
    label(d,w//2,51,text,79,yellow if on else 'white',w-32,8)
    return layer(im)
def badge(ep):
    im,d=canvas(226,80)
    d.rounded_rectangle((3,3,219,74),24,fill=coral,outline=ink,width=7)
    label(d,110,35,'PART '+str(ep),42,'white',182)
    return layer(im)
def card(a,b,c,good=False):
    im,d=canvas(828,288)
    d.rounded_rectangle((10,16,821,284),43,fill=ink)
    d.rounded_rectangle((5,4,817,270),42,fill=cream,outline=ink,width=8)
    d.ellipse((42,38,76,72),fill='#19876d' if good else coral)
    label(d,420,51,a,33,'#504858',645)
    label(d,415,131,b,69,ink,752)
    label(d,414,215,c,41,'#067262' if good else '#be253c',746)
    return layer(im)
def stamp(text,ok=False):
    im,d=canvas(710,175)
    d.rounded_rectangle((8,7,702,165),28,fill='#087366' if ok else '#d3183c',outline=ink,width=8)
    label(d,354,78,text,96,'white',660)
    return layer(im)
def head(text):
    im,d=canvas(990,239)
    label(d,496,110,text,151,cream,913,5,'Arial Bold')
    return layer(im)
def closeup(ep):
    im,d=canvas(1080,490)
    label(d,540,228,['Part 2  /  The reveal','DM “SEO”','DM “CAKE”'][ep-1],71,yellow,907)
    label(d,540,335,'@web_wizard.in',46,'white',742,0,'Arial Bold')
    return layer(im)
cards={4:('SEARCH','Eggless truffle cake','Ahmedabad',True),5:('SEARCH RESULTS','Bunty’s Bakery','Truffle cake page missing'),8:('WEB WIZARD   /   PAGE CHECK','/truffle-cake','1 tag found'),14:('SEARCH CONSOLE','Bunty’s Bakery','Select property',True),15:('URL INSPECTION','/truffle-cake','Inspect page',True),16:('LIVE TEST','Indexing allowed?','No  /  noindex detected'),18:('LIVE TEST   /   RECHECK','Indexing allowed','Request indexing',True),23:('INBOX   /   23 NEW','1 kg ka price?','Chocolate milega?'),25:('BUNTY’S BAKERY','Eggless truffle','View menu',True),26:('BUILD YOUR ORDER','Truffle  /  1 kg','Pick up at 6 PM',True),27:('WHATSAPP   /   NEW ORDER','Truffle  /  1 kg','Today at 6 PM',True)}
stamps={9:'? ? ? ? ? ? ?',10:'MISSING',11:'noindex',12:'HIDDEN',17:'noindex'}
titles=['Just one post.','The brief','20 cakes.','23 messages.','Today?!','The website','The checkout','The order','One last call.','The fun part.']
def photos():
    for n in range(8):
        vf=f'crop=iw/2-10:ih/2-10:iw/2*{n%2}+5:ih/2*{(n%4)//2}+5,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920'
        sp.run(['ffmpeg','-v','error','-y','-i',('studio.png' if n<4 else 'details.png'),'-vf',vf,'-q:v','1',f'cache/photo{n}.jpg'],check=True)
def render(ep,proof=False):
    if ep==3 and not all(Path(f'cache/photo{n}.jpg').exists() for n in range(8)):photos()
    title=names[ep-1]
    part=badge(ep);end=closeup(ep);subs=''
    if not proof:
        proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','4','-c:v','libx264','-crf','17','-preset','superfast','-movflags','+faststart',f'cache/{title}-picture.mp4'],stdin=sp.PIPE)
    proofs=[]
    for j,(_,text,_) in enumerate(beats[ep-1]):
        i=(ep-1)*10+j
        lines=text.split('|')
        subs+=f'{j+1}\n00:00:{j*3:02d},000 --> 00:00:{j*3+3:02d},000\n'+text.replace('|','\n')+'\n\n'
        labels=[[cap(s,k==m) for k,s in enumerate(lines)] for m in range(2)]
        ui=card(*cards[i]) if i in cards else None
        st=stamp(stamps[i]) if i in stamps else None
        if ep<3:
            cap3d=cv.VideoCapture(f'cache/{i}.mp4')
            if proof:cap3d.set(cv.CAP_PROP_POS_FRAMES,45)
        else:
            photo=cv.imread(f'cache/photo{[0,2,1,5,4,2,6,5,7,3][j]}.jpg')
            h1=head(titles[j])
        for frame in ([45] if proof else range(90)):
            t=frame/30;u=t/3
            if ep<3:
                ok,raw=cap3d.read()
                if not ok:raise RuntimeError(f'Run bake.py for shot {i}')
                a=cv.resize(raw,(1080,1920),interpolation=cv.INTER_LINEAR)
                place(a,part,191,196)
            else:
                a=photo.copy()
                place(a,h1,522,323+72*math.exp(-t*7)-24*u,pop(t))
                # Animated underline and a moving telephone waveform.
                x=int(130+790*min(1,t*2.3))
                cv.line(a,(130,int(428-24*u)),(x,int(428-24*u)),(40,203,255),9,cv.LINE_AA)
                if j in (0,4,8):
                    for m in range(21):
                        height=int((7+28*math.sin(t*13+m*.8)**2)*math.sin(math.pi*(m+1)/22))
                        cv.line(a,(405+m*13,518-height),(405+m*13,518+height),(245,245,255),7,cv.LINE_AA)
            if ui is not None:
                place(a,ui,517,1151+int(214*math.exp(-t*9)+10*math.sin(4*t)),pop(t))
            if st is not None:
                when=1 if i==12 else .16
                if t>=when:
                    v=0 if i!=17 else max(0,t-1)*1000
                    place(a,st,516+v,1182-v*.56,pop(t-when))
                if i==17 and t>=1.34:place(a,stamp('REMOVED',True),516,1182,pop(t-1.34))
            if j==9 and t>=1.84:
                r=min(1,(t-1.84)*5.5);a=cv.addWeighted(a,1-.87*r,np.full_like(a,(49,23,13)),.87*r,0)
                place(a,endmark,535,750+100*(1-r),.86+.14*r)
                place(a,end,538,981+140*(1-r))
            else:
                which=int(t>1.28)
                for k,c in enumerate(labels[which]):
                    place(a,c,517,1394+93*k,pop(t if k==0 else max(0,t-1.28)) if k==which else 1)
            if proof or frame==43:
                proofs.append(cv.resize(a,(216,384),interpolation=cv.INTER_AREA))
            if not proof:proc.stdin.write(a.tobytes())
        if ep<3:cap3d.release()
        print(ep,j,flush=True)
    cv.imwrite(title+'-Shots.jpg',np.vstack([np.hstack(proofs[:5]),np.hstack(proofs[5:])]))
    if proof:return
    proc.stdin.close()
    if proc.wait():raise RuntimeError('encoding failed')
    Path(title+'.srt').write_text(subs)
    if '--picture' not in sys.argv: mux(ep)
def mux(ep):
    title=names[ep-1]
    info=mix(ep)
    if not info['narration']:raise RuntimeError('Run voice.py first')
    src=Path('cache')/(title+'.mp4')
    sp.run(['ffmpeg','-loglevel','error','-y','-i',f'cache/{title}-picture.mp4','-i',f'cache/{ep}.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(src)],check=True)
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(src),'-f','null','-'],check=True)
    report=quality.run_gate(src,config.load_settings(),config.load_client('web-wizard'))
    report.update(info)
    Path(title+'-QC.json').write_text(json.dumps(report,indent=2))
    if not report['pass']:raise RuntimeError(quality.explain(report))
    src.replace(title+'.mp4')
    sp.run(['ffmpeg','-v','error','-y','-ss','0.79','-i',title+'.mp4','-frames:v','1','-q:v','2',title+'-Cover.jpg'],check=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg.isdigit():
            if '--mux' in sys.argv:mux(int(arg))
            else:render(int(arg),'--proof' in sys.argv)
