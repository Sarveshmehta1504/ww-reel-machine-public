set -e
blender -b --factory-startup --python-exit-code 1 -P assembly.py
blender -b One-More-V4.blend --python-exit-code 1 -P check_blend.py
