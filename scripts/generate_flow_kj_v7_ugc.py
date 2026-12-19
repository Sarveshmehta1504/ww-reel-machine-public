#!/usr/bin/env python3
"""Generate 4 UGC Wedding-Find 9:16 Omni 1.2 Flash scenes on acc4 (referencing cast_sheet_pro.png, zero static slides)."""
import json
from pathlib import Path
from PIL import Image
from reelmachine import flow_render, watermark

out_dir = Path("runs/krishna_viral_07/flow_clips")
out_dir.mkdir(parents=True, exist_ok=True)

# Create fast 1280px JPEG of the multi-angle character sheet so every scene locks face + angles + saree
sheet_png = Path("clients/krishna-jewellers/cast/niyati_desai/cast_sheet_pro.png")
sheet_jpg = Path("clients/krishna-jewellers/cast/niyati_desai/cast_sheet_ref.jpg")
im = Image.open(sheet_png).convert("RGB")
im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
im.save(sheet_jpg, quality=90)

niyati_sheet = str(sheet_jpg.resolve())
mangal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400192_18d1a25f.jpg").resolve())
bridal_ref = str(Path("assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg").resolve())

project_url = "https://flow.google.com/project/1779b921-bcf9-4b8c-9703-2c27860ec5c5?hl=en"

scenes = [
    (
        "v7_s1_hold_reveal",
        [niyati_sheet, mangal_ref],
        'NO TEXT IN THE IMAGE. '
        'Cozy, authentic handheld UGC vertical video in a warm sunlit Indian dressing room with a soft blurred vanity mirror, warm fairy lights, and wardrobe behind her. '
        'Niyati Desai, the exact 24-year-old Gujarati woman from the character turnaround sheet (deep royal maroon Banarasi silk saree with gold zari border, white mogra flowers, maroon-gold bindi), is seated/standing waist-up holding up the exact 22K gold bridal mangalsutra (black-bead strands with ornate gold meenakari fan pendant) in her hand toward the camera to show it off excitedly. '
        'She smiles brightly and speaks naturally in Gujarati: "લગ્ન સીઝન માટે સાણંદની બેસ્ટ ફાઇન્ડ મળી ગઈ છે!" '
        'Soft warm indoor natural vanity lighting, authentic Instagram creator UGC aesthetic, 9:16 vertical.'
    ),
    (
        "v7_s2_mirror_tryon",
        [niyati_sheet, mangal_ref],
        'NO TEXT IN THE IMAGE. '
        'Cozy authentic UGC vertical video in the same warm sunlit Indian dressing room. '
        'The exact same 24-year-old Gujarati woman Niyati Desai in her deep royal maroon Banarasi silk saree is now WEARING the exact 22K gold bridal mangalsutra around her neck, matching gold jhumkas, and gold bangles. '
        'She turns gracefully into a 3/4 side-profile toward a warm vanity mirror, gently adjusting the mangalsutra clasp/pendant with her fingers and admiring how it drapes, then glances back at camera speaking Gujarati: "જુઓ તો ખરા, આ ૨૨ કેરેટ મીનાકારીનો લુક કેટલો રોયલ લાગે છે!" '
        'Natural warm indoor vanity lighting, smooth organic movement, 9:16 vertical.'
    ),
    (
        "v7_s3_bridal_switch",
        [niyati_sheet, bridal_ref],
        'NO TEXT IN THE IMAGE. '
        'Same warm sunlit Indian dressing room UGC aesthetic. '
        'Quick energetic cut: Niyati Desai in her deep royal maroon Banarasi silk saree is now WEARING the exact antique gold bridal necklace with emerald-green beads and matching chandbali drop earrings from the second reference image, plus gold bangles. '
        'She tilts her head to show off the chandbali earring and necklace sparkle, smiling with excitement and speaking Gujarati: "અને દુલ્હન માટે આ એમેરાલ્ડ બ્રાઇડલ સેટ - એકદમ પરફેક્ટ!" '
        'Warm natural indoor lighting, authentic UGC creator feel, 9:16 vertical.'
    ),
    (
        "v7_s4_comment_cta",
        [niyati_sheet, bridal_ref],
        'NO TEXT IN THE IMAGE. '
        'Same warm sunlit dressing room UGC aesthetic. '
        'Niyati Desai in her deep royal maroon Banarasi silk saree wearing the exact antique gold & emerald bridal necklace, chandbali earrings, and gold bangles leans slightly toward camera with a warm, excited, inviting smile and playful hand gesture, speaking Gujarati: "તમે પણ ટ્રાય કરશો? ભાવ અને ડિઝાઇન માટે કમેન્ટમાં ગોલ્ડ લખો!" '
        'Warm golden indoor lighting, authentic Instagram viral creator energy, 9:16 vertical.'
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
print("ALL_V7_UGC_CLIPS_DONE", flush=True)
