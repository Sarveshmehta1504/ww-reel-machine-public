import bpy,os
s=bpy.context.scene
for name in ['Agent','Owner','Rao','Nisha']:
 d=bpy.data.objects[name+'_skin'].data
 for o in bpy.data.objects[name+'_teeth'].children:o.hide_render=True;o.hide_viewport=True
 top=[78,191,80,81,82,13,312,311,310,415,308];bottom=[78,95,88,178,87,14,317,402,318,324,308]
 attr=d.attributes.new('Interior','FLOAT','POINT')
 for i in top[1:-1]:attr.data[i].value=1
 for i in [0,37,267,39,269,40,270]:attr.data[i].value=1
 for i in (78,308):attr.data[i].value=.42
 m=d.materials[1];n=m.node_tree.nodes;link=m.node_tree.links.new
 a=n.new('ShaderNodeAttribute');a.attribute_name='Interior'
 ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
 r.elements[0].color=(.08,.012,.015,1);r.elements[1].color=(.12,.053,.028,1)
 for v,c in [(.32,(.028,.003,.003,1)),(.59,(.014,.002,.002,1)),(.625,(.38,.279,.185,1)),(.88,(.35,.24,.18,1))]:r.elements.new(v).color=c
 link(a.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
s.frame_set(1);s.render.filepath='//frames/'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Midnight.blend'),compress=True)
