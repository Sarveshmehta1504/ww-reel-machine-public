# The Cake Case

Three original 30-second Web Wizard stories in Hindi with Roman Hinglish captions. Bunty and his bakery are fictional. The app and search screens illustrate the story. No messages or orders are sent. This is a local production, with no publishing steps.

The first two episodes share a baker, his daughter and the same cake counter. The last episode uses generated still photography with kinetic titles, an animated telephone waveform and order cards. All three use voice-over. The third is a vertical adaptation of the service montage idea. It does not simulate live speech. Source observations and route scores are under decisions. No creator footage, scripts or audio are included.

## Build on this Mac

Use Python 3 with the project's NumPy, SciPy, OpenCV, Pillow, onnxruntime and kokoro_onnx. The project needs clang++ with C++20, FFmpeg, FFprobe, macOS supplemental Arial fonts and assets/tm_logo.png. Existing Hindi Kokoro model and voices are under ~/.cache/portrait-voice. Reuse the existing WAV takes to skip synthesis. Music beds are original local Web Wizard scores from Samosa and House Lights.

From this folder, in order:

    python3 plan.py
    python3 bake.py
    python3 voice.py
    python3 finish.py 1 2 3 --proof
    python3 finish.py 1 2 3

Run voice.py with one or more take numbers such as 2-3 to regenerate edited lines. Episode numbers start at 1, take indices at 0. For separate passes run finish.py with --picture and then --mux. The cache is disposable. The video export is H.264 with AAC audio. Inspect the shot sheets and QC reports after rendering.

## Learning from actual posts

From the root, run python3 reel.py learn-perf --client web-wizard --file posts.json with the complete current client snapshot. Each row in the JSON array should give post_id, status (published), age_hours, views, dms, saves, shares, format and route_id. Use a consistent observation window across posts and an explicit zero for measured zero events. Missing metrics do not count as zero. Use dialogue_comedy / R15 for the first two and product_showcase / R16 for the third. No observations have been fabricated for these films.

The director uses the last published record per ID, at least 48 hours old. Scores stay neutral until two routes each have three valid posts in the same format. It compares medians of DMs per view for leads, saves plus shares per view for authority, and views for reach. Scores are shrunk toward neutral for small samples. The effect is bounded by the existing performance weight. Reference tags cake-case-3d and cake-case-studio enable these specific episodes for the director. They do not replace ordinary daily production.

Technical references for the fictional diagnosis:
https://developers.google.com/search/docs/crawling-indexing/block-indexing
https://support.google.com/webmasters/answer/9012289?hl=en
