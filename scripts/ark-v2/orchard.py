"""Blender-built Mediterranean set pieces. Local coordinates in metres."""
import bpy,random,math
from mathutils import Vector as V
from math import sin,cos,pi
from pathlib import Path
dest=Path(__file__).resolve().parent/'maps'
random.seed(82)
r=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('Paint')
mat.use_nodes=True
nodes=mat.node_tree.nodes
paint=nodes.new('ShaderNodeVertexColor')
paint.layer_name='Pigment'
mat.node_tree.links.new(paint.outputs[0],nodes.get('Principled BSDF').inputs[0])
verts=[];faces=[];colors=[]
def face(ps,c,f=1):
    colors.extend([tuple((int(c[i:i+2],16)/255)**2.2*f for i in (0,2,4))+(1,)]*len(ps))
    faces.append(list(range(len(verts),len(verts)+len(ps))))
    verts.extend(ps)
def save(name):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    attr=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    for v,col in zip(attr.data,colors): v.color=col
    mesh.materials.append(mat)
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    verts.clear();faces.clear();colors.clear()
def stick(a,b,ra,rb,c,n=6):
    a,b=V(a),V(b);z=(b-a).normalized();x=z.orthogonal().normalized();y=z.cross(x)
    ps=[cos(i*2*pi/n)*x+sin(i*2*pi/n)*y for i in range(n)]
    for i,q in enumerate(ps):
        p=ps[i-1]
        face([a+p*ra,a+q*ra,b+q*rb,b+p*rb],c,r(.64,1.1))
def leaves(p,ext,c,count,s):
    for _ in range(count):
        a=r(0,2*pi);h=r(-1,1);m=(1-h*h)**.5
        norm=V((m*cos(a),m*sin(a),h))
        d=r(.2,1)**.4
        pos=V(p)+V([norm[i]*ext[i]*d for i in range(3)])
        x=norm.orthogonal().normalized()*s;y=norm.cross(x)
        face([pos-x,pos-y,pos+x*1.6,pos+y],c,r(.63,1.15)*(.65+.32*h+.3*d))
stick((0,0,0),(0,0,6),.16,.035,'493220')
for i in range(17):
    leaves((0,0,1+i*.35),(.15+.62*sin(pi*(i+3)/20)**.6,)*2+(.69,),'324833',62,.19)
save('Cypress')
stick((0,0,0),(.22,0,1.3),.29,.17,'59422a',9)
for i in range(12):
    a=i*2.4
    p=V((cos(a)*r(.6,1.7),sin(a)*r(.6,1.7),r(2.1,3.9)))
    q=p*.7+V((0,0,.13))
    stick((.2,0,1.18),q,.12,.068,'584434')
    stick(q,p,.08,.028,'574534')
    leaves(p,(1.1,1.12,.9),random.choice(['6f773d','667044','576034','898950']),260,.125)
save('Olive')
def box(x,y,z,w,d,h,col):
    ps=[V((x+i*w/2,y+j*d/2,z+k*h/2)) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    for ids in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:face([ps[i] for i in ids],col)
box(0,0,2.9,11,6,5.8,'e3b580')
for i in range(550):
    x=r(-5.45,5.45);z=r(.05,5.75)
    box(x,-3.006,z,r(.02,.27),.01,r(.018,.095),random.choice(['eabe89','d6a572','d9ab7d'] if z>.45 else ['ac7959','88513b']))
for x in [-5.4,5.4]:
    for i in range(30):box(x,-2.94,i*.19+.1,r(.25,.49),.24,.176,random.choice(['9e5338','bc6540','ac4e35']))
for x in [-4.35,-2.2,0,2.2,4.35]:
    for z in [1.65,4.32]:
        if z<2 and x==0:continue
        box(x,-3.05,z,1,.1,1.56,'eed4ab')
        box(x,-3.11,z,.86,.05,1.4,'362622')
        box(x,-3.16,z,.045,.07,1.4,'bc8857')
        box(x,-3.16,z,.83,.07,.05,'bc8857')
        box(x,-3.16,z-.82,1.18,.34,.13,'c88d58')
        for s in [-1,1]:
            box(x+s*.74,-3.09,z,.45,.12,1.5,'294234')
            for i in range(12):box(x+s*.74,-3.17,z+.11*i-.62,.39,.054,.072,'435438')
box(0,-3.11,1.18,1.72,.23,2.36,'39251f')
for i in range(18):
    a=i*pi/18;b=(i+1)*pi/18
    def point(angle,rad,y):return (cos(angle)*rad,y,2.35+sin(angle)*rad)
    face([(0,-3.18,2.35),point(a,.87,-3.18),point(b,.87,-3.18)],'39251f')
    face([point(a,.87,-3.2),point(a,1.12,-3.2),point(b,1.12,-3.2),point(b,.87,-3.2)],random.choice(['b5633d','a04732']))
for s in [-1,1]:
    face([(-5.5*s,-3,5.8),(-5.5*s,0,7.2),(-5.5*s,3,5.8)],'e3b580')
    for i in range(65):
        x=-5.85+i*.183
        stick((x,s*3.45,5.71),(x,0,7.28),.112,.106,random.choice(['a4472d','bd4b2a','953522','ac4126']),7)
    box(0,s*3.38,5.63,11.95,.15,.16,'563521')
box(3,.52,7,.6,.52,2.5,'d0835c')
box(3,.52,8.3,.84,.76,.22,'913623')
save('Casa')
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'orchard.blend'))
bpy.ops.export_scene.gltf(filepath=str(dest/'orchard.glb'),export_format='GLB')
