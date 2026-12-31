import bpy,json,os,bisect
s=bpy.context.scene
s.render.filepath=os.path.abspath('frames')+'/'
s.render.use_persistent_data=True
s.frame_step=1
s.eevee.use_raytracing=False
s.render.use_overwrite=False
cuts=json.load(open('cuts.json'));starts=[x[0] for x in cuts]
cols={c.name:c for c in s.collection.children}
print(list(cols),flush=True)
def enable(scene,*args):
 frame=scene.frame_current
 shot=cuts[bisect.bisect_right(starts,frame)-1][1]
 active=['Camera']
 if shot=='Money':active+=['01_HookStage']
 elif shot=='New Year':active+=['January']
 elif shot in ('Bus','Exit','Waiting'):active+=['Last stop']
 else:
  active+=['02_PoliceStation','Evidence']
  if shot in ('Owner','Agent'):active+=['Agent','Owner']
  elif shot=='Inspector':active+=['Rao']
  elif shot=='Developer':active+=['Nisha']
  elif shot=='Desk':active+=['Owner','Rao','Agent']
  elif shot=='Entry':active+=['Owner','Nisha','Agent']
  elif shot=='Mobile':active+=['Rao']
  elif shot=='Report':active+=['Rao']
 for name,c in cols.items():
  val=name not in active and name!='Performers'
  if c.hide_render!=val:c.hide_render=val
bpy.app.handlers.frame_change_pre.append(enable)
enable(s)
s.frame_start=int(os.getenv('FIRST',1));s.frame_end=int(os.getenv('LAST',2760))
bpy.ops.render.render(animation=True)
