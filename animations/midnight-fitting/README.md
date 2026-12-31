# Web Wizard • After closing

Open [the local screening room](viewer.html) or select an MP4 from the out folder. The two vertical shorts form a single story. The third stands alone.

| Film | Source post | Edit | Story decision |
|---|---|---|---|
| Chai aur sherwani | [Post one](https://www.instagram.com/p/DhkAMzjj4MC/) | 74.40 s, portrait | A groom’s chest measurement on a tea bill turns a business problem into a mystery. The last two digits set up the next episode. |
| Button ke peeche | [Post two](https://www.instagram.com/p/Dhkk58QoUu5/) | 122.73 s, portrait | The tea stall gets a wedding party. An envelope takes the viewer inside a link. A real test message in the fictional story settles the argument. |
| Thoda aur bada | [Post three](https://www.instagram.com/p/Dhj7XX0u6_0/) | 40.87 s, landscape | An oversized logo blocks the door. The final request for something bigger means a table for six. |

Ten browser frames per reference informed the observations in decisions/. Private retention analytics were unavailable. These are original fictional scenes. No source recording, script, music or creator voice appears in the films. The third post was live action. Its adaptation uses generated photographs, animated typography and a working visual demonstration of the fictional booking interface. No personal phone numbers, real bookings or messages are used.

## Web Wizard logo

The films use the supplied transparent white logo with its original lettering, symbol and ™. The dark backing keeps the mark readable over changing shots. In the café film the oversized yellow W belongs to the fictional Westend Café. The closing card identifies Web Wizard with the complete official mark. All three source logo files are preserved under brand/. The white artwork is framed in branding.js by excluding only the square canvas’s empty margins.

## Rebuild in the Reel Machine workspace

Use this folder under animations/midnight-fitting. The project includes the cast audio, timing, original scores from the local House Lights project, original generated café artwork and typography licenses. It needs Python 3 with NumPy, SciPy, Pillow, OpenCV and requests, Node, Chrome with WebGL, FFmpeg and FFprobe. The Web Wizard workspace provides the route and quality modules.

    npm ci --prefer-offline --no-audit --no-fund
    python3 build.py --proof
    python3 build.py
    node test-viewer.mjs

The first two films render the stage at 720 × 1280, then upscale with Lanczos to 1080 × 1920. Film three composites at 1920 × 1080. Both routes target 30 fps, H.264, AAC stereo. The illustrations of the booking flow use masked examples. The first two films have 3D puppets, timed mouth motion from the audio envelope, three sets, phone inserts, and a mail sorter. The ad uses a photographic contact sheet and code-drawn interfaces. Stock voices from ElevenLabs v3 play each role. Captions are spoken-line translations in Romanized Hindi. In-frame highlighting estimates word positions within each timed line.

To change dialogue, edit story.txt. Each line names the actor and camera cue, followed by Hindi and Romanized captions. Preserve scene keys unless editing film.js and studio.js. Move the affected actor’s old JSON and MP3 outside audio/ before requesting a new take. Only the optional build.py --record path uses ElevenLabs credits. The key belongs in the workspace .env. A mismatch between a script and cached speech stops the build.

## Using the decisions and learning loop

plan.py checks the catalog and expects compatible aspect, medium, format and ElevenLabs support. The project tag scopes both production routes to this series. A new project may register its own reference_profile in config/routes.json. The director reports rejected routes and stops when no verified match is available. Example from the repository root:

    python3 reel.py decide --concept "Shop dialogue comedy" --goal views --client web-wizard --ref-tag midnight-fitting --reference animations/midnight-fitting/decisions/1/reference.json --out runs/ww-trio/decision-check

For each published episode record post_id, status published, age_hours, views and available outcome counts. Keep all posts in the client snapshot together. The last row for a post takes precedence. The learning command replaces the client summary. Do not feed it the empty template. Keep missing metrics null. Starts, held_3s and completions must be counts using the same audience definition. Record these only if measured. A reach count and a replay-inclusive play count are different measures.

    python3 reel.py learn-perf --client web-wizard --file path/to/complete-snapshot.json

At least two opening types need three published examples each, at least 48 hours old, in the same format and length band. Bands split at 30, 60 and 90 seconds. Next-test suggestions prioritize median completion with three-second hold as a tiebreaker. Tied results remain neutral. This is descriptive evidence, not a forecast of virality. For the shop opener test a direct accusation against opening on the tea bill. For the tutorial compare the wedding party gag with the wrong inbox. For the café compare the phone request with the blocked door. Change one variable per comparison.
