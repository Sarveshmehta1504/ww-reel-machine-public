"""Project management, 3D WebGL still generation, and rendering for 3d-science-shorts."""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
from typing import Optional

from . import tools


def _proj_dir(slug_or_path: str) -> pathlib.Path:
    p = pathlib.Path(slug_or_path)
    if p.exists() and p.is_dir():
        return p.resolve()
    return (tools.RUNS_DIR / slug_or_path).resolve()


def _run_kit_script(script_name: str, args: list[str]) -> None:
    script = tools.KIT_DIR / "scripts" / script_name
    env = os.environ.copy()
    chrome = tools.find_chrome()
    if chrome and not env.get("CHROME_PATH"):
        env["CHROME_PATH"] = chrome
    subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(tools.KIT_DIR),
        env=env,
        check=True,
    )


def init_stills_project(slug: str, example: str = "harbour", overwrite: bool = False) -> pathlib.Path:
    proj = tools.RUNS_DIR / slug
    proj.mkdir(parents=True, exist_ok=True)
    ex_dir = tools.KIT_DIR / "examples" / example
    if not (ex_dir / "plan.json").exists():
        raise FileNotFoundError(f"Example '{example}' has no plan.json")
    for src_name, dst_name in (("plan.json", "plan.json"), ("clip-script.txt", "script.txt"), ("sources.md", "sources.md")):
        src = ex_dir / src_name
        dst = proj / dst_name
        if src.exists() and (overwrite or not dst.exists()):
            shutil.copy2(src, dst)
    return proj


def init_3d_project(slug: str, example: str = "harbour", overwrite: bool = False) -> pathlib.Path:
    proj = tools.RUNS_DIR / slug
    if proj.exists() and overwrite:
        shutil.rmtree(proj)
    args = [str(proj)]
    if example in ("harbour", "turtle"):
        args += ["--example", example]
    _run_kit_script("new_story.py", args)
    return proj


def voice_plan(target: str) -> dict[str, object]:
    proj = _proj_dir(target)
    _run_kit_script("voice_plan.py", [str(proj)])
    return {"ok": True, "project": str(proj), "wav": str(proj / "build" / "voice.wav"), "words": str(proj / "build" / "words.json")}


def prompts(target: str) -> dict[str, object]:
    proj = _proj_dir(target)
    _run_kit_script("prompts.py", [str(proj)])
    return {"ok": True, "project": str(proj), "prompts_dir": str(proj / "prompts")}


def alive(target: str, masks: bool = False, shot: Optional[int] = None) -> dict[str, object]:
    proj = _proj_dir(target)
    args = [str(proj)]
    if masks:
        args.append("--masks")
    if shot is not None:
        args += ["--shot", str(shot)]
    _run_kit_script("alive.py", args)
    return {"ok": True, "project": str(proj), "masks": masks, "shot": shot}


def edit(
    target: str,
    cuts: str = "whip",
    fx: Optional[str] = None,
    tts: str = "kokoro",
    voice: Optional[str] = None,
    stills_only: bool = False,
) -> dict[str, object]:
    proj = _proj_dir(target)
    args = [str(proj)]
    if cuts == "hard":
        args += ["--cuts", "hard"]
    if fx:
        args += ["--fx", str(pathlib.Path(fx).resolve())]
    if stills_only:
        args.append("--stills-only")

    if tts == "kokoro":
        if not (proj / "build" / "voice.wav").exists() or not (proj / "build" / "words.json").exists():
            voice_plan(str(proj))
        # Pre-compress slightly so encode.py linear loudnorm hits -14 LUFS within -1.0 dBTP
        words_data = json.loads((proj / "build" / "words.json").read_text(encoding="utf-8"))
        rows = [[round(w["s"], 3), round(w["e"], 3), w["w"]] for sh in words_data["shots"] for w in sh["words"]]
        norm_words = proj / "build" / "norm_words.json"
        norm_wav = proj / "build" / "norm_voice.wav"
        norm_words.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(proj / "build" / "voice.wav"),
                "-af", "acompressor=threshold=-18dB:ratio=3:attack=5:release=50,alimiter=limit=-2.0dB",
                "-ar", "24000", "-ac", "1", str(norm_wav),
            ],
            check=True,
        )
        args += ["--wav", str(norm_wav), "--words", str(norm_words)]
    else:
        script_txt = proj / "script.txt"
        lines = [ln.strip() for ln in script_txt.read_text(encoding="utf-8").splitlines() if ln.strip()]
        ext_wav = proj / "build" / "ext_voice.wav"
        ext_words = proj / "build" / "ext_words.json"
        tools.synth_external_narration(lines, ext_wav, ext_words, provider=tts, voice=voice)
        args += ["--wav", str(ext_wav), "--words", str(ext_words)]

    _run_kit_script("edit.py", args)
    out_mp4 = proj / "out" / "short.mp4"
    res: dict[str, object] = {"ok": out_mp4.exists(), "project": str(proj), "out_dir": str(proj / "out")}
    if out_mp4.exists():
        res["probe"] = tools.ffprobe_summary(out_mp4)
    return res


def render_3d(target: str, mode: str = "full", draft: bool = False) -> dict[str, object]:
    proj = _proj_dir(target)
    if mode == "stills":
        args = [str(proj), "stills"]
        if draft:
            args.append("--draft")
        _run_kit_script("render.py", args)
        return {"ok": True, "project": str(proj), "sheet": str(proj / "build" / "stills_sheet.jpg")}

    if not (proj / "build" / "voice.wav").exists():
        _run_kit_script("voice.py", [str(proj)])
    args = [str(proj)]
    if draft:
        args.append("--draft")
    _run_kit_script("render.py", args)
    out_mp4 = proj / "out" / "short.mp4"
    res: dict[str, object] = {"ok": out_mp4.exists(), "project": str(proj)}
    if out_mp4.exists():
        res["probe"] = tools.ffprobe_summary(out_mp4)
    return res


def _render_web_wizard_3d_stills(proj: pathlib.Path) -> list[pathlib.Path]:
    """Render 8 custom 1080x1920 3D WebGL scenes via headless Chrome + Three.js for the Web Wizard viral story ad."""
    chrome = tools.find_chrome()
    if not chrome:
        raise RuntimeError("Chrome or Edge is required to render 3D WebGL stills")

    three_js = (tools.KIT_DIR / "renderer" / "three.min.js").resolve().as_uri()
    shots_dir = proj / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)
    build_dir = proj / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    html_path = build_dir / "ww_3d_stills.html"
    html_code = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{ margin: 0; padding: 0; width: 1080px; height: 1920px; overflow: hidden; background: #070b14; }}
  canvas {{ display: block; width: 1080px; height: 1920px; }}
</style>
<script src="{three_js}"></script>
</head>
<body>
<script>
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({{ antialias: true, preserveDrawingBuffer: true }});
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
document.body.appendChild(renderer.domElement);

function makeScene(bgHex, fogHex) {{
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgHex);
  scene.fog = new THREE.FogExp2(fogHex, 0.035);
  const cam = new THREE.PerspectiveCamera(42, W / H, 0.1, 120);
  const hemi = new THREE.HemisphereLight(0x93c5fd, 0x0f172a, 0.9);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xffffff, 2.2);
  key.position.set(6, 12, 8);
  key.castShadow = true;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x38bdf8, 1.4);
  rim.position.set(-8, 5, -6);
  scene.add(rim);
  return {{ scene, cam }};
}}

function addFloor(scene, color=0x0b1220) {{
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(60, 60),
    new THREE.MeshStandardMaterial({{ color, roughness: 0.72, metalness: 0.2 }})
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -2.2;
  floor.receiveShadow = true;
  scene.add(floor);
  const grid = new THREE.GridHelper(32, 32, 0x1e3a8a, 0x111827);
  grid.position.y = -2.18;
  scene.add(grid);
}}

function box(w, h, d, color, emissive=0x000000, ei=0, metal=0.25, rough=0.35) {{
  const m = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    new THREE.MeshStandardMaterial({{ color, emissive, emissiveIntensity: ei, metalness: metal, roughness: rough }})
  );
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}}

function cyl(rTop, rBot, h, color, emissive=0x000000, ei=0) {{
  const m = new THREE.Mesh(
    new THREE.CylinderGeometry(rTop, rBot, h, 32),
    new THREE.MeshStandardMaterial({{ color, emissive, emissiveIntensity: ei, metalness: 0.35, roughness: 0.3 }})
  );
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}}

window.renderShot = function(shotId) {{
  let sc;
  if (shotId === 1) {{
    // Shot 1: 95M daily posts storm - towering glowing feed monoliths overwhelming one small shopfront
    sc = makeScene(0x060913, 0x060913);
    addFloor(sc.scene, 0x090d1a);
    sc.cam.position.set(0, 1.8, 11.5);
    sc.cam.lookAt(0, 0.8, 0);
    for (let i = 0; i < 28; i++) {{
      const col = i % 3 === 0 ? 0xf43f5e : (i % 2 === 0 ? 0x3b82f6 : 0x8b5cf6);
      const h = 1.6 + ((i * 7) % 5) * 0.9;
      const slab = box(1.1, h, 0.18, 0x1e293b, col, 0.55);
      const ang = (i / 28) * Math.PI * 2;
      const rad = 3.6 + (i % 3) * 1.4;
      slab.position.set(Math.cos(ang) * rad, h * 0.3 - 1.2, Math.sin(ang) * rad - 1.5);
      slab.lookAt(0, slab.position.y, 0);
      sc.scene.add(slab);
    }}
    // Small dim shopfront in center
    const shop = box(1.8, 1.5, 1.6, 0x334155, 0xf59e0b, 0.18);
    shop.position.set(0, -1.4, 0.4);
    sc.scene.add(shop);
  }} else if (shotId === 2) {{
    // Shot 2: Boosting a random post - single coin/megaphone glowing weakly while phone sits idle
    sc = makeScene(0x0a0f1e, 0x0a0f1e);
    addFloor(sc.scene);
    sc.cam.position.set(2.4, 1.6, 8.2);
    sc.cam.lookAt(0, 0.3, 0);
    const phone = box(2.4, 4.4, 0.25, 0x0f172a, 0x1d4ed8, 0.25, 0.6, 0.25);
    phone.position.set(0, 0.2, 0);
    phone.rotation.y = -0.25;
    sc.scene.add(phone);
    const screen = box(2.05, 3.8, 0.05, 0x1e293b, 0x3b82f6, 0.45);
    screen.position.set(0, 0.2, 0.14);
    screen.rotation.y = -0.25;
    sc.scene.add(screen);
    // Floating amber coins drifting away
    for (let i = 0; i < 7; i++) {{
      const coin = cyl(0.32, 0.32, 0.08, 0xfbbf24, 0xf59e0b, 0.35);
      coin.rotation.x = Math.PI / 2;
      coin.rotation.z = i * 0.4;
      coin.position.set(-1.8 + i * 0.65, 1.2 + Math.sin(i) * 0.9, 1.2 - i * 0.25);
      sc.scene.add(coin);
    }}
  }} else if (shotId === 3) {{
    // Shot 3: 75% warm leads leaking out of a broken pipe
    sc = makeScene(0x13080d, 0x13080d);
    addFloor(sc.scene, 0x160a10);
    sc.cam.position.set(0, 1.4, 8.8);
    sc.cam.lookAt(0, 0.1, 0);
    const pipeL = cyl(0.55, 0.55, 4.2, 0x475569, 0x000000, 0);
    pipeL.rotation.z = Math.PI / 2;
    pipeL.position.set(-2.3, 0.6, 0);
    sc.scene.add(pipeL);
    const pipeR = cyl(0.55, 0.55, 3.2, 0x334155, 0x000000, 0);
    pipeR.rotation.z = Math.PI / 2;
    pipeR.position.set(2.4, 0.6, 0);
    sc.scene.add(pipeR);
    // Glowing red/orange lead spheres spilling out of the gap
    for (let i = 0; i < 16; i++) {{
      const drop = new THREE.Mesh(
        new THREE.SphereGeometry(0.18 + (i % 3) * 0.06, 20, 20),
        new THREE.MeshStandardMaterial({{ color: 0xf43f5e, emissive: 0xe11d48, emissiveIntensity: 0.75 }})
      );
      drop.position.set((i % 4 - 1.5) * 0.28, 0.2 - i * 0.16, (i % 3 - 1) * 0.25);
      sc.scene.add(drop);
    }}
  }} else if (shotId === 4) {{
    // Shot 4: Pretty website with a locked front door (cutaway architecture)
    sc = makeScene(0x09111f, 0x09111f);
    addFloor(sc.scene);
    sc.cam.position.set(2.8, 1.9, 8.5);
    sc.cam.lookAt(0, 0.3, 0);
    const frame = box(3.6, 4.2, 1.8, 0x1e293b, 0x2563eb, 0.22);
    frame.position.set(0, 0.1, 0);
    sc.scene.add(frame);
    const door = box(1.3, 2.3, 0.2, 0x0f172a, 0x000000, 0);
    door.position.set(0, -0.8, 0.92);
    sc.scene.add(door);
    // Padlock
    const lockBody = box(0.75, 0.65, 0.25, 0xf59e0b, 0xd97706, 0.45, 0.7, 0.2);
    lockBody.position.set(0, -0.7, 1.15);
    sc.scene.add(lockBody);
    const shackle = new THREE.Mesh(
      new THREE.TorusGeometry(0.24, 0.07, 12, 24, Math.PI),
      new THREE.MeshStandardMaterial({{ color: 0xfcd34d, metalness: 0.85, roughness: 0.2 }})
    );
    shackle.position.set(0, -0.35, 1.15);
    sc.scene.add(shackle);
  }} else if (shotId === 5) {{
    // Shot 5: Web Wizard unified engine - 3 glowing nodes (Website, WhatsApp, CRM) connected by cyan/emerald beams
    sc = makeScene(0x04141d, 0x04141d);
    addFloor(sc.scene, 0x051822);
    sc.cam.position.set(0, 2.2, 9.5);
    sc.cam.lookAt(0, 0.4, 0);
    const positions = [[-2.4, 0.4, 0], [0, 1.1, 0.5], [2.4, 0.4, 0]];
    const colors = [0x3b82f6, 0x10b981, 0x06b6d4];
    positions.forEach((p, idx) => {{
      const ped = cyl(0.9, 1.05, 0.4, 0x1e293b);
      ped.position.set(p[0], -1.8, p[2]);
      sc.scene.add(ped);
      const core = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.78, 0),
        new THREE.MeshStandardMaterial({{ color: colors[idx], emissive: colors[idx], emissiveIntensity: 0.65, metalness: 0.4, roughness: 0.2 }})
      );
      core.position.set(p[0], p[1], p[2]);
      sc.scene.add(core);
    }});
    const beam1 = cyl(0.08, 0.08, 2.7, 0x38bdf8, 0x38bdf8, 0.9);
    beam1.rotation.z = -1.3;
    beam1.position.set(-1.2, 0.75, 0.25);
    sc.scene.add(beam1);
    const beam2 = cyl(0.08, 0.08, 2.7, 0x10b981, 0x10b981, 0.9);
    beam2.rotation.z = 1.3;
    beam2.position.set(1.2, 0.75, 0.25);
    sc.scene.add(beam2);
  }} else if (shotId === 6) {{
    // Shot 6: 5-second instant reply - high-speed neon ring + emerald pulse
    sc = makeScene(0x031712, 0x031712);
    addFloor(sc.scene, 0x041b15);
    sc.cam.position.set(0, 1.2, 8.2);
    sc.cam.lookAt(0, 0.3, 0);
    for (let r = 0; r < 3; r++) {{
      const ring = new THREE.Mesh(
        new THREE.TorusGeometry(1.1 + r * 0.65, 0.09, 16, 48),
        new THREE.MeshStandardMaterial({{ color: 0x10b981, emissive: 0x059669, emissiveIntensity: 0.7 - r * 0.18 }})
      );
      ring.position.set(0, 0.4, -r * 0.4);
      sc.scene.add(ring);
    }}
    const bolt = box(0.55, 2.1, 0.3, 0x34d399, 0x10b981, 0.85);
    bolt.rotation.z = -0.35;
    bolt.position.set(0, 0.4, 0.4);
    sc.scene.add(bolt);
  }} else if (shotId === 7) {{
    // Shot 7: 4X booked calls - ascending glowing 3D bar chart + golden spheres
    sc = makeScene(0x060d1f, 0x060d1f);
    addFloor(sc.scene);
    sc.cam.position.set(2.5, 1.8, 9.2);
    sc.cam.lookAt(0, 0.4, 0);
    const heights = [1.2, 2.1, 3.3, 4.8];
    heights.forEach((h, i) => {{
      const bar = box(0.85, h, 0.85, 0x2563eb, i === 3 ? 0x10b981 : 0x3b82f6, i === 3 ? 0.75 : 0.4);
      bar.position.set(-2.1 + i * 1.4, h / 2 - 2.0, 0);
      sc.scene.add(bar);
    }});
  }} else {{
    // Shot 8: Web Wizard CTA - dark obsidian stage with glowing cobalt/gold arch
    sc = makeScene(0x050814, 0x050814);
    addFloor(sc.scene, 0x070b18);
    sc.cam.position.set(0, 1.3, 8.8);
    sc.cam.lookAt(0, 0.3, 0);
    const arch = new THREE.Mesh(
      new THREE.TorusGeometry(2.1, 0.14, 20, 64),
      new THREE.MeshStandardMaterial({{ color: 0x3b82f6, emissive: 0x2563eb, emissiveIntensity: 0.8 }})
    );
    arch.position.set(0, 0.5, -0.5);
    sc.scene.add(arch);
    const inner = new THREE.Mesh(
      new THREE.TorusGeometry(1.65, 0.06, 16, 48),
      new THREE.MeshStandardMaterial({{ color: 0xfbbf24, emissive: 0xf59e0b, emissiveIntensity: 0.75 }})
    );
    inner.position.set(0, 0.5, -0.2);
    sc.scene.add(inner);
  }}
  renderer.render(sc.scene, sc.cam);
  return true;
}};
</script>
</body>
</html>"""
    html_path.write_text(html_code, encoding="utf-8")

    # Capture 8 screenshots via Chrome CDP or Playwright
    from playwright.sync_api import sync_playwright

    out_paths: list[pathlib.Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome,
            headless=True,
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        for idx in range(1, 9):
            page.evaluate(f"window.renderShot({idx})")
            shot_path = shots_dir / f"s{idx:02d}.png"
            page.screenshot(path=str(shot_path), type="png")
            out_paths.append(shot_path)
        browser.close()

    # Composite Web Wizard logo cleanly onto shot 8 (upper-center inside the glowing arch)
    logo_path = tools.ROOT / "assets" / "tm_logo_white.jpg"
    if logo_path.exists():
        from PIL import Image, ImageChops
        s8 = Image.open(shots_dir / "s08.png").convert("RGB")
        logo = Image.open(logo_path).convert("RGB")
        # Resize logo to 420px wide and screen-blend black background onto dark obsidian arch
        lw = 440
        lh = int(logo.height * (lw / logo.width))
        logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)
        # Crush near-black background to pure 0 before screen-blending so no rectangle shows
        logo = logo.point(lambda p: 0 if p < 32 else p)
        # Screen blend at center (x=540, y=740)
        x0 = (1080 - lw) // 2
        y0 = 740 - lh // 2
        patch = s8.crop((x0, y0, x0 + lw, y0 + lh))
        blended = ImageChops.screen(patch, logo)
        s8.paste(blended, (x0, y0))
        s8.save(shots_dir / "s08.png")

    return out_paths


def create_web_wizard_viral_project(slug: str = "web-wizard-viral", overwrite: bool = True) -> pathlib.Path:
    """Create a research-backed Web Wizard viral Instagram story ad using 3d-science-shorts."""
    proj = tools.RUNS_DIR / slug
    proj.mkdir(parents=True, exist_ok=True)

    shots_plan = [
        {
            "id": "s01",
            "say": "Ninety-five million Instagram posts drop every day, and your business is invisible.",
            "cutaway": False,
            "image": "Towering glowing 3D social feed monoliths surrounding one dim shopfront.",
            "cast": [],
            "motion": "Glow pulses on the monoliths. Slow push in.",
            "move": "push",
            "avoid": [[0.25, 0.28, 0.75, 0.58]],
            "alive": {
                "glow": [[0.10, 0.25, 0.90, 0.65]],
                "move": "push",
            },
            "overlays": [
                {"type": "counter", "from": 0, "to": 95, "unit": "M", "label": "daily posts", "word": "million", "at": [0.05, 0.45]}
            ],
        },
        {
            "id": "s02",
            "say": "Most owners boost a random post, wait by the phone, and wonder why nobody buys.",
            "cutaway": False,
            "image": "Tilted 3D smartphone with drifting amber coins.",
            "cast": [],
            "motion": "Slow drift left.",
            "move": "drift-left",
            "avoid": [[0.22, 0.28, 0.78, 0.58]],
        },
        {
            "id": "s03",
            "say": "But three out of four warm leads leave if you take more than five minutes to reply.",
            "cutaway": False,
            "image": "Broken 3D pipeline spilling glowing red lead spheres.",
            "cast": [],
            "motion": "Slow push in.",
            "move": "push",
            "avoid": [[0.22, 0.28, 0.78, 0.58]],
            "overlays": [
                {"type": "counter", "from": 0, "to": 75, "unit": "%", "label": "leads lost", "word": "four", "at": [0.05, 0.45]}
            ],
        },
        {
            "id": "s04",
            "say": "You see, a pretty website without automation is a shop with a locked front door.",
            "cutaway": True,
            "image": "Cutaway 3D storefront with a heavy golden padlock on the door.",
            "cast": [],
            "motion": "Slow drift right.",
            "move": "drift-right",
            "avoid": [[0.22, 0.28, 0.78, 0.58]],
        },
        {
            "id": "s05",
            "say": "So Web Wizard wires your site, WhatsApp bot, and CRM into one instant engine.",
            "cutaway": False,
            "image": "Three glowing 3D octahedron nodes linked by cyan and emerald beams.",
            "cast": [],
            "motion": "Energy rises from the central node. Slow push in.",
            "move": "push",
            "avoid": [[0.20, 0.28, 0.80, 0.58]],
            "alive": {
                "glow": [[0.15, 0.28, 0.85, 0.62]],
                "move": "push",
            },
        },
        {
            "id": "s06",
            "say": "Every DM and form lead gets a smart reply in five seconds flat.",
            "cutaway": False,
            "image": "Emerald neon speed rings and glowing lightning core.",
            "cast": [],
            "motion": "Slow drift up.",
            "move": "drift-up",
            "avoid": [[0.22, 0.28, 0.78, 0.58]],
            "overlays": [
                {"type": "counter", "from": 60, "to": 5, "unit": "s", "label": "reply time", "word": "five", "at": [0.05, 0.60]}
            ],
        },
        {
            "id": "s07",
            "say": "That is why our clients turn dead clicks into booked calls while they sleep.",
            "cutaway": False,
            "image": "Ascending glowing 3D bar chart with emerald peak bar.",
            "cast": [],
            "motion": "Slow pull back.",
            "move": "pull",
            "avoid": [[0.22, 0.28, 0.78, 0.58]],
            "overlays": [
                {"type": "counter", "from": 1, "to": 4, "unit": "X", "label": "booked calls", "word": "calls", "at": [0.05, 0.55]}
            ],
        },
        {
            "id": "s08",
            "say": "Comment AUTO and scale your business with Web Wizard today.",
            "cutaway": False,
            "image": "Web Wizard glowing cobalt and gold portal.",
            "cast": [],
            "motion": "Slow push in.",
            "move": "push",
            "avoid": [[0.22, 0.25, 0.78, 0.56]],
        },
    ]

    plan = {
        "title": "Why 75% of Instagram Leads Vanish (Web Wizard)",
        "style": "Dark obsidian 3D editorial render with electric cobalt, emerald and amber rim lighting. Vertical 9:16 frame. Finish with no text, letters, numbers, logos",
        "cutaway": "Clean 3D architectural cutaway showing the storefront door and pipeline.",
        "cast": {},
        "shots": shots_plan,
    }

    plan_path = proj / "plan.json"
    script_path = proj / "script.txt"
    sources_path = proj / "sources.md"

    if overwrite or not plan_path.exists():
        plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    if overwrite or not script_path.exists():
        script_path.write_text("\n".join(s["say"] for s in shots_plan) + "\n", encoding="utf-8")
    if overwrite or not sources_path.exists():
        sources_path.write_text(
            "# Sources\n"
            "- Internal viral research (`research/report.md`, post #40 / td #18): 95 million Instagram posts per day hook benchmark.\n"
            "- Web Wizard brand & services (`clients/web-wizard/client.json`): websites, CRM, AI chatbots, WhatsApp automation, Meta ads.\n",
            encoding="utf-8",
        )

    if overwrite or not (proj / "shots" / "s01.png").exists():
        _render_web_wizard_3d_stills(proj)

    return proj
