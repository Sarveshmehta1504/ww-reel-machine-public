set -e
blender -b Web-Wizard-24.blend -t 5 -o '//frames/' -j 1 -a > render.log 2>&1
tail -5 render.log
