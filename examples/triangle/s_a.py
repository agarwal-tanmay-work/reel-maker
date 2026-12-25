"""0.0 to 8.7: never earn money, the triangle arrives, its three names, the first pair, wait."""
from base import *
CAP[:] = [q for q in CAP if q[2] not in ("It's", 'and')]
NV, MN, EARN = HD.fit('NEVER', 1000), HD.fit('MONEY', 1000), SE.run('earn', 158)
hard = lambda p: p ** 1.55                                                       # heavy things speed up until they hit
LAND = (2.62, 3.04, 3.48)
DUST = [Puff(3 + i, 150, ('#CFC7B6', '#A79F8E', '#6B655A'), 420) for i in range(3)]


def hook(g, t):                                                                  # 0.0 - 4.0
    sh = [shake(t, a, m, 9, 15, i) for i, (a, m) in enumerate(((.42, 9), (1.04, 16), (LAND[0], 13), (LAND[1], 13), (LAND[2], 26)))]
    dx, dy, dr = (sum(q[i] for q in sh) for i in range(3))
    push = kf(t, (0, .10), (.34, .0, out), (2.1, .02, linear), (3.5, .05, inout), (4.0, .07, linear))
    with g.at(W / 2 + dx, H / 2 + dy, 1, dr, ax=W / 2, ay=H / 2):
        v = room(g, t, push=push)
        # NEVER stands up; the first beam knocks it away
        def nev(i, n):
            d = t - .20 - i * .030; s = spring(d, 2.7, .62) if d > 0 else 0; e = t - 2.50 - .02 * i
            if e > 0: return (i - 1.2) * 620 * e + 900 * e, -1500 * e + 2100 * e * e, 1, (i - 2) * 160 * e + 60 * e, 1
            return 0, (1 - s) * NV.cap * 1.05, 1, 0, 1 if d > 0 else 0
        with (g.clip(box=(0, 0, W, 215 + NV.cap + 8)) if t < 2.44 else g.at(0, 0)): g.letters(NV, W / 2, 215 + NV.cap, nev, c=CREAM)
        # MONEY slams in, then lets go, letter by letter
        def mon(i, n):
            d, e = t - 1.0 - i * .012, t - 1.80 - .05 * ((i * 3) % 5)
            if d <= 0: return 0, 0, 1, 0, 0
            if e > 0: return (i - 2) * 60 * e, 2900 * e * e, 1, (1 if i % 2 else -1) * (30 + 150 * e) * min(1, e * 6), 1
            return 0, 0, lerp(1.6, 1, span(d, 0, .13, out)), 0, span(d, 0, .04)
        g.letters(MN, W / 2, 215 + NV.cap + 40 + MN.cap, mon, c=CREAM)
        d = t - .74; e = max(0, t - 1.84)                                        # "earn", on a red strip across the join
        if d > 0 and e < .8:
            with g.at(258 - 500 * e, 562 + 2600 * e * e - 300 * e, lerp(1.5, 1, span(d, 0, .12, out)), -8 - 160 * e):
                q = skia.Path(); q.addPoly([skia.Point(-172, -66), skia.Point(170, -72), skia.Point(176, 60), skia.Point(-168, 68)], True)
                with g.at(6, 10): g.path(q, '#000000', .45, blur=9)
                g.path(q, RED, span(d, 0, .04)); g.text(EARN, 0, 40, CREAM)
        # three bare beams
        cam = Cam(W / 2, 1052, 158, yaw=kf(t, (2.2, 16), (LAND[2], 0, inout)), pitch=kf(t, (2.2, -9), (LAND[2], 0, inout)), about=MID)
        fly = {0: come(cam, t, 2.10, LAND[0], (-9.5, 5.5, 3), (1, .3, .2), -210, hard), 1: come(cam, t, 2.50, LAND[1], (9.5, 4, 4), (.2, 1, .3), 220, hard), 2: come(cam, t, 2.98, LAND[2], (1.5, -9.5, 7), (.3, .2, 1), 170, hard)}
        if t > 2.08: set3(g, cam, ('great' if t > 2.10 else None, 'cheap' if t > 2.50 else None, 'quick' if t > 2.98 else None), fly, (0, 0, 0), .95)
        for i, (px, py) in enumerate(((330, 900), (560, 560), (850, 1230))): grit(g, t - LAND[i], px, py, 60, 11 + i)
        him(g, t, v)
    say(g, t, 1506, CREAM, 72, back=.42)
    if t < .36:                                                                  # it all starts on the property page, which is snatched away
        p = span(t, .05, .34, bezier(.6, 0, .9, .6))
        with g.at(W / 2 - 260 * p, 900 - 2300 * p, .66, -2 - 24 * p, ax=1100, ay=1370):
            g.box(-20, 30, 2240, 3360, '#000000', .5, blur=40); g.c.drawImage(PAGE.im, 0, 0, SMOOTH, P())


STAMP = (4.18, 4.74, 5.28)
def kick(t, t0): d = t - t0; return 0 if d < 0 else math.exp(-9 * d) * math.cos(20 * d)
def named(g, t, stick=True):                                                     # 4.0 - 5.75
    sh = [shake(t, a, 11, 11, 16, i) for i, a in enumerate(STAMP)]; dx, dy, dr = (sum(q[i] for q in sh) for i in range(3))
    with g.at(W / 2 + dx, H / 2 + dy, 1, dr, ax=W / 2, ay=H / 2):
        news(g, t)
        m = span(t, 4.0, 4.34, swift); cam = Cam(W / 2, lerp(1052, 742, m), lerp(165, 143, m), about=MID)
        out_ = ((-.87, .5), (.87, .5), (0, -1)); fly = {i: (cam.world(*(v * .34 * kick(t, STAMP[i]) for v in out_[i])), None) for i in range(3)}
        with shadowed(g): set3(g, cam, ('great', 'cheap', 'quick'), fly, [t >= s for s in STAMP], 1.0)
        for i, (px, py) in enumerate(((330, 640), (750, 640), (540, 1000))): DUST[i].draw(g, t - STAMP[i], px, py, 150, 40, 120)
        if stick: SP.sticker(g, t, W / 2, 2010 + 900 * (1 - spring(t - 3.96, 1.7, .68)) + 1100 * span(t, 5.62, 5.86, inn), .66, 0)


HOUSE_Y = 1296
def pair1(g, t):                                                                 # 5.75 - 7.78  great + cheap, over a house
    news(g, t); m = span(t, 5.70, 6.10, inout); cam = Cam(W / 2, lerp(742, 770, m), lerp(143, 152, m), about=MID)
    s = spring(t - 6.02, 1.9, .62); w = 740
    g.line(60, HOUSE_Y + 12, 60 + 960 * span(t, 6.0, 6.3, out), HOUSE_Y + 12, INK, 7)
    q = kick(t, 5.86)
    fly = {0: (cam.world(-.10 * q, .06 * q), None), 1: (cam.world(.10 * q, .06 * q), None), 2: go(cam, t, 5.84, (.9, 1.6, 2.5), 34, (.4, .3, 1), 150)}
    with shadowed(g): set3(g, cam, ('great', 'cheap', 'quick' if t < 6.9 else None), fly)
    if t > 6.0: spr('h_a').draw(g, W / 2, HOUSE_Y + 8 + 900 * (1 - s), w, 0, .30, ay=1)
    SP.sticker(g, t, W / 2, 2010 + 1100 * span(t, 5.62, 5.86, inn), .66, 0) if t < 5.88 else None
    d = t - 7.08                                                                 # the price tag swings in on its string
    if d > 0:
        a = 46 * math.exp(-2.1 * d) * math.cos(8.2 * d); px, py, ln = 600, 1010, 40 * span(d, 0, .12, out)
        hx, hy = px + ln * math.sin(math.radians(a)), py + ln * math.cos(math.radians(a)); g.line(px, py, hx, hy, INK, 4); spr('tag_cheap').draw(g, hx, hy, 384, -9 + a * .55, .45, ax=.108, ay=.5)
    say(g, t)


TEAR = [7.79 + i * .033 for i in range(12)]
def calendar(g, t):                                                              # 7.78 - 8.7
    news(g, t); d = t - 8.20; b = 7 * math.exp(-6 * d) * math.sin(22 * d) if d > 0 else 0
    with g.at(W / 2, 330, 1, .8 * b, ax=W / 2, ay=330):
        for i in range(12, -1, -1):
            u = t - TEAR[i] if i < 12 else -1
            if i < 12 and u > .5 or i > next((j for j in range(12) if t < TEAR[j] + .0), 12): continue
            n = 'cal_wait' if i == 12 else f'cal_{i}'; s = 1 if i % 2 else -1
            if u <= 0: spr(n).draw(g, W / 2, 352, 800, .5 * s * (i < 12), .04, ay=0)
        for i in range(12):
            u = t - TEAR[i]; s = 1 if i % 2 else -1
            if 0 < u < .5: spr(f'cal_{i}').draw(g, W / 2 + s * 2600 * u * (.35 + rnd('c', i)), 352 + 380 - 800 * u + 14500 * u * u, 800, s * (90 + 260 * rnd('d', i)) * u, .75, ay=.4)
        spr('cal_bar').draw(g, W / 2, 330, 850, 0, .1)
    say(g, t)
