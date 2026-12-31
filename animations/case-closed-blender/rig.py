import sys,os
sys.path.insert(0,os.getcwd())
from studio import *
import studio
s.timeline_markers.clear()
s.eevee.taa_render_samples=3
s.render.resolution_percentage=60
def actor(file,name):
 stage(name)
 with bpy.data.libraries.load(os.path.abspath('../../scripts/one-more-v4/performance/'+file+'.blend')) as (a,b):b.objects=a.objects
 root=next(o for o in b.objects if o and o.name=='Prakash')
 root.name=name
 def link(o):
  if o.hide_render:return
  studio.G.objects.link(o);o.animation_data_clear()
  for c in o.children:link(c)
 link(root)
 return root
if __name__=='__main__':
 a=actor('Memory','Vikram')
 for o in a.children:
  if not o.hide_render:print(o.name,tuple(round(i,2) for i in o.location),o.active_material and o.active_material.name,[(q.name,q.active_material and q.active_material.name) for q in o.children if not q.hide_render][:7])
