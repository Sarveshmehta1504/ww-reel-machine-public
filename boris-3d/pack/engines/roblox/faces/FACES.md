# Face decals

Every face in this folder is an original drawing made for this kit. They are 512x512 PNGs with a transparent
background, drawn in one simple cartoon language: solid dark features, round or oval eyes, thick brows, simple
mouths, and a few extras (tears, sweat drops, blush, glasses, moustaches).

`evil`, `monster` and `love` are hand-drawn (their editable sources are in `src/`). All other faces were drawn in code from a
table of parts (eyes, brows, mouth, extras), at 4x and downsampled to 512x512. To add your own face, draw any 512x512
transparent PNG with the features in the same area (eyes about 40 % down, mouth about 70 % down, a margin of about
70 px) and save it here under a new name.

## How faces are used

A scene picks a face by file name (without `.png`). The engine loads `faces/<name>.png` and puts it on the front of
the head. If a file is missing, the engine draws a simple placeholder face and logs a warning, so a typo never breaks
a render, but it will look plain.

## Aliases

`aliases.json` maps a short, generic mood name to the face that plays it best, for example `"angry": "noob_angry"`.
Use it when you think in moods ("angry", "sad", "scream") and want the stronger, more specific drawing. Every generic
name also has its own simpler file, so using it directly is fine too. To retarget a mood, change the value in
`aliases.json`; keep the keys, code relies on them.

## The faces

### Calm and happy
| name | expresses | use it when |
|---|---|---|
| smile | soft smile, bright eyes | default friendly face, small talk |
| classic_smile | wide calm smile with dimples | the default calm look, narration shots |
| happy | closed happy eyes, open laugh, blush | delighted, laughing |
| happy_derp | big goofy eyes, huge open grin | over-excited, silly joy |
| grin | wide toothy grin | confident, pleased with a plan |
| goofy_tongue | wink and tongue out | joking, teasing, being silly |
| love | heart eyes, blush, smile | crush, adoring something |

### Smug and sly
| name | expresses | use it when |
|---|---|---|
| smug | half-lidded eyes, one raised brow, smirk | showing off, "I told you so" |
| leo_smug | sideways half-lidded look, small smirk | scheming, lying, plotting |
| blonde_smug | side-eye with lashes, smile, blush | flirty, playful confidence |
| dion_smirk | droopy eyes, small v smirk, a sweat drop | pretending everything is fine |
| evil | narrow eyes, sharp brows, toothy grin | villain moment, evil plan |

### Worry and fear
| name | expresses | use it when |
|---|---|---|
| worried | raised inner brows, small frown | concern, bad news coming |
| glasses_worry | glasses, raised brows, wobbly mouth | a careful character getting worried |
| nervous | wide eyes, wavy mouth, sweat drop | awkward, caught out, anxious |
| bug_eyes | huge eyes, tiny pupils, eye bags | stressed out, exhausted panic |
| scared | wide eyes, clenched teeth, shaking ticks | frightened, bracing for something |
| sis_scared | huge shiny eyes with lashes, open frown, dread lines | terrified, horror reveal |
| sweat | side glance, flat mouth, big sweat drops | nervous silence, "oh no" |

### Surprise
| name | expresses | use it when |
|---|---|---|
| surprised | big eyes, raised brows, small o mouth | mild surprise, curiosity |
| shocked | wide eyes, tiny pupils, tall open mouth | big shock, gasp |
| o_eyes | ring eyes, round open mouth | blank astonishment |
| derp_o | huge crossed eyes, tiny mouth | dumbfounded, confused |
| dad_shock | forehead lines, bushy moustache, o mouth | an older character in shock |
| girl_o | star eyes with lashes, blush, small o mouth | amazed, starstruck |

### Sad
| name | expresses | use it when |
|---|---|---|
| sad | droopy eyes, frown | disappointment, quiet sadness |
| teary | big watery eyes, wobbly mouth | about to cry, pleading, lonely |
| cry | shut eyes, tear streams, frown | crying |
| sob | shut eyes, wide open wail, tear waterfalls | full sobbing, dramatic grief |
| kid_cry | squeezed eyes, clenched teeth, flying tears | bawling tantrum |
| moustache_sad | droopy moustache, one tear | grumpy, sad older character |

### Moustaches
| name | expresses | use it when |
|---|---|---|
| moustache | bushy moustache, calm eyes | an older character, neutral |
| dad_moustache | curly moustache, closed happy eyes | cheerful dad type |

### Anger
| name | expresses | use it when |
|---|---|---|
| angry | V brows, frown | annoyed, angry |
| noob_angry | wide eyes, sharp brows, open angry mouth | outraged |
| furious | slit eyes, gritted teeth, anger mark | boiling with rage |
| mom_rage | forehead lines, huge yelling mouth with teeth | a parent yelling |
| mom_teeth | V brows, zigzag gritted teeth | furious, holding it in |
| mom_red_eyes | red spiral eyes, open yelling mouth | losing it completely |
| noob_yell | V brows, big open yelling mouth | shouting |
| squint_mad | narrow slit eyes, low brows, grumpy frown | irritated, suspicious |
| squint_frown | > < eyes, small frown | straining, frustrated effort |

### Flat, tired, strange
| name | expresses | use it when |
|---|---|---|
| neutral | plain eyes, straight mouth | blank, listening |
| glasses_frown | square glasses, flat frown | deadpan, unimpressed |
| nerd | round glasses, buck-tooth grin | the clever kid, excited about facts |
| sleepy | closed eyes, little mouth, sleep bubble | asleep, bored to sleep |
| noob_unamused | half-lidded eyes, flat mouth | bored, unimpressed |
| meme_man | tiny eyes with bags, dread lines, thin mouth | stunned dread, awkward silence |
| scream | tall screaming mouth, tiny pupils | horror scream |
| mannequin_scream | solid black eyes and mouth | eerie, creepy, uncanny |
| monster | dark square face, glowing red eyes, teeth | creature, jump scare |
