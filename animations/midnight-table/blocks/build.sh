set -eo pipefail
python3 sound.py
node render.mjs | ffmpeg -v error -y -f image2pipe -framerate 30 -vcodec mjpeg -i - -i mix.wav -vf 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p' -c:v libx264 -threads 6 -crf 16 -preset veryfast -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 192k -af 'loudnorm=I=-16:TP=-1.8:LRA=9,aresample=48000' -movflags +faststart Booking-Preview.mp4
ffmpeg -v error -xerror -i Booking-Preview.mp4 -f null -
ffmpeg -y -v error -i Booking-Preview.mp4 -vf 'fps=1,scale=180:320,tile=5x5' -frames:v 1 review.jpg
