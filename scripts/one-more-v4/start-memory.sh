set -e
blender -b --factory-startup --python-exit-code 1 -P memory.py
CLIP=M RANGE="1 360 2" blender -b Memory.blend --python-exit-code 1 -P lens.py
