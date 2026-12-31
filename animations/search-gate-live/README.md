# Web Wizard • The missing sofa & Ek last change

Open viewer.html in the delivery folder to play the three films. Each MP4 has a companion SRT, cover, scene sheet and technical report in out/. Posts.txt has suggested copy. Nothing has been posted.

## What changed

1. [Google ko chitthi](https://www.instagram.com/p/DhkAMzjj4MC/) runs 48.6 seconds. A furniture maker sees his sofa in a rival's search results. His son points him to an unexpected guard. A complaint pad, hand raise, green sofa insert, rival showroom, laptop reactions and silhouette carry the story.
2. [Website ka chowkidar](https://www.instagram.com/p/Dhkk58QoUu5/) runs 67.2 seconds. The gate and crawler lead to a live URL inspection, the blocked products path, the difference between crawling, indexing and ranking, a targeted fix and a retest. This is a fictional example. A blocked crawl alone cannot establish why a URL is absent from search.
3. [Ek last change](https://www.instagram.com/p/Dhj7XX0u6_0/) runs 40.87 seconds. A client asks which of 46 versions is final, then wants the site on the cloud. Five Google Flow takes animate the call, the file hunt, the cloud reveal, an overnight shift and the last change. The work is performed as visual comedy under a phone conversation. There is no phoneme-level dubbing of the live-action face.

The linked Instagram players guided staging and cut order through ten sampled moments per reel. All dialogue, characters, footage and music are separate from those references. The first two films use the actual performances to set the duration. The earlier reference lengths remain in decision metadata for comparison.

## Production

The R12 scenes are rendered at 1080 × 1920 in Three.js. Bill and Liam are the two stock ElevenLabs v3 voices. The system trims dead air, gives each role a different pitch, cuts on recorded lines and uses voice energy to animate mouths. Romanized captions use character alignment with interpolation when token counts differ. The two finished conversations average about 194 and 190 words per minute, measured from the written captions.

The R7 widescreen edit uses Google Flow Omni 1.2 Flash at 1280 × 720, 24 fps. The 1920 × 1080 master is scaled to HD and conformed to 30 fps. The local directions and original character sheet are included. The first shot is matched across a hand change. The edit discards Flow audio and keeps the existing ElevenLabs Brian and Charlie performances. All three films use local original House Lights instrumentals. The white Web Wizard logo is the supplied PNG, including the trademark. The source also includes the alternate black and JPG originals.

## Rebuild in Reel Machine on this Mac

Extract the source into animations/search-gate-live under the project root. The source package contains the takes and alignment files. No credentials or installed dependencies are included. The Mac build uses Node, Chrome, FFmpeg with VideoToolbox and libx264, FFprobe, Python, the reelmachine package, NumPy, SciPy, OpenCV, Pillow and requests.

    npm ci --prefer-offline --no-audit --no-fund
    python3 build.py
    node test-viewer.mjs
    python3 archive.py
    python3 archive.py source

The default build uses local media and makes no paid voice or Flow requests. story.txt contains Hindi and Romanized lines. For a changed portrait voice part, move that role's cached MP3 and alignment JSON out of audio/ and use build.py --record with ElevenLabs access. This spends credits. The third mix and timing are locked to the supplied dialogue master. flow/edit.py contains the source and output frame boundaries. flow/direction.json records the action prompts and image indices in office.png, counted from zero left to right. Generating replacement footage is separate from the offline build.

plan.py checks the local route catalog, limits the third episode to the downloaded Flow footage and uses the delivered durations in metrics-template.json. Add actual audience results after publication. Technical checks do not predict reach.
