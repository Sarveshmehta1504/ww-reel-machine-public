set -e
blender -b The-Missing-4000-Final.blend -t 5 --python-exit-code 1 -P render.py > render.log 2>&1
tail -6 render.log
