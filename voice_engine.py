#!/usr/bin/env python3
"""Unified Pro Voice Engine for Gujarati (gu-IN), Hindi (hi-IN), and English (en-IN).

Backends (in recommended quality order for Indian languages):
1. sarvam        - Sarvam AI Bulbul v3/v4 (https://api.sarvam.ai/text-to-speech). Best native
                   Gujarati, Hindi, English & code-mixed (Gujlish/Hinglish) realism. Free ₹100 signup credit.
2. elevenlabs_web - ElevenLabs Web UI via Playwright (eleven_web.py). Free access to native Gujarati
                   library voices (Hetalben, Rinkal, Aarika, Ravi Bhai) after one-time Chrome login.
3. indic_parler  - AI4Bharat Indic-Parler-TTS (100% free local open-source on Apple Silicon MPS/MLX).
4. elevenlabs    - ElevenLabs REST API (eleven_v3 / eleven_multilingual_v2).
5. edge          - Microsoft Edge Neural TTS (unlimited offline-free fallback).
"""
import argparse, asyncio, base64, json, os, pathlib, re, subprocess, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
if (ROOT / '.env').exists():
    for _ln in (ROOT / '.env').read_text().splitlines():
        _ln = _ln.split('#', 1)[0].strip()
        if '=' in _ln:
            _k, _v = _ln.split('=', 1)
            os.environ.setdefault(_k.strip(), _v.strip())

GU_ACRONYMS = {
    'HUID': 'એચ યુ આઈ ડી',
    'BIS': 'બી આઈ એસ',
    'ISO': 'આઈ એસ ઓ',
    'KDM': 'કે ડી એમ',
    'CRM': 'સી આર એમ',
    'POS': 'પી ઓ એસ',
    'ERP': 'ઈ આર પી',
    'API': 'એ પી આઈ',
    'GST': 'જી એસ ટી',
    'UPI': 'યુ પી આઈ',
    'QR': 'ક્યુ આર',
    'AI': 'એ આઈ',
    'DM': 'ડી એમ',
}

GU_PHRASES = [
    (r"Government of India[’']?s", 'ગવર્નમેન્ટ ઓફ ઇન્ડિયાની'),
    (r'\bVerify\s+HUID\b', 'વેરિફાય એચ યુ આઈ ડી'),
    (r'\bBIS\s+CARE\s+App\b', 'બી આઈ એસ કેર એપ'),
    (r'\bHallmarked\s+Gold\s+Ornaments\b', 'હોલમાર્ક્ડ ગોલ્ડ ઓર્નામેન્ટ્સ'),
    (r'\bSince\s+1998\b', 'સિન્સ નાઇન્ટીન નાઇન્ટી એઇટ'),
    (r'\b1998\b', 'નાઇન્ટીન નાઇન્ટી એઇટ'),
    (r'\b22\s*(?:કેરેટ|K)\b', 'બાવીસ કેરેટ'),
    (r'\b6\s+અંકનો\b', 'છ અંકનો'),
]


def normalize_tts_text(text, lang='gu'):
    """Spell out acronyms (HUID, BIS, etc.) letter-by-letter & normalize phrases for natural TTS speech."""
    out = text
    if lang == 'gu':
        for pat, rep in GU_PHRASES:
            out = re.sub(pat, rep, out, flags=re.IGNORECASE)
        for acr, spell in GU_ACRONYMS.items():
            out = re.sub(rf'\b{acr}\b', spell, out)
    else:
        for acr in GU_ACRONYMS:
            spaced = '. '.join(list(acr)) + '.'
            out = re.sub(rf'\b{acr}\b', spaced, out)
    return out

LANG_MAP = {
    'gu': {'sarvam': 'gu-IN', 'edge': 'gu-IN-DhwaniNeural'},
    'hi': {'sarvam': 'hi-IN', 'edge': 'hi-IN-MadhurNeural'},
    'en': {'sarvam': 'en-IN', 'edge': 'en-IN-NeerjaNeural'},
}


def tts_sarvam(text, out_path, lang='gu', speaker='priya', model='bulbul:v3', pace=1.0):
    """Synthesize via Sarvam AI Bulbul v3 TTS (native Gujarati/Hindi/English + code-mixing)."""
    key = os.environ.get('SARVAM_API_KEY', '').strip()
    if not key:
        raise RuntimeError('SARVAM_API_KEY not set in .env (claim free ₹100 credit at https://dashboard.sarvam.ai)')
    lang_code = LANG_MAP.get(lang, LANG_MAP['gu'])['sarvam']
    sp = os.environ.get('SARVAM_SPEAKER', speaker).strip() or speaker
    payload = json.dumps({
        'text': text,
        'target_language_code': lang_code,
        'speaker': sp,
        'model': model,
        'pace': pace,
    }).encode()
    req = urllib.request.Request(
        'https://api.sarvam.ai/text-to-speech',
        data=payload,
        headers={'api-subscription-key': key, 'Content-Type': 'application/json'},
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=60).read())
    audio_b64 = resp['audios'][0]
    raw_wav = pathlib.Path(out_path).with_suffix('.sarvam.wav')
    raw_wav.write_bytes(base64.b64decode(audio_b64))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(raw_wav), '-ar', '44100', '-ac', '1', str(out_path)], check=True)
    raw_wav.unlink(missing_ok=True)
    return str(out_path)


FISH_DEFAULT_VOICES = {
    'gu': '28da9950c356460a92dc6468defb9c29',  # Energetic Gujarati Female
    'hi': '2e88923b8e4c4b49b9595397d7d6ccbc',  # Hindi
    'en': '28da9950c356460a92dc6468defb9c29',  # Indian English
}


def tts_fish_audio(text, out_path, reference_id=None, model='s2.1-pro-free', lang='gu'):
    """Synthesize via Fish Audio REST API (auto-falls back to s2.1-pro-free on 402)."""
    import urllib.error
    key = os.environ.get('FISH_API_KEY', '').strip()
    if not key:
        raise RuntimeError('FISH_API_KEY not set in .env')
    ref = reference_id or os.environ.get('FISH_REFERENCE_ID', '').strip() or FISH_DEFAULT_VOICES.get(lang)
    body = {'text': text, 'format': 'mp3', 'mp3_bitrate': 192}
    if ref:
        body['reference_id'] = ref
    req_model = os.environ.get('FISH_MODEL', model).strip() or model
    models_to_try = [req_model, 's2.1-pro-free'] if req_model != 's2.1-pro-free' else ['s2.1-pro-free']
    for m in models_to_try:
        for try_ref in ([ref, FISH_DEFAULT_VOICES.get(lang)] if ref and ref != FISH_DEFAULT_VOICES.get(lang) else [ref]):
            if try_ref:
                body['reference_id'] = try_ref
            req = urllib.request.Request(
                'https://api.fish.audio/v1/tts',
                data=json.dumps(body).encode(),
                headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json', 'model': m},
            )
            try:
                pathlib.Path(out_path).write_bytes(urllib.request.urlopen(req, timeout=60).read())
                return str(out_path)
            except urllib.error.HTTPError as e:
                if e.code == 400:
                    continue
                if e.code == 402 and m != 's2.1-pro-free':
                    break
                raise
    raise RuntimeError('Fish Audio synthesis failed after model/reference fallbacks')
    return str(out_path)


def tts_indic_parler(text, out_path, lang='gu', description=None):
    """Synthesize 100% locally via AI4Bharat Indic-Parler-TTS on Apple Silicon MPS or CPU."""
    import torch, soundfile as sf
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    repo = 'ai4bharat/indic-parler-tts'
    tok = AutoTokenizer.from_pretrained(repo)
    model = ParlerTTSForConditionalGeneration.from_pretrained(repo).to(device)
    desc = description or 'A warm, expressive female speaker delivers clear narration at a lively pace with studio acoustic quality.'
    inp = tok(desc, return_tensors='pt').to(device)
    pmp = tok(text, return_tensors='pt').to(device)
    with torch.no_grad():
        gen = model.generate(input_ids=inp.input_ids, prompt_input_ids=pmp.input_ids)
    wav = gen.cpu().numpy().squeeze()
    sf.write(str(out_path), wav, model.config.sampling_rate)
    return str(out_path)


def tts_pocket_gujarati(text, out_path, ref_wav=None):
    """100% free GPU Gujarati voice-cloning TTS via meeeetxd/gujarati-pocket-tts Space."""
    import shutil
    from gradio_client import Client, handle_file
    ref = pathlib.Path(ref_wav) if ref_wav else (ROOT / 'assets' / 'voice_refs' / 'gu_female_ref.wav')
    if not ref.exists():
        raise RuntimeError(f'Reference voice not found: {ref}')
    hf_tok = os.environ.get('HF_TOKEN', '').strip() or None
    c = Client('meeeetxd/gujarati-pocket-tts', hf_token=hf_tok, verbose=False)
    res = c.predict(text=text, voice_audio=handle_file(str(ref)), api_name='/synthesize')
    out_p = pathlib.Path(out_path)
    if out_p.suffix.lower() == '.mp3':
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(res[0]), '-c:a', 'libmp3lame', '-b:a', '192k', str(out_p)], check=True)
    else:
        shutil.copy(res[0], out_p)
    return str(out_p)


def tts_elevenlabs_web(text, out_path):
    import voices
    voices.tts(text, out_path, backend='elevenlabs_web')
    return str(out_path)


def tts_elevenlabs(text, out_path, voice_id=None, model_id='eleven_v3'):
    import voices
    voices.tts(text, out_path, voice=voice_id, backend='elevenlabs', model=model_id)
    return str(out_path)


def tts_edge(text, out_path, lang='gu', rate='+10%'):
    import edge_tts
    voice = LANG_MAP.get(lang, LANG_MAP['gu'])['edge']
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(out_path)))
    return str(out_path)


def synthesize(text, out_path, backend='auto', lang='gu'):
    """Auto-select best available realistic backend for the requested language."""
    spoken_text = normalize_tts_text(text, lang=lang)
    if backend == 'auto':
        import eleven_web
        if os.environ.get('SARVAM_API_KEY', '').strip():
            backend = 'sarvam'
        elif eleven_web.saved_accounts():
            backend = 'elevenlabs_web'
        elif os.environ.get('FISH_API_KEY', '').strip():
            backend = 'fish'
        else:
            try:
                __import__('parler_tts')
                backend = 'indic_parler'
            except ImportError:
                backend = 'edge'

    dispatch = {
        'sarvam': lambda: tts_sarvam(spoken_text, out_path, lang=lang),
        'fish': lambda: tts_fish_audio(spoken_text, out_path, lang=lang),
        'pocket_gu': lambda: tts_pocket_gujarati(spoken_text, out_path),
        'elevenlabs_web': lambda: tts_elevenlabs_web(spoken_text, out_path),
        'indic_parler': lambda: tts_indic_parler(spoken_text, out_path, lang=lang),
        'elevenlabs': lambda: tts_elevenlabs(spoken_text, out_path),
        'edge': lambda: tts_edge(spoken_text, out_path, lang=lang),
    }
    if backend not in dispatch:
        raise ValueError(f'Unknown voice backend: {backend}')
    return {'backend': backend, 'lang': lang, 'spoken_text': spoken_text, 'output': dispatch[backend]()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Unified Pro Voice Engine (Gujarati / Hindi / English)')
    ap.add_argument('text')
    ap.add_argument('output')
    ap.add_argument('--lang', choices=['gu', 'hi', 'en'], default='gu')
    ap.add_argument('--backend', choices=['auto', 'sarvam', 'fish', 'pocket_gu', 'elevenlabs_web', 'indic_parler', 'elevenlabs', 'edge'], default='auto')
    a = ap.parse_args()
    print(json.dumps(synthesize(a.text, a.output, a.backend, a.lang), indent=2))
