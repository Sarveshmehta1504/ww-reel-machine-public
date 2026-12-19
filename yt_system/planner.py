"""YouTube weekly planner: 1 anchor long-form, 1 cheap long-form, 3 YouTube Shorts per week."""
import datetime
from typing import Any, Dict, List, Optional

from . import ROOT
from reelmachine import planner as reel_planner
from reelmachine.config import load_client
from reelmachine.util import read_json, write_json


WEEKLY_SLOTS = (
    (0, "longform_anchor"),
    (1, "short"),
    (2, "short"),
    (3, "longform_cheap"),
    (4, "short"),
)


def load_yt_history(slug: str) -> List[Dict[str, Any]]:
    """Combine YouTube longform, YouTube Shorts, and Reel history to prevent 14-day repeats."""
    yt_hist = read_json(ROOT / "runs" / "youtube" / slug / "history.json", []) or []
    sh_hist = read_json(ROOT / "runs" / "youtube_shorts" / slug / "history.json", []) or []
    rl_hist = reel_planner.load_history(slug)
    return rl_hist + yt_hist + sh_hist


def record_yt_run(slug: str, entry: Dict[str, Any], kind: str = "youtube") -> None:
    folder = "youtube_shorts" if kind == "short" else "youtube"
    p = ROOT / "runs" / folder / slug / "history.json"
    hist = read_json(p, []) or []
    hist.append(entry)
    write_json(p, hist[-300:])


def build_youtube_week(slug: str, days: int = 7, start_date: Optional[datetime.date] = None) -> List[Dict[str, Any]]:
    """Plan a YouTube schedule (anchor + cheap long-form + 3 Shorts per 7-day cycle)."""
    cfg = load_client(slug)
    start = start_date or datetime.date.today()
    sim = list(load_yt_history(slug))
    plan: List[Dict[str, Any]] = []
    no_repeat = int(cfg.get("no_repeat_days", 14))

    weeks = max(1, (days + 6) // 7)
    for w in range(weeks):
        for offset, kind in WEEKLY_SLOTS:
            day_idx = w * 7 + offset
            if day_idx >= days:
                continue
            d = start + datetime.timedelta(days=day_idx)
            pillar = reel_planner.pick_pillar(cfg["pillars"], sim, d)
            picked = reel_planner.pick_topic(cfg["topics"], sim, d, no_repeat, pillar=pillar)
            entry = {
                "date": d.isoformat(),
                "format": kind,
                "pillar": picked.get("pillar"),
                "topic": picked["topic"],
            }
            plan.append(entry)
            sim.append({"date": d.isoformat(), "topic": picked["topic"], "pillar": picked.get("pillar")})
    return plan
