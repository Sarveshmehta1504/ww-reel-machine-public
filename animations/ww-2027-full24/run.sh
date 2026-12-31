blender -b -t 5 --factory-startup --python-exit-code 1 -P scene.py > build.log 2>&1
tail -15 build.log
