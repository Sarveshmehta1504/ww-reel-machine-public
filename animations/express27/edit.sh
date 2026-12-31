set -e
cd "$(dirname "$0")"
out=Web-Wizard-Express-2027.mp4
ffmpeg -v error -y -filter_complex_threads 3 -i sprint.mp4 -i ../last-train/0.mp4 -i ../last-train/1.mp4 -i ../last-train/mix.wav -i badge.png -loop 1 -framerate 24 -i card.png -filter_complex "
[0:v]fps=24,trim=start_frame=24:end_frame=120,setpts=PTS-STARTPTS,setsar=1[r];
[1:v]fps=24,trim=start_frame=96:end_frame=336,setpts=PTS-STARTPTS,setsar=1[a];
[2:v]fps=24,trim=end_frame=336,setpts=PTS-STARTPTS,setsar=1[b];
[r][a][b]concat=n=3:v=1:a=0,delogo=x=1129:y=569:w=62:h=62,eq=gamma=1.075:saturation=1.16,scale=1920:1080:flags=lanczos[film];
[film][4:v]overlay=48:44:enable='lt(t,25)'[base];
[5:v]format=rgba,fade=t=in:st=24.96:d=0.46:alpha=1[card];
[base][card]overlay=shortest=1,format=yuv420p[v];
[0:a]atrim=start=1:end=5,asetpts=PTS-STARTPTS,volume=0.28,afade=t=out:st=3.78:d=0.22[steps];
[3:a][steps]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[s]" -map '[v]' -map '[s]' -t 28 -c:v libx264 -threads 5 -crf 16 -preset veryfast -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames "$out"
ffmpeg -v error -xerror -y -i "$out" -filter_complex '[0:v]split=2[x][y];[x]fps=1,scale=272:154,tile=4x7[s];[y]select=eq(n\,642)[c]' -map '[s]' -frames:v 1 proof.jpg -map '[c]' -frames:v 1 cover.png -map 0:a -f null -
