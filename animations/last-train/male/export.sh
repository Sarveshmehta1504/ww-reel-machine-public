set -e
dst=Web-Wizard-2027-Hindi-ElevenLabs.mp4
ffmpeg -v error -y -i Web-Wizard-Last-Train-2027.mp4 -i male/mix.wav -i male/Hindi.srt -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -c:s mov_text -metadata:s:a:0 language=hin -metadata:s:s:0 language=hin -disposition:s:0 0 -movflags +faststart "$dst"
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration,width,height "$dst"
ffmpeg -v error -xerror -y -i "$dst" -filter_complex '[0:v]fps=1/3.75,scale=420:-2,tile=2x4[board]' -map '[board]' -frames:v 1 male/check.jpg -map 0:a -f null -
