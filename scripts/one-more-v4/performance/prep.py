from pathlib import Path
p=Path('mesh.py');s=Path('pass1.bak').read_text().replace("'Moustache','Stubble'","'Moustache','Shadow •','Stubble'")
s=s.replace('o.location.z=.006;o.location.y=-.141','o.location.z=.004;o.location.y=-.157;o.location.x*=1.09')
s=s.replace("  if m.startswith(('Mouth',","""  if not woman and m.startswith('Hammered brass') and o.type=='CURVE':
   if min(u.co.y for u in o.data.splines[0].bezier_points)<-.12:
    o.location.y-=.014
    if min(u.co.y for u in o.data.splines[0].bezier_points)<-.151:o.scale.x=1.46
    else:o.scale.x=1.045
  if not woman and m.startswith('Antique gold') and o.type=='MESH' and o.location.y<-.12:
   o.location.y-=.014;o.location.x*=1.045
  if m.startswith(('Mouth',""")
s=s.replace("if name.startswith('Spectacles'):", "if name.startswith('Spectacles'):")
s=s.replace("if m.startswith(('Smoke','Pepper','Satin hair')) and o.type=='MESH' and o.location.z>.086:", """if m.startswith(('Smoke','Pepper')) and o.type=='MESH' and o.location.z>.04 and not woman and abs(o.location.x)>.062:
   o.scale.x*=.847;o.scale.y*=.905
  if m.startswith(('Smoke','Pepper','Satin hair')) and o.type=='MESH' and o.location.z>.086:""")
s=s.replace(" y-=.005*np.exp", " y+=.008*np.exp(-((z+.037)/.033)**2-(x/.021)**2)\n y-=.005*np.exp")
s=s.replace("q[:,2]+=.0145*g", "q[:,2]+=.011*g").replace("q[mb[1:-1],2]-=.002","q[mb[1:-1],2]-=.0035")
s=s.replace("for strand in range(580 if not woman else 330):","for strand in range(1040 if not woman else 485):").replace("z0=(.068 if woman else .065)+.041*v-.027*(1-v)**3+rng.uniform(-.01,.006)","z0=(.068 if woman else .063)+.041*v-.027*(1-v)**3+rng.uniform(-.012,.009)+(.006*cos(66*u)+.004*sin(129*u+side) if not woman else .0)").replace("if strand%3==1:","if strand%2==1:").replace("side*.126,-.031,za+.015","side*.133,-.044,za+.022").replace("side*.137,.025,za+.002","side*.145,.016,za+.005").replace("side*.12,.076,za-.006","side*.132,.069,za-.011").replace('side*u-.009,y0+.007','side*u-.019,y0+.003').replace('side*u-.018,-.05,.206-u*u*2.36','side*u-.023,-.048,.191-u*u*2.16').replace('side*u*.87-.023,.055,.191-u*u*1.656','side*u*.87-.029,.055,.179-u*u*1.656')
s=s.replace("(.142,.121,.097),(.39,.376,.335),(.045,.037,.032)","(.19,.174,.15),(.33,.31,.278),(.087,.068,.055)")
s=s.replace(" print(i,'nose'", """ if i==0:
  import bmesh
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1)
  gem=B.meshes.new('Kumkum');bm.to_mesh(gem);bm.free()
  bind=B.objects.new('Kumkum',gem);h.users_collection[0].objects.link(bind);bind.parent=h
  bind.location=(.002,-.143,.046);bind.scale=(.0046,.002,.0046)
  gem.materials.append(mat('Sindoor',(.37,.012,.007)))
 print(i,'nose'""")
s=s.replace('s.render.resolution_percentage=83;s.eevee.taa_render_samples=6','s.render.resolution_percentage=90;s.eevee.taa_render_samples=6')
p.write_text(s)
