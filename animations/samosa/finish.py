import subprocess as sp
# Repair the overscan of the two kitchen pushes on the first master.
# This is unnecessary when recompiling from the corrected film.js.
sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i','Samosa.mp4','-i','mix.wav','-map','0:v','-map','1:a','-vf',"fillborders=top=68:mode=reflect:enable='between(n,83,208)+between(n,476,517)'",'-c:v','libx264','-threads','5','-preset','veryfast','-crf','19','-maxrate','10M','-bufsize','16M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-movflags','+faststart','-c:a','aac','-b:a','192k','-ar','48000','Web-Wizard-Samosa.mp4'],check=True)
