stage('09   •   Camera department')
cam=B.cameras.new('Anamorphic prime');cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_start=.021;cam.clip_end=135
cam.dof.use_dof=True;cam.dof.aperture_blades=8;cam.dof.aperture_ratio=1.21
camera=obj(cam,(0,0,0));s.camera=camera
cuts={1:'Seam',15:'Sweet spot',34:'Into orbit',60:'Under the wires',81:'The target',97:'Tea time',123:'A sound',149:'The wrist',176:'Caught',214:'One hand',246:'The decision',270:'Third umpire'}
for f,name in cuts.items():s.timeline_markers.new(name,frame=f)
def lens(f,eye,look,mm,tilt=0,ap=3.6,dist=None):
 eye,look=V(eye),V(look);rot=(look-eye).to_track_quat('-Z','Y').to_euler();rot.rotate_axis('Z',deg(tilt))
 key(camera,f,location=eye,rotation_euler=rot)
 key(cam,f,lens=mm);key(cam.dof,f,focus_distance=dist or (eye-look).length,aperture_fstop=ap)
def track(f,center,rel,aim,*args):
 lens(f,V(center)+V(rel),V(center)+V(aim),*args)
def flight(f):
 if f<14:
  u=(14-f)/13;return V((-.032-.067*u,-18.91+.72*u,.324+.198*u))
 if f<=96:
  u=(f-14)/82
  return V((-.032-.567*sin(u*pi),-18.91+15.19*u,.324+2.026*u+8.74*u*(1-u)))
 u=(f-96)/105
 return V((-.032-u*.108,-.54-3.18*(1-u)**1.56,2.35-.365*u-.592*u*u))
def orbit(f):
 pos=flight(f)
 if f<=14:
  u=(f-1)/13
  track(f,pos,(-.231-.12*u,.119+.14*u,.06-.095*u),(0,0,.004),46-7*u,-12+5*u,6.3)
 elif f<34:
  u=(f-15)/18
  track(f,pos,(-.656+.482*u,.557,.118-u*.29),(0,-.031,0),34+u*22,-6+11*u,4)
 elif f<60:
  u=(f-34)/25
  track(f,pos,(.137-.309*u,.329+u*.116,-.032-.086*u),(0,0,.006),54-7*u,13-19*u,6)
 elif f<81:
  u=(f-60)/21
  track(f,pos,(.73-.4*u,-1.3+.42*u,.421-.361*u),(0,.03,0),31+6*u,-10+17*u,7)
 elif f<97:
  u=(f-81)/15
  track(f,pos,(.21+.116*u,-.57-.231*u,.067),(0,1.72,-.591),32,4-5*u,9,4.11)
for f in range(1,97):orbit(f)
for f in range(1,202):
 key(ball,f,location=flight(f),rotation_euler=(.11*f,.72+.042*f,.23*f))
# The key and rim follow the slow motion cricket ball.
bounce=pivot('Travelling bounce')
lamp((-.155,.252,.262),(0,0,0),2.35,'ffe0ae',.21,bounce)
lamp((.17,-.13,.12),(0,0,0),2.13,'83dbff',.16,bounce)
for f in range(1,202):key(bounce,f,location=flight(f))
