import sys,os;sys.path.insert(0,os.getcwd())
from rig import *
import json
men=[]
for j in range(2):
 a=actor(['Memory','Wedding'][j],['Vikram','Inspector Rao'][j])
 men.append(a)
 cloth=paint(['Claret','Khaki'][j],['831d2d','b59867'][j],tex=108)
 a.location=(-.46+j*.92,0,0);a.rotation_mode='XYZ';a.rotation_euler=(0,0,.58-j*1.16)
 for o in list(studio.G.objects):
  if o.active_material and o.active_material.name.startswith('Indigo cotton'):o.active_material=cloth
  if o.name.startswith(('Embroidery','Brocade','Emerald','Oxidised','Grain leather')):o.hide_render=True
  if o.name.startswith(('Sleeve','Forearm','Palm')):
   o.rotation_mode='XYZ';o.rotation_euler=((-0.22,0,0) if 'Sleeve' in o.name else (-1.23,0,.1) if 'Forearm' in o.name else (0,0,0))
  if o.name.startswith('Portrait') and o.type=='EMPTY':h=o;h.rotation_mode='XYZ';h.rotation_euler=(0,0,0)
  if o.name.startswith('Prakash • skin'):o.data.shape_keys.animation_data_clear()
 if j:
  cyl((0,.006,.147),.176,.079,cloth,h,n=64)
  cyl((0,.006,.126),.178,.04,ink,h,n=64)
  oval((0,-.134,.105),(.151,.098,.012),ink,h)
  oval((0,-.174,.151),(.023,.007,.028),brass,h)
  for side in [-1,1]:
   box((side*.174,0,1.411),(.121,.075,.018),night,.005,a)
   for u in range(3):cyl((side*(.138+u*.033),0,1.424),.013,.009,brass,a,n=6)
  box((.115,-.159,1.296),(.124,.015,.037),ink,.003,a)
  text('S. RAO',(.115,-.169,1.296),.033,pearl,a)
stage('Night shift')
plaster=paint('Plaster','a2c5ab',tex=9);green=paint('Green','14554e',tex=21)
box((0,1.7,1.6),(8,.12,7),plaster)
box((0,1.6,.68),(8,.12,1.42),green)
box((0,1.5,1.38),(8,.11,.045),wood)
for x in [-1.6,0,1.6]:
 box((x,1.52,1.88),(.72,.074,.91),wood,.012)
 box((x,1.47,1.88),(.66,.05,.85),night)
 for k in range(5):box((x-.28+k*.14,1.42,1.88),(.018,.04,.85),nickel)
 for k in range(16):oval((x+ran(-.31,.31),1.433,ran(1.53,2.24)),.009,pick([lampY,lampB,lampW]))
for x in [-.83,.83]:
 box((x,1.48,1.94),(.42,.055,.55),wood)
 box((x,1.44,1.94),(.38,.044,.51),bone)
 text('NOTICE',(x,1.41,2.11),.092,ink)
 for i in range(10):box((x,1.41,2.035-.03*i),(.31,.01,.006),ink)
box((0,-.84,.94),(3,.82,.085),wood,.018)
box((0,-.84,.984),(2.83,.77,.008),green,.002)
for x in [-.88,.82,-.14]:
 for k in range(4):
  z=1.008+.043*k
  box((x,-.78,z),(.31,.26,.038),bone,.005)
  box((x,-.78,z+.021),(.32,.27,.007),wine,.003)
lamp((-1.5,-2.1,3.1),(0,0,1.5),145,'ffe0bd',1.55,shadow=True)
lamp((1.5,-1.9,2.45),(0,0,1.53),103,'ffe8cd',1.35)
lamp((0,1.31,2.82),(0,0,1.54),183,'87d9ff',1.1)
if not os.path.isfile('animate.py'):
 for i,(eye,tgt,mm) in enumerate([((.08,-1.15,1.65),(-.46,0,1.55),68),((-.04,-1.26,1.64),(.46,0,1.56),64),((0,-2.55,1.64),(0,0,1.5),52)]):
  aim(i+1,eye,tgt,mm,5.6);s.frame_set(i+1);s.render.filepath=os.path.abspath('look%d.jpg'%i);bpy.ops.render.render(write_still=True)
else:exec(open('animate.py').read())
