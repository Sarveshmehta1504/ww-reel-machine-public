def rest(o):
 o.animation_data_clear()
rest(dad);rest(dh);rest(gh)
for f in range(1,362,3):
 n=ease(f,184,216)*(1-ease(f,308,352))
 key(dad,f,location=(-.01+.189*n,.033*n,-.061+.067*n+.007*sin(f*.081)),rotation_euler=(0,.052*n,-.119*n))
 key(dh,f,rotation_euler=(.277-.16*n+n*.123*sin(f*.26),.05+.102*n*cos(f*.107),-.02-.113*n*sin(f*.06)))
 key(gh,f,rotation_euler=(-.071+.055*sin(.086*f)+.16*ease(f,296,346),.026-.156*ease(f,100,136)+.19*ease(f,184,265)+.034*sin(.067*f),.03-.104*ease(f,100,129)*(1-ease(f,145,177))+.028*cos(.063*f)))
 key(girl,f,location=(-.168+.009*cos(.064*f),-2.39,.192+.009*sin(.119*f)))
for o in list(B.objects):
 if o.parent in [gh,dh] and o.name.startswith('Blink'):
  rest(o)
  for f in range(1,362,2):
   v=min([min(1,abs(f-j)/3.8) for j in ([29,115,179,268,319] if o.parent==gh else [44,151,197,239,291])])
   key(o,f,scale=(1.12 if o.parent==gh else 1,1,(1.36 if o.parent==gh else 1)*(.049+v*(1-.22*ease(f,204,232)*(1-ease(f,266,288))))))
 if o.parent in [gh,dh] and o.type=='MESH' and o.data.shape_keys:
  rest(o.data.shape_keys)
  for k in list(o.data.shape_keys.key_blocks)[1:]:
   for f in range(1,362,2):
    if k.name=='Speak':
     v=.07
     if o.parent==gh and 137<f<202 or o.parent==dh and 256<f<325:v=.4+.32*sin(.907*f)+.19*cos(.43*f)
    else:v=.854-.78*ease(f,181,274) if o.parent==gh else .15+.81*ease(f,192,229)-.53*ease(f,252,306)
    key(k,f,value=max(v,0))
# Time within the memory, in frames. The shot on the right is later printed in the album.
takes=[
(1,'The shop',(.585,-.366,1.109),(.054,-.884,1.317),(0,-2.45,1.318),41,6),
(58,'Gold cup',(-.319,-1.666,1.041),(-.189,-1.748,1.13),(-.17,-2.13,1.013),58,6),
(105,'My first race',(-.529,-1.554,1.403),(-.352,-1.757,1.339),(-.168,-2.29,1.276),61,5),
(155,'One together?',(.193,-1.433,1.262),(.053,-1.653,1.378),(-.162,-2.26,1.245),57,5),
(202,'He laughs',(-.588,-1.033,1.477),(-.227,-1.043,1.628),(.087,-.168,1.553),52,5.7),
(261,'The dilemma',(.565,-1.028,1.458),(.43,-.904,1.649),(.159,-.175,1.607),64,5.1),
(308,'Next time',(.066,-.491,1.528),(.015,-.627,1.5),(.052,-2.25,1.123),45,7)]
s.timeline_markers.clear()
for i,(a,name,start,end,t,mm,ap) in enumerate(takes):
 s.timeline_markers.new(name,frame=a)
 stop=takes[i+1][0] if i+1<len(takes) else 361
 for f in range(a,stop):
  u=(f-a)/(stop-a)
  aim(f,lerp(start,end,u),t,mm+u*3.5,ap,-2.8+3.9*u if i in [0,1,3,4] else 0)
s.frame_end=360
