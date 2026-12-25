"""21.1 to 39.7: far away, falling bricks, other factors, the record, the papers, the third pair, the bill, the ruin again."""
from base import *
HERE_, NOTES = HAND.run('you are here', 150), [(HAND.run(s, 148), x, y, r, c, a) for s, x, y, r, c, a in (('water?', 90, 470, -6, BLUE, (330, 500, 440, 640)), ('parking?', 640, 400, 5, RED, (800, 440, 690, 590)), ('power cuts?', 40, 1330, 4, RED, (300, 1230, 380, 1130)), ('sunlight?', 640, 1290, -5, BLUE, (780, 1190, 720, 1110)), ('road?', 420, 270, -3, BLUE, (540, 300, 545, 560)))]
ARR = [[Mark(p, 8, 60 + i) for p in arrow(*a[5], bend=.16, head=34)] for i, a in enumerate(NOTES)]


def far(g, t):                                                                   # 21.06 - 23.3  a very long way from the city
    X = kf(t, (21.06, -120), (21.42, 20, linear), (21.80, 2400, swift), (21.98, 2430, linear), (22.30, 4800, swift), (22.40, 4815, linear), (22.70, 6100, swift), (23.3, 6130, linear)); G_ = 1240
    news(g, t, X * .22); a, b, c = shake(t, 22.98, 9, 12, 15, 3)
    with g.at(a, b):
        for i in range(-1, 14):                                                  # poles and wires, further back
            x = i * 640 - X * .72; 
            if -700 < x < 1700:
                g.line(x, 700, x, G_ - 40, INK, 9); g.line(x - 62, 742, x + 62, 742, INK, 8); g.line(x - 44, 782, x + 44, 782, INK, 6)
                for q in (-56, 56, 0): p = skia.Path(); p.moveTo(x + q, 740); p.quadTo(x + q + 320, 830, x + q + 640, 740); g.path(p, INK, .8, w=3)
        g.box(-10, G_ - 6, 1090, G_ + 104, INK); [g.box(q - 60, G_ + 40, q + 60, G_ + 54, CREAM) for q in ((j * 260 - X * 1.0) % 2080 - 300 for j in range(8))]
        for i, x0 in enumerate((0, 2400, 4800)):
            x = 540 + (x0 - X) * 1.0
            if -400 < x < 1480: spr(f'mile_{i}').draw(g, x, G_ + 6, 520, 0, .10, ay=1)
        x = 560 + (6100 - X)
        if x < 1500:
            spr('h_c').draw(g, x, G_ + 4, 470, 0, .10, ay=1); d = t - 22.66      # the pin
            if d > 0:
                y = 868 - 900 * (1 - span(d, 0, .30, lambda p: p * p)); q = skia.Path(); q.moveTo(x, y + 92); q.cubicTo(x - 22, y + 40, x - 66, y + 8, x - 66, y - 40); q.arcTo(skia.Rect.MakeLTRB(x - 66, y - 106, x + 66, y + 26), 180, 180, False); q.cubicTo(x + 66, y + 8, x + 22, y + 40, x, y + 92); q.close()
                with g.at(6, 10): g.path(q, '#000000', .35, blur=8)
                g.path(q, RED); g.dot(x, y - 40, 27, CREAM); write(g, HERE_, x - 6, y - 150, -5, span(t, 22.98, 23.18, linear), RED, 'c', t)
    say(g, t)


WALL, BR = Img(here('wall.png')), json.load(open(here('wall.json')))
_r = np.random.default_rng(12); FALLS = {int(i): 23.70 + .030 * n + .02 * _r.random() for n, i in enumerate(_r.permutation([i for i, b in enumerate(BR) if 0 < b[0] + b[2] / 2 < 1080 and 60 < b[1] < 640])[:22])}
def wall(g, t):                                                                  # 23.3 - 24.24  the painted wall gives up
    k, x0, y0 = 1.0, 0, 440; a, b, c = shake(t, 23.78, 13, 5, 13, 2); news(g, t, 30, 90)
    with g.at(W / 2 + a, H / 2 + b, 1 + .03 * span(t, 23.3, 24.24), c, ax=W / 2, ay=H / 2):
        with g.at(8, 18): g.box(x0, y0, x0 + 1080 * k, y0 + 760 * k, '#000000', .45, blur=22)
        with g.at(x0, y0, k):
            g.c.drawImage(WALL.im, 0, 0, SMOOTH, P())
            for i, t0 in FALLS.items():
                if t > t0:
                    x, y, w, h = BR[i]; g.box(x - 3, y - 3, x + w + 3, y + h + 3, '#1A130F'); g.fill if False else None; g.c.drawRect(skia.Rect.MakeXYWH(x - 3, y - 3, w + 6, 26), P(shader=lin(0, y - 3, 0, y + 24, [(0, '#000000', .8), (1, '#000000', 0)])))
            for i, t0 in FALLS.items():
                d = t - t0
                if 0 < d < .8:
                    x, y, w, h = BR[i]; q = rnd('b', i) - .5
                    with g.at(x + w / 2 + q * 420 * d, y + h / 2 + 90 * d + 2900 * d * d, 1 + .5 * d, q * 420 * d):
                        g.box(-w / 2 + 8, -h / 2 + 12, w / 2 + 8, h / 2 + 12, '#000000', .35, blur=9); g.c.drawImageRect(WALL.im, skia.Rect.MakeXYWH(max(0, x), y, min(w, 1080 - max(0, x)), h), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMOOTH, P())
        for n, (i, t0) in enumerate(FALLS.items()):
            if n % 4 == 0: x, y, w, h = BR[i]; grit(g, t - t0, x0 + (x + w / 2) * k, y0 + (y + h) * k, 26, i, 90, ('#B4513A', '#8E5B4A', '#D9CFBE'))
    say(g, t)


def factors(g, t):                                                               # 24.24 - 25.8
    news(g, t, -40, 160); e = spring(t - 24.20, 2.2, .6); spr('h_d').draw(g, W / 2, 1130, 600 * (.9 + .1 * e), .6 * wob(t, 5), .2, ay=1)
    for i, (run, x, y, r, c, a) in enumerate(NOTES):
        t0 = 24.28 + i * .22; write(g, run, x, y, r, span(t, t0, t0 + .20, linear), c, 'l', t); L_, hd = ARR[i]; L_.draw(g, span(t, t0 + .12, t0 + .26, inout), t, c); hd.draw(g, span(t, t0 + .24, t0 + .32, linear), t, c)
    say(g, t)


def record(g, t):                                                                # 25.8 - 27.44
    a, b, c = shake(t, 26.0, 12, 11, 15, 3); z = span(t, 26.80, 27.10, swift); k = lerp(1, 2.35, z); news(g, t, 0, 0, c='#4568D6')
    with g.at(W / 2 + a, lerp(H / 2, 830, z) + b, k * (1 + .02 * span(t, 27.0, 27.44)), c, ax=W / 2, ay=lerp(H / 2, 1096, z)):
        p = span(t, 26.40, 26.84, inout); s = span(t, 25.78, 26.0, lambda q: q ** 1.7); d = t - 26.40
        if t > 26.36: spr('disc').draw(g, W / 2, lerp(700, 1096, p), 830, -300 * (1 - span(t, 26.40, 27.0, out)) + 5 * (t - 27.0), .12 + .1 * p)
        with g.clip(box=(-200, -400, 1300, 1080 if t > 26.36 else 3000)) if False else g.at(0, 0): spr('sleeve').draw(g, W / 2, lerp(700, 636, p), 860 * lerp(1.9, 1, s), lerp(-16, -2, s), lerp(1.4, .3, s), a=span(t, 25.78, 25.84))
    say(g, t, 1540, CREAM) if t < 26.86 else None


DOCS = [('doc_title', 27.52, 326, 640, -8, 620), ('doc_plan', 27.74, 770, 690, 6, 620), ('doc_agree', 27.98, 540, 1010, -1.5, 700)]
TK = [Mark(tick(330, 690, 210), 24, 70), Mark(tick(800, 640, 210), 24, 71)]
_s = np.array([(0, 0), (18, -70), (40, -88), (44, -20), (30, 34), (66, -10), (92, -34), (100, 6), (128, -26), (150, 2), (176, -58), (196, -92), (188, 10), (222, -24), (250, 0), (282, -30), (330, -14), (400, -40)], float); SIGN = Mark(curve(_s * 1.0 + (0, 0)), 9, 72, .8)
def papers(g, t):                                                                # 27.44 - 29.72
    q = [shake(t, d[1], 12, 13, 16, i) for i, d in enumerate(DOCS)]; a, b, c = (sum(z[i] for z in q) for i in range(3)); z = span(t, 28.42, 28.86, swift); news(g, t, 0, 0, c='#F2BE4A')
    fx, fy = 474, 1298                                                           # the line to sign on
    with g.at(W / 2 + a, lerp(H / 2, 940, z) + b, lerp(1, 1.86, z) * (1 + .03 * span(t, 28.8, 29.72)), c, ax=lerp(W / 2, fx, z), ay=lerp(H / 2, fy - 40, z)):
        for n, t0, x, y, r, w in DOCS:
            p = span(t, t0 - .13, t0, lambda v: v ** 1.6)
            if p > 0: spr(n).draw(g, x, y, w * lerp(1.75, 1, p), r + 14 * (1 - p), lerp(1.3, .18, p), a=span(p, 0, .3))
            if n == 'doc_plan': pass
        [m.draw(g, span(t, t0, t0 + .14, inout), t, BLUE) for m, t0 in zip(TK, (28.10, 28.24))] if t < 28.7 and False else None
        with g.at(330, 1294, .92, -1.5): SIGN.draw(g, span(t, 29.16, 29.58, linear), t, BLUE, grain=False)
        if t > 28.5:
            p = span(t, 29.16, 29.58, linear); u = follow(SIGN, p); w_ = 1 - span(t, 29.08, 29.16); e = span(t, 28.5, 28.8, out); px, py = 330 + u[0] * .92, 1294 + u[1] * .92
            pen(g, px + 30 * w_ * math.sin(9 * t) + 500 * (1 - e), py - 46 * w_ - 18 * w_ * math.sin(13 * t) - 300 * (1 - e), -50, 470, .35 + .4 * w_, 'pen_blue')
    say(g, t, 1578, INK)


JOIN3 = (30.46, 31.36); NUM = Img(here('digits.png')); CASE = spr
def meter(g, t, x, y, w):
    """Seven rolling wheels that end on all nines."""
    k = w / 1010; s = spr('meter')
    with g.at(x, y, k, 0, ax=505, ay=165):
        g.box(156, 74, 956, 256, '#17110A')
        with g.clip(box=(160, 78, 952, 252)):
            for j in range(7):
                stop = 33.02 + .05 * j; v = [3, 5, 7, 9, 12, 16, 22][j]; u = max(0.0, stop - t); pos = 9 - v * (u - .10 * (1 - math.exp(-u / .10))) if t < stop else 9 + .16 * math.exp(-14 * (t - stop)) * math.sin(50 * (t - stop)); q = pos % 10; cx = 160 + 113 * j
                for o in (-1, 0, 1):
                    n = int(math.floor(q)) + o; g.c.drawImageRect(NUM.im, skia.Rect.MakeXYWH(0, (n % 10) * 150, 110, 150), skia.Rect.MakeXYWH(cx + 2, 165 - 75 + (n - q) * 150, 109, 150), SMOOTH, P())
                g.box(cx - 2, 70, cx + 2, 260, '#17110A')
            g.fill(shader=lin(0, 78, 0, 252, [(0, '#000000', .72), (.25, '#000000', .05), (.7, '#000000', 0), (1, '#000000', .6)]))
    s.draw(g, x, y, w, 0, .5)
def pair3(g, t):                                                                 # 29.72 - 33.42  great + quick, then the price
    q = [shake(t, a, m, 9, 15, i) for i, (a, m) in enumerate(((JOIN3[0], 14), (JOIN3[1], 26), (32.72, 14), (33.34, 10)))]; dx, dy, dr = (sum(z[i] for z in q) for i in range(3))
    with g.at(W / 2 + dx, H / 2 + dy, 1, dr, ax=W / 2, ay=H / 2):
        v = room(g, t, push=.06 * span(t, 29.72, 33.4)); cam = Cam(W / 2, 640, 134, yaw=kf(t, (29.7, 18), (JOIN3[1], 0, inout)), pitch=kf(t, (29.7, 6), (JOIN3[1], 0, inout)), about=MID)
        fly = {0: come(cam, t, 29.94, JOIN3[0], (-10, 3, 3), (1, 1, 1), 95, lambda p: p ** 1.5), 1: come(cam, t, JOIN3[1] - .20, JOIN3[1], (12, 2.4, 2), (1, 1, 1), -30, linear)}
        with shadowed(g, 10, 22, 20, .6): set3(g, cam, ('great' if t > 29.94 else None, 'quick' if t > JOIN3[1] - .20 else None, None), fly, (1, 1, 0), .97)
        for i in range(9):                                                       # speed lines behind the fast one
            u = span(t, JOIN3[1] - .16 + .008 * i, JOIN3[1] + .16 + .01 * i); y = 420 + i * 52
            if 0 < u < 1: g.line(760 + 40 * (i % 3) + 500 * u, y, 1180, y - 30, CREAM, 5 * (1 - u), .8 * (1 - u))
        grit(g, t - JOIN3[1], 560, 330, 60, 8); him(g, t, v); s = spring(t - 32.60, 2.0, .62)
        if t > 32.56: meter(g, t, W / 2, 1486 + 800 * (1 - s), 940)
    say(g, t, 1506, CREAM, 72, back=.42)


BILL = [(33.42, None, None), (33.50, 'THE BILL', None), (33.62, 'Premium location', '₹₹₹'), (34.42, 'Better amenities', '₹₹₹'), (35.52, 'High demand', '₹₹₹₹'), (35.98, 'TOTAL', None)] + [(36.12 + .052 * i, None, '₹' * 11) for i in range(16)]
B1, B2, B3 = Face('Archivo.ttf', wdth=84, wght=640), HD, Face('Archivo.ttf', wdth=100, wght=900)
ROLL = PP.stock(760, 2400, '#FAF6EA', .9, .14, 77); ROLL = Img(PP.rgba(ROLL, PP.edge(760, 2400, 1.0, 5)))
PLUS = [(HAND.fit(s, z), x, y, r, t0) for s, z, x, y, r, t0 in (('prime spot!', 400, 612, 276, 3, 33.66), ('+ pool  + gym', 440, 600, 386, 3, 34.42), ('+ lift (works!)', 450, 596, 500, 2, 34.86))]
FULL = HD.run(W2('HOUSE FULL'), 170)
def sold(g, t):
    """The house gets better, and so does its price."""
    a, b, c = shake(t, 35.62, 13, 12, 15, 5); up = -900 * span(t, 36.12, 36.6, inn)
    with g.at(a, b + up):
        e = spring(t - 33.38, 2.2, .6); spr('h_b').draw(g, 332, 640, 540 * (.88 + .12 * e), -1, .18, ay=1); d = t - 33.56
        if d > 0:
            y = 276 - 600 * (1 - span(d, 0, .24, lambda p: p * p)); q = skia.Path(); x = 318; q.moveTo(x, y + 92); q.cubicTo(x - 22, y + 40, x - 66, y + 8, x - 66, y - 40); q.arcTo(skia.Rect.MakeLTRB(x - 66, y - 106, x + 66, y + 26), 180, 180, False); q.cubicTo(x + 66, y + 8, x + 22, y + 40, x, y + 92); q.close()
            with g.at(6, 10): g.path(q, '#000000', .35, blur=8)
            g.path(q, RED); g.dot(x, y - 40, 27, CREAM)
        for i, (run, x, y, r, t0) in enumerate(PLUS): write(g, run, x, y, r, span(t, t0, t0 + .36, linear), BLUE if i else RED, 'l', t)
        p = span(t, 35.50, 35.62, lambda v: v ** 1.7)
        if p > 0:
            with g.at(304, 500, .63 * lerp(2.1, 1, p), -9):
                w, h = FULL.w / 2 + 40, 112; g.box(-w, -h, w, h, CREAM, .92 * span(p, .2, 1)); g.box(-w, -h, w, h, RED, span(p, .2, 1), w=14); g.text(FULL, 0, FULL.cap / 2, RED, span(p, .2, 1))
def bill(g, t):                                                                  # 33.42 - 36.96  it prints itself
    news(g, t, 60, -60); LH = 122; y1 = 1330; n = 0.0
    for i, (t0, _, _) in enumerate(BILL): n += span(t, t0, t0 + (.10 if i < 6 else .045), inout) * (1.45 if i in (1,) else 1.0)
    j = 2.5 * math.sin(170 * t) * (1 if any(0 < t - b[0] < .16 for b in BILL) or 35.98 < t < 36.94 else 0); top = y1 - n * LH - 60 - 58 * span(t, 33.50, 33.60)
    if t < 36.6: sold(g, t)
    with g.at(j, 0):
        with g.clip(box=(0, -200, W, y1)):
            with g.at(10, 20): g.box(160, top, 920, y1 + 60, '#000000', .36, blur=22)
            hp, yy = max(10, y1 + 80 - top), 0
            while yy < hp:                                                       # as much paper as it takes
                q0 = 0 if yy == 0 else 60; m_ = min(2300 - q0, hp - yy); g.c.drawImageRect(ROLL.im, skia.Rect.MakeXYWH(0, q0, 760, m_), skia.Rect.MakeXYWH(160, top + yy, 760, m_ + 1), SMOOTH, P()); yy += m_
            y = top + 40
            for i, (t0, a_, b_) in enumerate(BILL):
                y += LH * (1.45 if i == 1 else 1.0)
                if y > y1 + LH or y < -LH or t < t0: continue
                if a_ == 'THE BILL': r = B2.run(W2(a_), 164); g.text(r, 540, y - 36, INK); g.line(200, y - 8, 880, y - 8, INK, 5)
                elif a_ == 'TOTAL': g.line(200, y - 104, 880, y - 104, INK, 5); g.text(B2.run(a_, 118), 200, y - 12, INK, align='l')
                elif a_: g.text(B1.run(a_, 62), 200, y - 26, INK, align='l'); g.text(B3.run(b_, 58), 880, y - 26, RED, align='r')
                elif b_: g.text(B3.fit(b_, 680), 540, y - 30, RED)
        g.box(96, y1 - 34, 984, y1 + 62, '#000000', .4, blur=16, rr=20); g.box(96, y1 - 40, 984, y1 + 56, INK, rr=20); g.box(140, y1 - 12, 940, y1 + 4, '#000000'); g.box(140, y1 + 4, 940, y1 + 8, '#4A443D')
        [g.dot(910 - 36 * q, y1 + 32, 9, (RED if int(t * 12) % 2 else '#5A241B') if q == 0 else '#4A443D') for q in range(3)]
    say(g, t, 1520)


EXP, BET, DOES = HD.fit('EXPENSIVE', 930), HD.fit('BETTER', 610), SE.run("doesn't automatically mean", 78)
def again(g, t):                                                                 # 36.96 - 39.68  same ruin, new price
    news(g, t, -60, 40); base = 1300; a, b, c = shake(t, 37.62, 12, 11, 15, 2); a2, b2, _ = shake(t, 39.16, 12, 11, 15, 4)
    with g.at(W / 2 + a + a2, H / 2 + b + b2, 1, c, ax=W / 2, ay=H / 2):
        g.line(50, base - 46, 1030, base - 46, INK, 7); spr('ruin').draw(g, 450, base, 1000, 0, .12, ay=.925)
        f = span(t, 37.44, 37.66, inout); w = 5 * math.sin(3 * t) + 26 * math.exp(-5 * max(0, t - 37.66)) * math.sin(18 * max(0, t - 37.66)); hx, hy = 470, 960; g.line(455, 830, hx, hy, INK, 5)
        with g.tilt(hx, hy, rx=180 * f if f < .5 else 180 * f - 180, d=1600): spr('tag_dear' if f >= .5 else 'tag_cheap').draw(g, hx, hy, 520, -7 + w * .4, .5, ax=.108, ay=.5)
        d, y0 = t - 37.50, 212
        if d > 0:
            with g.at(W / 2, y0 + EXP.cap / 2, lerp(1.5, 1, span(d, 0, .12, out))): g.text(EXP, 0, EXP.cap / 2, INK, span(d, 0, .04))
        write(g, DOES, W / 2, y0 + EXP.cap + 92, -1.5, span(t, 37.74, 38.72, linear), INK, 'c', 0); yb = y0 + EXP.cap + 138
        if t > 39.06:
            with g.at(W / 2, yb + BET.cap / 2, lerp(1.6, 1, span(t, 39.06, 39.16, out))): g.text(BET, 0, BET.cap / 2, RED, span(t, 39.06, 39.09))
    SP.sticker(g, t, 742, 2090 + 900 * (1 - spring(t - 36.94, 1.8, .7)), .57, 1)
    say(g, t, 420, INK, 96) if t < 37.5 else None
