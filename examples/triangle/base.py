"""What every scene of this reel shares: type, inks, the ground, the beams, the captions."""
from moves import *
from tri import *
END = 49.7
INK, CREAM, NEWS, BLUE, RED, YEL = '#1B1815', '#F6F0E2', '#E9E1D0', '#2348B8', '#E8452C', '#EDB02E'
HD, HM, HW = Face('Archivo.ttf', wdth=62, wght=900), Face('Archivo.ttf', wdth=84, wght=900), Face('Archivo.ttf', wdth=125, wght=900)
TB, SE, HAND = Face('Archivo.ttf', wdth=80, wght=780), Face('DMSerif-I.ttf'), Face('JustMe.ttf')
L = Look(display=HD, tall=HD, text=TB, typed=TB, hand=HAND, ink=INK, paper=NEWS, accent=RED, white=CREAM, dark='#0B0B0D', strip=CREAM)
W2 = lambda s: s.replace(' ', '  ')
SP = Speaker(her=dict(gain=1.06, contrast=.10, sat=.92, wb=[.985, 1.0, .985]), room=dict(sat=.0, gain=.62, contrast=.12))
GROUND, PAGE = Img(here('news.jpg')), Img(here('page.jpg'))
BARE = Img(os.path.join(FOLDER, 'plates', 'empty.jpg'))                       # the room with nobody in it
S_ = {}
def spr(n, blur=20):
    """Sprites are slow to prepare, so each one is made once."""
    if n not in S_: S_[n] = Sprite(n + '.png', blur)
    return S_[n]
def news(g, t=0, x=0.0, y=0.0, k=1.0, r=0.0, c=None):
    """The newsprint ground. It never sits perfectly still."""
    with g.at(W / 2 + 5 * wob(t, 71, .25), H / 2 + 5 * wob(t, 72, .22), 1.03 * k, r, ax=GROUND.w / 2 + x, ay=GROUND.h / 2 + y):
        m = skia.TileMode.kMirror; g.c.drawRect(skia.Rect.MakeLTRB(x - 900, y - 1300, x + 2400, y + 3600), P(shader=GROUND.im.makeShader(m, m, SMOOTH)))
    if c: g.fill(c, blend='multiply')
# ---- the beams
N = 6
SKIN = {n: {k: Img(here(f'beam_{n}_{k}.png')) for k in ('plain', 'label', 'end')} for n in ('great', 'cheap', 'quick')}
BEAM = {(n, a): Beam(a, N, SKIN[n]) for n in SKIN for a in (0, 1, 2)}        # 1 = left side, 0 = right side, 2 = bottom
MID = centre(N)
def shadowed(g, dx=16, dy=26, s=18, a=.42):
    return g.layer(filt=skia.ImageFilters.DropShadow(dx, dy, s, s, int(a * 255) << 24))
def set3(g, cam, who, fly={}, label=(1, 1, 1), light=1.0, order=(0, 1, 2)):
    """Draw beams. who = names for (left, right, bottom), None leaves one out. fly[slot] = (shift, turn) of a beam on the move."""
    for ax in order:
        slot = {1: 0, 0: 1, 2: 2}[ax]
        if who[slot]:
            mv, tn = fly.get(slot, ((0, 0, 0), None)); BEAM[(who[slot], ax)].draw(g, cam, move=mv, turn=tn, label=bool(label[slot]), light=light)
def come(cam, t, t0, t1, frm, spin=(1, .3, .2), deg=200, ease=None):
    """A beam arriving from somewhere off the screen, tumbling, and stopping dead in its place."""
    p = span(t, t0, t1, ease or bezier(.35, .1, .55, 1)); q = 1 - p
    return cam.world(*(v * q for v in frm)), rot(spin, deg * q) if q > 0 else None
def go(cam, t, t0, vel, grav=26, spin=(1, .4, .3), deg=260):
    """A beam that has lost its hold: vel in cubes a second, then gravity."""
    d = max(0.0, t - t0); return cam.world(vel[0] * d, vel[1] * d - .5 * grav * d * d, vel[2] * d if len(vel) > 2 else 0), rot(spin, deg * d) if d > 0 else None
# ---- captions: plain ink on the page, cream over footage. Words the pictures already shout are left out.
CAP = [(1.26, 2.10, 'in real estate market'), (2.14, 3.24, "if you don't understand"), (3.26, 3.98, 'this triangle.'), (4.04, 4.22, "It's"), (5.18, 5.32, 'and'),
       (5.76, 6.76, 'Want a great property'), (6.78, 7.74, 'at a cheap price?'), (7.80, 8.40, 'Be ready to'),
       (8.70, 9.62, 'Finding that perfect deal'), (9.66, 10.88, 'takes proper research,'), (11.40, 12.24, 'and negotiations.'),
       (12.30, 13.38, "Always compare the property's"), (13.42, 14.12, 'price with'), (14.14, 14.98, 'similar properties'),
       (16.16, 17.44, "Don't confuse a cheap price"), (17.46, 18.50, 'with a good deal.'), (18.58, 19.36, 'Want something cheap'), (19.38, 20.32, 'in a quick deal?'),
       (21.10, 22.58, 'You might have to compromise on'), (22.60, 23.30, 'location,'), (23.36, 24.22, 'construction'), (24.24, 25.76, 'or other important factors.'),
       (25.84, 26.68, 'Always check the'), (27.30, 28.40, 'and legal documents'), (28.42, 29.70, 'before making a decision.'),
       (29.78, 30.84, 'Looking for something great,'), (30.86, 32.02, "but it's a fast closure?"), (32.06, 32.62, "Well, that's going to"),
       (33.46, 34.36, 'Premium locations,'), (34.40, 35.46, 'better amenities,'), (35.50, 35.96, 'high demand'), (35.98, 36.94, 'comes with a price.'),
       (36.98, 37.50, 'And remember,'), (39.70, 40.64, "Understand what you're"), (40.66, 41.44, 'compromising on'), (41.46, 42.20, 'before investing'), (42.22, 43.38, 'your hard-earned money,'),
       (43.42, 44.22, 'because getting all'), (44.24, 45.08, 'three in a single deal'), (45.10, 45.62, 'is almost'), (47.45, 48.40, 'See you in the next.')]
WT = json.load(open(here('words.json'), encoding='utf-8'))['words']
def _times(a, b, txt):
    k = [w for w in WT if a - .12 <= w['start'] < b + .02]; n = txt.split(' '); o, i = [], 0; nrm = lambda s: s.lower().strip('.,?!')
    for q in n:
        m = next((j for j in range(i, len(k)) if nrm(k[j]['word']) == nrm(q)), None)
        if m is None: o.append(o[-1] + .1 if o else a)
        else: o.append(k[m]['start']); i = m + 1
    return o
CAP = [(a, b, s, _times(a, b, s)) for a, b, s in CAP]
def say(g, t, y=1500, c=INK, size=70, x=W / 2, back=0.0, bar=False):
    """The caption line. back > 0 puts a soft dark patch behind it, for footage."""
    n = next((q for q in CAP if q[0] - .03 <= t < q[1]), None)
    if not n: return
    a, b, s, tw = n; R = [TB.run(w, size) for w in s.split(' ')]; sp = size * .27; tot = sum(r.w for r in R) + sp * (len(R) - 1); k = min(1, 900 / tot); q = x - tot * k / 2; o = 1 - span(t, b - .06, b)
    if back: g.box(q - 26, y - size * .86, q + tot * k + 26, y + size * .28, '#000000', back * o * span(t, a - .03, a + .05), rr=30, blur=24)
    if bar:                                                                      # a black bar with the words knocked out, like the headers on the page
        e = 0.0; ends = []
        for r in R: e += r.w; ends.append(e); e += sp
        z = 0.0
        for w_, a0 in zip(ends, tw): z = lerp(z, w_, span(t, a0 - .07, a0 + .05, out_soft))
        if z > 4: g.box(q - 24, y - size * .93, q + z * k + 24, y + size * .30, INK, o)
    for r, a0 in zip(R, tw):
        p = span(t, a0 - .05, a0 + .08, out_soft)
        if p > 0:
            with g.at(q, y + 14 * (1 - p), k):
                if back: g.text(r, 0, 3, '#000000', .5 * p * o, 'l', blur=7)
                g.text(r, 0, 0, c, p * o, 'l')
        q += (r.w + sp) * k
# ---- him
LOWER = 130
def room(g, t, k=None, push=0.0, blur=6, y=None, x=W / 2, gain=1.0):
    """His room, printed in black and white, so that he and the beams have all the colour."""
    k = k or SP.shot('wide'); y = SP.low(k) + LOWER if y is None else y; hx, hy = 5 * wob(t, 1, .35), 5 * wob(t, 2, .31)
    g.fill('#0B0B0D'); z = max(k * (1 + push * .6) * 1.13, .0) * SP.w / BARE.w; ay = BARE.h * SP.hy / SP.h
    with g.at(x + hx * .6, y + hy * .6 - 46, z, 0, ax=BARE.w * SP.hx / SP.w, ay=ay):
        q = blur / z; m = skia.TileMode.kMirror
        with g.layer(filt=skia.ImageFilters.Blur(q, q, skia.TileMode.kClamp) if blur > 0 else None):
            g.c.drawRect(skia.Rect.MakeLTRB(-BARE.w, -BARE.h * .3, 2 * BARE.w, BARE.h), P(shader=BARE.im.makeShader(m, m, SMOOTH), cf=skia.ColorFilters.Compose(tone(gain=gain), SP.cf_room)))
    g.fill(shader=lin(0, 0, 0, 900, [(0, '#0B0B0D', .62), (.55, '#0B0B0D', .28), (1, '#0B0B0D', 0)])); return k * (1 + push), x + hx, y + hy
def him(g, t, v, **q): SP.cut(g, t, v[0], v[1], v[2], **q)
def pen(g, x, y, r=-52, w=620, lift=.6, n='pen_red'):
    """A ballpoint with its tip at (x, y)."""
    spr(n, 14).draw(g, x, y, w, r, lift, ax=.004, ay=.5)
def follow(m, p):
    """Where the tip of a Mark is when it is drawn up to p."""
    c = m.v[0][0]; i = clamp(p) * (len(c) - 1); j = int(i); return lerp(tuple(c[j]), tuple(c[min(j + 1, len(c) - 1)]), i - j)

def grit(g, d, x, y, n=70, seed=1, spread=190, c=('#CFC7B6', '#8E8574', '#5E574B')):
    """Bits of plaster shaken loose: they drop, they do not explode."""
    if not 0 < d < .9: return
    r = np.random.default_rng(seed); u, v, w = r.normal(0, spread, n), r.uniform(-260, 120, n), r.integers(0, 3, n); X = x + r.normal(0, 40, n) + u * d; Y = y + v * d + 1500 * d * d
    for i in range(3): dots(g, X[w == i], Y[w == i], c[i], (5, 9, 6)[i], 1 - span(d, .5, .9))
def tag_note(g, run, x, y, r, p, ink=RED, c=CREAM):
    """A pen note on a scrap of paper, slapped down."""
    if p <= 0: return
    with g.at(x, y, lerp(1.5, 1, out(clamp(p))), r):
        a, b = run.w / 2 + run.size * .24, run.size * .52; q = skia.Path(); q.addPoly([skia.Point(-a, -b), skia.Point(a, -b + 7), skia.Point(a - 6, b), skia.Point(-a + 7, b - 6)], True)
        with g.at(8, 14): g.path(q, '#000000', .42, blur=12)
        g.path(q, c); g.text(run, 0, run.size * .27, ink)

def pulled(g, t, t0, t1, A, B, far=1.12):
    """Scene A is a sheet that somebody yanks upwards; B was lying underneath."""
    p = span(t, t0, t1, bezier(.7, 0, .75, .7)); B(g, t); y = -H * far * p
    g.fill(shader=lin(0, H + y, 0, H + y + 170, [(0, '#000000', .55), (1, '#000000', 0)]))
    with g.at(W / 2, y, 1, -2.5 * p, ax=W / 2):
        with g.clip(box=(-60, -200, W + 60, H)): A(g, t)
