"""Instagram growth engine: hook scoring, caption linting, humanizer, 7-day planner & comment triage."""
import datetime, json, pathlib, subprocess, sys, tempfile
from . import config

SKILLS = config.IG_SKILLS_DIR


def score_hooks(hooks_list):
    """Score one or more hook lines using instagram-agent-skill/hookscore.py."""
    hookscore_py = SKILLS / 'ig-reel' / 'hookscore.py'
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as tf:
        tf.write('\n'.join(h.strip() for h in hooks_list if h.strip()) + '\n')
        tpath = pathlib.Path(tf.name)
    try:
        res = subprocess.run([sys.executable, str(hookscore_py), str(tpath)], capture_output=True, text=True)
        return {'returncode': res.returncode, 'report': res.stdout.strip() or res.stderr.strip()}
    finally:
        tpath.unlink(missing_ok=True)


def lint_and_humanize_caption(caption_text):
    """Run instagram-agent-skill humanize.py + caption.py for 125-char feed preview."""
    humanize_py = SKILLS / 'ig-human' / 'humanize.py'
    caption_py = SKILLS / 'ig-caption' / 'caption.py'
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as tf:
        tf.write(caption_text.strip() + '\n')
        tpath = pathlib.Path(tf.name)
    try:
        h_res = subprocess.run([sys.executable, str(humanize_py), str(tpath)], capture_output=True, text=True)
        cleaned = h_res.stdout.strip() or caption_text.strip()
        tpath.write_text(cleaned + '\n')
        c_res = subprocess.run([sys.executable, str(caption_py), str(tpath)], capture_output=True, text=True)
        return {
            'original': caption_text.strip(),
            'humanized': cleaned,
            'feed_preview_125': cleaned.replace('\n', ' ')[:125],
            'caption_lint': c_res.stdout.strip() or c_res.stderr.strip(),
        }
    finally:
        tpath.unlink(missing_ok=True)


def build_weekly_plan(client_slug):
    """Generate a 7-day high-retention Instagram Reels + Carousel + Story growth plan."""
    c = config.load_client(client_slug)
    brand = c.get('name', client_slug)
    city = c.get('address_en', 'Sanand')
    phone = c.get('phone', '')
    today = datetime.date.today()

    pillars = [
        ('Reel (3D HUID Education)', 'સોનું તો ખરીદી લીધું… પણ HUID નંબર ચેક કર્યો?', 'HUID', 'Step-by-step BIS CARE App verification'),
        ('Reel (Swipe-to-Try)', 'કયું નેકલેસ તમારા લુક પર બેસ્ટ લાગશે?', 'BRIDAL', 'Interactive swipe carousel + real jewellery macro'),
        ('Carousel (5 Slides)', '22K vs 18K vs 24K — લગ્નસરા માટે સાચું શું?', 'PURITY', 'Saveable educational comparison guide'),
        ('Reel (Craftsmanship Reveal)', 'એક સ્કેચથી 22K ગોલ્ડ માસ્ટરપીસ સુધીની સફર', 'DESIGN', 'Pencil-to-gold reveal with real bridal set'),
        ('Story Sequence (3 Frames)', 'આજનો ગોલ્ડ રેટ & નવું કલેક્શન Poll', 'RATE', 'Interactive poll + DM keyword trigger'),
        ('Reel (Trust & Proof)', '૧૯૯૮ થી સાણંદનો અતૂટ વિશ્વાસ — 100% HUID', 'VISIT', 'Showroom heritage + customer trust'),
        ('Carousel (Buyer Checklist)', 'સોનું ખરીદતા પહેલા આ 4 વસ્તુ જરૂર ચેક કરો', 'CHECK', 'High-save buyer checklist for brides & families'),
    ]

    schedule = []
    for i, (fmt, hook, kw, angle) in enumerate(pillars):
        day = (today + datetime.timedelta(days=i)).isoformat()
        schedule.append({
            'date': day,
            'format': fmt,
            'hook': hook,
            'dm_keyword': kw,
            'angle': angle,
            'cta': f'Comment "{kw}" for details or visit {brand}, {city} ({phone})',
            'status': 'planned',
        })

    plan = {
        'client': client_slug,
        'brand': brand,
        'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'keyword_funnels': {
            'HUID': f'22K HUID Hallmarked Gold purity verification guide + {brand} ({city}) showroom details ({phone}).',
            'BRIDAL': f'Latest Lagnasara Bridal Collection photos & showroom appointment at {brand}, {city} ({phone}).',
            'RATE': f'Today’s 22K / 18K gold rate update from {brand}, {city}. Call/WhatsApp {phone}.',
        },
        'schedule': schedule,
    }
    out = config.client_dir(client_slug) / 'weekly_plan.json'
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    return plan, out


def classify_and_draft_replies(client_slug, comments):
    """Classify comments (keyword/lead/question/support/noise) and draft human-approved replies."""
    c = config.load_client(client_slug)
    brand = c.get('name', client_slug)
    city = c.get('address_gu', c.get('address_en', 'Sanand'))
    phone = c.get('phone', '')

    keywords = {'huid', 'rate', 'price', 'bridal', 'visit', 'address', 'purity', 'check', 'dm'}
    lead_words = ('shop', 'where', 'location', 'buy', 'order', 'kahan', 'kya', 'ketla', 'ગ્રામ', 'ભાવ', 'ક્યાં')
    question_words = ('?', 'kaise', 'how', 'kevi', 'કેવી', 'શું', 'ક્યારે')

    triaged = []
    for item in comments:
        txt = (item.get('text') or '').strip()
        low = txt.lower()
        user = item.get('username', 'viewer')

        if any(k == low or f' {k} ' in f' {low} ' for k in keywords):
            cat = 'keyword'
            reply = f'નમસ્તે @{user}! 🙏 વિગતો તમને DM માં મોકલી છે. વધુ માહિતી માટે {brand}, {city} ({phone}) પર સંપર્ક કરો.'
        elif any(w in low for w in lead_words):
            cat = 'lead'
            reply = f'નમસ્તે @{user}! ✨ {brand}, {city} ખાતે 100% 22K HUID Hallmarked દાગીના ઉપલબ્ધ છે. વધુ માહિતી માટે કૉલ/WhatsApp કરો: {phone}'
        elif any(w in low for w in question_words):
            cat = 'question'
            reply = f'ખૂબ સરસ પ્રશ્ન @{user}! દાગીના પરનો 6-અંકનો HUID નંબર BIS CARE App માં નાખીને તમે જાતે શુદ્ધતા ચેક કરી શકો છો. 💛'
        elif len(low) <= 3 or low in ('nice', 'super', 'good', 'wah'):
            cat = 'support'
            reply = f'ખૂબ ખૂબ આભાર @{user}! 🙏💛'
        else:
            cat = 'noise'
            reply = ''

        triaged.append({
            'id': item.get('id', ''),
            'username': user,
            'text': txt,
            'category': cat,
            'draft_reply': reply,
            'approved': False,
            'posted': False,
        })

    order = {'keyword': 0, 'lead': 1, 'question': 2, 'support': 3, 'noise': 4}
    triaged.sort(key=lambda x: order.get(x['category'], 9))
    out = config.client_dir(client_slug) / 'reply_queue.json'
    out.write_text(json.dumps({'client': client_slug, 'items': triaged}, ensure_ascii=False, indent=2))
    return triaged, out
