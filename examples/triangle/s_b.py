"""8.7 to 21.1: hunting through the classifieds, haggling, comparing, the false front, the second pair."""
from base import *
BOX = {k: v for k, v in json.load(open(here('page.json'))).items()}
mid = lambda k: ((BOX[k][0] + BOX[k][2]) / 2, (BOX[k][1] + BOX[k][3]) / 2)
def ad_ring(k, sd=1, pad=26, w=7): a, b, c, d = BOX[k]; return Mark(np.vstack([ring((a + c) / 2, (b + d) / 2, (c - a) / 2 + pad, (d - b) / 2 + pad, -120, 0), ring((a + c) / 2 + 5, (b + d) / 2 - 3, (c - a) / 2 + pad + 9, (d - b) / 2 + pad + 5, -118, 40)]), w, sd, 1.4)
def ad_x(k, sd=1): a, b, c, d = BOX[k]; return [Mark([(a - 6, b + 14), ((a + c) / 2, (b + d) / 2 + 8), (c + 8, d - 16)], 8, sd), Mark([(c + 4, b + 4), ((a + c) / 2 + 8, (b + d) / 2), (a - 8, d - 6)], 8, sd + 1)]
X1, X2, RG = ad_x('sea', 3), ad_x('metro', 5), ad_ring('perfect', 7, 34)
MORE = [(k, ad_ring(k, 20 + i, 18, 17)) for i, k in enumerate(('want', 'ready', 'herit', 'park', 'farm', 'let', 'shop', 'abroad', 'lux'))]
NOTE = {k: HAND.run(s, 190) for k, s in dict(want='call', ready='visit twice', farm='floods?', abroad='why selling?', shop='check papers').items()}


NAT = dict(want=(1480, 640), ready=(640, 820), farm=(1010, 2080), abroad=(720, 500), shop=(1480, 1960))
def classifieds(g, t):                                                           # 8.7 - 10.9
    (ax, ay), (bx, by), (cx, cy) = mid('sea'), mid('metro'), mid('perfect')
    x = kf(t, (8.76, ax - 40), (8.98, ax, linear), (9.10, bx, swift), (9.18, bx + 16, linear), (9.34, cx, swift), (9.68, cx, linear), (10.04, 1100, swift)); y = kf(t, (8.76, ay + 60), (8.98, ay, linear), (9.10, by, swift), (9.18, by, linear), (9.34, cy + 20, swift), (9.68, cy, linear), (10.04, 1240, swift))
    k = kf(t, (8.76, 1.72), (9.34, 1.80, linear), (9.68, 1.92, linear), (10.04, .60, swift), (10.9, .63, linear)); r = kf(t, (8.76, -3), (9.10, 3, swift), (9.34, -2.5, swift), (9.68, -2, linear), (10.04, 1.5, swift), (10.9, 0, linear))
    a, b, c = shake(t, 9.60, 8, 12, 15, 2); g.fill('#CFC6B3')
    with g.at(W / 2 + a, H / 2 - 110 + b, k, r + c, ax=x, ay=y):
        g.c.drawImage(PAGE.im, 0, 0, SMOOTH, P())
        for M_, t0 in ((X1, 8.80), (X2, 9.08)):
            for i, m in enumerate(M_): m.draw(g, span(t, t0 + .09 * i, t0 + .09 + .09 * i, inout), t, RED)
        p = span(t, 9.36, 9.66, inout); RG.draw(g, p, t, RED)
        for i, (key, m) in enumerate(MORE):
            t0 = 9.98 + i * .075; q = span(t, t0, t0 + .16, inout); m.draw(g, q, t, RED)
            if key in NOTE: a_, b_ = mid(key); tag_note(g, NOTE[key], *NAT[key], -5 + 9 * (i % 2), (t - t0 - .10) / .12)
        if t < 9.72:
            hx, hy = follow(X1[0], span(t, 8.80, 8.89)) if t < 8.89 else follow(X1[1], span(t, 8.89, 8.98)) if t < 9.03 else follow(X2[0], span(t, 9.08, 9.17)) if t < 9.17 else follow(X2[1], span(t, 9.17, 9.26)) if t < 9.30 else follow(RG, p)
            pen(g, hx, hy, -48, 430, .7)
    g.fill(shader=rad(W / 2, H / 2 - 100, 1250, [(0, '#000000', 0), (.7, '#000000', 0), (1, '#1B1815', .30)]))
    say(g, t, 1520, CREAM, 74, bar=True)


PW = [Face('Archivo.ttf', wdth=w, wght=900).run('PATIENCE', 236) for w in np.linspace(62, 125, 12)]
SL = [HAND.fit('last price?', 320), HAND.fit('last LAST price?', 500)]
def haggle(g, t):                                                                # 10.9 - 12.3
    v = room(g, t, SP.shot('mid') * .98, push=.03 * span(t, 10.9, 12.3), y=1085)
    u = span(t, 10.88, 12.28) ** 1.15 * 8.5; i = min(int(u), 10); q = PW[i]; w = lerp(PW[i].w, PW[i + 1].w, u - i)      # the word is in no hurry at all
    with g.at(W / 2, 452, 1, 0, kx=w / q.w): g.text(q, 0, 0, CREAM, span(t, 10.9, 10.96))
    him(g, t, v)
    for run, t0, x, y, r, s in ((SL[0], 11.44, 212, 590, -6, -1), (SL[1], 11.76, 764, 664, 3, 1)):
        d = t - t0
        if d > 0:
            z = spring(d, 3.0, .5)
            with g.at(x + s * 300 * (1 - z), y, .5 + .5 * z, r * (2 - z)):
                a, b = run.w / 2 + 34, 78; p = skia.Path(); p.addPoly([skia.Point(-a, -b), skia.Point(a, -b + 6), skia.Point(a - 5, b), skia.Point(s * -70 + 44, b), skia.Point(s * -110, b + 52), skia.Point(s * -70 - 20, b), skia.Point(-a + 6, b - 5)], True)
                with g.at(7, 13): g.path(p, '#000000', .5, blur=11)
                g.path(p, CREAM); g.text(run, 0, 34, RED if s > 0 else INK)
    say(g, t, 1520, CREAM, 72, back=.5)


PLOT = [(0, 0, 'h_c', 'tag_2'), (1000, 0, 'h_a', 'tag_2b'), (1000, 1010, 'h_d', 'tag_5'), (0, 1010, 'h_b', 'tag_2')]
TAGT = (12.52, 13.30, 14.06, 14.92)
LOOP = Mark(np.vstack([ring(500, 610, 940, 1010, -140, 0), ring(506, 604, 962, 1034, -138, 30)]), 19, 31, 3)
OUT = Mark(ring(1090, 1210, 330, 170, -120, 24), 13, 33, 2); LOC, HMM = HAND.run('in the same locality', 270), HAND.run('hmm!', 220)
ROADS = [(TB.run('MAIN ROAD', 74), 60, 560, 0), (TB.run('40 FT ROAD', 74), 500, 40, -90), (TB.run('40 FT ROAD', 74), 500, 1170, -90)]
def street(g, t):                                                                # 12.3 - 16.14
    X = kf(t, (12.28, 40), (13.06, 0, linear), (13.32, 1000, swift), (13.84, 1010, linear), (14.10, 1000, swift), (14.72, 985, linear), (15.06, 500, swift), (16.00, 500), (16.22, 995, inn)); Y = kf(t, (12.28, 150), (13.84, 130, linear), (14.10, 1120, swift), (14.72, 1120, linear), (15.06, 640, swift), (16.00, 640), (16.22, 98, inn))
    k = kf(t, (12.28, 1.02), (13.06, 1.08, linear), (13.32, 1.05, inout), (14.72, 1.08, linear), (15.06, .535, swift), (16.00, .55, linear), (16.22, 1.31, inn)); r = kf(t, (12.28, -1.2), (13.32, 1.2, inout), (14.10, -1.2, inout), (15.06, 0, swift))
    news(g, t, X * .16, Y * .16)
    with g.at(W / 2, 830, k, r, ax=X, ay=Y):
        for a, b, c, d in ((500, -1100, 500, 2100), (-1500, 560, 2500, 560)):    # two roads
            dx, dy = (88, 0) if a == c else (0, 88); g.line(a - dx, b - dy, c - dx, d - dy, INK, 9); g.line(a + dx, b + dy, c + dx, d + dy, INK, 9); n = 26
            for i in range(n): g.line(lerp(a, c, i / n), lerp(b, d, i / n), lerp(a, c, (i + .5) / n), lerp(b, d, (i + .5) / n), INK, 7, cap='butt') if hasattr(g, 'line') else None
        for run, x, y, r_ in ROADS: 
            with g.at(x, y, 1, r_): g.box(-run.w / 2 - 30, -46, run.w / 2 + 30, 46, NEWS); g.text(run, 0, run.cap / 2, INK)
        for i, (x, y, h, tag) in enumerate(PLOT):
            t0 = TAGT[i]; e = spring(t - (t0 - .20), 2.2, .6) if i else 1
            spr(h).draw(g, x, y + 330, 760 * (.86 + .14 * e), 0, .16, ay=1); d = t - t0
            if d > 0:
                a = 40 * math.exp(-2.4 * d) * math.cos(9 * d); ln = 120 * span(d, 0, .10, out); px, py = x + (-40 if tag == 'tag_5' else 60), y + 40; hx, hy = px + ln * math.sin(math.radians(a)), py + ln * math.cos(math.radians(a)); g.line(px, py, hx, hy, INK, 5); g.dot(px, py, 9, INK)
                spr(tag).draw(g, hx, hy, 470 if tag == 'tag_5' else 360, -7 + a * .5, .5, ax=.12, ay=.5, a=1 - (i == 1) * span(t, 16.06, 16.18))
        OUT.draw(g, span(t, 14.34, 14.60, inout), t, RED); write(g, HMM, 1096, 836, -8, span(t, 14.56, 14.72, linear), RED, 'l', t)
        LOOP.draw(g, span(t, 15.18, 15.74, inout), t, BLUE); write(g, LOC, 500, 1860, -3, span(t, 15.0, 15.86, linear), BLUE, 'c', t)
    say(g, t)


FALL = (17.80, 18.14)
TILT = 1
FD = Puff(9, 520, ('#8E8574', '#B9AE99', '#5E574B'), 900, up=True)
def front(g, t):                                                                 # 16.14 - 18.56  the pretty house is only a flat
    a, b, c = shake(t, FALL[1], 24, 8, 14, 4); a2, b2, _ = shake(t, 16.24, 6, 12, 15, 2); a, b = a + a2, b + b2; base = 1206
    with g.at(W / 2 + a, H / 2 + b, 1 + .035 * span(t, 16.22, 18.5), c, ax=W / 2, ay=H / 2):
        news(g, t, 60, 20); g.line(50, base - 60, 1030, base - 60, INK, 7)
        spr('ruin').draw(g, W / 2, base, 1230, 0, .12, ay=.925) if t > FALL[0] - .05 else None
        p = span(t, *FALL, lambda q: q ** 2.4); s = 1
        lean = 2.2 * math.sin(40 * (t - 17.62)) * span(t, 17.62, 17.8) if t < FALL[0] else 0
        if p < 1:
            by = base - 40 + 800 * (1 - s)
            with g.tilt(W / 2, by, rx=TILT * 88 * p, k=1.0, d=1500):
                spr('front').draw(g, W / 2, by + 40, 1230, lean * .25, .10 + .5 * p, ay=.925)
                d = t - 16.90
                if d > 0:
                    w = 44 * math.exp(-2.2 * d) * math.cos(8.4 * d); ln = 120 * span(d, 0, .10, out); px, py = W / 2 - 20, by - 470; hx, hy = px + ln * math.sin(math.radians(w)), py + ln * math.cos(math.radians(w)); g.line(px, py, hx, hy, INK, 5); spr('tag_cheap').draw(g, hx, hy, 520, -8 + w * .5, .5, ax=.108, ay=.5)
        FD.draw(g, t - FALL[1], W / 2, base + 30, 470, 20, 520)
    say(g, t)


JOIN2 = (19.26, 19.94)
TAPE = [(20.38, 1, 742, -8, 0, 0), (20.52, -1, 1432, 6, 210, 1), (20.66, 1, 1566, -4, 90, 1)]
def sling(g, x, y, ends, a=1.0):
    """Cable, hook and two straps down to a beam."""
    g.line(x, -40, x, y - 150, INK, 8); [g.line(x, y - 12, ex, ey, INK, 6) for ex, ey in ends]; spr('hook', 12).draw(g, x, y, 118, 0, .3, ay=.93)
def pair2(g, t):                                                                 # 18.56 - 21.06  cheap + quick, over his head
    q = [shake(t, a, m, 9, 15, i) for i, (a, m) in enumerate(((JOIN2[0], 12), (JOIN2[1], 22), (20.44, 16)))]; dx, dy, dr = (sum(z[i] for z in q) for i in range(3))
    with g.at(W / 2 + dx, H / 2 + dy, 1, dr, ax=W / 2, ay=H / 2):
        v = room(g, t, push=.05 * span(t, 18.56, 21.0)); cam = Cam(W / 2, 640, 134, yaw=kf(t, (18.56, -14), (JOIN2[1], 0, inout)), pitch=kf(t, (18.56, 8), (JOIN2[1], 0, inout)), about=MID); fly = {}
        for s, t1 in ((0, JOIN2[0]), (1, JOIN2[1])):
            z = 1 - span(t, t1 - .74, t1, bezier(.3, 0, .6, 1)); w = .5 * math.sin(5 * (t - t1)) * z; fly[s] = (cam.world((-1.4 if s == 0 else 1.6) * z + w, 7.5 * z, 0), rot((1, 1, 1), (14 if s == 0 else -14) * z))
        sl = span(t, 20.40, 20.56, inn); fly[1] = (fly[1][0] + cam.world(.42 * sl, -.95 * sl), rot((1, 1, 1), -9 * sl)) if t > 20.4 else fly[1]
        for s, t1, cx in ((0, JOIN2[0], 352), (1, JOIN2[1], 728)):
            u = span(t, t1 + .10, t1 + .55, inn); z = 1 - span(t, t1 - .74, t1, bezier(.3, 0, .6, 1)); oy = -7.5 * 134 * z; hx = cx + (-1.4 if s == 0 else 1.6) * 134 * z
            if u < 1: sling(g, hx, 330 + oy - 700 * u, [(hx - 90 * (1 - u), 470 + oy - 560 * u), (hx + 90 * (1 - u), 470 + oy - 560 * u)])
        with shadowed(g, 10, 22, 20, .6): set3(g, cam, ('cheap' if t > 18.5 else None, 'quick' if t > 19.18 else None, None), fly, (1, 1, 0), .97)
        grit(g, t - 20.42, 560, 330, 90, 3); grit(g, t - 20.60, 610, 360, 60, 5); grit(g, t - JOIN2[1], 560, 330, 40, 6)
        for front_ in (0, 1):
            for t0, s, y, r, off, fr in TAPE:
                p = span(t, t0, t0 + .17, out)
                if p > 0 and fr == front_: spr('tape', 14).draw(g, W / 2 + s * (1 - p) * -2300 + off - 100, y, 2300, r, .35)
            if not front_: him(g, t, v)
    if t < 20.4: say(g, t, 1506, CREAM, 72, back=.42)
