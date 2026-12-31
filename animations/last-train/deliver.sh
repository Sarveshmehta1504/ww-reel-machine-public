set -e
cd "$(dirname "$0")"
f=Web-Wizard-Last-Train-2027.mp4
ffmpeg -v error -y -i 0c.mp4 -i 1c.mp4 -i mix.wav -loop 1 -framerate 24 -i title.png -filter_complex "[0:v]fps=24,setsar=1,trim=duration=14,setpts=PTS-STARTPTS[a];[1:v]fps=24,setsar=1,trim=duration=14,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,scale=1920:1080:flags=lanczos,fade=t=out:st=24.85:d=1.35:color=0xfff4da[base];[3:v]format=rgba,fade=t=in:st=25.02:d=0.79:alpha=1[title];[base][title]overlay=shortest=1:format=auto,format=yuv420p[v]" -map '[v]' -map 2:a -t 28 -c:v libx264 -preset veryfast -crf 16 -c:a aac -b:a 256k -movflags +faststart "$f"
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames "$f"
ffmpeg -v error -xerror -y -i "$f" -filter_complex '[0:v]fps=1,scale=320:180,tile=4x7[out]' -map '[out]' -frames:v 1 final.jpg -map 0:a -f null -
ffmpeg -v error -y -ss 26.5 -i "$f" -frames:v 1 cover.png
