#!/usr/bin/env python3
"""Outlier finder: ranks public YouTube Shorts / channels by multiple over channel median."""
import argparse, json, pathlib, statistics, subprocess


def find_outliers(query_or_channel, limit=12, out_json=None):
    target = query_or_channel if query_or_channel.startswith('http') else f'ytsearch{limit}:{query_or_channel}'
    res = subprocess.run([
        'yt-dlp', '--flat-playlist', '--dump-single-json', '--no-warnings', target
    ], capture_output=True, text=True, timeout=45)
    if res.returncode != 0 or not res.stdout.strip():
        return {'query': query_or_channel, 'outliers': []}

    data = json.loads(res.stdout)
    entries = data.get('entries', [])
    views = [e.get('view_count') or 0 for e in entries if (e.get('view_count') or 0) > 0]
    med = statistics.median(views) if views else 1

    ranked = []
    for e in entries:
        vc = e.get('view_count') or 0
        if vc <= 0:
            continue
        ranked.append({
            'id': e.get('id', ''),
            'title': e.get('title', ''),
            'channel': e.get('channel') or e.get('uploader', ''),
            'views': vc,
            'median_views': int(med),
            'outlier_multiple': round(vc / max(1, med), 2),
            'url': e.get('url') or f"https://www.youtube.com/watch?v={e.get('id', '')}",
        })
    ranked.sort(key=lambda x: x['outlier_multiple'], reverse=True)
    rep = {'query': query_or_channel, 'median_views': int(med), 'outliers': ranked[:limit]}
    if out_json:
        pathlib.Path(out_json).write_text(json.dumps(rep, ensure_ascii=False, indent=2))
    return rep


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('query')
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    print(json.dumps(find_outliers(a.query, a.limit, a.out or None), ensure_ascii=False, indent=2))
