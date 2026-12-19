#!/usr/bin/env python3
"""Generate 4 EMOTIONAL STORY 9:16 Omni 1.2 Flash scenes on acc4: First Salary Surprise Gold Gift for Mom."""
import json
from pathlib import Path
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_10/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

diya_sheet = str(Path("clients/krishna-jewellers/cast/diya_shah/cast_sheet_pro.png").resolve())
chain_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400194_e847cfae.jpg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v10_s1_secret",
        [diya_sheet],
        'NO TEXT IN THE IMAGE. NO WEDDING OR HUID OR EXCHANGE CONTENT. '
        'Warm sunlit modern home interior. Diya Shah, the exact 28-year-old Gujarati woman from the character turnaround sheet (indigo-blue handblock cotton-silk saree with terracotta border, sleeveless navy blouse, tiny minimal gold bindi), looks excitedly at her phone showing a happy smile, then leans toward camera whispering a happy secret in Gujarati: "આજે મારી પહેલી કમાણી આવી... અને મમ્મી માટે એક ખાસ સરપ્રાઈઝ છે!" '
        'Warm morning sunlight, authentic emotional storytelling, 9:16 vertical.'
    ),
    (
        "v10_s2_showroom_pick",
        [diya_sheet, chain_ref],
        'NO TEXT IN THE IMAGE. '
        'Warm heritage jewellery showroom interior. Diya Shah from the first reference image gently holds up the exact delicate 22K gold beaded mala chain with tassel pendant from the second reference image on a velvet tray, admiring it with a proud nostalgic smile and speaking Gujarati: "મારા પપ્પા કહેતા કે સાણંદમાં સાચું સોનું એટલે ફક્ત કૃષ્ણા જ્વેલર્સ!" '
        'Soft warm showroom lighting, heartfelt commercial feel, 9:16 vertical.'
    ),
    (
        "v10_s3_mom_surprise",
        [diya_sheet, chain_ref],
        'NO TEXT IN THE IMAGE. '
        'Heartwarming living room moment. Diya Shah stands beside her affectionate 55-year-old Gujarati mother (warm smile, pastel cotton saree) and gently places the exact 22K gold beaded tassel chain from the second reference image around her mother neck. Her mother beams with happy emotion and touches the pendant. Diya smiles softly and speaks Gujarati: "મમ્મીના ચહેરાની આ ખુશી સામે દુનિયાની દરેક વસ્તુ ફીકી છે!" '
        'Warm golden indoor lighting, genuine Indian family emotion, 9:16 vertical.'
    ),
    (
        "v10_s4_share_cta",
        [diya_sheet, chain_ref],
        'NO TEXT IN THE IMAGE. '
        'Same warm sunlit living room with her smiling mother softly visible in the background wearing the 22K gold beaded tassel chain. Diya Shah looks warmly into camera with a heartfelt smile and speaks Gujarati: "તમે પણ તમારી પહેલી કમાણીથી મમ્મીને શું આપશો? કમેન્ટમાં લખો!" '
        'Warm golden light, authentic emotional story ending, 9:16 vertical.'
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
print("ALL_V10_STORY_CLIPS_DONE", flush=True)
