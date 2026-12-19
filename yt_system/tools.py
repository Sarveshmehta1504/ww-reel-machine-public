"""Python wrappers for the six zero-dependency youtube-agent-skill CLI tools and voice.md profiles."""
import json
import pathlib
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional

from . import ROOT, SKILLS_DIR, YT_SKILL_ROOT
from reelmachine.config import load_client
from reelmachine.util import read_json


TOOLS = {
    "hookscore": SKILLS_DIR / "yt-script" / "hookscore.py",
    "title": SKILLS_DIR / "yt-package" / "title.py",
    "deadair": SKILLS_DIR / "yt-edit" / "deadair.py",
    "chapters": SKILLS_DIR / "yt-chapters" / "chapters.py",
    "retention": SKILLS_DIR / "yt-retention" / "retention.py",
    "swipe": SKILLS_DIR / "yt-viral" / "swipe.py",
}


def _run_tool(tool_key: str, args: List[str], expect_json: bool = True) -> Any:
    script = TOOLS[tool_key]
    if not script.exists():
        raise FileNotFoundError(f"Missing youtube-agent-skill tool: {script}")
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    if proc.returncode != 0 and not proc.stdout.strip():
        raise RuntimeError(f"{tool_key} failed (exit {proc.returncode}): {proc.stderr.strip()}")
    out = proc.stdout.strip()
    if expect_json:
        try:
            return json.loads(out)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"{tool_key} returned non-JSON output: {out[:300]}") from exc
    return out


def score_hook(hook_text: str) -> Dict[str, Any]:
    """Score a single spoken hook via hookscore.py --json."""
    res = _run_tool("hookscore", ["--hook", hook_text, "--json"])
    return res[0] if isinstance(res, list) and res else res


def score_hooks(hooks: List[str]) -> List[Dict[str, Any]]:
    """Rank multiple hook candidates via hookscore.py --json."""
    clean = [h.strip() for h in hooks if h and h.strip()]
    if not clean:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write("\n".join(clean) + "\n")
        tmp_path = tf.name
    try:
        res = _run_tool("hookscore", [tmp_path, "--json"])
        return res if isinstance(res, list) else [res]
    finally:
        pathlib.Path(tmp_path).unlink(missing_ok=True)


def lint_package(title: str, thumb: str = "") -> Dict[str, Any]:
    """Lint a YouTube title + thumbnail text pairing via title.py --json."""
    args = ["--title", title, "--json"]
    if thumb:
        args.extend(["--thumb", thumb])
    res = _run_tool("title", args)
    return res[0] if isinstance(res, list) and res else res


def analyze_deadair(transcript_path: str, floor: float = 0.4) -> Dict[str, Any]:
    """Generate an edit decision list (dead air, fillers, retakes) via deadair.py --json."""
    return _run_tool("deadair", [str(transcript_path), "--floor", str(floor), "--json"])


def generate_chapters(transcript_path: str, target: int = 8) -> Dict[str, Any]:
    """Generate YouTube-validated chapters from a transcript via chapters.py --json."""
    return _run_tool("chapters", [str(transcript_path), "--target", str(target), "--json"])


def analyze_retention(csv_path: str, transcript_path: Optional[str] = None) -> Dict[str, Any]:
    """Analyze a YouTube Studio retention CSV export via retention.py --json."""
    args = [str(csv_path), "--json"]
    if transcript_path:
        args.extend(["--transcript", str(transcript_path)])
    return _run_tool("retention", args)


def rank_viral(collected_json: str, min_multiple: float = 2.0) -> List[Dict[str, Any]]:
    """Rank collected niche videos by own-channel median multiple via swipe.py --json."""
    return _run_tool("swipe", [str(collected_json), "--min", str(min_multiple), "--json"])


def voice_profile_path(client_slug: Optional[str] = None) -> pathlib.Path:
    """Return the voice.md path for a client (or global ~/.claude/youtube/voice.md)."""
    if client_slug:
        return ROOT / "clients" / client_slug / "youtube" / "voice.md"
    return pathlib.Path.home() / ".claude" / "youtube" / "voice.md"


def init_voice_profile(client_slug: Optional[str] = None, force: bool = False) -> pathlib.Path:
    """Create voice.md from youtube-agent-skill/templates/voice.md, pre-filled if client_slug is given."""
    dst = voice_profile_path(client_slug)
    if dst.exists() and not force:
        return dst
    tpl = YT_SKILL_ROOT / "templates" / "voice.md"
    content = tpl.read_text(encoding="utf-8") if tpl.exists() else "# voice.md\n"
    if client_slug:
        cfg = load_client(client_slug)
        brief = read_json(ROOT / "research" / client_slug / "brief.json", {}) or {}
        audience = brief.get("audience") or f"Prospective customers for {cfg.get('name', client_slug)}"
        services = ", ".join(cfg.get("services", [])[:6])
        header = (
            f"# voice.md — {cfg.get('name', client_slug)} ({client_slug})\n\n"
            f"- Brand: {cfg.get('name', client_slug)}\n"
            f"- Language: {cfg.get('language', 'en')}\n"
            f"- Website: {cfg.get('site_url', '')}\n"
            f"- Core offerings: {services}\n"
            f"- Target viewer: {audience}\n\n"
        )
        content = header + content
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(content, encoding="utf-8")
    return dst
