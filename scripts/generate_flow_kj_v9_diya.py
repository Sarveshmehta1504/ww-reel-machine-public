#!/usr/bin/env python3
"""Generate 4 NON-WEDDING viral story 9:16 Omni 1.2 Flash scenes on acc4 with brand-new character Diya Shah."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_09/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

diya_ref = str(Path("clients/krishna-jewellers/cast/diya_shah/portrait_ref.jpg").resolve())
daily_chain_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400194_e847cfae.jpg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v9_s1_hook_story",
        [diya_ref, daily_chain_ref],
        'NO TEXT IN THE IMAGE. NO WEDDING OR BRIDAL ELEMENTS. '
        'Authentic creator-style vertical video in a bright modern sunlit office/cafe workspace. '
        'Diya Shah, the exact 28-year-old modern Gujarati woman from the first reference image (indigo-blue handblock cotton-silk saree with terracotta border, sleeveless navy blouse, tiny minimal gold bindi, small gold studs), is WEARING the exact delicate 22K gold beaded mala chain with tassel pendant from the second reference image around her neck. '
        'She leans toward camera with an expressive, helpful friend-to-friend look, holding up 3 fingers and speaking Gujarati: "જૂનું સોનું બદલાવતા પહેલાં આ ત્રણ સવાલ જરૂર પૂછજો!" '
        'Natural daylight, authentic Instagram creator aesthetic, 9:16 vertical.'
    ),
    (
        "v9_s2_purity_check",
        [diya_ref, daily_chain_ref],
        'NO TEXT IN THE IMAGE. NO WEDDING OR BRIDAL ELEMENTS. '
        'Waist-up vertical video inside a bright, transparent modern jewellery showroom counter with a digital gold weighing scale and karatmeter machine softly visible in the background. '
        'The exact same 28-year-old Gujarati woman Diya Shah in her indigo-blue handblock cotton-silk saree wearing the exact delicate 22K gold beaded chain with tassel pendant points toward the counter scale and speaks clearly in Gujarati: "પહેલું - કેરેટમીટર પર પ્યોરિટી ટેસ્ટ અને પૂરા સો ટકા એક્સચેન્જ વેલ્યુ!" '
        'Clean natural showroom lighting, trustworthy editorial tone, 9:16 vertical.'
    ),
    (
        "v9_s3_daily_wear",
        [diya_ref, daily_chain_ref],
        'NO TEXT IN THE IMAGE. NO WEDDING OR BRIDAL ELEMENTS. '
        'Waist-up vertical video in warm golden outdoor/balcony daylight. '
        'Diya Shah in her indigo-blue handblock cotton-silk saree gently touches the delicate 22K gold beaded tassel chain on her collarbone and turns slightly in 3/4 profile so the gold beads catch the sunlight, smiling naturally and speaking Gujarati: "બીજું - સિક્સ ડિજિટ HUID હોલમાર્ક અને ઓછા મેકિંગ ચાર્જમાં ડેઈલી વેર ડિઝાઇન!" '
        'Soft warm daylight, effortless everyday luxury vibe, 9:16 vertical.'
    ),
    (
        "v9_s4_save_share_cta",
        [diya_ref, daily_chain_ref],
        'NO TEXT IN THE IMAGE. NO WEDDING OR BRIDAL ELEMENTS. '
        'Waist-up vertical video in bright natural indoor light. '
        'Diya Shah in her indigo-blue handblock cotton-silk saree wearing the exact 22K gold beaded tassel chain smiles warmly at camera and makes a friendly "save this" / welcoming gesture, speaking Gujarati: "આ રીલ સેવ કરી લો અને સાણંદના કૃષ્ણા જ્વેલર્સની મુલાકાત લો!" '
        'Crisp natural lighting, authentic Instagram creator energy, 9:16 vertical.'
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
print("ALL_V9_DIYA_CLIPS_DONE", flush=True)
