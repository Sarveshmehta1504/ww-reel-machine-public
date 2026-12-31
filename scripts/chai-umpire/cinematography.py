# Optical and surface direction • Dawn match
s.view_settings.look='AgX - Medium High Contrast'
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.048,.088,1)
s.render.image_settings.quality=100
s.eevee.taa_render_samples=12
s.eevee.use_raytracing=True
s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
s.eevee.fast_gi_distance=.32
s.eevee.fast_gi_thickness_near=.025
s.eevee.ray_tracing_options.trace_max_roughness=.38
s.eevee.ray_tracing_options.resolution_scale='2'
# Layer independent macro pigment, wear and fine grain in real coordinates
def weather(m,scale,fine,amplitude,tones,dist=.0004,axis=(1,1,1)):
 n=m.node_tree.nodes;link=m.node_tree.links.new;bs=n['Principled BSDF'].inputs
 xyz=n.new('ShaderNodeTexCoord').outputs['Object']
 v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=axis;link(xyz,v.inputs[0])
 def noise(sc):
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=6;t.inputs['Roughness'].default_value=.71
  link(v.outputs[0],t.inputs[0]);return t.outputs[0]
 t=noise(scale);g=noise(fine);c=n.new('ShaderNodeValToRGB');e=c.color_ramp.elements
 for i,(u,h) in enumerate(tones):
  p=e[i] if i<2 else e.new(u);p.position=u;p.color=color(h)
 link(t,c.inputs[0]);link(c.outputs[0],bs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=amplitude;b.inputs['Distance'].default_value=dist
 link(g,b.inputs['Height']);link(b.outputs[0],bs['Normal'])
 return m
def strength(m,val):m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=val
def rough(m,val):m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=val
strength(lampY,3.25);strength(lampB,3.4);strength(lampW,9)
weather(road,2.4,60,.36,[(.19,'101821'),(.5,'293139'),(.6,'434445'),(.71,'68655a')],.0034)
rough(road,.215)
weather(wood,5,114,.38,[(.32,'231617'),(.44,'63321a'),(.68,'a76d3d')],.00068,(1.2,1,15))
weather(willow,3,84,.26,[(.27,'85492a'),(.41,'bd884c'),(.52,'ebbd83'),(.71,'f5dfb6')],.00037,(14,4,.4))
weather(leather,3.9,83,.37,[(.21,'4c0608'),(.41,'850706'),(.56,'a90a0d'),(.68,'cd3122'),(.74,'d47f58')],.004)
rough(leather,.365)
leather.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.29
weather(brass,8,135,.32,[(.19,'353226'),(.39,'976430'),(.61,'d79441'),(.69,'ecbc6e')],.00042)
weather(pewter,7,114,.28,[(.23,'24343b'),(.45,'535e5f'),(.64,'a6a196')],.00062)
for i,m in enumerate(plaster):
 weather(m,.88,34,.53,[(.18,'191917'),(.39,'584c43'),(.43,'94745b'),(.445,['254552','396d71','807661','53636c','364458'][i]),(.68,'adb4af')],.0091)
# Star stamp, coloured foil and crease lines following the spherical shell
gold=paint('Worn gold foil','dfa343',.33,.59,tex=77)
for sign in [-1,1]:
 cap=pivot('Hot stamp',(0,0,0),ball);cap.rotation_euler.x=sign*pi/2
 for radius in [.0164,.0177]:
  ring((0,-sqrt(.04854**2-radius**2),0),radius,.00022,gold,cap,X)
 def emboss(x,z):return x,-sqrt(.04856**2-z*z-x*x),z
 for k in range(8):
  a=pi*k/4
  line([emboss(r*sin(a+t),r*cos(a+t)) for r,t in [(.006,-.35),(.013,0),(.006,.35)]],.00048,gold,cap,[.32,1,.32])
 for k in range(5):line([emboss(x,.0034*sin(x*503)+.0011*k-.002) for x in [-.003,-.001,.001,.003]],.00022,gold,cap)
for z in [-.0088,.0088]:
 ring((0,0,z),sqrt(.04849**2-z*z),.0002,wood,ball)
# Shape the practical sources away from the lens
for o in list(s.objects):
 if o.type!='LIGHT':continue
 d=o.data
 if o.parent==bounce:d.energy*=.38
 elif d.type=='SUN':d.energy=.87;d.color=color('77a9cd')[:3]
 elif o.users_collection[0].name.startswith('02'):d.energy*=.36
 else:d.energy*=.49
for o in list(B.objects):
 if o.type=='FONT' and o.parent and o.parent.name.startswith('Block'):
  o.data.materials[0]=bone
 if o.name.startswith('Tungsten') and o.type=='MESH' and o.parent and o.parent.name.startswith('Block'):o.data.materials[0]=lampY
