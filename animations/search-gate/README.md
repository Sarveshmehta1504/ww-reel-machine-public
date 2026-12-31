# Web Wizard • Search & Studio

Open viewer.html for the two-part furniture-shop story and the widescreen agency short. Posts.txt has the proposed Instagram copy. The out directory contains MP4 files, covers, caption files, shot samples and check reports. Nothing has been posted.

## What the references guided

Ten observations from each Instagram player informed the sequence and approximate pacing. The films match the aspect ratios and round the player durations to the nearest 30 fps frame. Decisions and sampled timestamps are in decisions/1 through decisions/3. There is no creator video, dialogue recording, music or script in these exports.

1. [Google ko chitthi](https://www.instagram.com/p/DhkAMzjj4MC/) • 74.40 seconds. A complaint letter, a raised hand, the other showroom, the father and son at the laptop, the audience question and a gate silhouette. The new Hinglish scene asks why the furniture maker sees his own sofa under a different store.
2. [Website ka chowkidar](https://www.instagram.com/p/Dhkk58QoUu5/) • 122.73 seconds. The same toy cast returns. The gate leads to an illustrated inspection, the typed rule, the crawler, the three steps and the return to the shop. The Search Console views are simplified fictional examples. A blocked crawl alone does not prove a URL cannot appear in results. Opening the gate does not guarantee indexing or ranking. See [Google’s robots.txt guide](https://developers.google.com/search/docs/crawling-indexing/robots/intro) and [URL Inspection documentation](https://support.google.com/webmasters/answer/9012289?hl=en).
3. [Ek last change](https://www.instagram.com/p/Dhj7XX0u6_0/) • 40.87 seconds. The phone call, hair-grab reaction, screen insert, sticky notes, cloud desk, night shift, team, close-up and black logo ending follow the widescreen post. The edit uses original generated photographic stills with programmatic light, screen activity, paper and cloud effects. The actor does not perform continuous live motion or lip sync.

## Production

The first two episodes use the R12 Three.js scene, procedural character meshes, heads, gaze, brows, hand gestures and mouth animation driven by the dialogue envelope. Portrait frames render at 720 × 1280 and scale to 1080 × 1920. The third uses R17 and a 1920 × 1080 canvas. The exported films use H.264 and stereo AAC. Embedded short captions use approximate word highlighting. The separate SRT files follow the timed lines.

The stock ElevenLabs v3 voices George and Chris play the father and son. Brian and Charlie play the client and agency worker. The six cached recordings and their timing files are in audio/. The original instrumental cues are from the local House Lights project. The supplied white Web Wizard PNG is framed at its original aspect ratio including the trademark. The alternative black and JPG originals accompany the source.

## Rebuild from this folder inside the Reel Machine

Use the Mac workspace with Node, Chrome, FFmpeg including VideoToolbox, FFprobe and Python with NumPy, SciPy, OpenCV, Pillow and requests. The project depends on the repository’s reelmachine modules. The source archive omits node_modules and credentials. Keep the directory two levels down from the workspace root at animations/search-gate.

    npm ci --prefer-offline --no-audit --no-fund
    python3 build.py --proof
    python3 build.py
    node test-viewer.mjs
    python3 archive.py
    python3 archive.py source

plan.py checks the route catalog after resolving the R12 and R17 assets to this project. story.txt contains the cast key and shot cue, the Hindi speech and the Romanized captions. mix.py locks dialogue groups to scene boundaries. film.js defines the shot list. studio.js contains the 3D models, cameras and movement. For new speech, move the changed role’s cached pair out of audio/ and run python3 build.py --record with ElevenLabs access. This optional step uses account credits. Cached rebuilds require no new voice requests. Use the metrics template only after publication. It contains no observed audience outcomes.
