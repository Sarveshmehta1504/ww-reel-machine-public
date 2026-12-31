set -e
while ! test -s frames/1980.jpg;do
 if grep -q 'Blender quit' render.log;then exit 1;fi
 sleep 20
done
python3 finish.py > finish.log 2>&1
python3 qc.py
