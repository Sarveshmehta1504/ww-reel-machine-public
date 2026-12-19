# The Claude dark history reel skill

One Claude skill, `dark-history-reel`, that makes the viral animated dark-history reel (the @bestanimationsw format:
23.7M views in 28 days, about 1M a video). A narrator says ONE line ("In 1986, a lake killed 1,746 people in a single
night."), a gold PLACE + YEAR card lands, then the story plays out in 2D cartoon scenes and short captions over eerie
music, with a chilling last line and an end title.

You give Claude a strange true event (or let it pick one of 30). Claude checks the facts against real sources, writes
it in the format's exact shape, makes 18-20 matching cartoon stills with gpt-image-2 (about $0.03 each), and animates
everything in code: camera moves, fog, light rays, fireflies, bubbles, spray, tears rolling down faces, blinks, shakes,
flashes, the captions, the title cards, the grain and the music. 1080x1920, about 65 seconds.

**About $0.70 a video.** No video model. The hook voice is one sentence on your own ElevenLabs key (or the free Mac voice).

## Install (Claude Code)
1. Unzip, then `mv dark-history-reel ~/.claude/skills/`
2. Needs ffmpeg (`brew install ffmpeg`) and Python 3 with Pillow and numpy (`pip install pillow numpy`).
3. A VidLab key (vidlab.ai) in `VIDLAB_API_KEY` for the stills. For the hook voice, `ELEVENLABS_API_KEY`, or the free Mac voice.

## Use it
Open Claude Code in an empty folder and say:
"Use the dark-history-reel skill: the Great Molasses Flood, Boston 1919."

## Example
`examples/lake-nyos`: the 1986 Lake Nyos disaster in Cameroon. 68.1 s, 18 shots, $0.75 on VidLab. The stills and the
voice are included, so `python3 scripts/build.py examples/lake-nyos/plan.json` renders it for $0.

Fonts: Inter and Cinzel, SIL Open Font License (see assets/fonts).
