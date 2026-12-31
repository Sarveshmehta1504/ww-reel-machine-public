import json,subprocess as sp
from pathlib import Path
path=str(Path('First-Order.blend').resolve())
snippet=f"""import bpy
bpy.ops.wm.open_mainfile(filepath={path!r})
s=bpy.context.scene
print(len(s.objects),s.frame_end,s.render.fps,len(s.timeline_markers))
for f in [1,117,246,414,703,1027,1512]:
 s.frame_set(f)
 print(f,round(s.camera.location.x/11),round(s.camera.location.y,3))
"""
sp.run(['rust-blender-mcp','--factory-startup','call','--launch',json.dumps({'Exec':{'code':snippet}})],check=True)
