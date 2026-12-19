#!/usr/bin/env python3
"""Generate 3 ZERO-DIALOGUE luxury editorial 9:16 Omni 1.2 Flash scenes on acc4."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_05/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

kavya_ref = str(Path("clients/krishna-jewellers/cast/kavya_mehta/portrait_clean.png").resolve())
haram_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400174_295275ad.jpg").resolve())
bridal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg").resolve())
chain_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400189_e8890991.jpg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v5_s1_bridal_lotus",
        [kavya_ref, haram_ref],
        'NO TEXT IN THE IMAGE. NO DIALOGUE, NO SPEAKING, mouth gently closed in a serene graceful smile. '
        'Waist-up medium-wide cinematic shot with generous headroom and rich heritage showroom depth behind her. '
        'Kavya Mehta, the exact 26-year-old Gujarati woman from the first reference image, wears a deep emerald-teal Banarasi silk saree with gold zari border, jasmine gajra, tiny maroon bindi, and is WEARING the exact 22K gold coin haram necklace, matching ruby-emerald jhumka earrings, and stacked gold bangles from the second reference image. '
        'Surrounded by warm glowing brass diyas and soft pink lotus floral bokeh in a sandstone-and-teak heritage showroom, she slowly turns toward camera and delicately touches the gold coin pendant near her collarbone as warm golden light glints off the gold. '
        'Silent luxury fashion commercial, smooth slow camera push-in, 9:16 vertical.'
    ),
    (
        "v5_s2_emerald_glam",
        [kavya_ref, bridal_ref],
        'NO TEXT IN THE IMAGE. NO DIALOGUE, NO SPEAKING, mouth gently closed in a poised royal smile. '
        'Waist-up medium-wide editorial bridal shot with generous headroom and warm temple-courtyard depth. '
        'The exact same 26-year-old Gujarati woman Kavya Mehta in deep emerald-teal Banarasi silk saree and jasmine gajra is WEARING the exact antique gold bridal necklace with emerald-green beads, matching chandbali earrings, and gold bangles from the second reference image. '
        'She gracefully tilts her head and raises her bangle-adorned hand softly near her shoulder as warm candlelight illuminates the emerald beads and antique gold craftsmanship. '
        'Silent luxury Indian jewellery commercial, warm golden-hour lighting, 9:16 vertical.'
    ),
    (
        "v5_s3_groom_luxury",
        [chain_ref],
        'NO TEXT IN THE IMAGE. NO DIALOGUE, NO SPEAKING, confident relaxed smile with mouth closed. '
        'Waist-up medium-wide luxury editorial shot with generous headroom inside a warm heritage Indian jewellery showroom. '
        'A handsome 27-year-old Gujarati groom in a crisp ivory-white linen kurta is WEARING the exact heavy 22K heritage gold chain from the reference image resting cleanly over his kurta collar, with a gold ring on his hand. '
        'He slowly adjusts his collar and turns slightly as warm showroom spotlights catch the gleaming 22K gold links. '
        'Silent luxury menswear jewellery editorial, smooth cinematic motion, 9:16 vertical.'
    ),
]

results = {}
for name, refs, prompt in scenes:
    clean_out = out_dir / f"{name}_clean.mp4"
    if clean_out.exists() and clean_out.stat().st_size > 100_000:
        print(f"Skipping {name} (already exists)", flush=True)
        results[name] = {"raw": "cached", "clean": str(clean_out)}
        continue
    print(f"Generating {name} via acc4 studio...", flush=True)
    files = flow_render.generate_clip_via_studio(
        project=project_url,
        prompt=prompt,
        account_id="acc4",
        studio_url="http://127.0.0.1:8790",
        reference_images=refs,
        duration_sec=5,
        max_credits=100,
        timeout_sec=240,
    )
    print(f"{name} raw:", files, flush=True)
    raw = Path(files[0])
    wres = watermark.clean_video(raw, clean_out, timeout=600)
    print(f"{name} clean:", wres, flush=True)
    results[name] = {"raw": str(raw), "clean": str(clean_out)}

(out_dir / "manifest.json").write_text(json.dumps(results, indent=2))
print("ALL_V5_ACC4_CLIPS_DONE", flush=True)
