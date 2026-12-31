for i in 0 1; do
 until test -s "$i.mp4" && ffprobe -v error -show_entries format=duration "$i.mp4" >/dev/null 2>&1; do sleep 6; done
 python3 prep.py "$i" || exit 1
done
