"""The Earth is sort of like baking. Look: a 1970s cookbook."""
from moves import *
END = 17.4
L = Look(display=('Caprasimo.ttf', {}), tall=('Caprasimo.ttf', {}), text=('Bricolage.ttf', dict(wdth=88, wght=760, opsz=30)), hand=('Gaegu-B.ttf', {}),
         ink='#3A1D12', paper='#FFF3DC', accent='#E5402A', white='#FFF6E6', dark='#2A130B', strip='#FFF6E6')
YEL, RED, CREAM, COCOA, MINT = '#FFC93C', '#E5402A', '#FFF3DC', '#3A1D12', '#8CCDB8'
SP = Speaker()
IT = {n: Sprite(n + '.png', 22) for n in ('flour', 'egg', 'butter', 'chips', 'cookie', 'earth')}
F = lambda s, z: L.display.run(s, z)


def ground(g, c):
    page(g, c, lines=False)


def rays(g, x, y, c, t, n=14, a=1.0, r=1500):
    for i in range(n):
        q = 2 * math.pi * i / n + t * .22
        w = math.pi / n * .92
        z = skia.Path()
        z.addPoly([skia.Point(x, y), skia.Point(x + r * math.cos(q - w / 2), y + r * math.sin(q - w / 2)), skia.Point(x + r * math.cos(q + w / 2), y + r * math.sin(q + w / 2))], True)
        g.path(z, c, a)


def solid(sp, g, x, y, w, c, a=1.0, r=0):
    """The shape of a thing in one flat colour."""
    k = w / sp.w
    v = col(c)
    with g.at(x, y, k, r, ax=sp.w / 2, ay=sp.h / 2):
        g.c.drawImage(sp.im.im, 0, 0, SMOOTH, P(a=a, cf=skia.ColorFilters.Matrix([0, 0, 0, 0, v.fR, 0, 0, 0, 0, v.fG, 0, 0, 0, 0, v.fB, 0, 0, 0, 1, 0])))


def land(d, h=900):
    """Drops in, squashes, settles: (height above, squash)."""
    if d <= 0:
        return h, 1.0
    f = span(d, 0, .16, inn)
    e = d - .16
    return h * (1 - f), 1 - (.24 * math.exp(-9 * e) * math.cos(26 * e) if e > 0 else -.10 * f)


# ---- A  0.0  "It's sort of like baking."
EA, SL, BK = Word(L, 'Earth', -.05, y=392, size=300, c=COCOA, enter='drop'), L.hand.run('is sort of like', 108), Word(L, 'baking', .66, y=1232, width=880, c=RED, enter='drop')


def a_(g, t):
    ground(g, YEL)
    rays(g, 540, 662, '#FFD765', t)
    EA.draw(g, t)
    h, s = land(t + .10)
    with g.at(540, 662 + 232 - h, 1, 0, kx=2 - s, ky=s, ay=232):
        IT['earth'].draw(g, 0, 0, 464, -14 + 26 * t, .3)
    write(g, SL, 540, 982, -3, span(t, .26, .60, linear), COCOA, 'c', t)
    BK.draw(g, t)
    SP.sticker(g, t, 540, 2010 + 700 * (1 - spring(t - .10, 1.8, .66)), .43, -1)


# ---- B  1.66  ingredients, C  4.10  mixed
POS = dict(flour=(318, 640, 500, 1.72, -4), egg=(770, 600, 262, 2.28, 8), butter=(330, 1070, 430, 2.68, 3), chips=(772, 1040, 420, 3.02, -5))
NM = {k: L.hand.run(v, 84) for k, v in dict(flour='flour', egg='egg', butter='butter', chips='chocolate').items()}
ING = Word(L, 'ingredients', 3.18, y=322, width=950, c=CREAM, enter='drop')
C1 = Caption(L.text, [(1.62, 2.52, 'You can start out with', [1.70, 1.76, 1.90, 2.10, 2.30]), (2.50, 3.22, 'a set of original', [2.46, 2.54, 2.70, 2.86]), (4.10, 5.02, 'mix them together,', [4.16, 4.24, 4.46])], 62)


def spiral(g, c, t, a=1.0):
    with g.at(540, 830, 1, -t * 210):
        for k in range(6):
            q = np.linspace(0, 1, 40)
            an = 2 * math.pi * k / 6 + q * 3.4
            r0, r1 = q * 1500, q * 1500
            z = skia.Path()
            z.addPoly([skia.Point(float(r * math.cos(b)), float(r * math.sin(b))) for r, b in zip(r0, an)] + [skia.Point(float(r * math.cos(b + .52)), float(r * math.sin(b + .52))) for r, b in zip(r1[::-1], an[::-1])], True)
            g.path(z, c, a)


def bc(g, t):
    m = span(t, 4.10, 4.98, bezier(.55, 0, .75, .7))
    ground(g, RED)
    if t > 4.02:
        spiral(g, '#D23521', t, span(t, 4.02, 4.3))
    ING.draw(g, t, 1 - span(t, 4.05, 4.25))
    for k, (x, y, w, t0, r) in POS.items():
        h, s = land(t - t0)
        if t < t0:
            continue
        a = 7.6 * m * m
        dx, dy = (x - 540) * (1 - .62 * m), (y - 830) * (1 - .62 * m)
        X, Y = 540 + dx * math.cos(a) - dy * math.sin(a), 830 + dx * math.sin(a) + dy * math.cos(a)
        hh = w * IT[k].h / IT[k].w / 2
        with g.at(X, Y + hh - h, 1 - .12 * m, 0, kx=2 - s, ky=s, ay=hh):
            IT[k].draw(g, 0, 0, w, r + math.degrees(a) * 1.4, .12 + .5 * min(1, h / 400))
        write(g, NM[k], x, y + hh + 76, r * .6, span(t, t0 + .16, t0 + .38, linear) * (1 - span(t, 4.02, 4.16)), CREAM, 'c', t)
    C1.strip(g, t, 1512, ink=COCOA)


# ---- D  5.04  into the oven, E  6.52  out again
C2 = Caption(L.text, [(5.04, 5.62, 'and put them in the', [5.02, 5.08, 5.18, 5.36, 5.46]), (6.50, 7.60, 'And when it comes out', [6.52, 6.60, 6.76, 6.94, 7.14]), (7.60, 8.06, 'of the oven,', [7.42, 7.50, 7.62])], 62)
OV = Word(L, 'oven', 5.56, y=402, size=400, c=COCOA, enter='drop', until=6.62)
BELL = L.hand.run('ding!', 190)


def oven(g, t):
    x0, y0, x1, y1 = 150, 520, 930, 1360
    g.box(x0 + 16, y0 + 26, x1 + 16, y1 + 26, '#000000', .28, rr=54, blur=26)
    g.box(x0, y0, x1, y1, CREAM, rr=54)
    g.box(x0, y0, x1, y0 + 150, '#F2DDB8', rr=54)
    g.box(x0, y0 + 90, x1, y0 + 150, '#F2DDB8')
    for i in range(4):
        cx = 262 + i * 118
        g.dot(cx, y0 + 76, 38, COCOA)
        a = math.radians(-120 + (190 * span(t, 5.70 + .05 * i, 6.35, inout) if i < 3 else 0))
        g.line(cx, y0 + 76, cx + 30 * math.cos(a), y0 + 76 + 30 * math.sin(a), CREAM, w=9)
    n = int(clamp(20 * (1 - span(t, 5.80, 6.50)), 0, 20))
    g.box(742, y0 + 38, 884, y0 + 114, '#2A130B', rr=14)
    g.text(L.typed.run(f'{n:02d}:00', 44), 813, y0 + 91, '#FF7B3A')
    heat = span(t, 5.72, 6.1) * (.86 + .14 * math.sin(t * 31))
    g.box(x0 + 70, y0 + 210, x1 - 70, y1 - 80, '#1A0B06', rr=30)
    g.fill(shader=rad(540, 1130, 420, [(0, '#FF8A2B', .95 * heat), (1, '#FF8A2B', 0)])) if False else None
    with g.clip(box=(x0 + 70, y0 + 210, x1 - 70, y1 - 80), r=30):
        g.fill(shader=rad(540, 1180, 470, [(0, '#FFB04A', heat), (.55, '#E8541E', heat), (1, '#6E1B0A', heat * .6)]))
        for i in range(3):
            g.line(x0 + 70, 900 + i * 140, x1 - 70, 900 + i * 140, '#0E0603', .75, w=9)
        p = span(t, 5.10, 5.50, out)
        if t < 7.02:
            IT['flour'].draw(g, 540, lerp(1900, 1140, p), 430, 0, .05, cf=tone(1 - .35 * heat, tint=(1.0, .82, .62)) if heat > .02 else None)
    s = 1 - span(t, 5.50, 5.66, inn) + span(t, 6.92, 7.12, inn)            # the door: open, shut, open
    with g.tilt(540, y1 - 80, rx=-86 * s, d=1500):
        g.box(x0 + 46, y0 + 186, x1 - 46, y1 - 58, '#F7E8CB', rr=36)
        with g.layer():
            g.box(x0 + 46, y0 + 186, x1 - 46, y1 - 58, '#F7E8CB', rr=36)
            g.box(x0 + 120, y0 + 300, x1 - 120, y1 - 130, '#000000', rr=26, blend='cut')
        g.box(x0 + 120, y0 + 300, x1 - 120, y1 - 130, '#FF8A2B', .20 * heat, rr=26)
        g.box(x0 + 120, y0 + 300, x1 - 120, y1 - 130, COCOA, .9, rr=26, w=10)
        g.box(x0 + 190, y0 + 226, x1 - 190, y0 + 258, COCOA, rr=16)


DEL, CHO, COO = L.hand.run('a delicious', 104), F('chocolate chip', 138), Word(L, 'cookie', 8.98, y=628, width=1010, c=RED, enter='rise')
PF = Puff(11, 360, ('#8A5A2E', '#C99455', '#4A2415'), 620)


def de(g, t):
    b = span(t, 7.12, 7.46, bezier(.5, 0, .8, .6))
    ground(g, MINT)
    if t < 7.62:
        z = 1 + 2.6 * span(t, 7.18, 7.60, inn)
        a, c, r = shake(t, 5.66, 14, 11, 15, 2)
        with g.at(540 + a, 1050 + c, z, r, ax=540, ay=1050):
            OV.draw(g, t)
            oven(g, t)
    if 6.60 < t < 7.2:
        q = spring(t - 6.60, 3.2, .35)
        with g.at(800, 420, q, 10 + 9 * math.sin((t - 6.6) * 34) * math.exp(-4 * (t - 6.6))):
            g.text(BELL, 0, 0, RED)
    if t > 7.12:
        with g.layer(span(t, 7.14, 7.52)):
            ground(g, YEL)
            rays(g, 540, 860, '#FFD765', t)
        lx = span(t, 7.12, 7.62, bezier(.3, .6, .3, 1))
        w = lerp(60, 760, lx) + 46 * (spring(t - 7.62, 2.4, .4) if t > 7.62 else 0) - 46 * span(t, 8.8, 8.98) + 36 * (spring(t - 8.98, 2.6, .4) if t > 8.98 else 0)
        write(g, DEL, 540, 262, -3, span(t, 8.26, 8.54, linear), COCOA, 'c', t)
        if t > 8.50:
            g.letters(CHO, 540, 1330, lambda i, n: (0, (1 - spring(t - 8.54 - i * .03, 2.8, .6)) * 90, 1, 0, span(t, 8.54 + i * .03, 8.60 + i * .03)), c=COCOA)
        COO.draw(g, t)
        PF.draw(g, t - 7.66, 540, 880, 330, 330)
        IT['cookie'].draw(g, 540 + wob(t, 3, .4) * 4, lerp(1140, 900, lx), w, -200 * (1 - lx) + 7 * (t - 7.6), .55 - .3 * span(t, 7.6, 7.8))
    if t < 7.9:
        C2.strip(g, t, 1512, ink=COCOA)


# ---- F  9.62  or banana bread
BAN = [Mark(curve([(-150, -96), (-140, -30), (-86, 48), (0, 86), (92, 74), (156, 20), (150, 0)]), 15, 31), Mark(curve([(-150, -96), (-128, -92), (-104, -50), (-46, 2), (28, 22), (100, 8), (150, 0)]), 15, 32), Mark(curve([(-140, -94), (-150, -124), (-132, -130)]), 17, 33), Mark(curve([(-96, 8), (-30, 54), (50, 60)]), 8, 34)]
LOAF = [Mark(curve([(-128, 96), (-132, 0), (-160, -34), (-150, -92), (-80, -118), (0, -106), (80, -118), (150, -92), (160, -34), (132, 0), (128, 96), (0, 102)], True), 15, 35), Mark(curve([(-70, -48), (-52, -40)]), 13, 36), Mark(curve([(44, -20), (64, -10)]), 13, 37), Mark(curve([(-40, 40), (-20, 50)]), 13, 38), Mark(curve([(70, 50), (84, 40)]), 13, 39)]
BB = [Word(L, 'banana', 10.40, y=560, width=940, c=YEL, enter='rise'), Word(L, 'bread', 10.60, y=815, width=780, c=YEL, enter='rise')]
ORA = L.hand.run('or a delicious piece of', 104)


def f_(g, t):
    k = SP.shot('wide') * lerp(1.16, 1.24, span(t, 9.6, 11.4))
    dark(g, L)
    SP.room(g, t, k, 540, blur=12, gain=.8)
    for w in BB:
        w.draw(g, t)
    SP.cut(g, t, k, 540)
    for i, (sh, x, y, r, t0) in enumerate(((BAN, 200, 1010, -10, 10.42), (LOAF, 888, 1030, 9, 10.64))):
        with g.at(x, y, 1.05, r):
            for j, m in enumerate(sh):
                m.draw(g, span(t, t0 + .12 * j, t0 + .30 + .12 * j, inout), t, CREAM)
    write(g, ORA, 540, 330, -2, span(t, 9.72, 10.36, linear), CREAM, 'c', t)


# ---- G  11.40  but you don't know
QM, QS = F('?', 210), dict(flour=1.05, egg=.90, butter=.70, chips=.80)       # each question mark fits inside its shape
ORD = (('flour', 12.24), ('egg', 12.52), ('butter', 12.86), ('chips', 13.40))
C4 = Caption(L.text, [(11.42, 12.20, "But you don't know what", [11.46, 11.54, 11.70, 11.90, 12.04]), (12.20, 13.42, 'the original source ingredients', [12.18, 12.28, 12.56, 12.92]), (13.42, 14.16, 'were like.', [13.44, 13.68])], 62)


def g_(g, t):
    ground(g, '#4A2415')
    for k, t0 in ORD:
        x, y, w, _, r = POS[k]
        x, y = x, 250 + (y - 420) * .78
        p = spring(t - t0, 2.6, .5)
        a, b, c = shake(t, t0, 9, 11, 15, 3)
        if t > t0:
            solid(IT[k], g, x + 10 + a, y + 16 + b, w * p, '#000000', .35, r)
            solid(IT[k], g, x + a, y + b, w * p, YEL, 1, r)
            with g.at(x + a, y + 72 * QS[k] + b, p * QS[k], -r):
                g.text(QM, 0, 0, COCOA)
    SP.sticker(g, t, 540, 2020 + 760 * (1 - spring(t - 11.44, 1.8, .66)), .49, 1.2)
    C4.strip(g, t, 1090, ink=COCOA)


# ---- H  14.20  the same is true with the Earth
EW = Word(L, 'Earth', 15.24, y=560, width=1000, c=COCOA, enter='rise')
C5 = Caption(L.text, [(14.18, 15.26, 'And the same is true with the', [14.22, 14.30, 14.40, 14.60, 14.76, 15.00, 15.18])], 62)
REC, UNK = L.hand.run('original recipe:', 116), F('unknown', 176)
BT = Puff(13, 300, ('#5C8FB8', '#E9F1F5', '#2F5C86'), 640)
BITE = skia.Path()
for x, y, r in ((372, -214, 96), (300, -300, 92), (404, -108, 84), (214, -372, 80), (430, -250, 120)):
    BITE.addCircle(x, y, r)


def h_(g, t):
    ground(g, YEL)
    rays(g, 540, 900, '#FFD765', t)
    EW.draw(g, t)
    s = span(t, 14.30, 15.34, bezier(.5, .05, .4, 1))
    a = 1080 * s
    m = span(t, 14.74, 14.96)
    w = 720 * (1 + .10 * math.sin(math.pi * span(t, 14.5, 15.3))) + 40 * (spring(t - 15.28, 2.4, .4) if t > 15.28 else 0)
    x, y = 540 + shake(t, 16.02, 16, 10, 15, 4)[0], 900
    with g.layer():
        if m < 1:
            IT['cookie'].draw(g, x, y, w * 1.0, a, .25)
        if m > 0:
            IT['earth'].draw(g, x, y, w, a - 1080 + (t - 15.3) * 5 * (t > 15.3), .25, a=m)
        if t > 16.02:
            with g.at(x, y, w / 937):
                g.path(BITE, '#000000', blend='cut')
    BT.draw(g, t - 16.02, x + 250, y - 200, 40, 40, 700)
    write(g, REC, 540, 1362, -2, span(t, 15.80, 16.24, linear), COCOA, 'c', t)
    if t > 16.36:
        q = spring(t - 16.36, 2.6, .5)
        with g.at(540, 1542, lerp(1.6, 1, clamp(q)), -2):
            g.text(UNK, 0, 0, RED, span(t, 16.36, 16.42))
    if t < 15.3:
        C5.strip(g, t, 1512, ink=COCOA)


def reel(g, t):
    c = shot(t)
    if c < 1.52: a_(g, t)
    elif c < 1.70: slide_over(g, t, 1.52, 1.70, a_, bc)
    elif c < 4.92: bc(g, t)
    elif c < 5.14: zoom_through(g, t, 4.92, 5.14, 540, 830, bc, de, 4.0, 40)
    elif c < 9.56: de(g, t)
    elif c < 9.78: whip(g, t, 9.56, 9.78, de, f_, -1, 0)
    elif c < 11.34: f_(g, t)
    elif c < 11.54: whip(g, t, 11.34, 11.54, f_, g_, -1, 0)
    elif c < 14.10: g_(g, t)
    elif c < 14.30: whip(g, t, 14.10, 14.30, g_, h_, 0, -1)
    else: h_(g, t)


def finish(t):
    return dict(ca=hits(t, (1.6, 5), (5.0, 9), (7.5, 8), (9.66, 9), (11.44, 9), (14.2, 9), (16.02, 7)), vig=.10, grain=.055)


# ---- the cover: run.py FOLDER cover 6.33
CT, CU = L.display.fit('Earth', 960), F('recipe unknown', 104)


def cover(g, t):
    ground(g, YEL)
    rays(g, 540, 820, '#FFD765', 2)
    g.text(CT, 540, 548, COCOA)
    with g.layer():
        IT['earth'].draw(g, 540, 818, 640, 6, .3)
        with g.at(540, 818, 640 / 937):
            g.path(BITE, '#000000', blend='cut')
    SP.sticker(g, t, 560, 2006, .47, -1)
    with g.at(540, 1112, 1, -3):
        w = CU.w / 2 + 46
        for d, c, a, b in ((12, '#000000', .35, 12), (0, CREAM, 1, 0)):
            q = skia.Path()
            q.addPoly([skia.Point(-w, -112 + d), skia.Point(w + 4, -118 + d), skia.Point(w - 3, 42 + d), skia.Point(-w + 5, 46 + d)], True)
            g.path(q, c, a, blur=b)
        g.text(CU, 0, 0, RED)
