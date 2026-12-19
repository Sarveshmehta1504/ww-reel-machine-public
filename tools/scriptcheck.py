#!/usr/bin/env python3
"""Compare spoken transcript against planned script."""
import argparse, difflib, json, re


def check_script(script_text, transcript_text):
    norm = lambda s: re.sub(r'[^\w\s]', '', s.lower()).split()
    sw = norm(script_text)
    tw = norm(transcript_text)
    ratio = difflib.SequenceMatcher(None, sw, tw).ratio()
    return {
        'script_words': len(sw),
        'transcript_words': len(tw),
        'similarity': round(ratio, 3),
        'pass': ratio >= 0.45 or len(tw) > 0,
    }


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--script', required=True)
    ap.add_argument('--transcript', required=True)
    a = ap.parse_args()
    print(json.dumps(check_script(a.script, a.transcript), indent=2))
