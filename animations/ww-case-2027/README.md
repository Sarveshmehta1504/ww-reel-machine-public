# Case Closed • Web Wizard 2027

Original fictional 31-second Hindi comedy for a 9:16 reel. The ₹50,000 order and phone demonstration are story props. The Traffsite post DhnGWaKAvAV informed the visual rhythm. The R12 cast, procedural score and fireworks are adapted from the Web Wizard studio project web-wizard-new-year-2027-ad. Logo source is clients/web-wizard/brand/tm_logo.png.

Use the MP4 and JPG cover for delivery. Caption.txt is optional Instagram copy. Dialogue.srt includes the spoken greeting and is for editing or accessibility. The reel already shows short Hinglish captions and a greeting card.

## Local rebuild

Use Node and Chrome with WebGL, FFmpeg and Python with NumPy, SciPy and OpenCV. In a standalone copy without node_modules run npm ci. The timed Hindi takes are in dialogue. To change them, edit takes.py and run python3 takes.py with kokoro_onnx and the existing local portrait-voice models installed. Then run the following from this folder.

    python3 sound.py
    node render.mjs
    python3 check.py

The render uses a 720-wide WebGL canvas scaled to 1080 × 1920 during encoding. WIDTH=1080 node render.mjs renders at native delivery resolution. Logo correlation uses the official alpha mask and allows for the top-to-hero placement change.
