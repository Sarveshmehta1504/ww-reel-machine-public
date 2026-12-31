"""Read-only join of per-profile grid observations and local teardown cards."""
from voice import *
import json,csv,statistics,sqlite3,html,collections,zipfile
from PIL import Image
from statistics import median
notes=[
'Start on one roommate reacting. Pull wide to let the other roommate answer with a look. The new leader moves from a phone close-up to a shared living room.',
'Give a helper a concrete job. Let each follow-up question expose a rule the speaker forgot writing. Leave the last line dry.',
'Keep the viewer in second person. Repeat one object with a different implication on each appearance. The archived examples run several minutes, so this bus vignette is a compressed experiment.',
'Make the losing streak countable, then change what winning means. The new leader instead frames a fable as a two-way moral choice and uses a changing sky to mark time.',
'Introduce an impossible detail in a familiar place. Add evidence that makes both exits risky. Ask for a choice only after both costs are clear.',
'Show the failure count first, then the rule that sorts the mess. The new leader cuts from animated characters to a real settings panel before its keyword prompt.',
'Invite an early judgment about the supposed thief. Plant a clue, show its consequence, then let the owner change the rule.',
'Use a familiar office phrase and take it literally. The new leader alternates named colleagues in close-ups. Give the boss the last word.',
'Use a date as the first clue. An object from childhood carries the reveal. The new leader moves from a year card to a chart and a family decision.',
'Make an innocent object evidence of an old mistake. Ask which person deserves a call first, after the cost of waiting becomes clear.',
'Let viewers solve the easy calculation before introducing the missing condition. Keep cash and profit on screen together at the end.',
'Show a successful automation first. Let each new notification raise the personal cost, then have the assistant offer to solve the problem it made.',
'Repeat a visual signal so the viewer can predict the reply. Explain the signal once, then ask who started it.',
'Give the audience time to misread an ordinary gesture. Reveal the object and let the crowd repeat the gesture for a new reason.',
'Put a price on a simple shop rule and let a customer find the loophole. The grid leader alternates the shop, a calendar, a calculation and a two-person choice.'
]
grid=json.loads((out/'grid.json').read_text())
spots=json.loads((out/'spots.json').read_text())
conn=sqlite3.connect('file:'+str(root/'research/research.db')+'?mode=ro',uri=True)
conn.row_factory=sqlite3.Row
archive={r['code']:dict(r) for r in conn.execute("""SELECT replace(p.shortcode,'ig_','') code,creator_handle h,view_count old,fetched_at,round(duration_sec,2) duration,round(t.cuts_per_min,1) cpm,round(words_per_min) wpm,d.hook_type hook,word_count words FROM posts p JOIN teardowns t ON p.id=t.post_id LEFT JOIN reel_dna d ON p.id=d.post_id""")}
def number(s):
    if not s:return None
    s=s.replace(',','').lower()
    return round(float(s.rstrip('kmb'))*dict(k=1000,m=1000000,b=1000000000).get(s[-1],1))
def fmt(x):return f'{x:,.0f}' if x is not None else '—'
def url(h,k):return f'https://www.instagram.com/{h}/reel/{k}/'
rows=[]; cards=[]; sections=[]; done=[]; summary=[]; hooks=collections.defaultdict(list)
profiles=json.loads((root/'research/watchlist.json').read_text())['accounts']
for (i,title,lines,text,path,mp3),profile,note in zip(read(),profiles,notes,strict=True):
    h=profile['handle']; g=grid['profiles'][h]
    vals={k:number(v) for k,v in g.items() if v}
    base=median(vals.values()) if vals else None
    codes=set(g)|{k for k,r in archive.items() if r['h']==h}
    ranked=sorted(codes,key=lambda k:(-vals.get(k,-1),k))
    details=[]; measured=[]
    for k in ranked:
        a=archive.get(k,{}); b=spots.get(k,{}); v=vals.get(k)
        rel=round(v/base,2) if v is not None and base else None
        if a:measured.append(a)
        if a.get('hook') and rel!=None:hooks[a['hook']].append(rel)
        source=' + '.join(s for s,ok in [('grid',k in g),('archive',a),('five frames',b)] if ok)
        dur=a.get('duration') or b.get('seconds')
        row=dict(handle=h,code=k,url=url(h,k),source=source,snapshot=grid['at'],tile=g.get(k),views=v,median=base,multiple=rel,archive_views=a.get('old'),archived_at=a.get('fetched_at'),duration_sec=round(dur,2) if dur else None,cuts_per_min=a.get('cpm'),wpm=a.get('wpm') or None,hook_estimate=a.get('hook'),published=b.get('date'))
        rows.append(row)
        details.append(f'<tr><td><a href="{row["url"]}">{k}</a><td>{fmt(v)}<td>{str(rel)+"×" if rel!=None else "—"}<td>{fmt(dur)}<td>{a.get("hook") or "—"}<td>{source}</tr>')
    leader=ranked[0]; med=median(a['duration'] for a in measured)
    best=f'<a href="{url(h,leader)}">{fmt(vals[leader])} views</a> · {vals[leader]/base:.1f}× median' if vals else 'No visible counts'
    summary.append(f'| [@{h}]({profile["url"]}) | {len(vals)} | {fmt(base)} | '+(f'[{fmt(vals[leader])}]({url(h,leader)}) | {vals[leader]/base:.1f}×' if vals else '— | —')+f' | {len(measured)} | {med:.0f}s |')
    sections.append(f'### {i:02d}   {title} · @{h}\n\n{note}\n\nOpening line • {lines[0][1]}  \nFinal beat • {lines[-1][1]}\n')
    v=path/'final.mp4'; report=path/'check.json'; player=''
    if v.exists() and report.exists() and json.loads(report.read_text())['pass']:
        done.append(path)
        player=f'<video controls playsinline preload="none" poster="{i:02d}/cover.jpg" src="{i:02d}/final.mp4"></video>'
        if not (path/'cover.jpg').exists():subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','0.55','-i',str(v),'-frames:v','1','-vf','scale=432:768','-q:v','2',str(path/'cover.jpg')],check=True)
    cards.append(f'''<article>{player}<div><small>{i:02d} &nbsp; / &nbsp; @{h}</small><h2>{title}</h2>
    <p>{note}</p><p><b>{best}</b><br>{len(vals)} counts · {len(measured)} archived edits · {med:.0f}s typical archived length</p>
    <details><summary>Episode data and links</summary><div class="scroll"><table><tr><th>Reel<th>Views<th>Lift<th>Sec<th>Opening<th>Evidence</tr>{''.join(details)}</table></div></details></div></article>''')
with open(out/'episodes.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
total=sum(r['views'] is not None for r in rows); deep=sum('archive' in r['source'] for r in rows)
heading=f"{total} public view counts · {deep} archived breakdowns · {len(rows)} unique reels"
intro='The December 23 grid sample covers 14 accounts. The fifteenth, @goatingai, returned no tiles. Counts are rounded and change over time. Each multiple compares a reel with the median of its own sampled grid. Older posts have had more time to accumulate plays. The six five-frame checks sample the opening, middle and ending. Archived cuts and opening labels are automated estimates. Missing metrics stay blank. These observations cannot establish watch time, completion, saves, shares or why a reel spread.'
md=f"""# Gali 9 · Instagram field notes

{heading}

{intro}

## What to test first

1. **Lead with a mistake the viewer can spot.** In episode 2 the founder gets rejected by his own tool. Compare the rejection-first cut against one that opens on the bot asking about experience. Keep the payoff and duration constant.
2. **Let the audience do the maths.** Episode 11 shows the price before disclosing credit sales. Compare a short pause before the answer against an immediate calculation. Check replays and average watch time alongside reach.
3. **Give the final question a cost.** Episode 15 makes the viewer pick between honouring a shop sign and hiring the person who spotted the loophole. Compare with the same ending without a question. Count meaningful votes per thousand accounts reached.

Use comparable posting slots and record results at 24 hours and seven days. Where Insights provides them, compare the three-second hold, average watch time divided by runtime, completion, shares and saves per thousand reached. Repeat on several premises before keeping a change. Public play counts alone cannot measure these outcomes.

## Results by account

| Reference | Grid | Median views | Highest sampled | Multiple | Archived | Median length |
|---|---:|---:|---:|---:|---:|---:|
"""+"\n".join(summary)+"\n\n## Opening patterns in the matched sample\n\nThe archive favours high performers. These ratios describe this selected subset only. A zero-cut estimate may miss transitions.\n\n"+'\n'.join(f'- {k} · {len(v)} reels · median {median(v):.2f}× grid median' for k,v in sorted(hooks.items()))+"\n\n## How the episodes apply the findings\n\n"+'\n'.join(sections)
(out/'research.md').write_text(md)
(out/'index.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gali 9 • Reel room</title><style>
*{{box-sizing:border-box}}body{{max-width:1130px;margin:auto;background:#181421;color:#fff6db;font:17px/1.55 system-ui;padding:4vw}}h1,h2{{letter-spacing:-.05em;line-height:1;margin:.16em 0}}h1{{font-size:clamp(65px,12vw,150px)}}h2{{font-size:38px}}a,small,summary{{color:#ffcf56}}summary{{cursor:pointer}}article{{display:grid;grid-template-columns: minmax(180px,30%) minmax(0,1fr);gap:4vw;align-items:center;padding:35px 0;border-top:1px solid #56465c}}video{{width:100%;aspect-ratio:9/16;border-radius:12px;background:black}}.scroll{{overflow:auto;max-height:300px}}table{{font-size:13px;white-space:nowrap;text-align:left}}td,th{{padding:5px}}@media(max-width:630px){{article{{display:block}}video{{max-height:63vh;margin-bottom:24px}}}}</style>
<small>HINDI SHORTS &nbsp; / &nbsp; {len(done)} FILMS &nbsp; / &nbsp; ELEVENLABS</small><h1>Gali 9</h1><b>{heading}</b><p>{intro}</p><p><a href="episodes.csv">Full CSV</a> &nbsp; <a href="research.md">Research and test plan</a></p>{''.join(cards)}<script>document.addEventListener('play',e=>document.querySelectorAll('video').forEach(v=>{{if(v!==e.target)v.pause()}}),true)</script></html>''')
print(heading,len(done),flush=True)
if len(done)==15:
    contact=Image.new('RGB',(1080,1152))
    with zipfile.ZipFile(out/'Gali-9.zip','w') as z:
        for p in done:
            j=int(p.name)-1
            contact.paste(Image.open(p/'cover.jpg').resize((216,384)),(216*(j%5),384*(j//5)))
            for file in ['cover.jpg','final.mp4','check.json']:z.write(p/file,p.name+'/'+file)
        contact.save(out/'covers.jpg',quality=94)
        for file in ['README.md','render.cjs','audio.py','build.py','voice.py','stories.txt','package.json','package-lock.json','refresh.py','spot.py','review.py']:
            z.write(here/file,'source/'+file)
        for file in ['index.html','episodes.csv','research.md','covers.jpg']:z.write(out/file,file)
