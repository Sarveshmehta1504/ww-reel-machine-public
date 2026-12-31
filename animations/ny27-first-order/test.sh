blender -b --factory-startup -t 5 --python-exit-code 1 -P scene.py -P proof.py > build.log 2>&1
tail -15 build.log
