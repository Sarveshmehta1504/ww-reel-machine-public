from pathlib import Path
import sys,os,subprocess as sp,json
p=Path('mix.py')
s=p.read_text()
a=s.index('for name,data')
s=s[:a]+"""# Keep soft distant wedding sounds and room tone under the two quiet sections of the music-only print.
international=bed.copy()
for start,duration in [(11.75,5.29),(45.27,4.73)]:
 room=sosfilt(butter(2,[90,1630],fs=sr,btype='bandpass',output='sos'),rng.normal(size=(i(duration),2)),axis=0)
 room[:,1]=.68*room[:,0]+.32*room[:,1]
 put(international,room,start,-44.5,0,.58,.44)
put(international,guests[i(.1):i(4.66)],45.41,-36.4,-.04,1.03,.62)
put(international,clicks[i(.11):i(.64)],14.809,-35,.16)
"""+s[a:].replace("('Score-FX',bed)","('Score-FX',international)")
p.write_text(s)
