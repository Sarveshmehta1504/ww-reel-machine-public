p='render.mjs';q=open(p).read()
a=q.index(' const input=ep')
q=q[:a]+""" // Recut the clean plate to the observed hair grab, wide couch and shift change.
 const cuts=[[0,40,40],[68,89,67],[89,144,144],[144,240,240],[240,334,296],[334,427,427],[427,683,683],[683,810,855],[810,1034,1034],[1034,1226,1226]]
 const shots=cuts.map(([a,b,end],j)=>{
  const n=end-(j?cuts[j-1][2]:0)
  return '[0:v]trim=start_frame='+a+':end_frame='+b+',setpts=(PTS-STARTPTS)*'+n+'/'+(b-a)+',fps=30,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame='+n+',setpts=N/(30*TB)'+([0,1,3].includes(j)?',hflip':'')+'[part'+j+']'
 })
 const edit=shots.join(';')+';'+shots.map((_,j)=>'[part'+j+']').join('')+'concat=n='+cuts.length+':v=1:a=0,'
"""+q[a:]
a=q.index("'[0:v]hflip")
b=q.index('scale=1920:1080',a)
q=q[:a]+"edit+'"+q[b:]
q=q.replace(' let jpg=await shot(i/30)',""" let key=ep===3?(i<144?'hook':i<685?'clear':i<807?null:i<862?'clear':i<904?'web':i<944?'dev':i<1034?'growth':i<1054?'clear':i<1101?'last':i<1154?'change':i<1168?null:'logo'):null
 let jpg=key&&layers.has(key)?layers.get(key):await shot(i/30)
 if(key)layers.set(key,jpg)""").replace(' for(let i=0;i<frames;i++){',' const layers=new Map();for(let i=0;i<frames;i++){')
q=q.replace("i<807?null:i<862?", "i<855?null:i<862?")
open(p,'w').write(q)
p='film.js';q=open(p).read().replace("t<28.72?6","t<28.73?6").replace("t<30.63?'Web Design':t<31.98","t<30.13?'Web Design':t<31.46").replace("t<26.88","t<28.5").replace("26.88-t","28.5-t").replace("t<35.13?4","t<35.13?4")
open(p,'w').write(q)
p='flow/check_corner.py';q=open(p).read().replace('lt(n\\\\,89)','lt(n\\\\,67)+between(n\\\\,144\\\\,239)')
open(p,'w').write(q)
p='flow/verify.py';q=open(p).read().replace('(0,76,0,89),(74,216,240,427)','(0,34,0,40),(145,216,296,427)').replace('(96,240,810,1034)','(96,240,855,1034)')
open(p,'w').write(q)
