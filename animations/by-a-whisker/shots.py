layer('Photography')
cam=D.cameras.new('Prime');camera=obj('Camera',cam,(0,0,0));s.camera=camera
cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_start=.045;cam.clip_end=190;cam.dof.use_dof=True;cam.dof.aperture_blades=8
def shot(f,a,b,lens,roll=0,ap=2.8,focus=None):
 a,b=V(a),V(b)
 rot=(b-a).to_track_quat('-Z','Y').to_euler();rot.rotate_axis('Z',rad(roll))
 key(camera,f,location=a,rotation_euler=rot)
 key(cam,f,lens=lens)
 key(cam.dof,f,focus_distance=focus or (a-b).length,aperture_fstop=ap)
cuts=[(1,'Head to head'),(28,'Monsoon'),(52,'Mirchi'),(76,'Rubber'),(97,'Rooftops'),(124,'Overtake'),(153,'Last bend'),(181,'The line'),(202,'Wait'),(217,'Skid'),(246,'Uninvited'),(278,'Who, me?'),(300,'Across'),(329,'By a whisker')]
def direct(f,start,end):
 t=(f-1)/24;L=path(t,0);R=path(t,1);M=(L+R)*.5;C=kitty(t)
 u=(f-start)/(end-start);shake=.008*sin(t*19)
 def rel(O,A,B,*args):shot(f,O+V(A)+V((0,0,shake)),O+V(B),*args)
 if start==1:rel(M,(1.35-u*2.5,-4.54-u*1.26,.48+u*.49),(0,-.37,1.13),33+u*6,-6+9*u,2.4)
 if start==28:rel(L,(.39-.21*u,-1.33+.13*u,1.528),(0,-.11,1.523),51+u*6,3,3.5,1.125-.163*u)
 if start==52:rel(R,(-.37+.22*u,-1.35+.14*u,1.54+u*.035),(0,-.11,1.551),52+u*6,-3,3.6,1.132-.16*u)
 if start==76:rel(L,(.71+u*.28,-1.539+u*1.14,.177),(.01,-.91,.39+u*.091),34,-9+u*12,2.4,.84)
 if start==97:rel(M,(-1.385+u*2.53,-3.38,8.66-3.42*u),(0,.18,.21),34,11-22*u,4)
 if start==124:rel(R,(-3.85+.98*u,-2.549-u*1.23,.54+.92*u),(-.86,-.13,1.06),36,-8+u*4,2.8)
 if start==153:rel(L,(.76-u*1.88,-3.56+.57*u,1.11-u*.69),(.22,-.512,1.164),38+u*3,3-u*9,2.4)
 if start==181:shot(f,(-.49+u*.89,-6.51+u*1.04,1.29),(0,.4,2.187),29-4*u,0,3.2,9)
 if start==202:rel(R,(-.167+u*.089,-.848+.21*u,1.598),(-.01,-.129,1.579),45+u*7,-2,4.4,.59-.201*u)
 if start==217:shot(f,(.12+u*.29,-2.837-u*1.09,.348+.19*u),(0,1.4,.92),44-4*u,4-u*6,3.2,5.26)
 if start==246:rel(C,(.261-u*.36,-2.224+.48*u,.181),(.126,0,.59),39+u*4,-3+4*u,3.2,2.092-u*.693)
 if start==278:rel(C,(-.073+.173*u,-1.33+.11*u,.586),(0,-.29,.55),46+u*3,0,3.2,.954-.111*u)
 if start==300:rel(C,(-1.811+.37*u,-1.928,.911-.66*u),(0,.093,.476),45,5-5*u,3.8,2.37-.4*u)
 if start==329:rel(C,(.13-u*.26,-1.806+.231*u,.258+.096*u),(0,-.267,.61),43+u*2,0,3.4,1.419-.224*u)
for j,(start,name) in enumerate(cuts):
 end=cuts[j+1][0]-1 if j+1<len(cuts) else 384
 s.timeline_markers.new(name,frame=start)
 for f in range(start,end+1):direct(f,start,end)
# Sampling one camera pose per frame keeps the chase and camera in phase.
for act in D.actions:
 for layer0 in act.layers:
  for strip in layer0.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
