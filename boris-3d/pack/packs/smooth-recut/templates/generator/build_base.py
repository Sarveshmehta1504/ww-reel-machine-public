# build.py - generates index.html for the full edit from word timings + beat list.
# Doctrine: editing-style.md. Motion: motion/smooth.js. Canvas 1920x1080.
import json, re, html as H

W = json.load(open('words.json', encoding='utf-8'))
DUR = 58.83
INTRO_END = 0.0

def norm(s): return re.sub(r"[^a-z0-9/.]", "", s.lower()).rstrip(".")
CUR = [INTRO_END]
def find(phrase, after=None):
    """return (start,end) of first occurrence of phrase after time (default: running cursor - 12 s)"""
    if after is None: after = CUR[0] - 30
    ph = [norm(p) for p in phrase.split()]
    n = len(ph)
    for i in range(len(W) - n + 1):
        if W[i]['s'] < after: continue
        def m(a,b): return a==b or (len(b)>=3 and a.startswith(b)) or (len(a)>=4 and b.startswith(a)) or (len(b)>=2 and a.startswith(b) and len(a)<=len(b)+1)
        if all(m(norm(W[i+k]['w']), ph[k]) for k in range(n) if ph[k]):
            CUR[0] = max(CUR[0], W[i]['s'])
            return (W[i]['s'], W[i+n-1]['e'])
    raise SystemExit(f'phrase not found: {phrase!r} after {after}')
def ws(phrase, after=None): return find(phrase, after)[0]
def we(phrase, after=None): return find(phrase, after)[1]
def js(s): return json.dumps(s)

SC, JS = [], []
_id = [0]
def nid(p='e'):
    _id[0] += 1; return f'{p}{_id[0]}'

def scene_untimed(start, end, inner):
    i = nid('s')
    SC.append(f'<div class="scene" id="{i}">{inner}</div>')
    JS.append(f'tl.set("#{i}",{{autoAlpha:0}},0);tl.set("#{i}",{{autoAlpha:1}},q({start:.3f}));tl.set("#{i}",{{autoAlpha:0}},q({end:.3f}));')
    return i
def scene(start, end, inner, extra=''):
    i = nid('s')
    if end - start > 16: print(f'WARN long scene {i}: {start:.1f}-{end:.1f} ({end-start:.1f}s)')
    SC.append(f'<div class="scene clip" id="{i}" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="1" {extra}>{inner}</div>')
    return i

# ───────── primitives ─────────
def caption(text, t0, t1, pos='l', size=54, color='#fff', y=None, words_at=None, exit='up'):
    """Montserrat bold caption, words landing on their spoken times if words_at given."""
    i = nid('c')
    style = {'l': 'left:110px;width:540px;', 'r': 'left:1300px;width:520px;', 'tl': 'left:130px;width:700px;top:120px;',
             'tr': 'left:1180px;width:640px;top:120px;', 'bl': 'left:130px;width:800px;top:820px;', 'br': 'left:1000px;width:800px;top:820px;text-align:right;',
             'c': 'left:0;right:0;text-align:center;top:860px;'}[pos]
    if pos in ('l', 'r'): style += f'top:{y or 520}px;transform:translateY(-50%);'
    inner = f'<div class="n"><div class="cap" id="{i}" style="{style}font-size:{size}px;color:{color}">{text}</div></div>'
    s = scene(t0 - 0.05, t1 + 0.45, inner)
    if words_at:
        JS.append(f'(function(){{const el=document.querySelector("#{i}");const ws=S.words(el);const at={js(words_at)};ws.forEach((w,k)=>{{tl.fromTo(w,{{yPercent:90,opacity:0,filter:"blur(0.12em)"}},{{yPercent:0,opacity:1,filter:"blur(0em)",duration:0.5,ease:"snapOut"}},q(at[Math.min(k,at.length-1)]));}});}})();')
    else:
        JS.append(f'S.ramp(tl,"#{i}",{t0:.3f});')
    JS.append(f'S.drift(tl,"#{s} .n",{t0+0.5:.3f},{max(0.6, t1-t0-0.3):.3f},{{y:-10}});')
    JS.append(f'S.rampOut(tl,"#{i}",{t1+0.05:.3f});')
    return i

def hand(text, t0, t1, x, y, rot=-4, size=66, color='#FFD60A', zoom=None):
    """yellow tilted call-outs disabled per user."""
    return
    i = nid('h')
    inner = f'<div class="n"><div class="hand" id="{i}" style="left:{x}px;top:{y}px;transform:rotate({rot}deg);font-size:{size}px;color:{color}">{text}</div></div>'
    s = scene(t0 - 0.05, t1 + 0.4, inner)
    JS.append(f'S.ramp(tl,"#{i}",{t0:.3f},{{dur:0.45,stagger:0.07}});')
    JS.append(f'S.drift(tl,"#{s} .n",{t0+0.4:.3f},{max(0.5,t1-t0-0.2):.3f},{{y:-8,rotation:{-rot*0.15}}});')
    JS.append(f'S.rampOut(tl,"#{i}",{t1:.3f},{{dur:0.32}});')
    if zoom:
        ox, oy, sc = zoom
        JS.append(f'S.punchIn(tl,{t0-0.05:.3f},{{scale:{sc},dur:0.45,driftTo:1.012,driftDur:{max(0.8,t1-t0):.2f},origin:"{ox}% {oy}%"}});')
        JS.append(f'S.zoomOut(tl,{t1-0.1:.3f},{{dur:0.6}});')

def jump(t, scale, ox=48, oy=40):
    JS.append(f'tl.set("#vidcut",{{scale:{scale},transformOrigin:"{ox}% {oy}%"}},q({t:.3f}));')

def punch(t0, t1, scale=1.03, ox=48, oy=40):
    JS.append(f'S.punchIn(tl,{t0:.3f},{{scale:{scale},dur:0.6,driftTo:1.008,driftDur:{max(1,t1-t0-0.7):.2f},origin:"{ox}% {oy}%"}});S.zoomOut(tl,{t1-0.7:.3f},{{dur:0.7}});')

def stepcard(n, title, sub, icon, t0, t1):
    i = nid('st')
    inner = f'''<div class="stepcard" id="{i}">
      <div class="st-l" id="{i}-l">STEP</div><div class="st-n" id="{i}-n">{n}</div>
      <div class="st-c"><div class="st-ico" id="{i}-i">{icon}</div><div class="st-t" id="{i}-t">{title}</div><div class="st-s" id="{i}-s">{sub}</div></div></div>'''
    s = scene(t0, t1 + 0.55, inner)
    JS.append(f'''tl.fromTo("#{i}",{{yPercent:100}},{{yPercent:0,duration:0.7,ease:"snapOut"}},q({t0:.3f}));
S.ramp(tl,"#{i}-l",{t0+0.35:.3f},{{dur:0.4}});S.ramp(tl,"#{i}-n",{t0+0.4:.3f},{{dur:0.4}});
S.cardIn(tl,"#{i}-i",{t0+0.45:.3f},{{dir:"down",dist:120,dur:0.8}});S.ramp(tl,"#{i}-t",{t0+0.7:.3f},{{scaleHit:true}});S.ramp(tl,"#{i}-s",{t0+1.0:.3f},{{dur:0.45,stagger:0.05}});
S.drift(tl,"#{i}-i",{t0+1.2:.3f},{max(0.8,t1-t0-1.2):.2f},{{y:-10}});
tl.to("#{i}",{{yPercent:-100,duration:0.5,ease:"exitIn"}},q({t1:.3f}));''')
    jump(t1 + 0.3, 1.0)

def uicard(t0, t1, pos, inner_html, rows=None, w=None, dir=None, top=None):
    """dark glass card with optional rows revealed at times. rows: [(rowHtml, time), ...]"""
    i = nid('u')
    if rows: t0 = max(t0, rows[0][1] - 0.5)
    col = {'l': 110, 'r': 1300}[pos]; w = w or (540 if pos == 'l' else 520)
    rows_html = ''.join(f'<div class="mask"><div class="urow" id="{i}-r{k}">{r}</div></div>' for k, (r, _) in enumerate(rows or []))
    inner = f'<div class="n"><div class="ucard" id="{i}" style="left:{col}px;width:{w}px;top:{top or 540}px;transform:translateY(-50%)">{inner_html}{rows_html}</div></div>'
    s = scene(t0 - 0.05, t1 + 0.5, inner)
    JS.append(f'S.cardIn(tl,"#{i}",{t0:.3f},{{dir:"{dir or pos}",dist:120,dur:0.8}});')
    for k, (_, tr) in enumerate(rows or []):
        JS.append(f'tl.set("#{i}-r{k}",{{opacity:0}},0);S.maskUp(tl,"#{i}-r{k}",{tr:.3f},{{dur:0.55}});')
    JS.append(f'S.drift(tl,"#{s} .n",{t0+0.6:.3f},{max(0.6,t1-t0-0.5):.2f},{{x:{-12 if pos=="l" else 12}}});')
    JS.append(f'S.cardOut(tl,"#{i}",{t1:.3f},{{dir:"{dir or pos}",dist:160,dur:0.45}});')
    return i

def cursor(scene_id, path, click_at=None, size=44):
    """oversized mac cursor moving through [(t,x,y),...] with mid ease; click at times."""
    i = nid('cur')
    SC[-1] = SC[-1].replace(f'id="{scene_id}"', f'id="{scene_id}"', 1)
    # append cursor into the last scene
    SC[-1] = SC[-1][:-6] + f'<div class="cursor" id="{i}" style="width:{size}px"><svg viewBox="0 0 24 24"><path d="M5 3l14 9-6 1.5L16 20l-3 1.5-3-6.5L5 19z" fill="#fff" stroke="#000" stroke-width="1.5" stroke-linejoin="round"/></svg></div></div>'
    t0, x0, y0 = path[0]
    JS.append(f'tl.set("#{i}",{{x:{x0},y:{y0},opacity:0}},0);tl.to("#{i}",{{opacity:1,duration:OP}},q({t0:.3f}));')
    for (t, x, y) in path[1:]:
        JS.append(f'tl.to("#{i}",{{x:{x},y:{y},duration:0.55,ease:"mid"}},q({t:.3f}));')
    for tc in (click_at or []):
        JS.append(f'tl.to("#{i}",{{scale:0.82,duration:f(4),ease:"snapOut",yoyo:true,repeat:1,transformOrigin:"20% 15%"}},q({tc:.3f}));')
    return i

def clickfx(x, y, t):
    """clean click ring at a point (Apple style)."""
    i = nid('ck')
    SC[-1] = SC[-1][:-6] + f'<div class="ring" id="{i}" style="left:{x}px;top:{y}px"></div></div>'
    JS.append(f'tl.fromTo("#{i}",{{scale:0.2,opacity:0.9}},{{scale:1.6,opacity:0,duration:0.5,ease:"snapOut"}},q({t:.3f}));')

PROMPT_VID = {'x': 460, 'y': -190, 'scale': 0.50}
def prompt_mode(t0, t1, text, type_start, type_end, notes=None, chip=None):
    """facecam shrinks to top-right window; dark Claude prompt panel types the text; cursor sends."""
    i = nid('p')
    lines = H.escape(text)
    chip_html = f'<span class="chip">{chip}</span> ' if chip else ''
    inner = f'''<div class="n"><div class="panel" id="{i}">
      <div class="p-head"><img src="img/claude-color.png" class="p-logo"/><span class="p-title">Claude Code</span><span class="p-model">Opus 5 · low</span></div>
      <div class="p-body"><span id="{i}-txt">{chip_html}</span><span class="caret" id="{i}-car"></span></div>
      <div class="p-foot"><span class="p-hint">local · ultraedit</span><div class="p-send" id="{i}-send"><svg viewBox="0 0 24 24"><path d="M12 19V5m0 0l-6 6m6-6l6 6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div>
    </div></div>'''
    s = scene(t0 - 0.05, t1 + 0.9, inner)
    JS.append(f'''S.move(tl,"#vid",{t0:.3f},{{scale:{PROMPT_VID["scale"]},x:{PROMPT_VID["x"]},y:{PROMPT_VID["y"]},borderRadius:28}},0.8);
S.cardIn(tl,"#{i}",{t0+0.25:.3f},{{dir:"left",dist:160,dur:0.85}});
(function(){{const full={js(text)};const el=document.querySelector("#{i}-txt");const pre=el.innerHTML;const o={{n:0}};
tl.to(o,{{n:full.length,duration:{type_end-type_start:.3f},ease:"none",onUpdate:()=>{{el.innerHTML=pre+full.slice(0,Math.round(o.n)).replace(/\\n/g,"<br>");}}}},q({type_start:.3f}));
tl.fromTo("#{i}-car",{{opacity:1}},{{opacity:0,duration:0.5,ease:"none",repeat:{int((t1-t0)*2)},yoyo:true}},q({t0:.3f}));}})();
S.drift(tl,"#{s} .n",{t0+1.0:.3f},{max(1,t1-t0-1.2):.2f},{{y:-8}});
S.react(tl,"#{i}-send",{type_end+0.35:.3f});
S.cardOut(tl,"#{i}",{t1:.3f},{{dir:"left",dist:200,dur:0.5}});
S.move(tl,"#vid",{t1+0.05:.3f},{{scale:1,x:0,y:0,borderRadius:0}},0.8);''')
    cursor(s, [(type_end + 0.1, 1120, 300), (type_end + 0.2, 640, 735)], click_at=[type_end + 0.75])
    clickfx(660, 748, type_end + 0.75)
    notes = sorted(notes or [], key=lambda n: n[1])
    for k, (txt, a, b, x, y, ox, oy) in enumerate(notes):
        if k + 1 < len(notes): b = min(b, notes[k+1][1] - 0.15)
        b = max(b, a + 0.9)
        x, y = 1180, 640
        hand(txt, a, b, x, y, size=56, zoom=None)
        # light punch on the facecam window region
        JS.append(f'tl.to("#vid",{{scale:{PROMPT_VID["scale"]*1.08:.3f},x:{PROMPT_VID["x"]+(ox-50)*-2:.0f},y:{PROMPT_VID["y"]+(oy-50)*-1.4:.0f},duration:0.5,ease:"snapOut"}},q({a-0.05:.3f}));tl.to("#vid",{{scale:{PROMPT_VID["scale"]},x:{PROMPT_VID["x"]},y:{PROMPT_VID["y"]},duration:0.6,ease:"mid"}},q({b-0.1:.3f}));')

def clip(src, t0, t1, media_start=0, mode='full', label=None, label2=None, src2=None):
    i = nid('v')
    vid_attr = f'id="{i}-vid"'; vid_attr2 = f'id="{i}-vid2"' 
    if mode == 'full':
        inner = f'<div class="n"><div class="vwrap full" id="{i}"><video {vid_attr} class="clip" src="{src}" muted playsinline data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" data-media-start="{media_start}" data-track-index="3"></video>{f"<div class=vlabel id={i}-lb>{label}</div>" if label else ""}</div></div>'
        s = scene_untimed(t0, t1 + 0.55, inner)
        JS.append(f'tl.fromTo("#{i}",{{yPercent:100}},{{yPercent:0,duration:0.65,ease:"snapOut"}},q({t0:.3f}));tl.to("#{i}",{{yPercent:-100,duration:0.5,ease:"exitIn"}},q({t1:.3f}));')
        if label: JS.append(f'S.ramp(tl,"#{i}-lb",{t0+0.5:.3f},{{dur:0.4,stagger:0.06}});')
    elif mode == 'pip':
        inner = f'<div class="n"><div class="vwrap pip" id="{i}"><video {vid_attr} class="clip" src="{src}" muted playsinline data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" data-media-start="{media_start}" data-track-index="3"></video>{f"<div class=vlabel id={i}-lb>{label}</div>" if label else ""}</div></div>'
        s = scene_untimed(t0 - 0.05, t1 + 0.5, inner)
        JS.append(f'S.cardIn(tl,"#{i}",{t0:.3f},{{dir:"right",dist:160,dur:0.8}});S.drift(tl,"#{s} .n",{t0+0.7:.3f},{max(0.8,t1-t0-0.8):.2f},{{y:-10}});S.cardOut(tl,"#{i}",{t1:.3f},{{dir:"right",dist:200,dur:0.45}});')
        if label: JS.append(f'S.ramp(tl,"#{i}-lb",{t0+0.4:.3f},{{dur:0.4,stagger:0.06}});')
    elif mode == 'compare':
        inner = f'''<div class="cmp" id="{i}">
          <div class="cmp-a" id="{i}-a"><video {vid_attr} class="clip" src="{src}" muted playsinline data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" data-media-start="{media_start}" data-track-index="3"></video><div class="vlabel" id="{i}-la">{label}</div></div>
          <div class="cmp-b" id="{i}-b"><video {vid_attr2} class="clip" src="{src2}" muted playsinline data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" data-media-start="{media_start}" data-track-index="3"></video><div class="vlabel" id="{i}-lb">{label2}</div></div></div>'''
        s = scene_untimed(t0, t1 + 0.55, inner)
        JS.append(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:OP,ease:"none"}},q({t0:.3f}));S.cardIn(tl,"#{i}-a",{t0:.3f},{{dir:"left",dist:200,dur:0.8}});S.cardIn(tl,"#{i}-b",{t0+0.12:.3f},{{dir:"right",dist:200,dur:0.8}});S.ramp(tl,"#{i}-la",{t0+0.6:.3f},{{dur:0.4}});S.ramp(tl,"#{i}-lb",{t0+0.75:.3f},{{dur:0.4}});S.cardOut(tl,"#{i}-a",{t1:.3f},{{dir:"left",dist:240}});S.cardOut(tl,"#{i}-b",{t1:.3f},{{dir:"right",dist:240}});')
    return i

def listcard(title, items, t0, t1, pos='bl', title_color='#FFD60A'):
    """reference-style list: italic hand title + white bullet lines appearing one by one."""
    i = nid('ls')
    left = 110 if pos == 'bl' else 1200
    rows = ''.join(f'<div class="mask"><div class="li" id="{i}-{k}">{txt}</div></div>' for k, (txt, _) in enumerate(items))
    inner = f'<div class="n"><div class="lst" id="{i}" style="left:{left}px"><div class="hand lst-t" id="{i}-t" style="color:{title_color}">{title}</div>{rows}</div></div>'
    s = scene(t0 - 0.05, t1 + 0.5, inner)
    JS.append(f'S.ramp(tl,"#{i}-t",{t0:.3f},{{dur:0.45,stagger:0.07}});')
    for k, (_, tk) in enumerate(items):
        JS.append(f'tl.set("#{i}-{k}",{{opacity:0}},0);S.maskUp(tl,"#{i}-{k}",{tk:.3f},{{dur:0.55}});')
    JS.append(f'S.drift(tl,"#{s} .n",{t0+0.6:.3f},{max(0.6,t1-t0-0.5):.2f},{{y:-8}});S.cardOut(tl,"#{i}",{t1:.3f},{{dir:"up",dist:140,dur:0.45}});')

def bigstat(txt, sub, t0, t1, pos='r'):
    i = nid('bs')
    left = 1300 if pos == 'r' else 110
    inner = f'<div class="n"><div class="bstat" id="{i}" style="left:{left}px"><div class="bs-n" id="{i}-n">{txt}</div><div class="bs-s" id="{i}-s">{sub}</div></div></div>'
    s = scene(t0 - 0.05, t1 + 0.45, inner)
    JS.append(f'S.ramp(tl,"#{i}-n",{t0:.3f},{{dur:0.5,stagger:0.06,scaleHit:true}});S.ramp(tl,"#{i}-s",{t0+0.35:.3f},{{dur:0.45,stagger:0.05}});S.drift(tl,"#{s} .n",{t0+0.6:.3f},{max(0.6,t1-t0-0.5):.2f},{{y:-10}});S.rampOut(tl,"#{i}-n",{t1:.3f});S.rampOut(tl,"#{i}-s",{t1+0.03:.3f});')

# icons - ultra-minimal Apple-style line SVGs (no shading)
ICO = {
 'folder': '<svg viewBox="0 0 64 64"><path d="M6 18a4 4 0 0 1 4-4h14l6 6h24a4 4 0 0 1 4 4v26a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linejoin="round"/></svg>',
 'refs': '<svg viewBox="0 0 64 64"><rect x="8" y="14" width="30" height="38" rx="4" fill="none" stroke="currentColor" stroke-width="3.5"/><rect x="24" y="8" width="30" height="38" rx="4" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M33 22l10 6-10 6z" fill="currentColor"/></svg>',
 'play': '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="26" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M26 21l18 11-18 11z" fill="currentColor"/></svg>',
 'bolt': '<svg viewBox="0 0 64 64"><path d="M36 6L14 36h16l-2 22 22-30H34z" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linejoin="round"/></svg>',
 'doc': '<svg viewBox="0 0 64 64"><path d="M16 6h22l12 12v40H16z" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linejoin="round"/><path d="M38 6v12h12M24 32h18M24 42h18" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/></svg>',
 'phone': '<svg viewBox="0 0 64 64"><rect x="18" y="4" width="28" height="56" rx="6" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M28 52h8" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/></svg>',
 'mic': '<svg viewBox="0 0 64 64"><rect x="24" y="6" width="16" height="30" rx="8" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M14 30a18 18 0 0 0 36 0M32 48v10M22 58h20" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round"/></svg>',
 'film': '<svg viewBox="0 0 64 64"><rect x="8" y="14" width="48" height="36" rx="4" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M8 24h48M8 40h48M20 14v36M44 14v36" stroke="currentColor" stroke-width="3"/></svg>',
 'img': '<svg viewBox="0 0 64 64"><rect x="8" y="12" width="48" height="40" rx="4" fill="none" stroke="currentColor" stroke-width="3.5"/><circle cx="22" cy="26" r="5" fill="currentColor"/><path d="M8 46l16-14 10 9 8-6 14 11" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linejoin="round"/></svg>',
 'check': '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="26" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M20 33l8 8 16-18" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 'terminal': '<svg viewBox="0 0 64 64"><rect x="6" y="12" width="52" height="40" rx="6" fill="none" stroke="currentColor" stroke-width="3.5"/><path d="M18 26l8 6-8 6M32 40h12" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}
def ico(k, size=28, color='#fff'): return f'<span class="ico" style="width:{size}px;height:{size}px;color:{color}">{ICO[k]}</span>'


def blank(label, t0, t1, x, y, w, h, kind='thumb', dir='right', sub='reference - to be added'):
    """blank reference placeholder: dashed glass box with a label; filled in later."""
    i = nid('bk')
    inner = f'''<div class="n"><div class="blank" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="bk-ico">{ICO["img" if kind!="doc" else "doc"]}</div><div class="bk-l">{label}</div><div class="bk-s">{sub}</div></div></div>'''
    s = scene(t0 - 0.05, t1 + 0.5, inner)
    JS.append(f'S.cardIn(tl,"#{i}",{t0:.3f},{{dir:"{dir}",dist:140,dur:0.8}});S.drift(tl,"#{s} .n",{t0+0.6:.3f},{max(0.6,t1-t0-0.5):.2f},{{y:-10}});S.cardOut(tl,"#{i}",{t1:.3f},{{dir:"{dir}",dist:180,dur:0.45}});')
    return i

def dim(t0, t1, amount=0.55):
    i = nid('dm')
    SC.append(f'<div class="scene clip" id="{i}" data-start="{t0-0.05:.3f}" data-duration="{t1-t0+0.5:.3f}" data-track-index="1"><div class="dimmer" id="{i}-d" style="background:rgba(0,0,0,{amount})"></div></div>')
    JS.append(f'tl.fromTo("#{i}-d",{{opacity:0}},{{opacity:1,duration:0.35,ease:"snapOut"}},q({t0:.3f}));tl.to("#{i}-d",{{opacity:0,duration:0.35,ease:"exitIn"}},q({t1:.3f}));')
def hero_blanks(items, t0, t1, w=520, h=300, gap=40, top=None):
    """centered row of big blank placeholders over a dimmed frame. items: [(label, sub, time, kind, accent)]"""
    dim(t0, t1)
    i = nid('hb'); n = len(items); total = n*w + (n-1)*gap; x0 = (1920-total)//2; y = top if top is not None else (1080-h)//2 - 40
    def media(k, it):
        src = it[5] if len(it) > 5 else None
        if not src: return f'<div class="bk-ico">{ICO["img" if it[3]!="doc" else "doc"]}</div><div class="bk-l" style="font-size:36px">{it[0]}</div>'
        if src.endswith('.mp4'): m = f'<video class="clip" id="{i}-{k}-v" src="{src}" muted playsinline data-start="{it[2]-0.05:.3f}" data-duration="{t1-it[2]+0.6:.3f}" data-track-index="{4+k}"></video>'
        else: m = f'<img src="{src}">'
        return m + f'<div class="ph-l">{it[0]}</div>'
    boxes = ''.join(f'<div class="blank{" ph" if len(it)>5 else ""}" id="{i}-{k}" style="left:{x0+k*(w+gap)}px;top:{y}px;width:{w}px;height:{h}px">{media(k,it)}</div>' for k,it in enumerate(items))
    hasv = any(len(it)>5 and it[5].endswith('.mp4') for it in items)
    sc = (scene_untimed if hasv else scene)(t0 - 0.05, t1 + 0.55, f'<div class="n">{boxes}</div>')
    for k,it in enumerate(items):
        tk=it[2]
        JS.append(f'tl.set("#{i}-{k}",{{opacity:0}},0);S.cardIn(tl,"#{i}-{k}",{tk:.3f},{{dir:"down",dist:90,dur:0.75}});')
    JS.append(f'S.drift(tl,"#{sc} .n",{t0+0.8:.3f},{max(0.6,t1-t0-0.7):.2f},{{y:-10}});')
    for k in range(n): JS.append(f'S.cardOut(tl,"#{i}-{k}",{t1:.3f},{{dir:"down",dist:120,dur:0.45}});')
    return i

# ═══════════════════ BEATS ═══════════════════
exec(open("beats.py",encoding="utf-8").read())

CSS = r'''
@font-face{font-family:"Montserrat";src:url("fonts/Montserrat-Bold.woff2") format("woff2");font-weight:700;font-display:block}
@font-face{font-family:"Montserrat";src:url("fonts/Montserrat-ExtraBold.woff2") format("woff2");font-weight:800;font-display:block}
@font-face{font-family:"Montserrat";src:url("fonts/Montserrat-SemiBold.woff2") format("woff2");font-weight:600;font-display:block}
@font-face{font-family:"Inter";src:url("fonts/Inter-400-latin.woff2") format("woff2");font-weight:400;font-display:block}
@font-face{font-family:"Inter";src:url("fonts/Inter-700-latin.woff2") format("woff2");font-weight:700;font-display:block}
@font-face{font-family:"Kalam";src:url("fonts/kalam-700.ttf") format("truetype");font-weight:700;font-display:block}
:root{--white:#fff;--lg:#e5e5ea;--mg:#8e8e93;--dg:#1c1c1e;--blue:#007aff;--green:#34c759;--orange:#ff9500;--red:#ff3b30;--yellow:#FFD60A;
--shadow:0 4px 14px rgba(0,0,0,.5);--card:rgba(28,28,30,.82);--stroke:rgba(255,255,255,.16)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:#000;font-family:"Montserrat","Inter",ui-sans-serif,system-ui,sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
#root{position:relative;width:1920px;height:1080px;overflow:hidden;background:#000}
.cam{position:absolute;inset:0;will-change:transform}
#stage{position:absolute;inset:0}
#vid{position:absolute;inset:0;overflow:hidden;will-change:transform;box-shadow:0 20px 60px rgba(0,0,0,.5)}
#vidcut{position:absolute;inset:0;will-change:transform}
#vid video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
#gfx{position:absolute;inset:0}
.scene{position:absolute;inset:0;pointer-events:none}
.n{position:absolute;inset:0}
.col-r{position:absolute;left:1300px;width:520px}
.mask{overflow:hidden;padding:4px 200px;margin:0 -200px}
.w{display:inline-block;white-space:pre;will-change:transform,opacity,filter}
.cap{position:absolute;font-weight:800;line-height:1.05;letter-spacing:-0.02em;text-shadow:var(--shadow)}
.hand{position:absolute;font-family:"Kalam",cursive;font-weight:700;line-height:1.05;text-shadow:0 3px 12px rgba(0,0,0,.55);white-space:nowrap}
.strike{position:relative;display:inline-block;font-size:60px;font-weight:800;text-shadow:var(--shadow);margin-bottom:14px}
.strike .ln{position:absolute;left:-6px;right:-6px;top:52%;height:7px;border-radius:4px;background:var(--red);transform-origin:left center}
.ucard{position:absolute;background:var(--card);backdrop-filter:blur(30px);border-radius:24px;box-shadow:0 16px 40px rgba(0,0,0,.4),inset 0 0 0 1.5px var(--stroke);padding:26px 30px;font-family:"Inter",sans-serif}
.urow{font-size:28px;font-weight:700;padding:11px 0;display:flex;align-items:center;gap:12px;border-top:1px solid rgba(255,255,255,.08)}
.urow:first-child{border-top:0}.dim{color:var(--mg);font-weight:400}
.fold-h{font-size:30px;font-weight:700;display:flex;align-items:center;gap:12px;padding-bottom:10px}
.ico{display:inline-flex;flex:none}.ico svg{width:100%;height:100%}
.win{font-family:"Inter",sans-serif}.win-bar{display:flex;align-items:center;gap:8px;padding-bottom:14px;color:var(--mg);font-size:20px}.win-bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3c}.win-bar span{margin-left:8px}
.win-tabs{display:flex;gap:26px;font-size:24px;color:var(--mg);border-bottom:1px solid rgba(255,255,255,.1);padding-bottom:12px}.win-tabs .tab-on{color:#fff;font-weight:700;border-bottom:3px solid var(--orange);margin-bottom:-14px;padding-bottom:12px}
.win-row{padding-top:16px;font-size:24px}.seg{display:inline-flex;background:rgba(255,255,255,.08);border-radius:10px;padding:4px}.seg b,.seg span{padding:6px 18px;border-radius:8px}.seg b{background:rgba(255,255,255,.16)}
.pick{display:inline-flex;align-items:center;gap:10px;background:rgba(255,255,255,.08);border-radius:10px;padding:10px 16px;font-weight:700}
.mdl{font-family:"Inter",sans-serif}.mdl-name{font-size:40px;font-weight:700}.mdl-lab{color:var(--mg);font-size:20px;margin-top:14px;text-transform:uppercase;letter-spacing:.12em}
.eff{display:flex;gap:6px;margin-top:8px;background:rgba(255,255,255,.08);border-radius:12px;padding:5px}.eff span{flex:1;text-align:center;padding:10px 0;border-radius:9px;font-size:22px;color:var(--mg)}.eff .on{background:var(--orange);color:#1b0d05;font-weight:700}
.term{font-family:ui-monospace,Menlo,monospace;font-size:24px}.term-bar{display:flex;gap:8px;padding-bottom:14px}.term-bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3c}.term-l{padding:6px 0}.pr{color:var(--green)}
.stepcard{position:absolute;inset:0;background:#f5f5f7;color:#1c1c1e;font-family:"Inter",sans-serif}
.st-l,.st-n{position:absolute;top:50%;transform:translateY(-50%);font-size:34px;font-weight:700;letter-spacing:.22em}.st-l{left:150px}.st-n{right:150px;font-style:italic;font-size:44px}
.st-c{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center}
.st-ico{width:150px;height:150px;margin:0 auto 34px;color:#1c1c1e}.st-ico .ico{width:100%;height:100%}
.st-t{font-family:"Montserrat";font-size:84px;font-weight:800;letter-spacing:-0.025em;line-height:1}.st-s{font-size:30px;color:#6e6e73;margin-top:22px}
.panel{position:absolute;left:100px;top:170px;width:1020px;background:rgba(20,20,22,.94);border-radius:26px;box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 0 0 1.5px var(--stroke);font-family:"Inter",sans-serif;overflow:hidden}
.p-head{display:flex;align-items:center;gap:14px;padding:22px 30px;border-bottom:1px solid rgba(255,255,255,.08)}.p-logo{width:34px;height:34px}.p-title{font-weight:700;font-size:24px}.p-model{margin-left:auto;color:var(--mg);font-size:20px}
.p-body{padding:30px 34px;font-size:31px;line-height:1.42;min-height:420px;color:#f2f2f7;font-weight:400}.chip{background:rgba(255,149,0,.18);color:var(--orange);border-radius:8px;padding:2px 10px;font-weight:700}
.caret{display:inline-block;width:3px;height:34px;background:#fff;vertical-align:-6px;margin-left:3px}
.p-foot{display:flex;align-items:center;padding:18px 30px;border-top:1px solid rgba(255,255,255,.08)}.p-hint{color:var(--mg);font-size:20px}.p-send{margin-left:auto;width:52px;height:52px;border-radius:50%;background:var(--orange);display:flex;align-items:center;justify-content:center}.p-send svg{width:28px;height:28px}
.cursor{position:absolute;left:0;top:0;filter:drop-shadow(0 6px 10px rgba(0,0,0,.5))}.cursor svg{width:100%;height:auto;display:block}
.ring{position:absolute;width:60px;height:60px;margin:-30px 0 0 -30px;border-radius:50%;border:4px solid #fff;opacity:0}
.vwrap{position:absolute;overflow:hidden;background:#000}.vwrap video{width:100%;height:100%;object-fit:cover}
.vwrap.full{inset:0}.vwrap.pip{left:1120px;top:120px;width:700px;height:394px;border-radius:22px;box-shadow:0 20px 60px rgba(0,0,0,.55),inset 0 0 0 1.5px var(--stroke)}
.vlabel{position:absolute;left:34px;top:26px;font-size:34px;font-weight:800;text-shadow:var(--shadow)}
.cmp{position:absolute;inset:0;background:#0b0b0c}.cmp-a,.cmp-b{position:absolute;top:150px;width:900px;height:506px;border-radius:22px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.55),inset 0 0 0 1.5px var(--stroke)}.cmp-a{left:50px}.cmp-b{left:970px}.cmp-a video,.cmp-b video{width:100%;height:100%;object-fit:cover}
.lst{position:absolute;top:90px;width:800px}.lst-t{position:relative;font-size:58px;margin-bottom:14px;white-space:nowrap}.li{font-size:34px;font-weight:700;padding:5px 0;text-shadow:var(--shadow)}.li::before{content:"-  ";color:var(--mg)}
.bstat{position:absolute;top:540px;transform:translateY(-50%);width:560px}.bs-n{font-size:150px;font-weight:800;letter-spacing:-0.04em;line-height:1;text-shadow:var(--shadow)}.bs-s{font-size:40px;font-weight:700;color:var(--lg);margin-top:8px;text-shadow:var(--shadow)}
.four{position:absolute;left:130px;top:420px}.four-t{font-size:92px;font-weight:800;letter-spacing:-0.03em;text-shadow:var(--shadow)}.four-p{display:flex;gap:16px;margin-top:22px}.four-p span{width:72px;height:72px;border-radius:50%;background:var(--orange);color:#1b0d05;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:800}
.zone{position:absolute;left:400px;top:40px;width:1120px;height:1000px;border:5px solid var(--yellow);border-radius:34px;box-shadow:0 0 0 2000px rgba(0,0,0,.28)}
.demo{position:absolute;left:1230px;top:300px;width:560px;height:110px;background:var(--card);border-radius:20px;box-shadow:inset 0 0 0 1.5px var(--stroke)}.demo-track{position:absolute;left:60px;right:60px;top:53px;height:4px;background:rgba(255,255,255,.15);border-radius:2px}.demo-dot{position:absolute;left:52px;top:37px;width:36px;height:36px;border-radius:50%;background:var(--orange)}
.twobox{display:flex;gap:16px}.twobox div{width:150px;height:96px;border-radius:16px;background:var(--card);box-shadow:inset 0 0 0 1.5px var(--stroke);display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:800}
.ph{border:none!important;background:#000!important;backdrop-filter:none!important;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.5)!important}.ph img,.ph video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.ph-l{position:absolute;left:16px;bottom:14px;padding:6px 14px;border-radius:10px;background:rgba(0,0,0,.6);backdrop-filter:blur(12px);font-size:22px;font-weight:700;letter-spacing:.02em;color:#fff}
.blank{position:absolute;border:3px dashed rgba(255,255,255,.38);border-radius:24px;background:rgba(28,28,30,.55);backdrop-filter:blur(20px);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;box-shadow:0 16px 40px rgba(0,0,0,.35)}.bk-ico{width:54px;height:54px;color:rgba(255,255,255,.55)}.bk-ico svg{width:100%;height:100%}.bk-l{font-size:30px;font-weight:800;letter-spacing:-0.01em}.bk-s{font-size:18px;color:#c7c7cc;font-family:Inter,sans-serif}
.dimmer{position:absolute;inset:0}
.subbtn{position:absolute;left:820px;top:860px;display:flex;align-items:center;gap:18px;background:#fff;color:#0f0f0f;border-radius:999px;padding:18px 44px 18px 30px;font-size:44px;font-weight:800;box-shadow:0 20px 50px rgba(0,0,0,.5)}.subbtn img{width:56px;height:56px}
'''
html_out = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
<head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/>
<!-- generated by build.py · doctrine: editing-style.md · motion: motion/smooth.js -->
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="30" data-width="1920" data-height="1080">
<div class="cam" id="cam-drift"><div class="cam" id="cam-snap"><div class="cam" id="cam-cut"><div id="stage">
  <div id="vid"><div id="vidcut"><video id="a-roll" class="clip" src="input-video.mp4" muted playsinline data-start="0" data-duration="{DUR}" data-track-index="0"></video></div></div>
  <div id="gfx">
{chr(10).join(SC)}
  </div>
</div></div></div></div>
<audio id="a-roll-audio" src="input-video.mp4" data-start="0" data-duration="{DUR}" data-track-index="9" data-volume="1"></audio>
<script src="vendor/gsap.min.js"></script>
<script src="motion/smooth.js"></script>
<script>
(function(){{
const S=SMOOTH,q=S.q,f=S.f,OP=S.OP;
const tl=gsap.timeline({{paused:true}});
tl.set(["#cam-snap","#cam-drift","#cam-cut"],{{transformOrigin:"48% 40%"}},0);
{chr(10).join(JS)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
}})();
</script>
</div></body></html>'''
open('index.html', 'w', encoding='utf-8').write(html_out)
print('scenes:', len(SC), 'js lines:', len(JS))
