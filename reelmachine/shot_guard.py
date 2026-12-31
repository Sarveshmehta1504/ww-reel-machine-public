"""Check a one-pass edit timeline and compare the interior of rendered shots."""
from collections import Counter
import numpy as np


def check(script, video=None):
    edits = script.get("edits", [])
    problems = []
    if not edits:
        return {"ok": False, "detail": "No edits supplied"}
    for field in ("source", "angle"):
        values = [str(e.get(field) or "").strip().casefold() for e in edits]
        if field == "angle" and not any(values) and not script.get("distinct_shots"):
            continue
        for value, count in Counter(values).items():
            if not value or count > 1:
                problems.append(f"{field} {value or 'missing'} x{count}")
    if video:
        from .quality import _gray
        samples = []
        for i, edit in enumerate(edits):
            start = edit["seconds"]
            end = edits[i+1]["seconds"] if i+1 < len(edits) else edit["stop_frame"]/script.get("fps", 30)
            frames = []
            for fraction in (.25, .5, .75):
                g = _gray(str(video), start + (end-start)*fraction)
                if g.size != 108*192:
                    problems.append(f"cannot sample cut {i+1}")
                    break
                g = g.reshape(192,108)[26:-12,6:-6].astype(float).flatten()
                g -= g.mean()
                frames.append(g / max(1, np.linalg.norm(g)))
            if frames:
                a = np.stack(frames)
                for j, b in samples:
                    if (a @ b.T).max() > .975:
                        problems.append(f"near-identical frames in cuts {j+1} and {i+1}")
                samples.append((i, a))
    return {"ok": not problems, "detail": ", ".join(problems) or f"{len(edits)} distinct cuts"}
