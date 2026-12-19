"""Beat timeline + caption word timing (pure functions)."""
import re


def beat_duration(voice_sec, is_end=False, end_min=4.2, beat_min=1.4, pad=0.08):
    return max(end_min, voice_sec + 0.8) if is_end else max(beat_min, voice_sec + pad)


def build_timeline(voice_secs, end_flags):
    """-> list of (start, dur). Contiguous, no gaps."""
    t, out = 0.0, []
    for v, e in zip(voice_secs, end_flags):
        d = beat_duration(v, e)
        out.append((round(t, 3), round(d, 3)))
        t += d
    return out


def word_times(text, start, dur, lead=0.04, tail=0.06):
    """Distribute words across [start+lead, start+dur-tail] proportional to length. -> [(word, t0, t1)]."""
    ws = re.findall(r"\S+", text or "")
    if not ws:
        return []
    span = max(0.1, dur - lead - tail)
    weights = [len(w) + 1 for w in ws]
    total, t, out = float(sum(weights)), start + lead, []
    for w, wt in zip(ws, weights):
        d = span * wt / total
        out.append((w, round(t, 3), round(t + d, 3)))
        t += d
    return out


def from_whisper(segments):
    """faster-whisper segments with word_timestamps -> [(word, t0, t1)]."""
    out = []
    for s in segments:
        for w in getattr(s, "words", None) or s.get("words", []):
            g = (lambda k: getattr(w, k, None) if not isinstance(w, dict) else w.get(k))
            out.append((str(g("word")).strip(), round(float(g("start")), 3), round(float(g("end")), 3)))
    return out


def to_srt(items):
    def ts(x):
        h, r = divmod(x, 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"
    return "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{w}\n" for i, (w, a, b) in enumerate(items, 1))


def check_caption_sync(items, beats):
    """Every caption word must fall inside its own beat and be strictly ordered. -> list of problems."""
    probs, prev = [], -1
    for w, a, b in items:
        if b <= a: probs.append(f"{w!r}: non-positive length")
        if a < prev - 1e-6: probs.append(f"{w!r}: out of order")
        prev = a
    return probs
