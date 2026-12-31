# The final set only sees the tea stall. No alley lights are active after the cut.
import os,bpy
s=bpy.context.scene
s.render.use_motion_blur=False
exec(open('shoot.py').read())
