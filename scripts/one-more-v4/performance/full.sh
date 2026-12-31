set -e
while [ ! -f test/W165.jpg ];do if grep -q 'Traceback' /tmp/face4b.log;then exit 3;fi;sleep 2;done
sleep 3
LABEL=V PROOFS='141 187 251 344 360' blender -b ../Wedding.blend --python-exit-code 1 -P mesh.py
cp V.blend Wedding.blend
cp W.blend Wedding-pickups.blend
cp M.blend Memory.blend
python3 render.py M
python3 render.py V --all
blender -b --factory-startup --python-exit-code 1 -P desk.py
python3 render.py D
python3 render.py W
