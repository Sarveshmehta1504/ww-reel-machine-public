import pathlib,sys
sys.path.insert(0,'../..')
import voices
voices._tts_edge("It wouldn't fit.",pathlib.Path('fit.mp3'),'en-US-AndrewNeural','-6%' if False else 'en','-6%')
