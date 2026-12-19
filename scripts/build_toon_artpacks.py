#!/usr/bin/env python3
"""Generate crisp cel-shaded 2D cartoon PNG art packs for aarav & priya into assets/toon/<char>/."""
import base64
import json
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_BASE = ROOT / "assets" / "toon"

CHARACTERS = {
    "aarav": {
        "name": "AARAV",
        "chip": [250, 204, 21],
        "skin": [229, 161, 119],
        "skin_shadow": "#C98259",
        "sleeve": [124, 58, 237],
        "shirt": "#7C3AED",
        "shirt_shadow": "#5B21B6",
        "hair": "#1E1B24",
        "hair_hi": "#3B3647",
        "apron": False,
        "bun": False,
        "glasses": False,
        "long_sleeve": False,
        "head_h": 340,
        "head_dy": 10,
        "torso_w": 260,
    },
    "priya": {
        "name": "PRIYA",
        "chip": [94, 234, 212],
        "skin": [227, 164, 126],
        "skin_shadow": "#C68660",
        "sleeve": [13, 148, 136],
        "shirt": "#0D9488",
        "shirt_shadow": "#115E59",
        "hair": "#171923",
        "hair_hi": "#334155",
        "apron": False,
        "bun": True,
        "glasses": True,
        "long_sleeve": True,
        "head_h": 330,
        "head_dy": 10,
        "torso_w": 250,
    },
}

HTML = r"""<!DOCTYPE html>
<html><body>
<canvas id="head" width="1000" height="1200"></canvas>
<canvas id="torso" width="700" height="600"></canvas>
<script>
const INK = '#18141C';

function drawTorso(cfg) {
  const c = document.getElementById('torso');
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, 700, 600);
  ctx.save();
  ctx.translate(350, 560);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  // Shoulders / body
  ctx.fillStyle = cfg.shirt;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 14;
  ctx.beginPath();
  ctx.roundRect(-240, -420, 480, 430, 120);
  ctx.fill();
  // Cel shadow on right side
  ctx.save();
  ctx.clip();
  ctx.fillStyle = cfg.shirt_shadow;
  ctx.fillRect(90, -420, 180, 440);
  ctx.restore();
  ctx.beginPath();
  ctx.roundRect(-240, -420, 480, 430, 120);
  ctx.stroke();

  // Collar / Neck
  const skin = `rgb(${cfg.skin.join(',')})`;
  ctx.fillStyle = skin;
  ctx.beginPath();
  ctx.roundRect(-55, -510, 110, 125, 34);
  ctx.fill(); ctx.stroke();

  if (cfg.apron) {
    // Apron straps + bib
    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath();
    ctx.roundRect(-155, -360, 310, 360, 40);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#E2E8F0';
    ctx.fillRect(65, -352, 82, 344);
    ctx.fillStyle = '#DC2626';
    ctx.font = '900 44px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('CHAI & CO.', 0, -210);
    // Pocket
    ctx.strokeStyle = INK; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.roundRect(-75, -145, 150, 95, 18); ctx.stroke();
  } else {
    // Hoodie collar & drawstrings
    ctx.strokeStyle = INK; ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.arc(0, -395, 86, 0.1 * Math.PI, 0.9 * Math.PI);
    ctx.stroke();
    ctx.strokeStyle = '#F8FAFC'; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.moveTo(-34, -325); ctx.lineTo(-38, -210); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(34, -325); ctx.lineTo(38, -210); ctx.stroke();
  }
  ctx.restore();
  return c.toDataURL('image/png');
}

function drawHead(cfg, emotion, mouth, blink) {
  const c = document.getElementById('head');
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, 1000, 1200);
  ctx.save();
  ctx.translate(500, 660);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  const skin = `rgb(${cfg.skin.join(',')})`;

  // Hair bun behind head for Priya
  if (cfg.bun) {
    ctx.fillStyle = cfg.hair;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 16;
    ctx.beginPath();
    ctx.arc(-45, -340, 108, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    // Yellow pencil
    ctx.strokeStyle = '#FACC15';
    ctx.lineWidth = 22;
    ctx.beginPath();
    ctx.moveTo(-180, -405);
    ctx.lineTo(95, -280);
    ctx.stroke();
    ctx.strokeStyle = INK;
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.moveTo(-180, -405);
    ctx.lineTo(95, -280);
    ctx.stroke();
  }

  // Ears
  ctx.fillStyle = skin;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 16;
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(s * 245, 25, 52, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
  }

  // Head base (rounded cartoon silhouette)
  ctx.fillStyle = skin;
  ctx.beginPath();
  ctx.roundRect(-245, -275, 490, 530, 235);
  ctx.fill();
  // Cel shadow along right cheek/jaw
  ctx.save();
  ctx.clip();
  ctx.fillStyle = cfg.skin_shadow;
  ctx.beginPath();
  ctx.arc(140, 60, 220, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = skin;
  ctx.beginPath();
  ctx.arc(85, 25, 235, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = INK; ctx.lineWidth = 16;
  ctx.beginPath();
  ctx.roundRect(-245, -275, 490, 530, 235);
  ctx.stroke();

  // Hair front
  ctx.fillStyle = cfg.hair;
  ctx.beginPath();
  if (cfg.bun) {
    ctx.arc(0, -145, 252, Math.PI * 1.02, Math.PI * 1.98);
    ctx.quadraticCurveTo(110, -165, 0, -195);
    ctx.quadraticCurveTo(-110, -165, -250, -135);
  } else {
    ctx.moveTo(-245, -100);
    ctx.quadraticCurveTo(-245, -335, 0, -335);
    ctx.quadraticCurveTo(255, -335, 245, -100);
    ctx.quadraticCurveTo(130, -210, 45, -155);
    ctx.quadraticCurveTo(-20, -225, -110, -160);
    ctx.quadraticCurveTo(-185, -210, -245, -100);
  }
  ctx.closePath();
  ctx.fill(); ctx.stroke();

  // Hair highlight streak
  ctx.strokeStyle = cfg.hair_hi;
  ctx.lineWidth = 14;
  ctx.beginPath();
  ctx.arc(-40, -225, 130, Math.PI * 1.15, Math.PI * 1.55);
  ctx.stroke();

  // Eyes
  const eyeY = -30;
  for (const s of [-1, 1]) {
    const ex = s * 92;
    if (blink) {
      ctx.strokeStyle = INK;
      ctx.lineWidth = 15;
      ctx.beginPath();
      ctx.arc(ex, eyeY + 8, 40, Math.PI * 0.1, Math.PI * 0.9);
      ctx.stroke();
    } else {
      ctx.fillStyle = '#FFFFFF';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 13;
      ctx.beginPath();
      ctx.ellipse(ex, eyeY, 44, emotion === 'shocked' ? 54 : 46, 0, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
      // Iris / Pupil
      ctx.fillStyle = INK;
      const pr = emotion === 'shocked' ? 16 : 23;
      ctx.beginPath();
      ctx.arc(ex + s * -4, eyeY + 2, pr, 0, Math.PI * 2);
      ctx.fill();
      // Catchlight
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(ex + 9, eyeY - 11, 8, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Eyebrows
  ctx.strokeStyle = INK;
  ctx.lineWidth = 15;
  for (const s of [-1, 1]) {
    const ex = s * 92;
    ctx.beginPath();
    if (emotion === 'angry') {
      ctx.moveTo(ex - s * 42, eyeY - 76);
      ctx.lineTo(ex + s * 38, eyeY - 52);
    } else if (emotion === 'worried') {
      ctx.moveTo(ex - s * 42, eyeY - 58);
      ctx.lineTo(ex + s * 38, eyeY - 82);
    } else if (emotion === 'shocked') {
      ctx.arc(ex, eyeY - 74, 38, Math.PI * 1.15, Math.PI * 1.85);
    } else if (emotion === 'happy') {
      ctx.arc(ex, eyeY - 64, 38, Math.PI * 1.15, Math.PI * 1.85);
    } else {
      ctx.moveTo(ex - 38, eyeY - 68);
      ctx.lineTo(ex + 38, eyeY - 68);
    }
    ctx.stroke();
  }

  // Soft warm cheek blush
  ctx.fillStyle = 'rgba(244, 114, 108, 0.22)';
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(s * 140, 48, 36, 20, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Stylish round glasses for Priya
  if (cfg.glasses) {
    ctx.strokeStyle = INK;
    ctx.lineWidth = 11;
    for (const s of [-1, 1]) {
      ctx.beginPath();
      ctx.arc(s * 92, eyeY + 2, 62, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.moveTo(-30, eyeY);
    ctx.lineTo(30, eyeY);
    ctx.stroke();
  }

  // Nose
  ctx.strokeStyle = INK;
  ctx.lineWidth = 11;
  ctx.beginPath();
  ctx.arc(8, 42, 18, -Math.PI * 0.35, Math.PI * 0.45);
  ctx.stroke();

  // Mouth (m0=closed, m1=slight, m2=half, m3=wide)
  const my = 128;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 12;
  if (mouth === 0) {
    ctx.beginPath();
    if (emotion === 'happy') {
      ctx.arc(0, my - 12, 52, Math.PI * 0.15, Math.PI * 0.85);
    } else if (emotion === 'worried' || emotion === 'angry') {
      ctx.arc(0, my + 28, 42, Math.PI * 1.2, Math.PI * 1.8);
    } else if (emotion === 'shocked') {
      ctx.fillStyle = '#7F1D1D';
      ctx.ellipse(0, my + 6, 26, 22, 0, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.moveTo(-42, my);
      ctx.quadraticCurveTo(0, my + 12, 42, my);
    }
    ctx.stroke();
  } else {
    const h = mouth === 1 ? 20 : mouth === 2 ? 36 : 56;
    const w = mouth === 1 ? 42 : mouth === 2 ? 52 : 60;
    ctx.fillStyle = '#7F1D1D';
    ctx.beginPath();
    ctx.ellipse(0, my + 6, w, h, 0, 0, Math.PI * 2);
    ctx.fill();
    // Teeth / tongue inside
    ctx.save();
    ctx.clip();
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-w, my - h + 4, w * 2, 16);
    ctx.fillStyle = '#FB7185';
    ctx.beginPath();
    ctx.ellipse(0, my + h, w * 0.65, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    ctx.beginPath();
    ctx.ellipse(0, my + 6, w, h, 0, 0, Math.PI * 2);
    ctx.stroke();
  }

  ctx.restore();
  return c.toDataURL('image/png');
}
window.__drawTorso = drawTorso;
window.__drawHead = drawHead;
</script></body></html>"""


def _save_b64(data_url: str, path: pathlib.Path) -> None:
    raw = base64.b64decode(data_url.split(",", 1)[1])
    path.write_bytes(raw)


def main():
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page()
        pg.set_content(HTML)
        for char_key, cfg in CHARACTERS.items():
            cdir = OUT_BASE / char_key
            cdir.mkdir(parents=True, exist_ok=True)
            rig = {
                "name": cfg["name"],
                "chip": cfg["chip"],
                "skin": cfg["skin"],
                "sleeve": cfg["sleeve"],
                "long_sleeve": cfg["long_sleeve"],
                "head_h": cfg["head_h"],
                "head_dy": cfg["head_dy"],
                "torso_w": cfg["torso_w"],
            }
            (cdir / "rig.json").write_text(json.dumps(rig, indent=2))
            _save_b64(pg.evaluate("c => window.__drawTorso(c)", cfg), cdir / "torso.png")
            for em in ("neutral", "happy", "worried", "angry", "shocked"):
                for m in range(4):
                    _save_b64(pg.evaluate("([c, e, m, bl]) => window.__drawHead(c, e, m, bl)", [cfg, em, m, False]),
                              cdir / f"head_{em}_m{m}.png")
                    _save_b64(pg.evaluate("([c, e, m, bl]) => window.__drawHead(c, e, m, bl)", [cfg, em, m, True]),
                              cdir / f"head_{em}_m{m}_blink.png")
            print(f"Generated art pack for {char_key} -> {cdir}")
        b.close()


if __name__ == "__main__":
    main()
