set -e
LABEL=V PROOFS="141 161 187 212 251 333 344 360" blender -b ../Wedding.blend --python-exit-code 1 -P mesh.py
LABEL=M PROOFS="19 86 117 172 220 279 331" blender -b ../Memory.blend --python-exit-code 1 -P mesh.py
LABEL=W PROOFS="21 81 165" blender -b ../Wedding-pickups.blend --python-exit-code 1 -P mesh.py
