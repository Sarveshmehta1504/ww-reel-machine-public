stage('11   •   First brew')
# Cotton gamcha. Each pick follows the folds from the back of the shoulder.
def towel(u,v):
 t=max(0,(v-.325)/.675)
 x=-.18+u*.052+.012*sin(4*v)+.018*t
 y=.071-.236*sin(min(1,v/.365)*1.5708)-t*.015-.006*cos(9*u+2*v)-.005*sin(u*15+v*3)
 z=1.434-.019*u*u-.044*(v/.34-.65)**2 if v<=.325 else 1.429-.019*u*u-t*.318
 return x,y,z
nu,nv=49,49
pp=[towel(i/24-1,j/48) for j in range(nv) for i in range(nu)]
ff=[(i,i+nu,i+nu+1,i+1) for i in range(nu*(nv-1)) if i%nu!=nu-1]
linen=paint('Handloom','ceb28a',.81,tex=96)
o=obj(mesh('Gamcha',pp,ff,linen),(0,0,0));o.data.materials.append(red);o.data.materials.append(jade)
for k,face0 in enumerate(o.data.polygons):
 j,i=divmod(k,48)
 face0.material_index=1 if i in (2,5,6,7,40,41,42,45) or j in (40,41,44,45,46) else 2 if i in (10,37) or j==37 else 0
for i in range(38):
 a=towel(i/18.5-1,1)
 line([a,V(a)+V((0,-.001,-.012)),V(a)+V((ran(-.003,.003),-.002,ran(-.033,-.02)))],.001,linen if i%8 else red,taper=[1,.8,.14])
# Stretched and rolled edges on the sleeve, wrist creases and nails.
nail=paint('Fingernails','a96e50',.43,tex=115)
for j in range(3):
 x=.005+.022*j
 oval((x,-.058,.013),(.0077,.0021,.0092),nail,right)
for j in range(4):
 x=(j-1.5)*.023
 for k in range(2):
  line([(x-.008,-.042,-.011-k*.003),(x,-.044,-.012-k*.003),(x+.008,-.042,-.011-k*.003)],.00049,shade,left,[.12,1,.1])
oval((.002,-.003,.12),(.0077,.002,.009),nail,finger)
# Droplets on the wire strain out when the ball hits.
drip=paint('Amber condensation','cc833b',.109,.34)
db=drip.node_tree.nodes['Principled BSDF'].inputs
db['Coat Weight'].default_value=.68;db['Coat Roughness'].default_value=.082
for j in range(87):
 t=ran(-pi,pi);r=ran(.0012,.0036)
 origin=V((.097*cos(t),.097*sin(t),-.009))
 if j%4==0:
  oval((.098*cos(t),.098*sin(t),-.013),(r,r,r*1.34),drip,bowl,n=12);continue
 v=V((ran(.11,.51)*cos(t),ran(.11,.51)*sin(t),ran(.27,1.08)))
 o=oval((0,0,0),.001,drip,bowl,n=12)
 start=201+j%4
 for f in [start-1,start,start+2,start+5,start+8,start+12,start+16,start+19,start+22]:
  t=(f-start)*.018
  p=origin+t*v+V((0,0,-3.56*t*t))
  radius=r*(1-ease(f,start+11,start+22)) if f>=start and p.z>-.31 else 0.
  key(o,f,location=p,scale=(radius,radius,radius*(1.12+abs(v.z-7.12*t)*.47)))
# Soft, twisting three-dimensional ribbons of steam. The material uses interpolated
# point opacity, which falls off across each strand and over its lifetime.
mist=B.materials.new('Chai steam')
mist.surface_render_method='BLENDED'
mist.use_transparency_overlap=False
n=mist.node_tree.nodes;ln=mist.node_tree.links.new;n.clear()
mix=n.new('ShaderNodeMixShader')
attr=n.new('ShaderNodeAttribute');attr.attribute_name='vapour'
ln(attr.outputs['Fac'],mix.inputs[0]);ln(n.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
light=n.new('ShaderNodeEmission');light.inputs[0].default_value=(.83,.866,.934,1);light.inputs[1].default_value=1.174
ln(light.outputs[0],mix.inputs[2]);ln(mix.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
for j,(x,y,z) in enumerate([(.061,-.618,1.132),(.211,-.618,1.132),(-.186,-.618,1.132),(.25,-.516,1.27)]):
 for k in range(3):
  nx=13;nz=48;phi=ran(-pi,pi);size=ran(.143,.305)
  def point(i,l,phase):
   u=(i-6)/6;t=l/(nz-1);q=phase+phi-8*t
   return (.014*cos(q)+u*(.016+.029*t)+.018*t*sin(1.5*q)+.05*t*t,(.011+.024*t)*sin(q)+.01*u*sin(1.1*q),size*t)
  vv=[point(i,l,0) for l in range(nz) for i in range(nx)]
  ff=[(i,i+1,i+nx+1,i+nx) for i in range((nz-1)*nx) if i%nx!=nx-1]
  ob=obj(mesh('Kettle wisp',vv,ff,mist),(x,y,z))
  ob.visible_shadow=False
  op=ob.data.attributes.new('vapour','FLOAT','POINT')
  op.data.foreach_set('value',[.037*max(0,1-((i-6)/6)**2)**2*(1-l/(nz-1))**1.5*min(1,l/5) for l in range(nz) for i in range(nx)])
  ob.shape_key_add(name='Rest')
  for k0 in range(1,7):
   sk=ob.shape_key_add(name='Current %d'%k0)
   sk.data.foreach_set('co',[v for l in range(nz) for i in range(nx) for v in point(i,l,2*pi*k0/7)])
   for frame in range(70,333,8):key(sk,frame,value=float(((frame-70)//8+j)%7==k0))

