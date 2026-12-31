set -e
cd "$(dirname "$0")"
f=Web-Wizard-2027.mp4
ffmpeg -v error -y -i scene.mp4 -i mix.wav -i English.srt -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -c:s mov_text -metadata:s:s:0 language=eng -disposition:s:0 0 -movflags +faststart "$f"
ffmpeg -v error -xerror -i "$f" -f null -
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames "$f"
ffmpeg -loglevel error -y -ss 24 -i "$f" -frames:v 1 cover.png
ffmpeg -loglevel error -y -i "$f" -vf 'fps=1/4,scale=540:-2,tile=2x4' -frames:v 1 proof.jpg
