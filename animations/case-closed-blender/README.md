# Case Closed • Web Wizard New Year 2027

Play Web-Wizard-2027-Blender.mp4 for the finished film. The accompanying cover is a 9:16 JPEG. Caption.txt is optional Instagram copy. The SRT includes the greeting. The master has highlighted dialogue burned in, so leave the SRT off during normal playback.

## Edit the Blender scene

Open Case-Closed.blend in Blender 5.3.1. Select the scene camera with Numpad 0. Fifteen timeline markers identify the cuts. Vikram and Inspector Rao have separate arm, head and palm controls. The two skin meshes have animated jaw, cheek, brow, blink and gaze shape keys. The gestures and speech animation are stylized. The characters use fictional portrait textures and adapted geometry from our One More performance stage. See ATTRIBUTION.md and MediaPipe-LICENSE.txt for credits.

The shot animation uses native EEVEE. The 24 fps timeline runs through frame 828. We rendered on twos at 65% of the 1080 × 1920 delivery size. The full dialogue, music and effects mix is packed into the timeline. The postproduction stage adds the approved brand mark, subtitles, stamp, titles, color finish and fireworks. The 3D numerals and New Year sign are in the Blender scene. The order, business and chat are fictional.

## Re-export on this Mac

Use a working copy with Blender, FFmpeg, Python 3, Pillow, OpenCV, NumPy and the macOS supplemental fonts. No speech service is needed. From the project folder run these in order.

    mkdir -p frames
    blender -b Case-Closed.blend -t 5 -o '//frames/' -j 2 -a > render.log
    python3 finish.py
    python3 qc.py

Keep mix.wav beside the scripts for encoding. The approved white mark is a copy of clients/web-wizard/brand/tm_logo.png. The optional voice sources in dialogue are the eleven selected Hindi takes in sequence. The soundtrack adapts the project's existing Case Closed score. To rebuild mix.wav using SciPy run python3 sound.py. The finished MP4 is local only.
