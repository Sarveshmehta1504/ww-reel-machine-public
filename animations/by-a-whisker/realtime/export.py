# Export Blender's native evaluated meshes and rig transforms for R12.
import bpy,json,numpy as np,math,os
from mathutils import Matrix,Euler
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
geos={};spec=[];parts=[];anim=[];binfile=open('scene.bin','wb')
def array(seq,name,d,n=np.float32):
 a=np.empty(len(seq)*d,dtype=n);seq.foreach_get(name,a);return a.reshape(-1,d)
def geometry(o):
 if o.data in geos:return geos[o.data]
 geo=geos[o.data]=len(geos)
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 tri=array(m.loop_triangles,'loops',3,np.int32).flatten()
 ix=array(m.loops,'vertex_index',1,np.int32).flatten()
 no=array(m.corner_normals,'vector',3)
 vert=array(m.vertices,'co',3)
 dat=np.concatenate([vert[ix[tri]],no[tri]],axis=1).astype('f')
 mat=o.data.materials[0];b=mat.node_tree.nodes.get('Principled BSDF')
 spec.append([binfile.tell(),len(tri),list(mat.diffuse_color[:3]),b.inputs['Metallic'].default_value,b.inputs['Roughness'].default_value,b.inputs['Emission Strength'].default_value,mat.name])
 binfile.write(dat.tobytes())
 ev.to_mesh_clear()
 return geo
def flat(m):return [v for r in m.transposed() for v in r]
def add(o):
 if o not in anim:anim.append(o)
 return anim.index(o)
cam=s.camera;add(cam)
for o in s.objects:
 if o.type not in ('MESH','CURVE','FONT'):continue
 par=o;T=Matrix.Identity(4)
 while par and not par.animation_data:
  T=par.matrix_local@T;par=par.parent
 parts.append([geometry(o),add(par) if par else -1,flat(T)])
binfile.close()
print('geometry',len(spec),len(anim),len(parts),flush=True)
def fcurves(o):
 return {(c.data_path,c.array_index):c for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves}
cache={}
def sample(o,t):
 if o is None:return Matrix.Identity(4)
 if o not in cache:cache[o]=fcurves(o) if o.animation_data else {}
 def prop(k):
  return [cache[o][k,i].evaluate(t) if (k,i) in cache[o] else v for i,v in enumerate(getattr(o,k))]
 return sample(o.parent,t)@Matrix.LocRotScale(prop('location'),Euler(prop('rotation_euler')),prop('scale'))
C=fcurves(cam.data)
print(C.keys(),flush=True)
with open('animation.bin','wb') as stream:
 for f in range(1,385):
  a=np.array([flat(sample(o,f)) for o in anim],dtype='f')
  stream.write(a.tobytes())
data=dict(spec=spec,parts=parts,n=len(anim),names=[o.name for o in anim],shots=[m.frame for m in s.timeline_markers],camera=[[C[k,0].evaluate(f) for k in ['lens','dof.focus_distance','dof.aperture_fstop']] for f in range(1,385)])
json.dump(data,open('layout.json','w'))
