"""YouTube Long-Form production bundle: hooks, package lint, edit EDL, chapters, retention."""
import pathlib
import re
from typing import Any, Dict, List, Optional

from . import ROOT, tools
from reelmachine.util import today, write_json


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (s[:48] or "video")


def prepare_longform_bundle(
    client_slug: str,
    topic: str,
    title: str,
    thumb_text: str = "",
    hooks: Optional[List[str]] = None,
    srt_path: Optional[str] = None,
    retention_csv: Optional[str] = None,
    out_dir: Optional[pathlib.Path] = None,
    date: Optional[str] = None,
) -> Dict[str, Any]:
    """Run youtube-agent-skill tools and write a complete long-form production bundle."""
    date = date or today()
    run_dir = pathlib.Path(out_dir) if out_dir else (ROOT / "runs" / "youtube" / client_slug / date / _slugify(topic))
    run_dir.mkdir(parents=True, exist_ok=True)

    voice_path = tools.init_voice_profile(client_slug)
    ranked_hooks = tools.score_hooks(hooks or []) if hooks else []
    top_two_hooks = ranked_hooks[:2]
    package = tools.lint_package(title, thumb_text)

    edl = tools.analyze_deadair(srt_path) if srt_path else None
    chapters = tools.generate_chapters(srt_path) if srt_path else None
    retention = tools.analyze_retention(retention_csv, srt_path) if retention_csv else None

    if ranked_hooks:
        write_json(run_dir / "hooks.json", ranked_hooks)
    write_json(run_dir / "package.json", package)
    if edl is not None:
        write_json(run_dir / "edl.json", edl)
    if chapters is not None:
        write_json(run_dir / "chapters.json", chapters)
        lines = [f"{c['time']} {c['label']}" for c in chapters.get("chapters", []) if "time" in c and "label" in c]
        if lines:
            (run_dir / "chapters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if retention is not None:
        write_json(run_dir / "retention.json", retention)

    bundle = {
        "client": client_slug,
        "date": date,
        "topic": topic,
        "voice_profile": str(voice_path),
        "run_dir": str(run_dir),
        "top_hooks": top_two_hooks,
        "package": package,
        "edl_summary": {
            "cuts": len(edl.get("cuts", [])) if isinstance(edl, dict) else 0,
            "removed_sec": edl.get("removed_sec") if isinstance(edl, dict) else None,
        } if edl is not None else None,
        "chapters_count": len(chapters.get("chapters", [])) if isinstance(chapters, dict) else 0,
        "retention_summary": retention if retention is not None else None,
        "gate_question": "ship it, or change it?",
    }
    write_json(run_dir / "bundle.json", bundle)
    return bundle
