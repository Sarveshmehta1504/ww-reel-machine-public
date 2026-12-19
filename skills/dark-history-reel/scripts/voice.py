#!/usr/bin/env python3
"""The narrator. In this format only the HOOK is spoken (one sentence, 3-5 s); the rest of the story is told in captions
over the music. Speaks plan["hook"] and writes every word's timing (the hook captions appear word by word on it).

  python3 voice.py runs/x/plan.json            -> runs/x/voice.mp3 + runs/x/words.json  (cached: skips if text unchanged)

Providers (plan "voice": {"provider": ...}):
  elevenlabs (default)  needs ELEVENLABS_API_KEY (env, or a line ELEVENLABS_API_KEY=... in .env next to the plan).
                        Uses /v1/text-to-speech/<voice>/with-timestamps, so every word has its exact start/end.
                        A hook is ~60 characters = about 60 credits.
  say                   macOS built-in voice, $0, no key. Word times are estimated from word length (good enough
                        for captions; check the stills).
"""
import base64, hashlib, json, os, re, subprocess, sys, urllib.request

TOKEN = re.compile(r'\S+')
DEFAULT_VOICE = 'nPczCjzI2devNBz1zQrb'  # "Brian" premade voice: deep, calm narrator, available on every account


def text_of(plan):
    return plan['hook'].strip()


def api_key(run_dir):
    k = os.environ.get('ELEVENLABS_API_KEY')
    if k:
        return k
    for p in (os.path.join(run_dir, '.env'), os.path.join(os.getcwd(), '.env')):
        if os.path.exists(p):
            for ln in open(p):
                if ln.startswith('ELEVENLABS_API_KEY='):
                    return ln.split('=', 1)[1].strip().strip('"\'')
    return None


def words_from_chars(text, chars, starts, ends):
    words, cur, cs, ce = [], '', None, None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append(dict(w=cur, start=cs, end=ce))
            cur, cs = '', None
            continue
        if cs is None:
            cs = s
        cur += ch
        ce = e
    if cur:
        words.append(dict(w=cur, start=cs, end=ce))
    return words


def elevenlabs(text, voice, out_mp3, key):
    vid = voice.get('voice') or voice.get('voice_id') or DEFAULT_VOICE
    body = dict(text=text, model_id=voice.get('model', 'eleven_multilingual_v2'),
                voice_settings=dict(stability=voice.get('stability', 0.45), similarity_boost=voice.get('similarity', 0.8),
                                    style=voice.get('style', 0.15), use_speaker_boost=True, speed=voice.get('speed', 1.0)))
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128',
                                 data=json.dumps(body).encode(), headers={'xi-api-key': key, 'content-type': 'application/json'})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    open(out_mp3, 'wb').write(base64.b64decode(d['audio_base64']))
    al = d.get('alignment') or d.get('normalized_alignment')
    return words_from_chars(text, al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds'])


def mac_say(text, voice, out_mp3):
    aiff = out_mp3[:-4] + '.aiff'
    rate = str(voice.get('rate', 185))
    args = ['say', '-r', rate, '-o', aiff]
    if voice.get('name'):
        args += ['-v', voice['name']]
    subprocess.run(args + [text], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', aiff, '-ar', '44100', '-b:a', '160k', out_mp3], check=True)
    os.remove(aiff)
    dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-of', 'json', out_mp3],
                                          capture_output=True, text=True).stdout)['format']['duration'])
    toks = TOKEN.findall(text)
    # weight = letters + a pause after punctuation
    wts = [len(re.sub(r'[^A-Za-z0-9]', '', w)) + 2 + (5 if w[-1] in '.!?' else 3 if w[-1] in ',:;' else 0) for w in toks]
    tot = sum(wts)
    t, words = 0.05, []
    for w, k in zip(toks, wts):
        span = (dur - 0.2) * k / tot
        words.append(dict(w=w, start=round(t, 3), end=round(t + span * 0.8, 3)))
        t += span
    return words


def main():
    plan_path = sys.argv[1]
    run = os.path.dirname(os.path.abspath(plan_path))
    plan = json.load(open(plan_path))
    voice = plan.get('voice', {})
    text = text_of(plan)
    h = hashlib.sha1((text + json.dumps(voice, sort_keys=True)).encode()).hexdigest()[:12]
    out_mp3, out_w = os.path.join(run, 'voice.mp3'), os.path.join(run, 'words.json')
    if os.path.exists(out_w) and json.load(open(out_w)).get('hash') == h and os.path.exists(out_mp3):
        print('voice cached:', out_mp3)
        return
    prov = voice.get('provider', 'elevenlabs')
    print(f'speaking {len(text)} characters with {prov}...')
    if prov == 'say':
        words = mac_say(text, voice, out_mp3)
    else:
        key = api_key(run)
        if not key:
            sys.exit('No ELEVENLABS_API_KEY. Set it (env or .env), or use "voice": {"provider": "say"} for the free Mac voice.')
        words = elevenlabs(text, voice, out_mp3, key)
    n = len(TOKEN.findall(text))
    if len(words) != n:
        sys.exit(f'alignment gave {len(words)} words, text has {n}')
    json.dump(dict(hash=h, chars=len(text), provider=prov, words=words), open(out_w, 'w'), indent=1)
    print(f'wrote {out_mp3} + words.json ({len(words)} words, {words[-1]["end"]:.1f} s)')


if __name__ == '__main__':
    main()
