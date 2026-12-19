#!/usr/bin/env python3
"""Generate 4 bespoke 9:16 Omni 1.2 Flash scenes for Krishna Jewellers via Google Flow."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_02/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

kavya_ref = str(Path("clients/krishna-jewellers/cast/kavya_mehta/portrait_clean.png").resolve())
haram_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400174_295275ad.jpg").resolve())
bridal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg").resolve())
chain_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400189_e8890991.jpg").resolve())

project_url = "https://flow.google.com/project/51dfbdac-debd-4097-92d8-ee483a7e0bb3?hl=en"

scenes = [
    (
        "s1_kavya_haram",
        [kavya_ref, haram_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Close-up to medium-close-up of Kavya Mehta, the exact 26-year-old Gujarati woman from the first reference image, wearing a deep emerald-teal Banarasi silk saree with gold zari border, jasmine gajra in low bun, tiny maroon bindi. '
        'Around her neck and ears she is WEARING the exact 22K gold coin haram necklace and matching ruby-emerald gold jhumka earrings from the second reference image, plus gold bangles on her wrist. '
        'She gently touches the gold coin pendant near her collarbone in warm golden showroom lighting, looking into camera and speaking Gujarati: "લગ્નની ખરીદીમાં આ એક ભૂલ ક્યારેય ન કરતા!" '
        'Realistic skin texture, warm tungsten chandelier bokeh, luxury Indian jewellery commercial, 9:16 vertical.'
    ),
    (
        "s2_kavya_emerald_bridal",
        [kavya_ref, bridal_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Cinematic bridal portrait of the exact same 26-year-old Gujarati woman Kavya Mehta in deep emerald-teal Banarasi silk saree with gold zari border and jasmine gajra. '
        'She is WEARING the exact antique gold bridal necklace with emerald-green beads and matching chandbali drop earrings from the second reference image, with stacked gold bangles. '
        'Warm golden diya and soft lotus-petal bokeh glow behind her in a heritage showroom. She smiles gracefully and speaks Gujarati: "અસલી ૨૨ કેરેટ હોલમાર્ક અને એમેરાલ્ડની ચમક અલગ જ હોય!" '
        'Natural warm key light, crisp gold metallic specular highlights, realistic photography, 9:16 vertical.'
    ),
    (
        "s3_groom_chain",
        [chain_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Medium close-up of a handsome 27-year-old Gujarati groom in a crisp ivory-white linen kurta inside a warm heritage Indian jewellery showroom with soft glass display cases behind him. '
        'Around his neck he is WEARING the exact heavy 22K heritage gold chain from the reference image, resting clearly over his open kurta collar, with a gold ring on his hand as he adjusts his collar. '
        'He smiles confidently toward camera and speaks Gujarati: "વરરાજા માટે ભવ્ય ૨૨ કેરેટ હેવી ગોલ્ડ ચેઈન કલેક્શન!" '
        'Clean natural indoor daylight, realistic skin and fabric texture, luxury Indian jeweller commercial, 9:16 vertical.'
    ),
    (
        "s4_kavya_trust",
        [kavya_ref, haram_ref],
        'NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks. '
        'Warm medium shot of the exact same Gujarati woman Kavya Mehta in deep emerald-teal Banarasi silk saree, WEARING the exact 22K gold coin haram necklace and matching jhumka earrings from the second reference image, standing inside Krishna Jewellers heritage showroom. '
        'She smiles warmly with a welcoming namaste gesture and speaks Gujarati: "સાણંદના મોચી બજારમાં ૧૯૯૮ થી પરિવારોનો એક જ અતૂટ વિશ્વાસ." '
        'Soft golden-hour practical lighting, authentic luxury Indian jewellery commercial, 9:16 vertical.'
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
    wres = watermark.clean_media(raw, clean_out, mode="auto")
    print(f"{name} clean:", wres, flush=True)
    results[name] = {"raw": str(raw), "clean": str(clean_out)}

(out_dir / "manifest.json").write_text(json.dumps(results, indent=2))
print("ALL_FLOW_CLIPS_DONE", flush=True)
