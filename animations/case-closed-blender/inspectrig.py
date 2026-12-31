import bpy
for file in ['Wedding','Memory']:
 with bpy.data.libraries.load('../../scripts/one-more-v4/performance/'+file+'.blend') as (a,b):b.objects=['Prakash']+[x for x in a.objects if x.startswith(('Portrait','Prakash • skin'))]
 print(file,[(o.name,tuple(round(i,3) for i in o.location),o.parent and o.parent.name, list(o.data.shape_keys.key_blocks.keys()) if o.type=='MESH' and o.data.shape_keys else '') for o in b.objects if o and (o.type=='EMPTY' or 'skin' in o.name)][:14])
