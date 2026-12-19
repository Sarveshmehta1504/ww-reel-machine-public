#!/usr/bin/env python3
"""Build a Web Wizard 3D Cartoon Story Reel using Boris 3D (Three.js + Puppeteer + ElevenLabs Web + SFX)."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from boris_system import tools  # noqa: E402

RUNS_DIR = ROOT / "runs" / "boris-3d"

WW_3D_SCRIPT = (
    "It is two AM, and eighteen new customer messages just hit your WhatsApp. "
    "By morning, fourteen leads already went to your competitor because nobody replied. "
    "So your partner Juno installs one system: Web Wizard AI Bot plus CRM. "
    "Every lead gets an instant three-second reply, catalog, and booking link automatically. "
    "Zero extra staff. Zero missed sales. Comment AUTO to get Web Wizard."
)

WW_3D_SCENE_JS = """// 3D Cartoon Viral Short: "2 AM Missed Leads -> Web Wizard AI"
import { shot, loopShot } from '../engine.js';
const F = 1 / 30;

function officeDesk(S, mood, screenContent) {
  const P = S.place('home-office', { era: 'modern', mood });
  const desk = S.prop('desk', { at: [-.85, -.95], ry: .65 });
  const chair = S.prop('office_chair', { at: [.45, -.55], ry: -.35 });
  const mug = S.prop('mug', { on: desk, at: [-.6, -.85], fill: 'coffee' });
  const lamp = S.prop('desk_lamp', { on: desk, at: [-1.05, -1.1], lit: true });
  const mon = S.info('screen', {
    device: 'monitor', at: [-.95, .82, -1.1], ry: .75, w: .72,
    content: screenContent
  });
  return { P, desk, chair, mug, lamp, mon };
}

// ---- 1: 2 AM, 18 new WhatsApp messages ----
shot({ say: 'It is two', build(S) {
  const { chair, mon, mug } = officeDesk(S, 'warm', {
    bg: '#0f172a', fg: '#38bdf8', accent: '#22c55e', title: 'WHATSAPP', big: '18 LEADS', ui: 'app'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.25, face: 'sleepy' });
  you.sit(chair, -10, { ry: -.25, pose: 'neutral' });
  you.blinks({ every: [1.8, 3.2], seed: 1 });

  const clk = S.info('clock', { at: [1.25, 2.05, -3.92], time: '02:00', style: 'wall', r: .28 });
  const tMsg = S.at('messages');
  you.look(mon, tMsg);
  you.face('shocked', tMsg);
  S.camera('creep', { on: you, frame: 'mcu', yaw: 16, creep: .05, into: true });
  S.subject = you;
  S.sfx('pop', tMsg - 2 * F, { gain: -5 });
  return { you, clk, mon, mug };
} });

// ---- 2: 14 leads lost by morning ----
shot({ say: 'By morning, fourteen', trans: 'flash', build(S) {
  const { chair, mon } = officeDesk(S, 'warm', {
    bg: '#450a0a', fg: '#fecaca', accent: '#ef4444', title: 'MISSED', big: '14 LOST', ui: 'error'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.2, face: 'shocked' });
  you.sit(chair, S.t0 - 1, { ry: -.2, pose: 'neutral' });

  const tFourteen = S.at('fourteen'), tComp = S.at('competitor');
  const counter = S.info('led', {
    at: [.95, 1.55, -2.1], from: 1, to: 14, t0: tFourteen - .25, t1: tComp,
    style: 'seg', color: '#ef4444', header: 'LOST LEADS', headerColor: '#991b1b', mount: 'none'
  });

  you.jolt(tComp, { face: 'panic', h: .32, arms: true, sweat: true });
  you.extra('stress', tComp, S.t1, { anim: 'bob' });
  you.extra('sweat', tComp + 3 * F, S.t1, { anim: 'fall' });
  S.fx('sparks', { at: [-.85, 1.0, -1.0], count: 36 });

  S.camera('creep', { on: you, frame: 'ms', yaw: 0, react: [{ at: tComp, amt: .12 }], into: true });
  S.subject = you;
  S.sfx('thud', tComp, { gain: -3 });
  S.sfx('swish', tFourteen - 4 * F, { gain: -6 });
  return { you, mon, counter };
} });

// ---- 3: Juno installs Web Wizard AI Bot + CRM ----
shot({ say: 'So your partner', trans: 'dissolve', build(S) {
  const { chair, mon, mug } = officeDesk(S, 'day', {
    bg: '#082f49', fg: '#e0f2fe', accent: '#38bdf8', title: 'WEB WIZARD', big: 'AI + CRM', ui: 'app'
  });
  const you = S.char('main', { at: [.55, -.65], ry: -.4, face: 'tired' });
  you.sit(chair, S.t0 - 1, { ry: -.4, pose: 'think' });

  const juno = S.char('juno', { at: [-1.05, -.25], ry: 1.1, face: 'happy' });
  const jMug = S.prop('mug', { at: [-1.05, .8, -.25], fill: 'coffee' });
  juno.hold(jMug, 'R', S.t0 - 1, S.t1);
  juno.walk([[-.5, -.45]], S.t0 - .25, { style: 'stroll', face: you, arms: 'carry' });

  const tInstall = S.at('installs');
  juno.look(you, S.t0);
  juno.face('smug', tInstall);
  you.look(juno, tInstall);

  S.camera('creep', { on: [.05, 1.15, -.55], frame: 3.3, creep: .04, into: true });
  S.subject = juno;
  S.sfx('swish', tInstall - 3 * F, { gain: -6 });
  return { you, juno, mon, mug, jMug };
} });

// ---- 4: Instant 3-second reply + booking ----
shot({ say: 'Every lead gets', trans: 'whip', build(S) {
  const { chair, mon } = officeDesk(S, 'day', {
    bg: '#052e16', fg: '#dcfce7', accent: '#22c55e', title: 'AUTO-BOOKED', big: '18 / 18', ui: 'app'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.25, face: 'happy' });
  you.sit(chair, -10, { ry: -.25, pose: 'neutral' });

  const tReply = S.at('reply'), tBook = S.at('booking');
  const counter = S.info('led', {
    at: [.95, 1.55, -2.1], from: 1, to: 18, t0: tReply - .2, t1: tBook,
    style: 'seg', color: '#22c55e', header: 'BOOKED', headerColor: '#166534', mount: 'none'
  });
  you.face('starstruck', tBook);
  you.gesture('thumbsUp', tBook);
  you.extra('sparkle', tReply, S.t1, { anim: 'fade' });

  S.camera('creep', { on: you, frame: 'mcu', yaw: 16, creep: .05, into: true });
  S.subject = you;
  S.sfx('ding', tBook, { gain: -4 });
  return { you, mon, counter };
} });

// ---- 5: Comment AUTO to get Web Wizard ----
shot({ say: 'Zero extra staff.', trans: 'dissolve', build(S) {
  const { chair, mon } = officeDesk(S, 'day', {
    bg: '#0f172a', fg: '#fef08a', accent: '#eab308', title: 'WEB WIZARD', big: 'COMMENT AUTO', ui: 'app'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.2, face: 'starstruck' });
  you.sit(chair, -10, { ry: -.2, pose: 'neutral' });

  const tAuto = S.at('AUTO');
  you.gesture('celebrate', tAuto);
  you.look('camera', S.t0);
  you.extra('sparkle', S.t0, S.t1, { anim: 'fade' });

  S.camera('creep', { on: you, frame: 'mcu', yaw: 12, creep: .06, into: true });
  S.subject = you;
  S.sfx('pop', tAuto - 2 * F, { gain: -4 });
  return { you, mon };
} });

loopShot({ say: 'Comment AUTO to', trans: 'black' });
"""


def build(slug: str = "web-wizard-2am-leads", provider: str = "elevenlabs_web") -> None:
    proj_dir = RUNS_DIR / slug
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    (proj_dir / "scenes").mkdir(parents=True, exist_ok=True)
    (proj_dir / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "out").mkdir(parents=True, exist_ok=True)

    script_file = proj_dir / "script.txt"
    script_file.write_text(WW_3D_SCRIPT, encoding="utf-8")
    voice_wav = proj_dir / "audio" / "voice.wav"
    tools.generate_voiceover(WW_3D_SCRIPT, voice_wav, provider=provider, web_voice="Vikram")

    vo_info = tools._run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav),
    ])
    vo_dur = float(vo_info.stdout.strip())
    total_dur = round(vo_dur + 0.5, 2)

    (proj_dir / "project.json").write_text(
        json.dumps({
            "engine": "toon",
            "title": "2 AM Missed Leads - Web Wizard AI",
            "scenes": ["s01_story"],
            "end": total_dur,
            "settings": {"format": "vertical", "look": "cinema"},
        }, indent=2) + "\n",
        encoding="utf-8",
    )
    (proj_dir / "scenes" / "s01_story.js").write_text(WW_3D_SCENE_JS, encoding="utf-8")

    tools._run([
        "node", str(tools.TOOLS_DIR / "captions.mjs"), str(proj_dir),
        "--audio", "audio/voice.wav", "--script", "script.txt",
        "--max-words", "3", "--max-chars", "18", "--estimate",
    ], cwd=tools.ROOT)
    tools._run(["node", str(tools.TOOLS_DIR / "engine.mjs"), "timeline", str(proj_dir)], cwd=tools.ROOT)
    check_out = tools._run(["node", str(tools.TOOLS_DIR / "engine.mjs"), "check", str(proj_dir), "--layout"], cwd=tools.ROOT).stdout
    tools._run(["node", str(tools.TOOLS_DIR / "engine.mjs"), "sheet", str(proj_dir), "--n", "6"], cwd=tools.ROOT)
    tools._run(["node", str(tools.TOOLS_DIR / "engine.mjs"), "events", str(proj_dir)], cwd=tools.ROOT)

    cues_engine = proj_dir / "out" / "cues.engine.json"
    cues_arg = str(cues_engine) if cues_engine.exists() else "cues.json"
    if not cues_engine.exists():
        (proj_dir / "cues.json").write_text("[]\n", encoding="utf-8")
    tools._run([
        "node", str(tools.TOOLS_DIR / "mix.mjs"), str(proj_dir),
        "--voice", "audio/voice.wav", "--cues", cues_arg, "--dur", str(total_dur),
    ], cwd=tools.ROOT)

    tools._run([
        "node", str(tools.TOOLS_DIR / "engine.mjs"), "render", str(proj_dir),
        "--audio", "out/mix.m4a", "--fps", "30",
    ], cwd=tools.ROOT)
    final_mp4 = proj_dir / "out" / "final.mp4"
    print(json.dumps({
        "ok": True,
        "project_dir": str(proj_dir),
        "final_mp4": str(final_mp4),
        "duration_sec": total_dur,
        "check": check_out.strip(),
        "probe": tools.ffprobe_summary(final_mp4),
    }, indent=2))


if __name__ == "__main__":
    build()
