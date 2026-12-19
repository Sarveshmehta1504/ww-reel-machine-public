#!/usr/bin/env python3
"""Generate 4 zoomed-out waist-up 9:16 Omni 1.2 Flash scenes for Krishna Jewellers."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_03/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

kavya_ref = str(Path("clients/krishna-jewellers/cast/kavya_mehta/portrait_clean.png").resolve())
haram_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400174_295275ad.jpg").resolve())
bridal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg").resolve())
chain_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400189_e8890991.jpg").resolve())

project_url = "https://flow.google.com/project/51dfbdac-debd-4097-92d8-ee483a7e0bb3?hl=en"

scenes = [
    (
        "v3_s1_kavya_haram",
        [kavya_ref, haram_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Waist-up medium-wide shot with generous headroom and breathing space around the subject (do NOT zoom in close to the face). '
        'Kavya Mehta, the exact 26-year-old Gujarati woman from the first reference image, stands gracefully in a grand heritage Indian jewellery showroom with carved wooden arches, warm brass chandeliers, and blurred glass display counters behind her. '
        'She wears the deep emerald-teal Banarasi silk saree with gold zari border, jasmine gajra, tiny maroon bindi, and is WEARING the exact 22K gold coin haram necklace, matching ruby-emerald jhumka earrings, and stacked gold bangles from the second reference image. '
        'She gently rests one hand near the coin haram and speaks warmly in Gujarati: "લગ્નની ખરીદીમાં આ એક ભૂલ ક્યારેય ન કરતા!" '
        'Warm luxury Indian jewellery commercial lighting, natural depth of field, 9:16 vertical.'
    ),
    (
        "v3_s2_kavya_bridal",
        [kavya_ref, bridal_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Waist-up medium-wide cinematic bridal shot with generous headroom and rich background space (NOT a tight close-up). '
        'The exact same 26-year-old Gujarati woman Kavya Mehta in her deep emerald-teal Banarasi silk saree and jasmine gajra stands inside a warm heritage sandstone courtyard lit by glowing brass diyas and soft pink lotus floral decor in the background. '
        'She is WEARING the exact antique gold bridal necklace with emerald-green beads, matching chandbali earrings, and gold bangles from the second reference image. '
        'She turns gracefully toward camera, smiles, and speaks Gujarati: "અસલી ૨૨ કેરેટ હોલમાર્ક અને એમેરાલ્ડની ચમક અલગ જ હોય!" '
        'Warm golden-hour editorial lighting, crisp metallic gold highlights, 9:16 vertical.'
    ),
    (
        "v3_s3_groom_chain",
        [chain_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Waist-up medium-wide shot with generous headroom and showroom depth behind him (NOT a tight close-up). '
        'A handsome 27-year-old Gujarati groom in a crisp ivory-white linen kurta stands inside a warm luxury Indian jewellery showroom with illuminated display cases and warm wood paneling in the background. '
        'Around his neck he is WEARING the exact heavy 22K heritage gold chain from the reference image, clearly visible over his kurta collar, with a gold ring on his hand. '
        'He smiles confidently and speaks Gujarati: "વરરાજા માટે ભવ્ય ૨૨ કેરેટ હેવી ગોલ્ડ ચેઈન કલેક્શન!" '
        'Natural warm showroom lighting, realistic fabric and skin texture, 9:16 vertical.'
    ),
    (
        "v3_s4_kavya_closing",
        [kavya_ref, haram_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Waist-up medium-wide shot with generous headroom inside the warm Krishna Jewellers heritage showroom. '
        'The exact same Gujarati woman Kavya Mehta in deep emerald-teal Banarasi silk saree, WEARING the exact 22K gold coin haram necklace, matching jhumka earrings, and gold bangles from the second reference image, offers a warm welcoming namaste gesture with a gentle smile and speaks Gujarati: "સાણંદના મોચી બજારમાં ૧૯૯૮ થી પરિવારોનો એક જ અતૂટ વિશ્વાસ." '
        'Soft warm practical lighting, rich background depth, 9:16 vertical.'
    ),
]

results = {}
for name, refs, prompt in scenes:
    clean_out = out_dir / f"{name}_clean.mp4"
    if clean_out.exists() and clean_out.stat().st_size > 100_000:
        print(f"Skipping {name} (already exists)", flush=True)
        results[name] = {"raw": "cached", "clean": str(clean_out)}
        continue
    print(f"Generating {name} via acc2 studio...", flush=True)
    files = flow_render.generate_clip_via_studio(
        project=project_url,
        prompt=prompt,
        account_id="acc2",
        studio_url="http://127.0.0.1:8788",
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
print("ALL_V3_FLOW_CLIPS_DONE", flush=True)
