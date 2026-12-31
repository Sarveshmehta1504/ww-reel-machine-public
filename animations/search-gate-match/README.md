# Web Wizard • Reference timing edit

The three finished MP4s are in out/. The poster frames are unbranded. Each film has the supplied white Web Wizard™ wordmark on black at the very end. No corner badge is drawn over the story. Open viewer.html in the release folder to switch between films.

## Direction

| Instagram reference | Cut | First logo frame at 30 fps |
|---|---|---|
| [Google ko chitthi](https://www.instagram.com/p/DhkAMzjj4MC/) | 74.400 s • 1080 × 1920 | 2190 |
| [Website ka chowkidar](https://www.instagram.com/p/Dhkk58QoUu5/) | 122.733 s • 1080 × 1920 | 3618 |
| [Ek last change](https://www.instagram.com/p/Dhj7XX0u6_0/) | 40.867 s • 1920 × 1080 | 1154 |

Each film matches the reference player duration to the nearest 30 fps frame. Camera and staging choices follow ten sampled moments per post. The dialogue, people, models, sets and music are original or separately sourced. The edits are interpretations of the references. No reference footage, sound or screenshots appear in the films or ZIPs. The local comparison page uses the earlier research sheet separately.

In the first two episodes, a furniture maker sees his own green sofa at a rival shop. A site inspection leads to a blocked product path, a guard and a crawler. The fictional Search Console demonstration simplifies the interface. Unblocking crawling does not guarantee indexing or a particular rank.

The third film cuts from a phone call through a hunt for the final file, a floating office desk, an overnight shift and a last-minute client request. Its five Google Flow takes are 720p at 24 fps. The conform and final encode deliver 1080p at 30 fps. The dialogue plays over reaction shots. Mouth movements in the Flow performances are approximate.

## Production and rebuild

Place the source in animations/search-gate-match inside Reel Machine on this Mac. Node, Chrome, FFmpeg with VideoToolbox, FFprobe and Python with NumPy, SciPy, Pillow, OpenCV, requests and the repository modules are required.

    npm ci --prefer-offline --no-audit --no-fund
    python3 build.py
    node test-viewer.mjs
    python3 archive.py
    python3 archive.py source

The R12 models, lights, cameras and expression rigs live in studio.js. film.js controls cut points, the word highlighting, display graphics and the brand exit. story.txt has the Hindi lines and Romanized text. The voices are stock ElevenLabs v3 performances. Bill and Liam have two recording groups each, labelled A/F and B/G. The agency conversation retains Brian and Charlie. The two 3D mixes use timed performances, compact pauses and pitch separation between speakers. Character alignments estimate the highlight times for Romanized words. The local House Lights cues are original instrumentals. No new speech requests are made by default.

The source ZIP includes the cleaned, picture-only Flow timeline and the locked third dialogue mix. On this workstation, the original five takes are also kept separately for recutting. With those files present, the build reassembles the shots and runs the project's R7 visible watermark cleanup before final encoding. The setup is specific to this set of 1280 × 720 renders. The software checks the native frame count, compares the five takes with the export and measures the visible corner mark in both orientations. The phone continuity flip comes after cleanup. When rebuilding from the ZIP alone, the cleaned picture is ready to use. No Google login, source references or new generation credits are needed for this edit.

After publication, add measured outcomes to a copy of metrics-template.json. No audience results are assumed.
