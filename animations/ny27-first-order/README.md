# The first order of 2027

67 seconds at 24 fps. Original Hindi animated comedy for Web Wizard. A New Year sale has 10,000 clicks and only 6,000 recorded visits. Sharma reports his missing order just before midnight. A slow phone, a bus passenger and the son's test illustrate why repeated taps and abandoned page loads can make those counts differ. Web Wizard puts the product photo first, waits for a tap to start the heavy video, enables chat and checks visit tracking. The inspector closes the case when order 0001 lands at midnight.

The business, performance figures, price and confirmation are fictional. Clicks and visits are different metrics. The story does not establish that 4,000 people or actual purchases were lost.

## Open in Blender

First-Order.blend is the editable Blender 5.3.1 scene with a packed soundtrack. Use camera view and timeline markers. The four new character groups are Sharma, Inspector Dev, Aryan and Commuter. Each contains a Spine, Neck pivot, eyelids, gaze, brows, jaw and wrist controls. The varying shapes are stylized and the mouth timing is approximate. The brand, captions, analytics notes and fireworks are added in finish.py. The finished reel is supplied separately.

## Audio

Only project ElevenLabs Hindi recordings are used for the voices. Takes 1–11 are from scripts/ww-2027-blender/dialogue, originally recorded as Ayush M, Adii and Vikram S according to manifest.json. Take 12 is Chris from wizard-midnight-2027/dialogue/2.wav. The countdown is spoken by the commuter. Take 0 in the historical manifest is unused. Edited take 4 pauses for the two taps and bus sequence. No voices were cloned. The instrumental bed is from the project's midnight-2027 Sound production. Confirm usage rights for the existing takes before commercial distribution.

## Local export on macOS

Use Blender 5.3.1, FFmpeg with libx264, Python 3 with Pillow, OpenCV, NumPy, SciPy and soundfile. Use macOS supplemental Arial Black. Start in this directory. Render to an empty frames directory because existing frames will be skipped. The renderer uses numbered timeline markers to cull off-camera sets. Keep those marker prefixes when editing camera cuts.

    mkdir -p frames
    bash render.sh
    python3 finish.py
    python3 qc.py

EEVEE renders 67 percent of the 1080 × 1920 frame. Postproduction scales it to delivery size. Each of the 1,608 frames is rendered at its own time. The Instagram subtitles are already burned in. The SRT is for editing.

For a complete rebuild from code, run python3 mix.py, then blender -b --factory-startup --python-exit-code 1 -P scene.py -P thumb.py -P seat.py in a fresh copy. This replaces the scene so preserve hand edits. Editing speech timing also requires updating caption.py and shot times in sets.py.
