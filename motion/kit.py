"""kit: the pieces every reel uses. Speaker, sprites with shadows, hand-drawn marks, labels, captions, particles, shot changes.

    from kit import *          (also brings in everything from fx)
"""
from concurrent.futures import ThreadPoolExecutor
import json
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from fx import *
import paper as PP
import grade as GR

FOLDER = os.environ.get('REEL_FOLDER', os.getcwd())
_pool = ThreadPoolExecutor(3)


def here(name):
    """A file of this reel: art/name, name, or a full path."""
    for p in (name, os.path.join(FOLDER, 'art', name), os.path.join(FOLDER, name)):
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f'{name} (looked in {FOLDER} and its art folder)')


class Look:
    """What makes a reel look like one thing: four typefaces and five colours. Change these for every topic."""

    def __init__(self, display=('LeagueGothic.ttf', dict(wdth=100)), tall=('LeagueGothic.ttf', dict(wdth=78)), text=('Archivo.ttf', dict(wdth=88, wght=720)),
                 typed=('CourierPrime-B.ttf', {}), hand=('CoveredGrace.ttf', {}), ink='#111317', paper='#EDF0E1', accent='#FF4A1C', white='#F6F5EF', dark='#07080B', strip='#FAF9F3'):
        f = lambda v: v if isinstance(v, Face) else Face(v[0], **v[1])
        self.display, self.tall, self.text, self.typed, self.hand = f(display), f(tall), f(text), f(typed), f(hand)
        self.ink, self.paper, self.accent, self.white, self.dark, self.strip = ink, paper, accent, white, dark, strip


# ------------------------------------------------------------------ the speaker
class Speaker:
    """The person, cut out of every frame by `run.py FOLDER plates`.

    k is the size: 1.0 shows the clip as filmed. shot('wide') etc. work it out from the size of the head.
    Order in a scene:  room -> whatever goes behind them -> cut
    """

    def __init__(self, folder=None, her=None, room=None):
        self.f = os.path.join(folder or FOLDER, 'plates')
        self.m = json.load(open(os.path.join(self.f, 'plates.json'), encoding='utf-8'))
        self.half = os.environ.get('REEL_HALF') == '1' and os.path.isdir(os.path.join(self.f, 'half'))
        self.p = .5 if self.half else 1.0
        self.w, self.h, self.n = self.m['w'], self.m['h'], self.m['n']
        self.hx, self.hy, self.hh = self.m['head']          # middle of the head and its height, in clip pixels
        g = dict(self.m['grade']['her'], **(her or {})), dict(self.m['grade']['room'], **(room or {}))
        self.cf_her, self.cf_room = (skia.ColorFilters.Compose(tone(sat=q['sat']), skia.TableColorFilter.MakeARGB(np.arange(256, dtype=np.uint8), *GR.tables(q))) for q in g)
        self.cache = {}

    def shot(self, size):
        """'wide' leaves the top half free for big words, 'mid' is the normal frame, 'close' is a punch-in."""
        want = dict(wide=.245, mid=.30, close=.365).get(size, size)
        return want * H / self.hh

    def low(self, k):
        """Height for the head that keeps the bottom of the picture on the bottom of the frame."""
        return H - (self.h - self.hy) * k

    def words_y(self, k, y=None, size=60):
        """A caption line that never covers the mouth: under the chin if Instagram leaves room there, else above the hair."""
        y = self.low(k) if y is None else y
        chin, hair = y + .42 * self.hh * k, y - .62 * self.hh * k
        under = max(1512, chin + size * 1.35)
        return under if under <= 1590 else max(300, hair - size * .8)

    def _load(self, i):
        r = lambda d, f: cv2.imdecode(np.fromfile(os.path.join(self.f, 'half' if self.half else '', d, '%05d.jpg' % i), np.uint8), f)
        return Img.bgra(cv2.cvtColor(r('room', 1), cv2.COLOR_BGR2BGRA)), Img.bgra(cut_out(r('her', 1), r('edge', 0)))

    def get(self, t):
        i = int(clamp(math.floor(shot(t) * FPS + .5 + 1e-6), 0, self.n - 1))
        for q in (i, i + 1, i + 2):
            if q < self.n and q not in self.cache:
                self.cache[q] = _pool.submit(self._load, q)
        while len(self.cache) > 5:
            self.cache.pop(next(iter(self.cache)))
        return self.cache[i].result() if i in self.cache else self._load(i)

    def _at(self, g, k, x, y, r):
        return g.at(x, y, k / self.p, r, ax=self.hx * self.p, ay=self.hy * self.p)

    def room(self, g, t, k, x=W / 2, y=None, blur=7, a=1.0, r=0, gain=1.0, fade='auto'):
        """The real room behind them, softened. In a wide shot its top edge melts into the dark."""
        y = self.low(k) if y is None else y
        im = self.get(t)[0]
        top = y - self.hy * k
        if fade == 'auto':
            fade = (top + 10, top + 420) if top > -10 else None
        cf = skia.ColorFilters.Compose(tone(gain=gain), self.cf_room) if gain != 1 else self.cf_room
        with g.layer(a):
            b = blur * self.p
            soft = skia.ImageFilters.Blur(b, b, skia.TileMode.kClamp) if b > 0 else None
            if k * self.w < W * 1.12:               # the clip is narrower than the frame: carry the empty room outwards, mirrored, so there is no gap and no second person
                self.bare = getattr(self, 'bare', None) or Img(os.path.join(self.f, 'empty.jpg'))
                m, e = skia.TileMode.kMirror, self.bare
                with g.at(x, y, k * self.w / e.w, r, ax=self.hx * e.w / self.w, ay=self.hy * e.h / self.h):
                    q = blur * .5
                    with g.layer(filt=skia.ImageFilters.Blur(q, q, skia.TileMode.kClamp) if q > 0 else None):
                        g.c.drawRect(skia.Rect.MakeLTRB(-e.w, 0, 2 * e.w, e.h), P(shader=e.im.makeShader(m, m, SMOOTH), cf=cf))
            else:
                with self._at(g, k, x, y, r):
                    g.c.drawImage(im.im, 0, 0, SMOOTH, P(cf=cf, filt=soft))
            if fade:
                g.fill(shader=lin(0, fade[0], 0, fade[1], [(0, '#000000', 0), (1, '#000000', 1)]), blend='keep')

    def cut(self, g, t, k, x=W / 2, y=None, a=1.0, r=0, gain=1.0, **q):
        """Just the person."""
        y = self.low(k) if y is None else y
        cf = skia.ColorFilters.Compose(tone(gain=gain), self.cf_her) if gain != 1 else self.cf_her
        im = self.get(t)[1]
        gap = k * self.w < W * 1.04 and self.m.get('touches')      # shoulders end at the clip's edge: let them melt away, never show a straight cut
        with self._at(g, k, x, y, r):
            if not gap:
                g.c.drawImage(im.im, 0, 0, SMOOTH, P(a=a, cf=cf, **q))
            else:
                with g.layer(box=(0, 0, im.w, im.h)):
                    g.c.drawImage(im.im, 0, 0, SMOOTH, P(a=a, cf=cf, **q))
                    g.fill(shader=lin(0, 0, im.w, 0, [(0, '#000000', 0), (.11, '#000000', 1), (.89, '#000000', 1), (1, '#000000', 0)]), blend='keep')

    def sticker(self, g, t, x, y, k, r=0, border=13, lift=.35, white=(.972, .968, .945)):
        """The person as a scissor cut-out on the page. (x, y) is the middle of the bottom edge."""
        im = self.get(t)[1]
        kk = k / self.p
        r += .35 * (rnd('st', int(t * 8)) - .5)
        with g.at(x, y, kk, r, ax=self.hx * self.p, ay=im.h):
            b = border / kk
            m = skia.ColorFilters.Matrix([0, 0, 0, 0, white[0], 0, 0, 0, 0, white[1], 0, 0, 0, 0, white[2], 0, 0, 0, 3.2, -.55])
            s = (9 + 20 * lift) / kk
            g.c.drawImage(im.im, 0, 0, SMOOTH, P('#000000', filt=skia.ImageFilters.DropShadowOnly((10 + 26 * lift) / kk, (14 + 40 * lift) / kk, s, s, 0x70000000)))
            g.c.drawImage(im.im, 0, 0, SMOOTH, P(cf=m, filt=skia.ImageFilters.Dilate(b, b)))
            g.c.drawImage(im.im, 0, 0, SMOOTH, P(cf=skia.ColorFilters.Compose(tone(1.1, sat=.88, contrast=1.04), self.cf_her)))


# ------------------------------------------------------------------ pictures that cast a shadow
class Sprite:
    """A see-through picture lying on, or held above, the page. Make them with paper.py (photo, cut, stock)."""

    def __init__(self, src, blur=20):
        a = src if isinstance(src, np.ndarray) else cv2.imdecode(np.fromfile(here(src), np.uint8), -1)[..., [2, 1, 0, 3]]
        self.im = Img(a)
        self.w, self.h = self.im.w, self.im.h
        self.far, self.near = Img(PP.shadow(a[..., 3], blur), premul=True), Img(PP.shadow(a[..., 3], 5), premul=True)

    def draw(self, g, x, y, w, r=0, lift=.2, a=1.0, ax=.5, ay=.5, cf=None, shade=.42):
        """lift 0 = flat on the page, 1 = held well above it. shade=0 for soft-edged things such as smoke."""
        k = w / self.w
        with g.at(x, y, k, r, ax=self.w * ax, ay=self.h * ay):
            q = math.radians(r)
            dx, dy = (6 + 46 * lift) / k, (9 + 72 * lift) / k
            dx, dy = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q)
            for im, al, m in ((self.near, shade * .9 * (1 - lift), .25), (self.far, shade * (1 - .45 * lift), 1.0)):
                if al * a > .01:
                    g.c.drawImageRect(im.im, skia.Rect.MakeWH(im.w, im.h), skia.Rect.MakeXYWH(-80 + dx * m, -80 + dy * m, im.w * 4.0, im.h * 4.0), SMOOTH, P(a=clamp(al * a)))
            g.c.drawImage(self.im.im, 0, 0, SMOOTH, P(a=clamp(a), cf=cf))


# ------------------------------------------------------------------ marks drawn by hand
def _tooth():
    r = np.random.default_rng(3)
    n = r.normal(0, 1, (512, 512)).astype(np.float32)
    n = gaussian_filter(n, 1.0, mode='wrap') * 3.2 + gaussian_filter(n, 3.2, mode='wrap') * 7
    a = np.clip(.80 + n * .34, 0, 1)
    a = np.where(a > .42, np.clip(a * 1.25, 0, 1), a * .35)
    return Img(np.dstack([np.full((512, 512, 3), 255, np.uint8), (a * 255).astype(np.uint8)]))


class Mark:
    """A marker stroke along points. draw(p) draws it on from 0 to 1; it trembles slightly, like hand animation."""
    tooth = None

    def __init__(self, pts, w=12, seed=0, wob=1.6, taper=.35):
        pts = np.asarray(pts, np.float64)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        self.L = d[-1]
        n = max(8, int(self.L / 7))
        u = np.linspace(0, d[-1], n)
        base = np.c_[np.interp(u, d, pts[:, 0]), np.interp(u, d, pts[:, 1])]
        self.v = []
        for b in range(3):
            r = np.random.default_rng(seed * 31 + b)
            j = np.c_[gaussian_filter1d(r.normal(0, 1, n), 6), gaussian_filter1d(r.normal(0, 1, n), 6)] * wob * 2.6
            e = np.minimum(np.linspace(0, 1, n), np.linspace(1, 0, n)) * self.L
            ww = w * (1 + gaussian_filter1d(r.normal(0, 1, n), 5) * .55) * np.clip(e / (w * 1.4), taper, 1) ** .6
            self.v.append((base + j, ww / 2))

    def path(self, p=1.0, t=0.0, fps=9, start=0.0):
        c, w = self.v[int(t * fps) % 3]
        n = len(c)
        i1, i0 = clamp(p) * (n - 1), int(clamp(start) * (n - 1))
        m = int(i1)
        if m - i0 < 1:
            return None
        q, ww = c[i0:m + 1], w[i0:m + 1]
        if m < n - 1:
            q, ww = np.vstack([q, lerp(tuple(c[m]), tuple(c[m + 1]), i1 - m)]), np.r_[ww, w[m + 1]]
        tg = np.gradient(q, axis=0)
        tg /= np.maximum(np.hypot(*tg.T), 1e-6)[:, None]
        nm = np.c_[-tg[:, 1], tg[:, 0]] * ww[:, None]
        z = skia.Path()
        z.addPoly([skia.Point(float(a), float(b)) for a, b in np.vstack([q + nm, (q - nm)[::-1]])], True)
        for i in (0, -1):
            z.addCircle(float(q[i, 0]), float(q[i, 1]), float(ww[i]))
        z.setFillType(skia.PathFillType.kWinding)
        return z

    def draw(self, g, p=1.0, t=0.0, c='#FF4A1C', a=1.0, grain=True, start=0.0):
        z = self.path(p, t, 9, start)
        if z is None or a <= 0:
            return
        if grain:
            Mark.tooth = Mark.tooth or _tooth()
            g.c.drawPath(z, P(a=a, shader=Mark.tooth.shader(k=.9), cf=skia.ColorFilters.Blend(col(c).toColor(), skia.BlendMode.kSrcIn)))
        else:
            g.path(z, c, a)


def curve(pts, close=False, n=14):
    """A smooth line through a few points, for doodles: Mark(curve([(0,0), (40,-30), ...]))"""
    p = np.asarray(pts, float)
    q = np.vstack([p[-1:], p, p[:2]]) if close else np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    u = np.linspace(0, 1, n, endpoint=False)[:, None]
    o = [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(o + ([p[:1]] if close else [p[-1:]]))


# shapes for Mark, all around (x, y)
def tick(x=0, y=0, s=40):
    return [(x - .42 * s, y - .02 * s), (x - .12 * s, y + .32 * s), (x + .05 * s, y + .08 * s), (x + .55 * s, y - .62 * s)]


def cross(x=0, y=0, s=60):
    """Two strokes."""
    return [(x - s * .5, y - s * .48), (x + s * .5, y + s * .5)], [(x + s * .5, y - s * .5), (x - s * .48, y + s * .52)]


def ring(x, y, rx, ry=None, start=-100, over=18, n=90):
    """A circle that overlaps itself a little, the way people draw them."""
    a = np.radians(np.linspace(start, start + 360 + over, n))
    q = 1 + .018 * np.sin(a * 2 + 1) + .02 * np.linspace(0, 1, n)
    return np.c_[x + rx * q * np.cos(a), y + (ry or rx) * q * np.sin(a)]


def underline(x, y, w):
    return [(x, y), (x + .28 * w, y - .02 * w), (x + .62 * w, y + .016 * w), (x + w, y - .012 * w)]


def arrow(x0, y0, x1, y1, bend=.2, head=46):
    """A curved arrow: a line and a head."""
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    q = np.linspace(0, 1, 24)[:, None]
    L = (1 - q) ** 2 * np.array([x0, y0]) + 2 * q * (1 - q) * np.array([mx, my]) + q ** 2 * np.array([x1, y1])
    a = math.atan2(y1 - my, x1 - mx)
    e = lambda s: (x1 - head * math.cos(a + s), y1 - head * math.sin(a + s))
    return L, [e(.55), (x1, y1), e(-.55)]


def scrawl(x0, y0, x1, y1, seed=1, n=6):
    """An angry zigzag that crosses a whole area out."""
    r = np.random.default_rng(seed)
    K = [(lerp(x0, x1, u) + (26 if i % 2 else -26) + r.normal(0, 14), (y1 if i % 2 else y0) + r.normal(0, 24)) for i, u in enumerate(np.linspace(0, 1, n + 1))]
    o = np.array([lerp(a, b, v) for a, b in zip(K, K[1:]) for v in np.linspace(0, 1, 16, endpoint=False)] + [K[-1]])
    return np.c_[gaussian_filter1d(o[:, 0], 1.6, mode='nearest'), gaussian_filter1d(o[:, 1], 1.6, mode='nearest')]


def contour(alpha, inset=12):
    """The outline of a cut-out, for drawing it on before the picture arrives."""
    e = cv2.erode(alpha, np.ones((2 * inset + 1,) * 2, np.uint8))
    c = max(cv2.findContours((e > 120).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float)
    c = np.roll(c, -int(np.argmin(c[:, 0] + .6 * c[:, 1])), 0)
    return np.vstack([c, c[:30]])[::6]


# ------------------------------------------------------------------ words on the page
def slip(g, run, x, y, r=0, p=1.0, lift=.12, c='#F8F7F0', ink='#111317', seed=1, pad=(26, 16)):
    """A short label typed on its own strip of paper. p wipes it on."""
    if p <= 0:
        return
    w, h = run.w + 2 * pad[0], run.size * .74 + 2 * pad[1]
    with g.at(x, y, 1, r):
        with g.clip(box=(-w / 2 - 60, -h / 2 - 60, -w / 2 - 60 + (w + 120) * p, h / 2 + 80)):
            z = [rnd(seed, i) * 5 - 2.5 for i in range(8)]
            q = skia.Path()
            q.addPoly([skia.Point(-w / 2 + z[0], -h / 2 + z[1]), skia.Point(w / 2 + z[2], -h / 2 + z[3]), skia.Point(w / 2 + z[4], h / 2 + z[5]), skia.Point(-w / 2 + z[6], h / 2 + z[7])], True)
            with g.at(5, 8 + 10 * lift):
                g.path(q, '#000000', .34, blur=9)
            with g.at(2, 3):
                g.path(q, '#000000', .25, blur=2)
            g.path(q, c)
            g.text(run, 0, run.size * .25, ink)


def write(g, run, x, y, r=0, p=1.0, c='#FF4A1C', align='l', t=0):
    """Handwriting that appears as if being written. Give it about .03 s per letter."""
    if p <= 0:
        return
    ox = {'l': 0, 'c': -run.w / 2, 'r': -run.w}[align]
    b = int(t * 8) % 3
    with g.at(x + rnd('hx', b) * 2 - 1, y + rnd('hy', b) * 2 - 1, 1, r):
        with g.clip(box=(ox - 20, -run.size * 1.1, ox - 20 + (run.w + 40) * p, run.size * .5)):
            g.text(run, ox, 0, c, align='l')


class Caption:
    """What is being said, a few words at a time, each word arriving as it is spoken.

    items: [(start, end, 'words here', [time of each word])]. captions_from(words.json) writes them for you.
    draw() is white text for footage, strip() types it on paper for page scenes.
    """

    def __init__(self, face, items, size=60):
        self.i, self.f, self.z = items, face, size

    def _now(self, t):
        for t0, t1, txt, tw in self.i:
            if t0 - .02 <= t < t1:
                R = [self.f.run(w, self.z) for w in txt.split(' ')]
                sp = self.z * .27
                return t0, t1, R, tw, sp, sum(r.w for r in R) + sp * (len(R) - 1)

    def draw(self, g, t, y=1512, c='#F6F5EF', plate=.35, x=W / 2):
        n = self._now(t)
        if not n:
            return
        t0, t1, R, tw, sp, tot = n
        k = min(1, 930 / tot)
        q, o = x - tot * k / 2, 1 - span(t, t1 - .07, t1)
        if plate > 0:
            g.box(x - tot * k / 2 - 10, y - self.z * .78, x + tot * k / 2 + 10, y + self.z * .16, '#000000', plate * o * span(t, t0 - .02, t0 + .06), rr=30, blur=26)
        for r, a0 in zip(R, tw):
            p = span(t, a0 - .05, a0 + .09, out_soft)
            if p > 0:
                with g.at(q, y + 16 * (1 - p), k):
                    g.text(r, 0, 3, '#000000', .55 * p * o, 'l', blur=9)
                    g.text(r, 0, 2, '#000000', .35 * p * o, 'l', blur=2)
                    g.text(r, 0, 0, c, p * o, 'l')
            q += (r.w + sp) * k

    def strip(self, g, t, y=1512, x=W / 2, c='#FAF9F3', ink='#111317'):
        n = self._now(t)
        if not n:
            return
        t0, t1, R, tw, sp, tot = n
        k, px, h = min(1, 900 / tot), 24, self.z * 1.34
        w = q = 0.0
        for i, (r, a0) in enumerate(zip(R, tw)):
            q += r.w + (sp if i else 0)
            w = lerp(w, q, span(t, a0 - .07, a0 + .06, out_soft)) if t < a0 + .06 else q
        if w < 8:
            return
        o = span(t, t1 - .05, t1, inn)
        with g.at(x - tot * k / 2, y + 30 * o, k, (rnd('cs', t0) - .5) * 1.5):
            z = [rnd('ce', t0, i) * 4 - 2 for i in range(4)]
            T = -self.z * .96
            p = skia.Path()
            p.addPoly([skia.Point(-px, T + z[0]), skia.Point(w + px, T + z[1]), skia.Point(w + px + z[2], T + h + z[2]), skia.Point(-px + z[3], T + h + z[3])], True)
            with g.at(4, 8):
                g.path(p, '#000000', .38 * (1 - o), blur=9)
            with g.at(1.5, 2.5):
                g.path(p, '#000000', .30 * (1 - o), blur=1.6)
            g.path(p, c, 1 - o)
            q = 0.0
            with g.clip(p):
                for r, a0 in zip(R, tw):
                    e = span(t, a0 - .05, a0 + .08, out_soft)
                    g.text(r, q, 14 * (1 - e), ink, e * (1 - o), 'l')
                    q += r.w + sp


def captions_from(path='words.json', most=4, chars=26, skip=()):
    """Phrases for Caption from the reel's word times. skip = [(from, to)] where a big word already says it."""
    d = json.load(open(here(path), encoding='utf-8'))
    ws = [w for w in d['words'] if not any(a <= w['start'] < b for a, b in skip)]
    o, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        nx = ws[i + 1] if i + 1 < len(ws) else None
        end = nx is None or w['word'][-1] in '.,!?;:' or nx['start'] - w['end'] > .30 or len(cur) >= most or len(' '.join(q['word'] for q in cur + [nx])) > chars
        if end:
            t1 = min(nx['start'] - .03, w['end'] + .55) if nx else w['end'] + .4
            o.append((cur[0]['start'] - .03, max(t1, w['end']), ' '.join(q['word'] for q in cur), [q['start'] for q in cur]))
            cur = []
    return o


# ------------------------------------------------------------------ loose bits
PTS = getattr(skia.Canvas.PointMode, 'kPoints', None) or skia.Canvas.PointMode.kPoints_PointMode


def dots(g, x, y, c, w, a=1.0):
    """Thousands of grains at once."""
    if len(x):
        g.c.drawPoints(PTS, [skia.Point(float(u), float(v)) for u, v in zip(x, y)], P(c, a, w=w))


class Puff:
    """Dust thrown out by something landing. up=True throws it upward only."""

    def __init__(self, seed=1, n=420, colours=('#8E7450', '#BFA57C', '#5E4B33'), speed=700, up=False):
        r = np.random.default_rng(seed)
        self.a = r.uniform(math.pi, 2 * math.pi, n) if up else r.uniform(0, 2 * math.pi, n)
        self.v, self.s, self.c = r.gamma(2.2, speed / 2.2, n), r.integers(0, 3, n), colours

    def draw(self, g, d, x, y, rx=60, ry=60, fall=190):
        """d = seconds since the landing; rx, ry = the size of the thing that landed (half)."""
        if 0 < d < 1.0:
            e = 1 - math.exp(-5.2 * d)
            X, Y = np.cos(self.a) * (rx + self.v * e) + x, np.sin(self.a) * (ry + self.v * e) + y + fall * d * d
            for s, w in enumerate((6, 8, 5)):
                m = self.s == s
                dots(g, X[m], Y[m], self.c[s], w, 1 - span(d, .35, 1.0))


# ------------------------------------------------------------------ changing shots
def whip(g, t, t0, t1, A, B, dx=0, dy=-1):
    """Camera whips from scene A to scene B. (dx, dy) is the way A leaves: (0,-1) up, (-1,0) left."""
    p = span(t, t0, t1, swift)
    for f, q in ((A, p), (B, p - 1)):
        with g.at(dx * W * q, dy * H * q):
            with g.clip(box=(0, 0, W, H)):
                f(g, t)


def zoom_through(g, t, t0, t1, x, y, A, B, k=6.0, turn=8):
    """Fly into the point (x, y) of scene A and come out in scene B."""
    p, q = span(t, t0, lerp(t0, t1, .8), inn), span(t, lerp(t0, t1, .35), lerp(t0, t1, .95))
    if q < 1:
        with g.at(x, y, 1 + (k - 1) * p, turn * p, ax=x, ay=y):
            A(g, t)
    if q > 0:
        z = lerp(.5, 1, span(t, lerp(t0, t1, .3), t1 + .1, out))
        with g.layer(span(q, 0, .75)):
            with g.at(W / 2, H / 2, z, -turn * (1 - z) * 2, ax=W / 2, ay=H / 2):
                B(g, t)


def slide_over(g, t, t0, t1, A, B):
    """Scene B slides up over scene A like a fresh sheet of paper."""
    A(g, t)
    y = H * (1 - span(t, t0, t1, bezier(.55, 0, .2, 1)))
    g.fill(shader=lin(0, y - 190, 0, y, [(0, '#000000', 0), (1, '#000000', .55)]))
    with g.at(0, y):
        with g.clip(box=(0, 0, W, H + 40)):
            B(g, t)


def hits(t, *h):
    """Colour fringing that flares at each hit, for finish(): ca=hits(t, (1.2, 8), (3.4, 14))."""
    s = sum(a * (math.exp(-8 * (t - q)) if t >= q else math.exp(26 * (t - q))) for q, a in h)
    return s, s * .25


def flash(t, t0, amount=.8, d=.13):
    return 0.0 if t < t0 or t > t0 + d else amount * (1 - (t - t0) / d)
