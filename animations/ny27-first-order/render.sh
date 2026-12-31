set -e
blender -b First-Order.blend -t 5 --python-exit-code 1 -P render.py > render.log 2>&1
tail -5 render.log
