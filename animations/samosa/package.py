from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import json
assert json.load(open('final-checks.json'))['approved_ready']
assert json.load(open('poster-checks.json'))['ok']
def pack(name,files):
    with ZipFile(name,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
        for f in files:
            assert f.is_file() and not f.is_symlink() and f.name not in {'.env','.ig_session.json'}
            z.write(f,f.as_posix())
    with ZipFile(name) as z:
        assert z.testzip() is None
        print(name,len(z.namelist()),Path(name).stat().st_size)
paths=lambda names:[Path(p) for p in names.split()]
pack('Web-Wizard-Instagram.zip',paths('Web-Wizard-Samosa.mp4 Poster.jpg Samosa.srt post.txt Reel-Preview.jpg final-checks.json')+sorted(Path('parts').glob('*.mp4')))
pack('Web-Wizard-Project.zip',paths('README.md .gitignore package.json package-lock.json film.js extras.js render.mjs setup.py record.py sound.py sync.mjs rig.py verify.py parts.py cover.mjs poster.html poster-stage.js voice.txt caps.json arms.json narration.wav mix.wav music-32s-0db3800fd6e2.wav script.json Samosa.srt post.txt final-checks.json poster-checks.json lib/LICENSE-studio lib/LICENSE-director lib/kinematics.py lib/b-speech-timing.mjs')+[Path(f'take{n}.{ext}') for n in range(8) for ext in ['mp3','jsonl']])
