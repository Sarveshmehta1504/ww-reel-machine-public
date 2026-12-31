"""Check source identity and measure logo likeness directly in decoded frames."""
import json,subprocess,sys
from pathlib import Path
from PIL import Image
import numpy as np
import hashlib
root=Path(__file__).resolve().parent
ny='midnight-2027' in str(root) or (root/'Happy-New-Year-2027.mp4').exists()
logo=root/'logo.png'
source=root/'../../clients/web-wizard/brand/tm_logo.png'
if source.is_file():assert source.read_bytes()==logo.read_bytes()
original=Image.open(logo).getchannel('A').crop((30,410,1050,680))
checks=[]
def check(name,t,x,y,w):
    x,y,w=round(x),round(y),round(w)
    h=round(w*270/1020)
    args=['ffmpeg','-nostdin','-v','error','-threads','2']
    if t!=None:args+=['-ss',str(t)]
    args+=['-i',str(root/name),'-frames:v','1','-vf',f'format=gray,crop={w}:{h}:{round(x-w/2)}:{round(y-h/2)}','-f','rawvideo','-']
    raw=subprocess.check_output(args)
    frame=np.frombuffer(raw,np.uint8).reshape(h,w)
    mask=np.array(original.resize((w,h),Image.Resampling.LANCZOS))
    coeff=float(np.corrcoef(mask.ravel(),frame.ravel())[0,1])
    value={'file':name,'seconds':t,'correlation':round(coeff,4)}
    checks.append(value)
    print(name,t,round(coeff,4),flush=True)
if ny:
    name='Happy-New-Year-2027.mp4'
    for t in [1.4,4.21,7.42,14.13,17.01,19.17]:check(name,t,529,198,292)
    check(name,24.68,530,438,644)
    check(name,30.41,530,1346,571)
    check('Cover-2027.jpg',None,530,1346,571)
else:
    for i,at in enumerate([36.8,37.52,38.63],1):
        name=f'Part-{i}.mp4'
        check(name,.67,831,157,248)
        check(name,at,527,654,834)
        if i!=2:check(name,23.27 if i==1 else 16.92,513,1170,481)
        check(f'Cover-{i}.jpg',None,540,1452,630)
    for at in [1.16,37.32,71.03]:check('House-Lights.mp4',at,831,157,248)
    check('House-Lights.mp4',108.44,527,654,834)
result={'source_sha256':hashlib.sha256(logo.read_bytes()).hexdigest(),'checks':checks}
(root/'Logo-checks.json').write_text(json.dumps(result,indent=2))
assert all(item['correlation']>.78 for item in checks)
