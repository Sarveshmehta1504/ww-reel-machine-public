import bpy as b,os
s=b.context.scene
groups={}
def owner(o):
 while o.parent:o=o.parent
 return o
for o in list(s.objects):
 if o==s.camera:continue
 k=round(owner(o).location.x/11)
 if k not in groups:
  groups[k]=b.data.collections.new('Stage %d'%k);s.collection.children.link(groups[k])
 groups[k].objects.link(o);s.collection.objects.unlink(o)
markers=sorted((m.frame,int(m.name.split()[0]))for m in s.timeline_markers)
def choose(s,*args):
 k=max(m for m in markers if m[0]<=s.frame_current)[1]
 for j,c in groups.items():
  if c.hide_render!=(j!=k):c.hide_render=j!=k
b.app.handlers.frame_change_pre.append(choose)
s.frame_start=int(os.getenv('FIRST',1));s.frame_end=int(os.getenv('LAST',1608))
s.frame_set(s.frame_start);choose(s)
s.render.use_overwrite=False;s.render.filepath=os.path.abspath('frames')+'/';s.render.use_persistent_data=True
b.ops.render.render(animation=True)
