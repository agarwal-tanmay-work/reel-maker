"""moves: tested building blocks for scenes. Make them once at the top of scenes.py, then call .draw(g, t) in a scene.

Every time is a moment on the reel's clock, so put it on the word it belongs to (words.json has them).
These are starting points: change them, combine them, and write new ones for what this reel is about.
"""
from kit import *


class Word:
    """A giant word. Stand it behind the person by drawing it before Speaker.cut().

    enter: 'rise' (up from a hidden line), 'drop', 'slam' (from close to the lens), 'spread' (letters open up)
    fill:  an Img to use as the letters' surface. stone=time: from then on the letters crack and turn rough.
    """

    def __init__(self, look, text, at, y=782, width=940, x=W / 2, c=None, enter='rise', size=None, face=None, gap=.028, glow=0.0, shadow=.0, until=None, fill=None, stone=None, seed=9):
        self.f = face or look.display
        self.r = self.f.run(text, size) if size else self.f.fit(text, width)
        self.at, self.x, self.y, self.c, self.enter, self.gap, self.glow, self.shadow, self.until, self.fill, self.stone = at, x, y, c or look.accent, enter, gap, glow, shadow, until, fill, stone
        self.chip = Chips(self.r, seed) if stone else None

    def _letter(self, t):
        h = self.r.cap

        def f(i, n):
            d = t - self.at - i * self.gap
            if d <= 0:
                return 0, 0, 1, 0, 0
            s = spring(d, 2.6, .62)
            if self.enter == 'drop':
                return 0, -(1 - s) * h * .8, 1, (1 - s) * (12 if i % 2 else -13), span(d, 0, .06)
            if self.enter == 'slam':
                return 0, 0, lerp(1.7, 1, span(d, 0, .18, out)), 0, span(d, 0, .05)
            if self.enter == 'spread':
                return (i - (n - 1) / 2) * -(1 - s) * self.r.size * .16, 0, 1, 0, span(d, 0, .08)
            return 0, (1 - s) * h * .95, 1, 0, 1
        return f

    def draw(self, g, t, a=1.0):
        if t < self.at or (self.until and t > self.until):
            return
        if self.until:
            a *= 1 - span(t, self.until - .10, self.until)
        L = self._letter(t)
        box = (-W, -H, 2 * W, self.y + 14) if self.enter == 'rise' else (-W, -H, 2 * W, 2 * H)
        with g.clip(box=box):
            if self.stone and t >= self.stone:
                return self.chip.draw(g, t, t - self.stone, self.x - self.r.w / 2, self.y, self.fill, self.c, a)
            if self.shadow:
                with g.layer(self.shadow * a, blur=20):
                    g.letters(self.r, self.x + 8, self.y + 10, L, c='#000000')
            if self.glow and t < self.at + .7:
                with g.layer(self.glow * (1 - span(t, self.at + .08, self.at + .7)), 'screen', blur=26):
                    g.letters(self.r, self.x, self.y, L, c=self.c)
            with g.layer(a) if a < 1 else g.at():
                g.letters(self.r, self.x, self.y, L, c=self.c)


class Chips:
    """Letters that break up at the edges and drop crumbs."""

    def __init__(self, run, seed=9, amp=23, crumbs=60, last=.66):
        r = np.random.default_rng(seed)
        self.run, self.c, self.last = run, [], last
        for (gid, gx, gy, adv, _), p in zip(run.items, run.paths):
            m = skia.PathMeasure(p, False)
            while True:
                Ln = m.getLength()
                if Ln > 30:
                    n = max(12, int(Ln / 9))
                    q = [m.getPosTan(float(u)) for u in np.linspace(0, Ln, n, endpoint=False)]
                    v = lambda z: (z.fX, z.fY) if hasattr(z, 'fX') else (z[0], z[1])
                    pt, tg = np.array([v(a[0]) for a in q]), np.array([v(a[1]) for a in q])
                    k = max(5, int(Ln / 21))
                    d = np.where(r.random(k) < .74, r.uniform(-.08, .04, k), -r.uniform(.35, 1.0, k))
                    f = np.interp(np.linspace(0, k, n, endpoint=False), np.arange(k + 1), np.r_[d, d[0]]) + np.interp(np.linspace(0, k * 2.6, n, endpoint=False), np.arange(int(k * 2.6) + 2), r.normal(0, .05, int(k * 2.6) + 2))
                    w = np.ones(n)
                    for z in np.where(1 - np.clip((tg * np.roll(tg, 1, 0)).sum(1), -1, 1) > .12)[0]:
                        for e in range(-4, 5):                                  # leave corners alone, or chips turn into spikes
                            w[(z + e) % n] = min(w[(z + e) % n], abs(e) / 5)
                    self.c.append((pt + np.array([gx, gy]), np.c_[tg[:, 1], -tg[:, 0]] * (f * amp * w)[:, None]))
                if not m.nextContour():
                    break
        P_ = np.vstack([c[0] for c in self.c])
        self.from_ = P_[r.integers(0, len(P_), crumbs)]
        self.t, self.v, self.s, self.turn = r.uniform(0, last + .06, crumbs), r.normal(0, 120, (crumbs, 2)), r.gamma(3, 4.6, crumbs) + 6, r.uniform(-420, 420, crumbs)
        self.p = []
        for _ in range(crumbs):
            a = np.sort(r.uniform(0, 2 * math.pi, 6))
            z = skia.Path()
            z.addPoly([skia.Point(float(u), float(v)) for u, v in np.c_[np.cos(a), np.sin(a)] * r.uniform(.55, 1.0, 6)[:, None]], True)
            self.p.append(z)

    def draw(self, g, t, d, x, y, fill, c, a=1.0):
        st = round(span(d, 0, self.last) * 9) / 9
        q = skia.Path()
        q.setFillType(skia.PathFillType.kEvenOdd)
        for p, o in self.c:
            q.addPoly([skia.Point(float(u), float(v)) for u, v in p + o * st], True)
        h = self.run.cap
        with g.at(x, y):
            with g.at(5, 9):
                g.path(q, '#000000', .55 * a, blur=14)
            g.path(q, c, a)
            with g.clip(q):
                if fill is not None:
                    g.c.drawRect(skia.Rect.MakeLTRB(-60, -h - 60, self.run.w + 60, 60), P(a=clamp(st * 1.15) * a, shader=fill.shader(-300, -900, .42), cf=tone(1.05, contrast=.62, lift=.30)))
                with g.at(-3, -4):
                    g.path(q, '#FFFFFF', .5 * st * a, w=5)
        for i, z in enumerate(self.p):
            e = d - self.t[i]
            if 0 < e < 1.5:
                with g.at(x + self.from_[i, 0] + self.v[i, 0] * e, y + self.from_[i, 1] + (self.v[i, 1] - 90) * e + 1150 * e * e, self.s[i], self.turn[i] * e):
                    g.c.drawPath(z, P(('#D9D8D2', '#A9A8A2', '#83827E')[i % 3], a))


class Note:
    """A list on a torn sheet of paper. Good for plans, expectations, steps, mistakes.

    ticks / strikes / circle: times (or None) per line. crossed: time to scribble the whole thing out.
    extra: (text, time) handwritten under the list, ticked at tick_extra.
    """

    def __init__(self, look, title, lines, w=800, h=560, ticks=(), strikes=(), circle=None, crossed=None, extra=None, tick_extra=None, seed=21):
        c = PP.grid(PP.stock(w, h, '#F1F3E6', 1, .6, seed), 32, '#7FA58C', .42, 5, 4, 96)
        c[70:73] = c[70:73] * .45 + PP.hexc('#C8553A') * .55
        e = PP.edge(w, h, 1.4, seed + 1, 't', 12)
        self.s = Sprite(PP.rgba(PP.fibre_edge(c, e, 0, 2), e), 22)
        self.L, self.w, self.h = look, w, h
        self.title = look.display.fit(title, min(w - 160, 340 * len(title) / 12 + 60))
        big = min(1.32, (w - 215) / max(look.typed.run(s, 45).w for s in lines))      # as large as the sheet allows
        self.lines = [look.typed.run(s, 45 * big) for s in lines]
        self.ticks, self.strikes, self.circle, self.crossed, self.extra, self.tick_extra = list(ticks), list(strikes), circle, crossed, extra, tick_extra
        self.top = -h / 2 + 160
        n = len(lines) + (1 if extra else 0)
        self.step = min(82, (h - 185) / max(1, n))
        self._t = [Mark(tick(0, 0, 46), 11, 40 + i) for i in range(len(lines))]
        self._s = [Mark([(0, 0), (l.w * .33, -6), (l.w * .66, 4), (l.w + 34, -4)], 12, 130 + i) for i, l in enumerate(self.lines)]
        self._x = [[Mark(q, 9, 140 + 2 * i + j) for j, q in enumerate(cross(0, 0, 40))] for i in range(len(lines))]
        self._z = Mark(scrawl(-w * .43, -h * .38, w * .43, h * .24, 51), 34, 51, wob=2)
        self._e = look.hand.run(extra[0], 92) if extra else None
        self._b = Mark(tick(0, 0, 78), 17, 150, wob=1.4)

    def draw(self, g, t, x, y, k=1.0, r=0, lift=.12, shade=.42):
        L, l = self.L, -self.w / 2 + 70
        self.s.draw(g, x, y, self.w * k, r, lift, shade=shade)
        at = lambda v, i: v[i] if i < len(v) and v[i] is not None else 1e9
        with g.at(x, y, k, r):
            g.text(self.title, l, self.top, L.ink, align='l')
            for i, q in enumerate(self.lines):
                yy = self.top + 60 + i * self.step
                g.text(q, l + 68, yy + 14, L.ink, .93, 'l')
                g.box(l, yy - 20, l + 38, yy + 18, L.ink, .9, rr=4, w=3.2)
                with g.at(l + 24, yy - 6):
                    self._t[i].draw(g, span(t, at(self.ticks, i), at(self.ticks, i) + .10), t, L.accent)
                s0 = at(self.strikes, i)
                if t > s0:
                    with g.at(l + 19, yy - 1):
                        self._x[i][0].draw(g, span(t, s0, s0 + .05), t, L.accent)
                        self._x[i][1].draw(g, span(t, s0 + .04, s0 + .09), t, L.accent)
                    with g.at(l + 58, yy + 1):
                        self._s[i].draw(g, span(t, s0 + .03, s0 + .13), t, L.accent)
                if self.circle and self.circle[0] == i and t > self.circle[1]:
                    if not hasattr(self, '_c'):
                        self._c = Mark(ring(0, 0, q.w / 2 + 76, 41, -150, 22), 12, 77)
                    with g.at(l + 40 + q.w / 2, yy - 2):
                        self._c.draw(g, span(t, self.circle[1], self.circle[1] + .4, inout), t, L.accent)
            if self.extra:
                yy = self.top + 66 + len(self.lines) * self.step
                t0 = self.extra[1]
                g.box(l, yy - 20, l + 38, yy + 18, L.ink, span(t, t0 - .06, t0), rr=4, w=3.2)
                write(g, self._e, l + 68, yy + 18, -1, span(t, t0, t0 + .03 * len(self.extra[0])), L.ink, 'l', t)
                if self.tick_extra:
                    with g.at(l + 28, yy - 8):
                        self._b.draw(g, span(t, self.tick_extra, self.tick_extra + .1), t, L.accent)
            if self.crossed:
                self._z.draw(g, span(t, self.crossed, self.crossed + .22), t, L.accent)


class Slam:
    """A photo print that lands hard on the page: dust, tape, an optional circled detail and a title across it."""

    def __init__(self, look, picture, at, w=1010, title=None, title_at=None, circle=None, label=None, tapes=True, seed=8, r=-2.4):
        self.L, self.at, self.w, self.r = look, at, w, r
        self.s = picture if isinstance(picture, Sprite) else Sprite(picture, 26)
        self.puff = Puff(seed, 520)
        self.title, self.title_at = (look.display.fit(title, w * .84), title_at or at + .9) if title else (None, 0)
        self.circle = circle                                   # (x, y, rx, ry, time) measured from the middle of the print
        self._c = Mark(ring(0, 0, circle[2], circle[3], -120, 26), 15, 64, wob=2.2) if circle else None
        self.label = (look.typed.run(label[0], 46), label[1]) if label else None      # (text, time)
        self.tape = [Sprite(PP.tape(240, 74, 4 + 10 * i), 8) for i in range(2)] if tapes else []

    def draw(self, g, t, x, y, leave=None):
        d = t - self.at
        if d < 0:
            return
        o = span(t, leave, leave + .32, inn) if leave else 0
        if o >= 1:
            return
        x, y = x - 1500 * o, y - 700 * o
        p = clamp(d / .17) ** 2.2
        r, h = lerp(-11, self.r, p) - 26 * o, self.w * self.s.h / self.s.w
        self.puff.draw(g, d - .17, x, y, self.w * .46, h * .46)
        self.s.draw(g, x, y, self.w * lerp(1.75, 1, p), r, (1 - p) * 1.2 + .06)
        with g.at(x, y, 1, r):
            if self.circle and t > self.circle[4]:
                with g.at(self.circle[0], self.circle[1]):
                    self._c.draw(g, span(t, self.circle[4], self.circle[4] + .4, inout), t, self.L.accent)
            if self.title and t > self.title_at - .1:
                q = span(t, self.title_at - .08, self.title_at + .2)
                b = -h / 2 + 90 + self.title.cap
                m = self.w * .46
                with g.clip(box=(-m, -h / 2 + 42, m, h / 2 - 42)):
                    g.fill(shader=lin(0, -h / 2, 0, b + 160, [(0, '#000000', .8 * q), (1, '#000000', 0)]))
                f = lambda i, n: (0, (1 - spring(t - self.title_at - i * .022, 2.6, .6)) * 230, 1, 0, span(t, self.title_at + i * .022, self.title_at + .04 + i * .022))
                g.letters(self.title, 0, b, f, c=self.L.white)
            if self.label:
                slip(g, self.label[0], -self.w / 2 + self.label[0].w / 2 + 40, h / 2 - 66, -2, span(t, self.label[1], self.label[1] + .2, out), seed=5)
        for i, s in enumerate(self.tape):
            q = span(t, self.at + .34 + .12 * i, self.at + .44 + .12 * i, inn)
            if q > 0:
                s.draw(g, x + (-1 if i == 0 else 1) * self.w * .44, y - h * .46, lerp(330, 236, q), (-41 if i == 0 else 38) + (1 - q) * 14, (1 - q) * .9)


class Rip:
    """Tears the page open from top to bottom. For the moment the story turns.   rip.draw(g, t, under, over)"""

    def __init__(self, at, x0=640, x1=452, seed=5, rough=15):
        r = np.random.default_rng(seed)
        self.at = at
        self.y = np.arange(-160, H + 170, 9.0)
        n = len(self.y)
        z = lambda s: gaussian_filter1d(r.normal(0, 1, n), s) * s ** .5
        self.x = np.linspace(x0, x1, n) + z(16) * rough * 1.5 + z(4) * rough * .55 + r.normal(0, 1, n) * rough * .11
        e = z(3)
        self.half, self.lip = {}, {}
        for s, w in ((-1, 20 + e * 13), (1, 7 + e[::-1] * 5)):
            far = -700 if s < 0 else W + 700
            q = skia.Path()
            q.addPoly([skia.Point(far, -160), *[skia.Point(float(a), float(b)) for a, b in zip(self.x, self.y)], skia.Point(far, H + 170)], True)
            self.half[s] = q
            q = skia.Path()
            q.addPoly([skia.Point(float(a), float(b)) for a, b in zip(np.r_[self.x, (self.x + s * np.clip(w, 1.5, 60))[::-1]], np.r_[self.y, self.y[::-1]])], True)
            self.lip[s] = q

    def draw(self, g, t, under, over):
        d = t - self.at
        if d <= 0:
            return over(g, t)
        under(g, t)
        if d > .86:
            return
        a, fly = span(d, 0, .24, bezier(.5, .05, .7, .6)), span(d, .17, .80, bezier(.55, .02, .75, .55))
        jx, px, py = rnd('rp', int(t * 30)) * 5 * (1 - fly), float(self.x[-1]), H + 140
        for s in (-1, 1):
            with g.at(px + s * (14 * a + 1120 * fly) + jx * s, py + 190 * fly, 1 + .05 * fly, s * (5.4 * a + 13 * fly), ax=px, ay=py):
                with g.at(18 * (1 + fly), 26 * (1 + fly)):
                    g.path(self.half[s], '#000000', .62, blur=30 + 20 * fly)
                with g.clip(self.half[s]):
                    over(g, min(t, self.at + .02))
                with g.at(-s * 2, 3):
                    g.path(self.lip[s], '#000000', .30, blur=5)
                g.path(self.lip[s], '#FBFAF4')


class Pour:
    """Draws the outline of a thing, then fills it up with sand, rice, coffee: whatever it is said to be made of."""

    def __init__(self, sprite, w, outline_at, pour, colours=('#8C6E45', '#B8955F', '#5A472E'), ink='#111317', seed=12):
        a = cv2.imdecode(np.fromfile(here(sprite), np.uint8), -1)
        self.s, self.w, self.o, self.a, self.b, self.ink, self.cs = Sprite(a[..., [2, 1, 0, 3]], 26), w, outline_at, *pour, ink, colours
        al = a[..., 3]
        self.line = Mark(contour(al), 15 * al.shape[1] / 1350, 61, wob=2.6)
        ys = np.where((al > 120).any(1))[0]
        self.y0, self.y1 = float(ys[0]), float(ys[-1])
        self.wide = [(np.where(r > 120)[0][0], np.where(r > 120)[0][-1]) if (r > 120).any() else (al.shape[1] * .45, al.shape[1] * .55) for r in al]
        r = np.random.default_rng(seed)
        n = 5200
        self.gt, self.gx, self.gv, self.gs, self.gd = r.uniform(self.a, self.b - .05, n), np.clip(r.normal(0, .30, n), -1, 1), r.uniform(.9, 1.1, n), r.integers(0, 3, n), r.normal(0, 1, n)

    def level(self, t):
        return lerp(self.y1 + 40, self.y0 - 60, span(t, self.a + .16, self.b, bezier(.35, .1, .45, 1)))

    def heap(self, x, t):
        m = self.s.w / 2
        return 70 * np.cos((x - m) / (m * .45)) * (1 - span(t, self.b - .35, self.b)) + 9 * np.sin(x / 37 + t * 7) + 6 * np.sin(x / 17 - t * 9)

    def draw(self, g, t, x, y, r=0):
        s, k = self.s, self.w / self.s.w
        if t >= self.b:
            return s.draw(g, x, y, self.w, r, .10)
        with g.at(x, y, k, r, ax=s.w / 2, ay=s.h / 2):
            if t > self.a:
                lv = self.level(t)
                xs = np.linspace(-40, s.w + 40, 70)
                q = skia.Path()
                q.addPoly([skia.Point(-40, s.h + 80), *[skia.Point(float(a), float(b)) for a, b in zip(xs, lv - self.heap(xs, t))], skia.Point(s.w + 40, s.h + 80)], True)
                with g.clip(q):
                    s.draw(g, s.w / 2, s.h / 2, s.w, 0, .10)
            self.line.draw(g, span(t, self.o, self.o + .75, inout), t, self.ink)
            on = (t > self.gt) & (t < self.gt + .8)
            if on.any():
                lv, d = self.level(t), t - self.gt[on]
                l, r_ = self.wide[int(clamp(lv, self.y0, self.y1))]
                X = (l + r_) / 2 + self.gx[on] * (r_ - l) * .46 * np.clip(.35 + d * 1.5, 0, 1) + self.gd[on] * 7
                Y = -1250 + 1300 * d * self.gv[on] + 4100 * d * d
                ok = Y < lv - self.heap(X, t) + 8
                for i, w in enumerate((9, 11.5, 7.5)):
                    m = ok & (self.gs[on] == i)
                    dots(g, X[m], Y[m], self.cs[i], w)


class Compass:
    """A circle drawn like a compass drawing, with a number inside: a distance, an age, a price range."""

    def __init__(self, look, x, y, r, at, number=None, number_at=None, label=None, size=430, w=19):
        self.L, self.x, self.y, self.r, self.at = look, x, y, r, at
        self.m = Mark(ring(0, 0, r, None, 6, 4, 140), w, 71, wob=2.0)
        self.num = look.display.run(number, size) if number else None
        self.na = number_at or at + .68
        self.lab = look.typed.run(label, 44) if label else None

    def draw(self, g, t):
        p = span(t, self.at, self.at + .68, bezier(.45, .05, .3, 1))
        if p <= 0:
            return
        L, a = self.L, math.radians(6 + 360 * p)
        with g.at(self.x, self.y):
            self.m.draw(g, p, t, L.accent)
            ex, ey = self.r * math.cos(a), self.r * math.sin(a)
            g.line(0, 0, ex, ey, L.white, .95, w=5)
            g.dot(0, 0, 11, L.white)
            if self.num:
                g.letters(self.num, 0, -32, lambda i, n: (0, (1 - spring(t - self.na - i * .03, 2.6, .58)) * 300, 1, 0, span(t, self.na + i * .03, self.na + .05 + i * .03)), c=L.white)
            if self.lab:
                with g.at(self.r * .48, 24, 1, 6):
                    slip(g, self.lab, 0, 0, 0, span(t, self.na + .8, self.na + 1.0, out), seed=12)


class Compare:
    """Two circles at true scale: a small thing, then the big thing bursting out around it."""

    def __init__(self, look, small, big, ratio, small_at, big_at, x=W / 2, y=600, r=525):
        """small, big: the words. ratio = small / big, the honest one."""
        self.L, self.x, self.y, self.r, self.k, self.sa, self.ba = look, x, y, r, ratio, small_at, big_at
        self.ring = Mark(ring(0, 0, r, None, -100, 14, 170), 20, 74, wob=2.2)
        self.s, self.b = look.hand.run(small, 104), look.display.run(big, 360)

    def draw(self, g, t):
        L, x, y = self.L, self.x, self.y
        q = spring(t - self.ba, 1.7, .62)
        if t > self.ba:
            with g.at(x, y, q):
                g.dot(0, 0, self.r, L.accent, .13)
                self.ring.draw(g, 1, t, L.accent)
            g.letters(self.b, x, y - self.r * .225, lambda i, n: (0, (1 - spring(t - self.ba - .02 - i * .03, 2.6, .6)) * -160, 1, 0, span(t, self.ba + .02 + i * .03, self.ba + .07 + i * .03)), c=L.white)
        d = spring(t - self.sa, 2.4, .45)
        if t > self.sa:
            rr = max(9, self.r * self.k)
            g.dot(x, y, rr * d, L.accent)
            write(g, self.s, x + rr + 24, y + 34, -4, span(t, self.sa + .14, self.sa + .36), L.white, 'l', t)


class Hunt:
    """A circle hops over a picture looking for the right spot, and every spot gets crossed out.

    stops: [(time it gets there, (x, y) in the picture, time it is rejected or None)]
    """

    def __init__(self, look, picture, stops, r=166, k=1.15):
        self.L, self.im, self.s, self.r, self.k = look, picture if isinstance(picture, Img) else Img(here(picture)), stops, r, k
        self.g = [Mark(ring(0, 0, r, None, -90 + 40 * i, 22), 19, 81 + i, wob=1.6) for i in range(len(stops))]
        self.x = [[Mark(q, 29, 91 + i * 2 + j) for j, q in enumerate(cross(0, 0, r * 1.23))] for i in range(len(stops))]

    def where(self, t):
        p, h = self.s[0][1], 0.0
        for a, b in zip(self.s, self.s[1:]):
            u = span(t, b[0] - .20, b[0], inout)
            if u > 0:
                p = lerp(a[1], b[1], u)
            if 0 < u < 1:
                h = math.sin(math.pi * u)
        return p, h

    def draw(self, g, t, pull_back=None, dim=.86):
        t0 = self.s[0][0]
        hw, hh = W / 2, H / 2
        f = lambda s: (lambda p, k: (clamp(p[0], hw / k, self.im.w - hw / k), clamp(p[1] * .8 + self.im.h * .1, hh / k, self.im.h - hh / k)))(s[1], self.k)
        keys = [(t0 - .2, f(self.s[0]))]
        for a, b in zip(self.s, self.s[1:]):
            keys += [(b[0] - .20, f(a), linear), (b[0] + .08, f(b), inout)]
        c = kf(t, *keys)
        z = self.k * (1 + .010 * (t - t0))
        if pull_back:
            q = span(t, pull_back, pull_back + .45, swift)
            z = lerp(z, max(hw * 2 / self.im.w, hh * 2 / self.im.h) * 1.04, q)
            c = (clamp(lerp(c[0], np.mean([s[1][0] for s in self.s]), q), hw / z, self.im.w - hw / z), clamp(lerp(c[1], self.im.h / 2, q), hh / z, self.im.h - hh / z))
        z *= lerp(.62, 1, span(t, t0 - .2, t0 + .3, out))
        sh = np.sum([shake(t, s[2] if s[2] else t0 + .1, 13, 11, 16, i) for i, s in enumerate(self.s)], 0)
        with g.at(hw + sh[0], hh + sh[1], max(z, max(hw * 2 / self.im.w, hh * 2 / self.im.h)), sh[2] * .5, ax=c[0], ay=c[1]):
            g.c.drawImage(self.im.im, 0, 0, SMOOTH, P(cf=tone(dim, contrast=1.05)))
            for i, s in enumerate(self.s):
                if s[2] and t >= s[2]:
                    with g.at(*s[1]):
                        self.g[i].draw(g, 1, t, '#C9C6BC', .62)
                        self.x[i][0].draw(g, span(t, s[2], s[2] + .06), t, self.L.accent)
                        self.x[i][1].draw(g, span(t, s[2] + .05, s[2] + .12), t, self.L.accent)
            (x, y), h = self.where(t)
            cur = [i for i, s in enumerate(self.s) if t >= s[0] - .20]
            i = cur[-1] if cur else 0
            if not (self.s[i][2] and t >= self.s[i][2]):
                with g.at(x, y, lerp(4.2, 1, span(t, t0 - .08, t0 + .12, inn)) * (1 + .13 * h)):
                    self.g[0].draw(g, 1, t, self.L.accent, span(t, t0 - .08, t0 + .02))
                    g.dot(0, 0, 7, self.L.accent, span(t, t0 - .08, t0 + .02))


class Deal:
    """Photo prints dealt onto the page one after another. pics: [(sprite or file, x, y, degrees, time)]"""

    def __init__(self, look, pics, w=432):
        self.L, self.w = look, w
        self.p = [(q[0] if isinstance(q[0], Sprite) else Sprite(q[0], 16), *q[1:]) for q in pics]

    def draw(self, g, t):
        for i, (s, x, y, r, t0) in enumerate(self.p):
            p = span(t, t0, t0 + .20, out)
            if p > 0:
                z = 1 if i % 2 else -1
                s.draw(g, lerp(x + 900 * z, x, p), lerp(y + 500, y, p), self.w, lerp(r + 40 * z, r, p), (1 - p) * .9 + .06)


class Links:
    """Little circles joined by lines, drawn on one by one: matching, comparing, cause and effect. pairs: [((x,y),(x,y))]"""

    def __init__(self, look, pairs, at, every=.085):
        self.L, self.q, self.at, self.e = look, pairs, at, every
        self.m = [[Mark(ring(0, 0, 21, None, 40 * i + 30 * j, 20, 30), 6, 160 + 10 * j + i, wob=.8) for j in (0, 1)] for i in range(len(pairs))]

    def draw(self, g, t):
        for i, (a, b) in enumerate(self.q):
            t0 = self.at + i * self.e
            if t <= t0:
                continue
            with g.at(*a):
                self.m[i][0].draw(g, span(t, t0, t0 + .12), t, self.L.accent)
            with g.at(*b):
                self.m[i][1].draw(g, span(t, t0 + .10, t0 + .22), t, self.L.accent)
            q, dx, dy = span(t, t0 + .06, t0 + .20, inout), b[0] - a[0], b[1] - a[1]
            u = 22 / max(1, math.hypot(dx, dy))
            if q > 0:
                v = lerp(u, 1 - u, q)
                g.line(a[0] + dx * u, a[1] + dy * u, a[0] + dx * v, a[1] + dy * v, self.L.accent, .95, w=5)


class Typed:
    """Text typed letter by letter with a blinking block. For dates and places between chapters."""

    def __init__(self, look, text, at, size=84, each=.034, c=None):
        self.f, self.s, self.at, self.z, self.e, self.c = look.typed, text, at, size, each, c or look.white
        self.r = self.f.run(text, size)

    def draw(self, g, t, x=W / 2, y=900):
        s = self.s[:int(clamp((t - self.at) / self.e, 0, len(self.s)))]
        x0 = x - self.r.w / 2
        q = self.f.run(s or ' ', self.z)
        if s:
            g.text(q, x0, y, self.c, 1, 'l')
        if self.at < t < self.at + len(self.s) * self.e + .3 and int(t * 12) % 2:
            g.box(x0 + (q.w if s else 0) + 8, y - self.z * .74, x0 + (q.w if s else 0) + 8 + self.z * .45, y + self.z * .1, self.c, .9)


def picture(g, im, t, t0, fx=.5, fy=.5, k=1.0, push=.10, hit=16, y=0, cf=None):
    """A real photo or video frame filling the screen, with a hit as it lands and a slow push. For cutaways."""
    a, b, c = shake(t, t0, hit, 10, 15, 2)
    d = max(0, t - t0)
    s = max(W / im.w, H / im.h) * k * (1 + push * d + .10 * math.exp(-13 * d))
    x = clamp(fx * im.w, W / 2 / s, im.w - W / 2 / s)
    yy = clamp(fy * im.h, H / 2 / s, im.h - H / 2 / s)
    with g.at(W / 2 + a, H / 2 + b + y, s, c * .4, ax=x, ay=yy):
        g.c.drawImage(im.im, 0, 0, SMOOTH, P(cf=cf))


def dive(g, t, t0, t1, far, near, a, b, zoom=17, turn=28, cf=None):
    """One long fall into a picture. far, near: Img; a, b: the point (x, y) to land on in each."""
    p = span(t, t0, t1, bezier(.5, .02, .15, 1))
    z, base = math.exp(math.log(zoom) * p), max(W / far.w, H / far.h)
    hold = 1 + .035 * max(0, t - t1)
    with g.at(W / 2, 1010, 1, lerp(-turn + 2, 2, p)):
        with g.at(0, 0, base * 1.3 * z * hold, ax=a[0], ay=a[1]):
            g.c.drawImage(far.im, 0, 0, SMOOTH, P(cf=cf))
        f = span(p, .42, .70)
        if f > 0:
            s = max(W / 2 / min(b[0], near.w - b[0]), 1010 / b[1], (H - 1010) / (near.h - b[1])) * 1.10
            with g.at(0, 0, s * hold * z / zoom, ax=b[0], ay=b[1]):
                g.c.drawImage(near.im, 0, 0, SMOOTH, P(a=f, cf=cf))


def page(g, colour='#EDF0E1', x=0.0, y=0.0, k=1.0, r=0, lines=True, _c={}):
    """The desk: a sheet of squared paper as big as you need. (x, y) scrolls it."""
    key = (colour, lines)
    if key not in _c:
        a = PP.stock(1700, 2400, colour, 1, .55, 11)
        _c[key] = Img(((PP.grid(a, 40, '#7FA58C', .40, 5, 20, 20) if lines else a) * 255).astype(np.uint8))
    im = _c[key]
    with g.at(W / 2, H / 2, k, r, ax=W / 2, ay=H / 2):
        for i in range(-1, 2):                                        # sheets side by side, every second one mirrored so the joins do not show
            oy = (-y) % (2 * im.h) - im.h
            for q, m in ((oy + 0, 1), (oy + im.h, -1), (oy + 2 * im.h, 1), (oy - im.h, -1)):
                if -400 < q + im.h and q < H + 400:
                    with g.at(-310 - x + i * im.w, q + (im.h if m < 0 else 0), 1, ky=m):
                        if -400 < -310 - x + i * im.w + im.w and -310 - x + i * im.w < W + 400:
                            g.c.drawImage(im.im, 0, 0, SMOOTH, P())


def dark(g, look, glow=None):
    """A near-black ground. glow: a colour for one soft light, off-centre."""
    g.fill(look.dark)
    if glow:
        g.fill(shader=rad(700, 520, 1300, [(0, glow, .55), (1, look.dark, 0)]))
