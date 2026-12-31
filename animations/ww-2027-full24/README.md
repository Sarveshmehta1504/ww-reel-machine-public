# Chai Before Checkout

Web Wizard • New Year 2027

The 49-second master has 1,176 independently rendered frames at 24 fps. The on-screen case, shop and ad figures are fictional. The script illustrates a possible cause of a gap between clicks and visits. The film ends with the 2027 greeting.

## Files

Play Web-Wizard-2027-24fps.mp4. The Instagram copy is in Caption.txt. The SRT includes the greeting. The video already displays short Hinglish captions.

Open Web-Wizard-24.blend in Blender 5.3.1. Select camera view with Numpad 0. The timeline markers are the shot starts. The mix is packed into the sequencer. The two face meshes have jaw, cheek, eyelid, brow, gaze, rounding, spreading and closure controls. The dialogue keys use acoustic energy in frequency bands and the facial reactions are hand-directed. They approximate the spoken vowels and consonants. They are not performance capture. The cast is based on the project's fictional One More character meshes. See ATTRIBUTION.md and MediaPipe-LICENSE.txt.

## Local render

Work from the unpacked folder on macOS. The postproduction scripts require Python, NumPy, Pillow, OpenCV, FFmpeg and the supplemental Arial Black and Georgia Bold fonts. No speech service is needed. Run the following in sequence.

    mkdir -p frames
    bash render.sh
    python3 finish.py
    python3 qc.py

The Blender scene renders with EEVEE at 67% of the vertical delivery size. Each frame is scaled to 1080 × 1920. The finishing script adds the approved white brand asset, highlights, captions, grade and fireworks. The closing numerals and greeting are native 3D lettering. Source voice recordings are selected Sarvam Rohan and Aditya performances. The instrumental bed adapts Web Wizard's own prior Case Closed score. To remix the dialogue from the supplied takes run python3 sound.py with SciPy installed before encoding.
