#!/usr/bin/env python3
"""Generate 4 7-second 9:16 Omni 1.2 Flash scenes on acc4 with NEW 22K Meenakari Haar & fast snappy Gujarati dialogue."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_11/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

diya_sheet = str(Path("clients/krishna-jewellers/cast/diya_shah/cast_sheet_pro.png").resolve())
haar_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_6d674743.jpg").resolve())
ear_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400182_b5f709b9.jpg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v11_s1_secret",
        [diya_sheet],
        'NO TEXT IN THE IMAGE. '
        'Bright sunlit modern home interior. Diya Shah, the exact 28-year-old Gujarati woman from the character turnaround sheet (indigo-blue handblock cotton-silk saree with terracotta border, sleeveless navy blouse, tiny gold bindi), checks her phone with a bright excited smile and speaks briskly in Gujarati: "આજે પહેલી કમાણી આવી... મમ્મી માટે સરપ્રાઈઝ છે!" '
        'Fast, lively pacing, warm morning sunlight, 9:16 vertical.'
    ),
    (
        "v11_s2_showroom_pick",
        [diya_sheet, haar_ref],
        'NO TEXT IN THE IMAGE. '
        'Warm heritage jewellery showroom. Diya Shah from the first reference image holds up a velvet tray displaying the exact 22K gold red-silk-bead and peacock meenakari pendant haar necklace from the second reference image, smiling proudly and speaking briskly in Gujarati: "સાણંદમાં સાચું સોનું એટલે ફક્ત કૃષ્ણા જ્વેલર્સ!" '
        'Fast natural pacing, warm showroom lighting, 9:16 vertical.'
    ),
    (
        "v11_s3_mom_surprise",
        [diya_sheet, haar_ref, ear_ref],
        'NO TEXT IN THE IMAGE. '
        'Heartwarming living room moment. Diya Shah stands beside her smiling 55-year-old Gujarati mother (warm pastel saree) who is WEARING the exact 22K gold red-bead peacock meenakari haar necklace and the exact long gold filigree earrings from the reference images. Her mother touches the necklace with joyful emotion while Diya hugs her shoulder and speaks clearly and warmly in Gujarati: "મમ્મીની આ ખુશી સામે બધું જ ફીકું છે!" '
        'Complete sentence with natural pause at the end, warm golden indoor light, 9:16 vertical.'
    ),
    (
        "v11_s4_share_cta",
        [diya_sheet, haar_ref],
        'NO TEXT IN THE IMAGE. '
        'Same warm sunlit living room with her smiling mother softly visible in the background wearing the 22K red-bead meenakari haar. Diya Shah looks into camera with lively energy and speaks briskly in Gujarati: "તમે મમ્મીને શું આપશો? કમેન્ટમાં મા લખો!" '
        'Fast, engaging ending, warm golden light, 9:16 vertical.'
    ),
]

results = {}
for name, refs, prompt in scenes:
    clean_out = out_dir / f"{name}_clean.mp4"
    if clean_out.exists() and clean_out.stat().st_size > 100_000:
        print(f"Skipping {name} (already exists)", flush=True)
        results[name] = {"raw": "cached", "clean": str(clean_out)}
        continue
    print(f"Generating {name} (7s) via acc4 studio...", flush=True)
    files = flow_render.generate_clip_via_studio(
        project=project_url,
        prompt=prompt,
        account_id="acc4",
        studio_url="http://127.0.0.1:8790",
        reference_images=refs,
        duration_sec=7,
        max_credits=120,
        timeout_sec=360,
    )
    print(f"{name} raw:", files, flush=True)
    raw = Path(files[0])
    wres = watermark.clean_video(raw, clean_out, timeout=600)
    print(f"{name} clean:", wres, flush=True)
    results[name] = {"raw": str(raw), "clean": str(clean_out)}

(out_dir / "manifest.json").write_text(json.dumps(results, indent=2))
print("ALL_V11_CLIPS_DONE", flush=True)
