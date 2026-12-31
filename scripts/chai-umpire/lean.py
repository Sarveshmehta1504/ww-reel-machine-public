"""Keep only the set of the current shot in memory. Never saves the .blend."""
import bpy,os
s=bpy.context.scene
to_cut=[]
for group in s.collection.children:
 if group.name.startswith(('01','02','04')):
  to_cut+= [ob for ob in group.objects if ob.name!='Rain on asphalt']
bpy.data.batch_remove(ids=to_cut)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
print('Close-up set:', len(s.objects),flush=True)
exec(open('close.py').read())
