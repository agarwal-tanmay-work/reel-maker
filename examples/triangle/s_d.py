"""39.7 to 49.1: what each pair costs you, a quiet moment, the perfect triangle, and the walk around it."""
from base import *
COST = [(HAND.run("you'll wait", 160), 540, 236, -3, 40.12, (540, 376, 112)), (HAND.run("you'll pay", 144), 224, 1352, 3, 40.44, (150, 1164, 112)), (HAND.run("you'll risk it", 136), 816, 1352, -3, 40.70, (930, 1164, 112))]
RINGS = [Mark(np.vstack([ring(x, y, r, r, -120, 0), ring(x + 4, y - 3, r + 8, r + 6, -118, 30)]), 10, 90 + i, 2) for i, (_, _, _, _, _, (x, y, r)) in enumerate(COST)]


def recap(g, t):                                                                 # 39.68 - 41.44  the drawing worth saving
    news(g, t, 20, -40); e = spring(t - 39.62, 2.1, .62); cam = Cam(W / 2, 870, 143 * (.86 + .14 * e), yaw=10 * (1 - span(t, 39.64, 40.1, out)), about=MID)
    with shadowed(g): set3(g, cam, ('great', 'cheap', 'quick'))
    for (run, x, y, r, t0, _), m in zip(COST, RINGS):
        m.draw(g, span(t, t0, t0 + .20, inout), t, INK); write(g, run, x, y, r, span(t, t0 + .12, t0 + .42, linear), RED, 'c', t)
    say(g, t, 1506)


def quiet(g, t):                                                                 # 41.44 - 43.40  just him
    k = SP.shot('close') * .96; v = room(g, t, k, push=.05 * span(t, 41.44, 43.4), y=1010, blur=9, gain=.9); him(g, t, v); say(g, t, 1530, CREAM, 76, back=.45)


FLY4 = (43.72, 44.02, 44.42); STAGE = '#0D1024'
IMP = HD.fit('IMPOSSIBLE', 800); PICK, TWO = HD.fit(W2('PICK TWO.'), 900), None
def turn_at(t):
    """The walk around the triangle: (yaw, pitch, perspective)."""
    p = span(t, 45.08, 46.40, bezier(.5, 0, .2, 1)); q = span(t, 46.40, 49.7); return -5 * p - 4 * q, 33 * p + 3 * q, .55 * p
MET = HAND.fit('never touched', 452)
def GAP(u): return lerp(1006, 872, u) + 74 * math.sin(math.pi * u), lerp(1010, 1478, u)
def stage(g, t):                                                                 # 43.40 - 47.37  all three
    q = [shake(t, a, m, 9, 15, i) for i, (a, m) in enumerate(((FLY4[0], 10), (FLY4[1], 12), (FLY4[2], 30), (46.62, 16)))]; dx, dy, dr = (sum(z[i] for z in q) for i in range(3)); glow = span(t, FLY4[2], FLY4[2] + .25) * (1 - .55 * span(t, 45.1, 46.2))
    g.fill(STAGE); g.fill(shader=rad(W / 2, 800, 1250, [(0, '#3A4478', .55 + .45 * glow), (.55, '#1A2046', .6), (1, STAGE, 0)]))
    with g.at(W / 2 + dx, H / 2 + dy, 1, dr, ax=W / 2, ay=H / 2):
        for i in range(14):                                                      # light from behind, only while it is perfect
            an = i / 14 * 2 * math.pi + .10 * t; a = .10 * glow
            if a > .004: p = skia.Path(); p.addPoly([skia.Point(W / 2, 800), skia.Point(W / 2 + 1700 * math.cos(an - .11), 800 + 1700 * math.sin(an - .11)), skia.Point(W / 2 + 1700 * math.cos(an + .11), 800 + 1700 * math.sin(an + .11))], True); g.path(p, '#FFE9B0', a, blur=10)
        yw, pt, pp = turn_at(t); w_ = span(t, 45.08, 46.40, bezier(.5, 0, .2, 1)); k = 146 * (1 + .05 * span(t, FLY4[2], 45.2)) * (1 - .10 * w_); cam = Cam(W / 2 - 10 * w_, 836 + 150 * w_, k, yaw=yw, pitch=pt, p=pp, about=MID)
        fly = {0: come(cam, t, 43.18, FLY4[0], (-9, 6, 9), (1, .3, .2), -260, hard), 1: come(cam, t, 43.50, FLY4[1], (9, 5, 9), (.2, 1, .3), 260, hard), 2: come(cam, t, 43.84, FLY4[2], (0, -10, 9), (.3, .2, 1), 200, hard)}
        with shadowed(g, 0, 30, 34, .55): set3(g, cam, ('great', 'cheap' if t > 43.50 else None, 'quick' if t > 43.84 else None), {k_: v for k_, v in fly.items()} if t < 44.6 else {}, (1, 1, 1), 1.02 + .30 * math.exp(-9 * max(0, t - FLY4[2])) * (t > FLY4[2]))
        s = span(t, 44.50, 45.02)                                                # one sweep of light across the finished thing
        if 0 < s < 1:
            x = lerp(-300, 1400, s)
            with g.layer(blend='add'):
                set3(g, cam, ('great', 'cheap', 'quick'), {}, (1, 1, 1), .8); g.fill(shader=lin(x - 170, 0, x + 170, 110, [(0, '#000000', 0), (.5, '#000000', .8), (1, '#000000', 0)]), blend='keep')
        u = span(t, 45.60, 45.72)
        if u > 0 and t < 46.60:                                                  # the word comes apart at the same moment
            gap = 88 * span(t, 45.70, 46.40, inout); sp = lambda i, n: ((i - (n - 1) / 2) * gap * .12 + (gap * .5 if i > 5 else -gap * .5), 26 * span(t, 45.75, 46.4) * (1 if i > 5 else -.3), 1, 0, u)
            g.letters(IMP, W / 2, 250 + IMP.cap, sp, c=CREAM)
        gp = span(t, 46.16, 46.48, inout)                                       # the gap, pointed out
        if gp > 0:
            for i in range(13):
                u = i / 13
                if u < gp: a_, b_ = GAP(u), GAP(min(1, u + .042)); g.line(*a_, *b_, CREAM, 7)
            write(g, MET, 530, 1176, -5, span(t, 46.24, 46.56, linear), CREAM, 'l', t)
        d = t - 46.60
        if d > 0:
            with g.at(W / 2, 330, lerp(1.7, 1, span(d, 0, .12, out)), -2): g.text(PICK, 0, PICK.cap / 2, CREAM, span(d, 0, .04))
    if t < 45.62: say(g, t, 1500, CREAM, 74)


hard = lambda p: p ** 1.55
AD = json.load(open(here('page.json')))['perfect']; ADK = (AD[2] - AD[0]) / W
def out_shot(g, t):                                                              # him again, the triangle turning behind his head
    v = room(g, t, push=.03 * span(t, 47.37, 48.4)); yw, pt, pp = turn_at(t); c = span(t, 47.37, 48.5, inout); cam = Cam(W / 2, 1040, 158, yaw=lerp(-14, 0, c), pitch=lerp(30, 0, c), p=.4 * (1 - c), about=MID)
    set3(g, cam, ('great', 'cheap', 'quick'), {}, (0, 0, 0), .97); him(g, t, v)
HANDLE, P2 = HM.fit('@RealtywithSaksham', 344), HD.run(W2('PICK TWO.'), HD.fit(W2('PICK TWO.'), 366).size * .90)
def last(g, t):                                                                  # 47.37 - 49.7  he turns into an advertisement on the page it all began with
    z, z2 = span(t, 48.12, 48.50, bezier(.6, 0, .15, 1)), span(t, 49.24, 49.62, swift)
    if z <= 0: out_shot(g, t); say(g, t, 1506, CREAM, 72, back=.42); return
    k = math.exp(lerp(lerp(math.log(1 / ADK), math.log(1.98), z), math.log(.66), z2)) * (1 + .025 * span(t, 48.5, 49.24) * (1 - z2)); bx, by = (AD[0] + AD[2]) / 2, AD[1] + 210
    ax, ay, r = lerp(bx, 1100, z2), lerp(by, 1370, z2), lerp(-3 * z, -2, z2)
    g.fill('#CFC6B3')
    with g.at(W / 2, lerp(lerp(960, 850, z), 900, z2), k, r, ax=ax, ay=ay):
        g.c.drawImage(PAGE.im, 0, 0, SMOOTH, P()); x0, y0, x1, y1 = AD[0] + 4, AD[1] + 4, AD[2] - 4, AD[3] - 4; h2 = lerp(420, 262, span(z, .1, .8)); g.box(x0, y0, x1, max(y1, y0 + h2), CREAM)
        with g.clip(box=(x0 + 8, y0 + 8, x1 - 8, y0 + 8 + h2)):
            with g.at(bx, y0 + 8 + 210 - 112 * span(z, 0, .7), ADK, 0, ax=W / 2, ay=960):
                with g.layer(cf=tone(gain=1.12, sat=lerp(1, .0, span(z, .25, .85)), contrast=1.08)): out_shot(g, t)
        a = span(z, .35, .7); g.text(P2, bx, y0 + 18 + h2 + P2.cap, INK, a); g.text(HANDLE, bx, y1 - 13, RED, a); g.box(x0, y0, x1, y1, INK, w=8)
    if z2 <= 0: g.fill(shader=rad(W / 2, 850, 1250, [(0, '#000000', 0), (.55, '#000000', 0), (1, '#1B1815', .34 * z)]))
