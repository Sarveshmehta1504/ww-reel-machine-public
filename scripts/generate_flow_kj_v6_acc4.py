#!/usr/bin/env python3
"""Generate 4 brand-new zoomed-out 9:16 Omni 1.2 Flash scenes on acc4 for Niyati Desai."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_06/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

niyati_ref = str(Path("clients/krishna-jewellers/cast/niyati_desai/portrait_ref.jpg").resolve())
mangal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400192_18d1a25f.jpg").resolve())
bridal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg").resolve())
curb_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/WhatsApp Image 2026-10-22 at 11.50.30 PM (5).jpeg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v6_s1_niyati_mangalsutra",
        [niyati_ref, mangal_ref],
        'NO TEXT IN THE IMAGE. '
        'Waist-up medium-wide shot with generous headroom and rich heritage showroom depth behind her (NOT a tight close-up). '
        'Niyati Desai, the exact 24-year-old Gujarati woman from the first reference image, wears her deep royal maroon Banarasi silk saree with antique gold zari border, white mogra flowers in half-pinned hair, tiny maroon-gold bindi, and is WEARING the exact 22K gold bridal mangalsutra (3-line black beads with ornate gold meenakari fan pendant and pearl drops) from the second reference image, plus gold jhumka earrings and stacked gold bangles. '
        'She gently touches the mangalsutra pendant near her chest and speaks warmly in Gujarati to camera: "દુલ્હન માટે આ એક મંગળસૂત્ર જોયા પછી બીજું કંઈ ગમશે જ નહીં!" '
        'Warm luxury showroom lighting, crisp gold sparkle, 9:16 vertical.'
    ),
    (
        "v6_s2_niyati_emerald",
        [niyati_ref, bridal_ref],
        'NO TEXT IN THE IMAGE. '
        'Waist-up medium-wide cinematic bridal shot with generous headroom and warm heritage courtyard depth (NOT a tight close-up). '
        'The exact same 24-year-old Gujarati woman Niyati Desai in her deep royal maroon Banarasi silk saree and mogra flowers is standing amid warm glowing brass diyas and soft pink lotus garlands. '
        'She is WEARING the exact antique gold bridal necklace with emerald-green beads and matching chandbali drop earrings from the second reference image, plus gold bangles. '
        'She smiles radiantly and speaks Gujarati to camera: "૨૨ કેરેટ શુદ્ધ સોનું અને હાથની ઝીણી કારીગરીનો અસલી જાદુ!" '
        'Warm golden-hour editorial lighting, realistic skin and silk texture, 9:16 vertical.'
    ),
    (
        "v6_s3_groom_curb",
        [curb_ref],
        'NO TEXT IN THE IMAGE. '
        'Waist-up medium-wide shot with generous headroom inside a warm heritage Indian jewellery showroom (NOT a tight close-up). '
        'A handsome 27-year-old Gujarati groom in a crisp ivory-white linen kurta is WEARING the exact heavy 22K gold curb link chain from the reference image resting cleanly over his kurta collar, with a gold ring on his hand. '
        'He smiles confidently and speaks Gujarati to camera: "અને વરરાજા માટે ૨૨ કેરેટ રોયલ ગોલ્ડ ચેઈન કલેક્શન!" '
        'Clean natural indoor lighting, luxury Indian jeweller commercial, 9:16 vertical.'
    ),
    (
        "v6_s4_niyati_invite",
        [niyati_ref, mangal_ref],
        'NO TEXT IN THE IMAGE. NO DIALOGUE, mouth gently closed in a warm welcoming smile. '
        'Waist-up medium-wide shot with generous headroom inside the warm Krishna Jewellers showroom. '
        'The exact same Gujarati woman Niyati Desai in deep royal maroon Banarasi silk saree, WEARING the exact 22K gold bridal mangalsutra, gold jhumkas, and gold bangles from the second reference image, offers a graceful welcoming namaste gesture with a radiant smile. '
        'Warm showroom chandeliers in soft bokeh behind her, 9:16 vertical.'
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
        timeout_sec=360,
    )
    print(f"{name} raw:", files, flush=True)
    raw = Path(files[0])
    wres = watermark.clean_video(raw, clean_out, timeout=600)
    print(f"{name} clean:", wres, flush=True)
    results[name] = {"raw": str(raw), "clean": str(clean_out)}

(out_dir / "manifest.json").write_text(json.dumps(results, indent=2))
print("ALL_V6_ACC4_CLIPS_DONE", flush=True)
