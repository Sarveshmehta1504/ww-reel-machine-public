# The Missing 4,000

Web Wizard | Happy New Year 2027 | Hindi comedy | 1:55

The-Missing-4000.mp4 is the vertical master. The investigation, furniture business and analytics figures are fictional. The story explores repeat clicks, slow pages and missing tracking as possible reasons for a gap between clicks and recorded visits. The end greeting is the only Web Wizard branding in the film.

## Edit the film

Open The-Missing-4000-Final.blend in Blender 5.3.1. Use camera view and the 53 timeline markers to inspect the cuts. Owner, Rao, Agent, Nisha and Last stop contain the performers. The Hindi dialogue, effects and score are packed into the sequencer. For an isolated voice, use the numbered WAV takes with the times in places.json.

The four speaking roles use original synthetic Hindi performances. Anand voices the shopkeeper, Aditya voices the inspector, Kabir voices the ad manager and Ritu voices Nisha. The characters use fictional portrait textures from the project's cast and One More libraries. Faces combine fitted meshes, eye direction, lip rounding and spreading, closure, jaw movement, blinks and brow controls. The acoustic animation is an approximation. Movement and hand acting are stylized.

## Re-export on macOS

Install Blender, FFmpeg, Python 3, Pillow, NumPy, SciPy and OpenCV. The finish uses the macOS supplemental Arial Black and Georgia Bold fonts. In an empty output folder within this project named frames, render the scene with these commands from the project root.

    mkdir -p frames
    bash render.sh
    python3 finish.py
    python3 qc.py

Each Blender frame has its own time sample at 24 fps. Blender EEVEE renders at 67% and postproduction scales to 1080 × 1920. The renderer skips existing frames so move earlier images aside before revising a shot. It uses cuts.json to turn off sets that are outside the shot. If you change camera cuts, update those entries. The end lettering, phone, fan, register, laptop and bus are in the Blender file. Grade, captions, click and visit labels, timers, fireworks and the official end logo are in finish.py. The captions are already in the MP4. The SRT is also supplied for editing.

To rebuild mix.wav from the selected recordings run python3 sound.py. No voice service is needed for this. The music adapts the previous original Web Wizard instrumental bed.
