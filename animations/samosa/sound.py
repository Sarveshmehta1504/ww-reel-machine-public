from pathlib import Path
import numpy as np, subprocess as sp, json, wave
from scipy.signal import butter,sosfilt
S=48000
def s(t):return round(t*S)
def read(name,fx='anull',ch=1):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(name),'-af',fx,'-ar',str(S),'-ac',str(ch),'-f','f32le','-']),dtype='<f4').copy()
def write(name,x):
    with wave.open(name,'wb') as wav:
        wav.setparams((x.shape[1] if x.ndim==2 else 1,2,S,0,'NONE','NONE'));wav.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def rms(x):return np.sqrt(np.mean(x*x))
def fade(a,t=.016):
    n=min(len(a)//2,s(t));a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n);return a
# Cut only in measured silences. Place phone call, busy kitchen and replies on picture.
cuts=[(0,.075,1.23,0),(0,1.93,3.42,1.24),(1,.055,2.73,2.76),(1,3.51,4.98,5.45),(2,.055,4.95,6.94),(3,.05,3.96,11.9),(4,.05,1.39,15.85),(4,2.06,4.81,17.24),(5,.04,1.66,20.03),(5,2.4,4.21,21.73),(5,4.96,7.2,23.62),(6,.06,2.02,25.98),(7,.04,3.86,28.05)]
caps=[(0,'Ek missed call.'),(1.25,'Aur 100 samose gaye!'),(2.76,'Raju bhai ke dono haath'),(4.45,'kadhai pe the.'),(5.45,'Phone kaise uthaate?'),(6.94,'Waapas phone kiya,'),(8.26,'toh jawaab aaya…'),(9.34,'“Bhaiya, bagal waale ko'),(10.74,'order de diya.”'),(11.9,'Agle din, Web Wizard ne'),(13.48,'unki dukaan ka'),(14.4,'WhatsApp set kiya.'),(15.85,'Phir lunch ka time.'),(17.24,'Iss baar message aaya…'),(18.6,'“100 samose milenge?”'),(20.03,'Menu apne aap gaya.'),(21.73,'Customer ne pickup'),(22.7,'time chuna.'),(23.62,'Raju bhai ne order'),(24.98,'pakka kiya.'),(25.98,'Aur haan, hari chutney…'),(27.38,'DOUBLE!'),(28.05,'Apni dukaan ke liye'),(29.46,'Web Wizard ko'),(30.34,'DM karo “AUTO”.')]
def fmt(t):
    ms=round(t*1000);return f'00:00:{ms//1000:02},{ms%1000:03}'
Path('Samosa.srt').write_text(''.join(f'{i+1}\n{fmt(t)} --> {fmt(end)}\n{line}\n\n' for i,((t,line),end) in enumerate(zip(caps,[x[0] for x in caps[1:]]+[32]))))
Path('caps.json').write_text(json.dumps(caps,ensure_ascii=False,indent=2))
vo=np.zeros(s(32))
for n,l,r,at in cuts:
    a=read(f'take{n}.mp3','highpass=f=80,equalizer=f=3200:width_type=q:w=1.2:g=1.3')[s(l):s(r)]
    vo[s(at):s(at)+len(a)]+=fade(.76*np.tanh(.138*a/rms(a)/.76))
write('narration.wav',vo)
bed=read(next(Path('.').glob('music-*.wav')),'atempo=0.909',2).reshape(-1,2)[:len(vo)]
bed=bed*.035/rms(bed)
mix=vo[:,None]+bed
rng=np.random.default_rng(876)
def add(at,a,level,pan=0):
    x=fade(a.copy(),.008);mix[s(at):s(at)+len(x)]+=x[:,None]/rms(x)*level*np.array([1-pan,1+pan])
def tone(at,d,f,end,v,pan=0,decay=4):
    t=np.arange(s(d))/S
    add(at,np.sin(2*np.pi*t*(f+(end-f)*t/d/2))*np.exp(-decay*t/d),v,pan)
def noise(at,d,hz,v,p=0):
    t=np.arange(s(d))/S
    a=sosfilt(butter(2,[hz,hz*1.65],btype='bandpass',fs=S,output='sos'),rng.standard_normal(len(t)))
    add(at,a*np.sin(np.pi*t/d)**2,v,p)
for at in [.01,.31,5.57,5.87]:
    tone(at,.19,115,111,.048,.28,1);tone(at,.19,229,222,.016,.28,1)
for at in [1.18,2.63,6.8,9.19,11.75,15.71,17.14,23.49,25.82,27.94]:
    noise(at,.24,810,.022,-.26);tone(at+.08,.18,146,36,.049)
for at in [2.79,15.87]:
    noise(at,2.4 if at<3 else 1.45,4650,.009,-.4)
    for k in range(28):noise(at+.03+k*.045,.024,3300,.006,.36)
for at in [17.38,20.12,23.23,25.03,26.82,27.39,30.39]:
    tone(at,.17,769,764,.022,-.23);tone(at+.067,.37,1180,1180,.019,.2)
for at in [7.16,7.94]:
    tone(at,.28,440,440,.016,.4,1)
    tone(at,.28,480,480,.016,.4,1)
for at in [9.59,10.08,10.44]:
    tone(at,.16,314,120,.026,.32)
for at in [13.08,13.48,14.31,22.46,22.93,24.72,29.57]:
    noise(at,.055,1010,.032);tone(at,.09,360,96,.025)
mix[-s(.29):]*=np.linspace(1,0,s(.29))[:,None]
write('mix.wav',.845*np.tanh(mix*1.22/.845))
