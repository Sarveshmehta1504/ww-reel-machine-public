set -e
while ! test -e out/2.mp4 || ! grep -q '1200 / 1226' rev3.log || test -e proof/encode3.mp4; do sleep 6; done
python3 review/pairs.py 2 3
node test-viewer.mjs
node test-compare.mjs
python3 archive.py source
