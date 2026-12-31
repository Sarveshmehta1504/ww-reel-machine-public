set -eu
mkdir -p cache frames
python3 mesh.py
sh compile.sh
python3 view.py 1620
