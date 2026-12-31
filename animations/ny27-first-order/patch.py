from pathlib import Path
p=Path('scene.py')
s=p.read_text().replace("room(root,k)","room(root,k) if k!=4 else bus(root)").replace("-.21 if k==2","-.058 if k==2").replace("'★'","'D'").replace('elif k!=1:',"""elif k==4:
  ball(head,(0,.005,.422),(.56,.527,.303),'d95426')
  ball(head,(0,-.336,.321),(.549,.443,.047),'da6429')
  ball(head,(0,-.513,.472),(.097,.02,.084),white)
  txt(head,(0,-.54,.472),'27',.121,night)
 elif k!=1:""").replace("(.054","(.054").replace('(.18,0,0)],.014','(.18,0,0)],.014')
s=s.replace(" arms=[]",""" corners=[]
 for side in (-1,1):
  corners.append(line(jaw,[(0,0,0),(.042*side,.002,.008),(.077*side,.009,.036)],.014,'762e26',weights=[1,.93,.25]))
 arms=[]""").replace("  for j,m in enumerate(stache):","""  for j,cr in enumerate(corners):
   cr.location=(.147*(2*j-1)*lips.scale.x,-.013,0);cr.scale=(.004+happy,1,.004+happy);key(cr,'location','scale')
  for j,m in enumerate(stache):""")
s=s.replace("(.073,.024,.079)","(.067,.024,.072)").replace('.118),white','.109),white').replace("eye.scale.z=max","eye.scale.y=.38+.62*(1-blink);eye.scale.z=max").replace("(.013 if not j else -.013)","(.008 if not j else -.008)").replace("-.046","-.046")
s=s.replace("for k in range(1,5):cast(k)",'''def bus(p):
 global f
 box(p,(0,2,2),(8,.2,6),'0c1c3a')
 for j in range(14):
  o=ball(p,(0,1.82,random.uniform(1.85,3.78)),(.11,.032,.044),random.choice([bulb,'f54431+','53c8ff+']))
  for a in [14,20,48,53]:
   f=round(a*24)+1;o.location.x=(j-7)*.82+(a-17 if a<30 else a-51);key(o,'location')
 for j in [-1,1]:
  box(p,(.91*j,1.21,2.54),(.137,.16,3.26),'307282')
  line(p,[(j*.801,.77,1),(j*.801,.77,3.87)],.035,gold)
 box(p,(0,1.3,3.92),(5,.19,.13),'1e7591')
 for x in [-1,0,1]:
  line(p,[(x,1.08,3.93),(x,1.08,3.63)],.026,ink)
  ring(p,(x,1.08,3.525),.109,.103,.028,'fc8431')
 box(p,(0,.56,1.28),(1.79,.32,1.62),'12799c',.14)
for k in range(1,5):cast(k)''')
p.write_text(s)
