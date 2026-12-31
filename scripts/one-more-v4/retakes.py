import bpy,math,os
from mathutils import Vector as V,Euler
from math import sin,cos,pi,radians
s=bpy.context.scene
s.sequence_editor_clear()
s.name='2026   The invitation'
cam=s.camera;lens=cam.data
for o in [cam,lens]:o.animation_data_clear()
s.timeline_markers.clear()
def key(o,f,**props):
 for k,v in props.items():setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def ease(f,a,b):
 u=min(1,max(0,(f-a)/(b-a)));return u*u*(3-2*u)
def aim(f,eye,target,mm,ap=4.9,roll=0,dist=None):
 eye=V(eye);v=V(target)-eye;q=v.to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',radians(roll))
 key(cam,f,location=eye,rotation_euler=q);key(lens,f,lens=mm);key(lens.dof,f,aperture_fstop=ap,focus_distance=dist or v.length)
girl=s.objects['Mira'];dad=s.objects['Prakash']
def part(parent,prefix):return next(v for v in parent.children if v.name.startswith(prefix))
dh=part(dad,'Portrait');gh=part(girl,'Portrait')
# The bride asks him to stop. Lift palm through the foreground into the plane of focus.
arm=next(o for o in girl.children if o.name.startswith('Sleeve') and o.location.x<0)
fore=part(arm,'Forearm');hand=part(fore,'Palm')
for o in [arm,fore,hand,gh]:o.animation_data_clear()
pin=[(1,'Stop'),(61,'Looking through'),(97,'The answer'),(133,'One more')]
for f,n in pin:s.timeline_markers.new(n,frame=f)
for f in range(1,61):
 u=(f-1)/59;k=ease(f,1,14)*(1-.22*ease(f,26,58))
 key(gh,f,rotation_euler=(-.033+.091*sin(f*.1),-.04+.11*cos(f*.066),-.052+.07*cos(f*.19)))
 key(arm,f,rotation_euler=(-.21-.59*k,.164-.286*k,.02))
 key(fore,f,rotation_euler=(-1.142-.76*k,.06+.07*k,.91-.92*k))
 key(hand,f,rotation_euler=(-.43*k,.06*k,-.39+.33*k))
 aim(f,(.13-.212*u,-1.543-.361*u,1.514+.13*u),(-.121-.039*u,-2.966-.112*u,1.452+.06*u),52+8*u,8,2-3*u)
for f in range(61,97):
 u=(f-61)/35
 aim(f,(.553-.18*u,-.618-u*.092,1.721-.077*u),(.013,-.21,1.612),58+6*u,5,4-4*u)
# Use the father's post-reaction pose for the close insert and the final portrait.
def bake(root,samples):
 # Sample selected poses first. The underlying wedding actions have keyframes that fall inside the new cuts.
 cache=[]
 moving=[o for o in [root,*root.children_recursive] if o.animation_data and o.animation_data.action]
 for src,dst in samples:
  s.frame_set(src)
  for o in moving:
   kw={q:getattr(o,q).copy() for q in ('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler','location','scale')}
   cache.append((o,dst,kw))
 for o in moving:o.animation_data_clear()
 for o,dst,kw in cache:key(o,dst,**kw)
 for a in bpy.data.actions:
  for l in a.layers:
   for st in l.strips:
    for bb in st.channelbags:
     for fc in bb.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='LINEAR'
bake(dad,[(1,1),(62,61),(73,75),(86,96),(229,97),(243,112),(258,132),(337,133),(343,143),(352,157),(361,177)])
# Restore seated portrait pose behind the father
key(arm,132,rotation_euler=(-.23,.21,0));key(fore,132,rotation_euler=(-1.12,.07,.81));key(hand,132,rotation_euler=(0,0,.04))
for f in range(133,178):
 u=(f-133)/44
 key(gh,f,rotation_euler=(-.054,-.136,-.47+.48*ease(f,157,176)))
for f in range(97,133):
 u=(f-97)/35
 aim(f,(-.345+.165*u,-.645-.041*u,1.85-.037*u),(-.069,-.317,1.609),59,7,-8+u*6)
for f in range(133,178):
 u=(f-133)/44
 aim(f,(-.183+.184*u,-2.162-.069*u,1.625+.045*u),(.134+.045*u,-3.11,1.604),66+3*u,6.4,1-2*u)
# Vowel and smile controls
for h,syllables in [(gh,[(1,.3),(4,.82),(8,.02),(14,.17),(19,.61),(22,.06),(26,.7),(29,0),(33,.14),(36,.72),(39,.12),(43,.52),(47,.1),(51,.02),(60,.05),(133,.02),(177,.17)]),(dh,[(133,.1),(148,.06),(152,.81),(157,.15),(163,.1),(165,.68),(168,.17),(171,.85),(175,.3),(177,.19)])]:
 for o in h.children:
  if o.type=='MESH' and o.data.shape_keys:
   for k in list(o.data.shape_keys.key_blocks)[1:]:
    if k.name=='Speak':points=syllables
    elif h==gh:points=[(1,.03),(60,.09),(133,.88),(157,.98),(177,1)]
    else:points=[(96,.09),(122,.59),(132,.77),(133,.61),(147,.61),(171,.98),(177,1)]
    for f,v in points:key(k,f,value=v)
s.frame_start=1;s.frame_end=177;s.render.resolution_percentage=91;s.eevee.taa_render_samples=6
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Wedding-pickups.blend'),compress=True)
if os.getenv('PROOFS'):exec(open('lens.py').read())
