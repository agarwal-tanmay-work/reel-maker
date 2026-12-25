# The motion toolbox

`scenes.py` paints one frame at a time: `reel(g, t)` draws the picture for time `t`. The engine calls it several times per frame across the time a camera shutter would be open and averages the results in linear light, so anything that moves blurs like film. You never add blur yourself.

Contents: skeleton, layout, time and easing, drawing, speaker, type and captions, props, ready-made moves, changing shots, sound, mistakes already made.

## Skeleton

```python
from moves import *                 # brings kit, fx, numpy as np, math, skia
END = 24.0                          # seconds, including about 1 s after the last word
L  = Look(display=('BowlbyOne.ttf', {}), hand=('Gaegu-B.ttf', {}), accent='#0E7C66', ink='#1B1B1B', paper='#F4F1E6')
SP = Speaker()                      # needs `run.py FOLDER plates`
BIG = Word(L, 'mango', at=1.42, y=760, width=940)      # make things once, up here: it is slow work
CAP = Caption(L.text, captions_from(skip=[(1.4, 2.1)]))

def opening(g, t):
    k = lerp(SP.shot('wide'), SP.shot('wide') * 1.05, span(t, 0, 3))
    dark(g, L)
    SP.room(g, t, k, blur=8)        # 1 the room, softened
    BIG.draw(g, t)                  # 2 whatever stands behind them
    SP.cut(g, t, k)                 # 3 the person on top
    CAP.draw(g, t)

def reel(g, t):
    c = shot(t)                     # ALWAYS choose the scene with shot(t), never with t
    if c < 3.0: opening(g, t)
    elif c < 3.22: whip(g, t, 3.0, 3.22, opening, market, -1, 0)
    else: market(g, t)

def finish(t):                      # optional: the lens
    return dict(ca=hits(t, (1.42, 6), (3.1, 9)), flash=flash(t, 12.0), vig=.18, grain=.06)
```

## Layout

1080 x 1920. Instagram covers the top 180 px, the bottom 330 and, below the middle, the right 130. Words that matter live between y 220 and 1560; captions on baseline 1512. Giant words 400 to 560 px tall, labels never under 44 px, handwriting 80 and up. Check a sheet at 200 px wide: if you can't read it there, nobody can on a phone.

## Time and easing

`span(t, a, b, ease)` progress 0..1 through a..b · `kf(t, (0, 10), (1, 50, out), (2, 40, inout))` keyframes, also for tuples · `lerp(a, b, p)` · `spring(seconds_since, freq, damp)` physical overshoot · `wob(t, seed, speed)` handheld drift, times 4 to 7 px · `shake(t, t0, amount)` gives dx, dy, degrees for a hit · `steps(t, 8)` stop-motion · `rnd(any, keys)` repeatable random.

Eases: `out` arrivals · `inn` departures · `inout` drawing · `swift` camera moves · `back`, `antic` overshoot and wind-up · `bezier(x1,y1,x2,y2)`.

Typical lengths in seconds: a letter .15, a label .2, a card .4 with spring, a camera move .45 to .7, a whip .2, a drawn circle .4. Start things .05 before the word so they land on it. Let everything keep a tiny drift after it lands.

## Drawing (`g`)

`g.at(x, y, k=1, r=0, kx, ky, ax, ay)` move, scale, turn a block (`with`) · `g.tilt(x, y, rx, ry, rz)` 3D · `g.layer(a, blend, blur)` group · `g.clip(path=.. | box=(l,t,r,b), r=radius)` · `g.img(im, x, y, w=)` · `g.cover(im, k)` fill the frame · `g.text(run, x, y, colour, alpha, 'l|c|r')` · `g.letters(run, x, y, fn)` · `g.path(p, colour, w=stroke, trim=(0, p))` · `g.box`, `g.dot`, `g.line`, `g.fill`. Paint options: `blur=, blend='multiply|screen|add|cut|keep', shader=lin(..)|rad(..), cf=tone(gain, sat, contrast=, tint=)`.

Pictures: `Img('art/x.jpg')` flat, `Sprite('x.png')` casts a shadow: `.draw(g, x, y, width, degrees, lift)`, lift 0 lies on the page, 1 is held above it. Video cutaways: extract frames with ffmpeg and play them with `Frames('br/%04d.jpg', count)`, choosing the frame with `shot(t)`.

## Speaker

`SP.shot('wide'|'mid'|'close')` size for that framing (or a number: head height as a part of the frame) · `SP.room(g, t, k, blur=, gain=)` · `SP.cut(g, t, k)` · `SP.sticker(g, t, x, y_bottom, k, degrees)` scissor cut-out on a page. In a wide shot the space above the head is empty on purpose: that is the stage. A looming object, dimmed, behind the word gives depth (`blend='screen'` for things on black).

`SP.words_y(k)` gives a caption height that never covers the mouth: use it in every shot with their face (for a sticker, pass the head's height as y). Someone filmed close up has no room under the chin, so the words go above the hair or become part of the picture.

Exposure is set from the footage. Too dark or red? `Speaker(her=dict(gain=1.4, sat=.95))`. Relight, never retouch.

## Type and captions

`L.display.run(text, size)`, `.fit(text, width)`; the result has `.w`, `.cap`. `Word(L, text, at, y, width, enter='rise|drop|slam|spread', c=, glow=, shadow=, fill=Img, stone=time, until=)`. `slip(g, run, x, y, r, p)` typed label on paper. `write(g, run, x, y, r, p, colour, align, t)` handwriting. `Typed(L, text, at)` typewriter.

Captions carry the words the pictures don't: skip any word that is already standing there huge. `CAP.draw()` over footage (`plate=.5` on bright pictures), `CAP.strip()` on paper.

## Ready-made moves (`moves.py`)

| Move | Use it for |
| --- | --- |
| `Word` + `SP.cut` | the key word behind their head |
| `Note(L, title, lines, ticks, strikes, circle, crossed, extra)` | a plan, list, promise that gets ticked, crossed out, answered |
| `Slam(L, print, at, title, circle, label)` | a photo as proof, landing hard with dust and tape |
| `Rip(at).draw(g, t, under, over)` | the turn: what they thought, torn open to what it is |
| `Pour(sprite, w, outline_at, (a, b))` | what something is made of |
| `Compass`, `Compare` | a size, distance or amount; two amounts at true scale |
| `Hunt(L, picture, stops)` | searching, failing, "none of these" |
| `Deal`, `Links` | several examples; matching them up |
| `dive(g, t, t0, t1, far, near, a, b)`, `picture(g, im, t, t0)` | falling into a detail; real photos full screen |
| `page(g, colour, lines=)`, `Puff`, `Mark(ring/tick/cross/underline/arrow/scrawl)` | paper ground, dust, marker strokes |

Best is a new move made for this story. In the examples: a rocket climbing out of its own photograph, letters turning to stone, a cookie spinning into the Earth, a word rising from behind boulders (any photo with a clear skyline: mask it, draw word, draw the front again).

## Changing shots

`whip(g, t, a, b, A, B, dx, dy)` · `zoom_through(g, t, a, b, x, y, A, B)` fly into a point · `slide_over(g, t, a, b, A, B)` a new sheet · a hard cut on a strong word is often best · or let one object carry on into the next scene. Vary them, and give each a reason.

## Sound (`soundkit.py`)

`s = Mix(END, 'edited/edited.mp4')`, then by time: `thud whip dive swell impact` weight and air · `paper slip tear tape shutter` · `stroke circle scribble write` marker · `letters type ticks` · `rocks crumble pour crunch rumble` · `pop ding buzz clock` · `clang(t, g, f)` steel, `creak(t0, t1, g, f)` something giving way, `motor` a crane, `printer`, `crackle` an old record, `crickets` nobody for miles · `clip(file, t, a, b, gain)` a real recording (seconds a to b of the file, starting at t); music and effects step back for it by themselves. Every one takes `g` in dB: lower it for small things.

The mixer lifts softly spoken phrases, and makes room for speech inside the music. It then prints either "every word stands clear" or the exact words that are `HARD TO HEAR`: lower or move the sounds at those times and run it again. The hook is the line to protect: go easy on effects under it.

Music by section: `bright` tidy, `tense` dry tick, `sparse` room for jokes, `rise` working it out, `weight` depth without a tune, `open` it worked, `button` last note, `silence(a, b)`. Change section where the story turns, but keep one key and one beat: start each section on the beat grid (`examples/triangle/sound.py` shows how). `s.save()`.

## Mistakes already made, so you don't repeat them

- Choosing a scene with `t`: half the sub-frames show the old shot and one frame becomes a ghost. Use `shot(t)`.
- `paint.setShader()`: copies the whole picture on every call, 600 ms each. Use `P(shader=...)`.
- Making `Word`, `Sprite`, `Mark`, `Face` inside a scene function: seconds per frame. Make them at the top.
- Soft-edged pictures (smoke, glows) with a shadow show a dark band: `shade=0`.
- Titles wider than 960 px get cut by handheld drift. Things written at an edge fall off it: check the last frame of the writing.
- White words on bright rock, handwriting on busy photos: put them on a slip, or add `plate`.
- Voice processing shifts the voice by up to a frame. `check` measures it; anything over 12 ms is visible on the lips.
- A caption at the usual height can sit right on the mouth of someone filmed close. `SP.words_y(k)`.
- Letters touching inside a word ("comes" with m and e joined) means the font was drawn at other axes than it was spaced. The engine now refuses to load such a font; if you make a typeface yourself, keep skia's `Coordinates` and `VariationPosition` objects in variables until `makeClone` has run.
- A big word's tall letters (b, d, k, h) climb into the line above it. Look at one full-size still of every text pair, not only at the sheet.
- Drawn props need three tones (light, middle, dark) and no paper showing through gaps, or they look like clip art. Make the canvas larger than the drawing, or its edge cuts it flat.
- Narrow black type swallows its word spaces: use two spaces between words.
- Dust that flies out in a ring looks like a firework. Plaster and dirt fall: see `grit()` in `examples/triangle/base.py`.
- A newsprint or paper ground must repeat (mirrored) or a long camera move runs off its edge.
- An effect sheet looks strobed because it uses few sub-frames. The real render doesn't.
