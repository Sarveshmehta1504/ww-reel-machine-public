# beats v2 for IntroNEW (58.8 s). Face zone at 1080p: x 700-1220, y 60-720. Columns: left 110-650, right 1300-1820.
# v2: far fewer camera moves (5 gentle punches, no hard framing cuts); showcase moments centered over a dimmed frame.
FACE = "50% 38%"

# opening push, gentle
JS.append('tl.fromTo("#cam-drift",{scale:1.0},{scale:1.012,duration:3.0,ease:"none"},0);')

# 1 · "This thumbnail was made with AI ... just like this" - big centered thumbnail placeholder over dimmed frame
t0 = ws('This thumbnail'); t1 = we('just like this') + 0.35
hero_blanks([('MADE WITH AI', '', t0 + 0.2, 'thumb', True, 'img/p1.jpg')], t0 + 0.2, t1, w=1040, h=585, top=150)
caption('made with <span style="color:#FF9500">AI</span>', ws('made with'), ws('and today') + 0.4, 'l', size=56, y=880, words_at=[ws('made'), ws('with'), ws('AI')])
hand('just like this', ws('just like this'), t1, 1270, 760, rot=-4, size=58)

# 2 · "for your own videos"
t = ws('for your own videos'); caption('for your <span style="color:#FF9500">own</span> videos', t, we('videos') + 0.5, 'l', size=56, y=420, words_at=[t, ws('your', t), ws('own'), ws('videos')])

# 3 · face / skin / details list
t0 = ws('with your actual face'); t1 = we('look good') + 0.4
listcard('what you get', [('your actual face', ws('actual face')), ('natural skin', ws('natural skin')), ('tiny little details', ws('tiny little'))], t0, t1, 'bl')
hand('looks good', ws('look good'), t1 + 0.3, 1300, 420, rot=-5, size=60)
punch(ws('actual face'), t1, 1.03, 50, 38)

# 4 · "tried this before?"
t0 = ws("you're probably thinking"); t1 = we('AI before') + 0.3
caption('tried this<br>before?', ws("I've tried"), t1, 'r', size=60, y=400)

# 5 · plastic version - centered big placeholder
t0 = ws('made me look'); t1 = we('of myself') + 0.4
hero_blanks([('THE PLASTIC VERSION', '', ws('plastic') - 0.4, 'img', False, 'img/p2.jpg')], ws('plastic') - 0.4, t1, w=960, h=540, top=150)
hand('plastic version of me', ws('plastic'), t1, 110, 700, rot=-4, size=56)

# 6 · asked vs got - centered pair
t0 = ws('something completely'); t1 = we('asked for') + 0.5
hero_blanks([('WHAT I ASKED FOR', '', t0, 'img', False, 'img/p3.jpg'), ('WHAT I GOT', '', ws('than what I asked'), 'img', False, 'img/p4.jpg')], t0, t1, w=800, h=450, gap=48, top=240)
hand('completely different', ws('completely different'), ws('than what I asked') - 0.1, 110, 700, rot=-4, size=54)

# 7 · "And look, I get that" - clean footage, one gentle punch
punch(ws('And look'), we('get that') + 0.4, 1.035, 50, 38)

# 8 · three things
t = ws('give AI three things')
i = nid('tt')
SC.append(f'<div class="scene clip" id="{i}" data-start="{t-0.05:.3f}" data-duration="{ws("A clear reference")-t+0.3:.3f}" data-track-index="1"><div class="n"><div class="four" id="{i}-w" style="left:110px;top:380px"><div class="four-t" id="{i}-t" style="font-size:80px">3 things</div><div class="four-p"><span id="{i}-1">1</span><span id="{i}-2">2</span><span id="{i}-3">3</span></div></div></div></div>')
JS.append(f'S.ramp(tl,"#{i}-t",{ws("three things"):.3f},{{scaleHit:true}});S.react(tl,"#{i}-1",{ws("three things")+0.4:.3f});S.react(tl,"#{i}-2",{ws("three things")+0.55:.3f});S.react(tl,"#{i}-3",{ws("three things")+0.7:.3f});S.drift(tl,"#{i} .n",{t+0.8:.3f},1.6,{{y:-8}});S.cardOut(tl,"#{i}-w",{ws("A clear reference")-0.2:.3f},{{dir:"left",dist:160}});')

# 9 · the three inputs - centered row over dimmed frame, then the list of what each gives
t_face = ws('A clear reference'); t_ex = ws('an example'); t_br = ws('a breakdown'); t_mid = ws('so that it knows'); t_end = we('trying to make') + 0.4
hero_blanks([('1 · YOUR FACE', '', t_face, 'img', False, 'img/p5.jpg'), ('2 · DESIGN EXAMPLE', '', t_ex, 'thumb', False, 'img/p6.jpg'), ('3 · BREAKDOWN', '', t_br, 'doc', False, 'img/p7.jpg')], t_face, t_mid + 0.3, w=560, h=315, gap=40, top=300)
# after the reveal the cards leave and the "so it knows" list lands beside him with the footage clean again
listcard('so it knows', [('what you look like', ws('what you look like')), ('where everything belongs', ws('where everything')), ("what we're making", ws('actually trying'))], t_mid + 0.4, t_end, 'bl')

# 10 · the difference
t0 = ws("I'll show you the actual difference"); caption('the actual<br><span style="color:#FF9500">difference</span>', ws('actual difference'), we('that it makes') + 0.5, 'l', size=60, y=400)

# 11 · without / with inspiration - big centered compare over dimmed frame + list
t0 = ws('just adding an inspiration'); t1 = we('whole thumbnail') + 0.4
hero_blanks([('WITHOUT', '', t0, 'thumb', False, 'img/p8.jpg'), ('WITH INSPIRATION', '', ws('for the composition'), 'thumb', True, 'img/p9.jpg')], t0, t1, w=780, h=439, gap=48, top=390)
listcard('it changed', [('the whole layout', ws('whole layout')), ('the shadows', ws('shadows')), ('the lighting', ws('lighting')), ('the tiniest details', ws('tiniest'))], ws('changed the whole') - 0.2, t1, 'bl')
hand('sells the thumbnail', ws('sell the whole'), t1 + 0.2, 1250, 700, rot=-4, size=52)

# 12 · crazy how much better - one punch
t0 = ws("it's actually crazy"); hand('crazy', ws('crazy'), we('it gets') + 0.4, 1300, 400, rot=-6, size=72); punch(ws('crazy'), we('it gets') + 0.6, 1.03, 54, 38)

# 13 · walk you through
t0 = ws("walk you through"); caption('the whole<br>process', t0, we('whole process') + 0.5, 'l', size=60, y=400)

# 14 · prompts + fix the skin
t0 = ws('give you the prompts'); t1 = we('like yourself') + 0.4
listcard('you get', [('the prompts', ws('the prompts')), ('how to fix the skin', ws('fix the skin')), ('so you look like yourself', ws('look like yourself'))], t0, t1, 'bl')
punch(ws('fix the skin'), t1, 1.025, 46, 38)

# 15 · one clear photo - centered portrait placeholder
t0 = ws('it all starts'); t1 = we('clear photo') + 0.5
hero_blanks([('ONE CLEAR PHOTO', '', ws('one clear') - 0.3, 'img', True, 'img/p10.mp4')], ws('one clear') - 0.3, t1 + 0.3, w=520, h=520, top=200)
caption('it all starts with<br><span style="color:#FF9500">one clear photo</span>', t0, t1, 'l', size=52, y=400, words_at=[t0, ws('all'), ws('starts'), ws('with', t0), ws('one clear'), ws('clear'), ws('photo')])

# 16 · let's jump in → gentle push into the cut
t0 = ws("Let's jump")
caption("let's jump in", t0, DUR - 0.1, 'c', size=56)
JS.append(f'tl.to("#cam-snap",{{scale:1.03,duration:0.6,ease:"exitIn",transformOrigin:"{FACE}"}},q({we("jump in")-0.1:.3f}));')
