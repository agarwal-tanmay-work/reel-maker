"""fx: a small motion-graphics renderer for vertical reels.

Draws on the graphics chip with Skia, renders every frame several times across the time the
shutter would be open, and averages the results in linear light. That is real motion blur, the
same thing After Effects does, and it is what stops animation from looking like a web page.

A scene is a plain function  draw(g, t)  that paints the frame for time t (seconds).
"""
import functools, math, os, queue, subprocess, sys, threading
from contextlib import contextmanager
import numpy as np
import cv2
import skia
import uharfbuzz as hb
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ time and easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


class Clock:
    now = None      # the time of the frame being drawn, the same for all of its sub-frames


def shot(t):
    """Use this, not t, to decide which shot is on screen: a cut then falls between two frames instead of inside the blur."""
    return t if Clock.now is None else Clock.now + 1e-4


def lerp(a, b, p):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * p for x, y in zip(a, b))
    return a + (b - a) * p


@functools.lru_cache(maxsize=64)
def bezier(x1, y1, x2, y2):
    """CSS-style cubic bezier, as a function of progress 0..1 (values may overshoot)."""
    s = np.linspace(0, 1, 513)
    bx = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s ** 2 * x2 + s ** 3
    by = 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s ** 2 * y2 + s ** 3
    return lambda p: 0.0 if p <= 0 else 1.0 if p >= 1 else float(np.interp(p, bx, by))


linear = lambda p: p
out = bezier(.16, 1, .3, 1)          # arrives fast, settles softly
out_soft = bezier(.22, .8, .36, 1)
inn = bezier(.7, 0, .84, 0)          # leaves: slow start, fast end
inout = bezier(.65, 0, .35, 1)
swift = bezier(.76, 0, .18, 1)       # camera moves: hard acceleration, long settle
back = bezier(.3, 1.45, .5, 1)       # small overshoot
back_big = bezier(.25, 1.9, .45, 1)
antic = bezier(.6, -.35, .3, 1.15)   # pulls back first, then goes


def span(t, a, b, ease=None):
    """Progress of t through a..b, clamped to 0..1, optionally eased."""
    p = 1.0 if t >= b else 0.0 if t <= a or b <= a else (t - a) / (b - a)
    return ease(p) if ease else p


def kf(t, *keys):
    """Keyframes: kf(t, (0, 10), (1, 50, out), (2, 40, inout)). The ease belongs to the move INTO a key."""
    if t <= keys[0][0]:
        return keys[0][1]
    for k0, k1 in zip(keys, keys[1:]):
        if t < k1[0]:
            return lerp(k0[1], k1[1], (k1[2] if len(k1) > 2 else inout)((t - k0[0]) / (k1[0] - k0[0])))
    return keys[-1][1]


def spring(t, freq=2.4, damp=.5):
    """0 to 1 with a physical overshoot. t is seconds since the start."""
    if t <= 0:
        return 0.0
    w = 2 * math.pi * freq
    wd = w * math.sqrt(1 - damp * damp)
    return 1 - math.exp(-damp * w * t) * (math.cos(wd * t) + damp * w / wd * math.sin(wd * t))


def wob(t, seed=0, f=.45):
    """Smooth wandering noise, about -1..1. For handheld drift."""
    a, b, c = 1.7 * seed + .3, 2.9 * seed + 1.1, 4.3 * seed + 2.7
    return (math.sin(2 * math.pi * f * t + a) + .6 * math.sin(2 * math.pi * f * 1.73 * t + b) + .35 * math.sin(2 * math.pi * f * 2.91 * t + c)) / 1.95


def shake(t, t0, amp=18, decay=9, f=17, seed=1):
    """A hit: (dx, dy, degrees) that dies away after t0."""
    d = t - t0
    if d < 0 or d > 1.2:
        return 0.0, 0.0, 0.0
    e = amp * math.exp(-decay * d)
    return e * math.sin(2 * math.pi * f * d + seed), e * math.cos(2 * math.pi * f * .83 * d + seed * 2.1), e * .035 * math.sin(2 * math.pi * f * .6 * d + seed * .7)


def steps(t, fps=8):
    """Holds time for stop-motion looks: the same value for a whole step."""
    return math.floor(t * fps + 1e-6) / fps


def rnd(*key):
    """A repeatable random number 0..1 for a key."""
    h = 2166136261
    for k in key:
        for ch in str(k):
            h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    h ^= h >> 13
    h = (h * 0x5bd1e995) & 0xffffffff
    return ((h ^ (h >> 15)) & 0xffffff) / 0xffffff


# ------------------------------------------------------------------ colour and paint
@functools.lru_cache(maxsize=512)
def col(c, a=1.0):
    if isinstance(c, str):
        c = c.lstrip('#')
        v = [int(c[i:i + 2], 16) / 255 for i in range(0, len(c), 2)]
        return skia.Color4f(v[0], v[1], v[2], (v[3] if len(v) > 3 else 1.0) * a)
    return skia.Color4f(c[0], c[1], c[2], a)


BLEND = {n: getattr(skia.BlendMode, 'k' + m) for n, m in dict(
    over='SrcOver', add='Plus', multiply='Multiply', screen='Screen', overlay='Overlay', soft='SoftLight',
    hard='HardLight', darken='Darken', lighten='Lighten', diff='Difference', dodge='ColorDodge', burn='ColorBurn',
    inside='SrcIn', keep='DstIn', cut='DstOut', atop='SrcATop', color='Color', luma='Luminosity').items()}


def P(c='#ffffff', a=1.0, w=None, blur=0, shader=None, blend=None, cf=None, filt=None, effect=None, cap='round', join='round'):
    """A paint. w = stroke width (None fills)."""
    # the shader goes in here, not through setShader(): that copies the whole picture on every call
    p = skia.Paint(AntiAlias=True, Shader=shader) if shader is not None else skia.Paint(AntiAlias=True)
    q = col(c)
    p.setColor(skia.Color4f(q.fR, q.fG, q.fB, 1.0).toColor())
    p.setAlphaf(q.fA * a)
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap({'round': skia.Paint.kRound_Cap, 'butt': skia.Paint.kButt_Cap, 'square': skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin({'round': skia.Paint.kRound_Join, 'miter': skia.Paint.kMiter_Join, 'bevel': skia.Paint.kBevel_Join}[join])
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend:
        p.setBlendMode(BLEND[blend])
    if cf is not None:
        p.setColorFilter(cf)
    if filt is not None:
        p.setImageFilter(filt)
    if effect is not None:
        p.setPathEffect(effect)
    return p


def lin(x0, y0, x1, y1, stops):
    """Linear gradient. stops: [(position, colour, alpha)]."""
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(s[1], s[2] if len(s) > 2 else 1.0).toColor() for s in stops], [s[0] for s in stops])


def rad(x, y, r, stops):
    return skia.GradientShader.MakeRadial((x, y), r, [col(s[1], s[2] if len(s) > 2 else 1.0).toColor() for s in stops], [s[0] for s in stops])


def tone(gain=1.0, sat=1.0, lift=0.0, tint=(1, 1, 1), contrast=1.0):
    """Colour filter for grading a picture as it is drawn."""
    lr, lg, lb = .2126, .7152, .0722
    m = np.zeros((3, 5))
    for i in range(3):
        m[i, :3] = [(1 - sat) * lr, (1 - sat) * lg, (1 - sat) * lb]
        m[i, i] += sat
        m[i] *= gain * tint[i] * contrast
        m[i, 4] = lift + .5 * (1 - contrast)
    return skia.ColorFilters.Matrix([float(v) for v in np.vstack([m, [0, 0, 0, 1, 0]]).ravel()])


SMOOTH = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
SHARP = skia.SamplingOptions(skia.CubicResampler.Mitchell())


# ------------------------------------------------------------------ pictures
class Img:
    """A picture. From a file, or an array (H,W,3|4) in RGB(A) with plain (not premultiplied) alpha."""
    ctx = None  # set by Stage: pictures are parked on the graphics chip the first time they are drawn

    def __init__(self, src, premul=False):
        if isinstance(src, str):
            a = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_UNCHANGED)
            if a is None:
                raise FileNotFoundError(src)
            if a.ndim == 2:
                a = np.dstack([a] * 3)
            a = a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]
        else:
            a = src
        if a.shape[2] == 3:
            a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
        elif not premul:
            al = a[..., 3:].astype(np.uint16)
            a = np.dstack([((a[..., :3].astype(np.uint16) * al + 127) // 255).astype(np.uint8), a[..., 3]])
        a = np.ascontiguousarray(a, np.uint8)
        self.h, self.w = a.shape[:2]
        self._im = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, copy=True)
        self._gpu = False

    @property
    def im(self):
        if not self._gpu and Img.ctx is not None:
            self._im = self._im.makeTextureImage(Img.ctx, skia.GrMipmapped.kYes)
            self._gpu = True
        return self._im

    @classmethod
    def bgra(cls, a):
        """The quick way in for video frames: BGRA, colour already multiplied by alpha."""
        o = cls.__new__(cls)
        o.h, o.w = a.shape[:2]
        o._im, o._gpu = skia.Image.fromarray(a, colorType=skia.kBGRA_8888_ColorType, copy=True), False
        return o

    def shader(self, x=0, y=0, k=1.0, tile=True, r=0):
        m = skia.Matrix()
        m.postScale(k, k)
        m.postRotate(r)
        m.postTranslate(x, y)
        tm = skia.TileMode.kRepeat if tile else skia.TileMode.kDecal
        return self.im.makeShader(tm, tm, SMOOTH, m)


def cut_out(bgr, m):
    """BGR picture + mask -> BGRA ready for Img.bgra."""
    o = cv2.cvtColor(cv2.multiply(bgr, cv2.cvtColor(m, cv2.COLOR_GRAY2BGR), scale=1 / 255), cv2.COLOR_BGR2BGRA)
    cv2.insertChannel(m, o, 3)
    return o


class Frames:
    """Numbered picture files played by time. Optional second set for the cut-out's transparency."""

    def __init__(self, pattern, n, fps=FPS, alpha=None, keep=6):
        self.p, self.a, self.n, self.fps = pattern, alpha, n, fps
        self._get = functools.lru_cache(maxsize=keep)(self._load)

    def _load(self, i):
        a = cv2.imdecode(np.fromfile(self.p % i, np.uint8), cv2.IMREAD_COLOR)
        if self.a:
            m = cv2.imdecode(np.fromfile(self.a % i, np.uint8), cv2.IMREAD_GRAYSCALE)
            if m.shape != a.shape[:2]:
                m = cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
            return Img.bgra(cut_out(a, m))
        return Img.bgra(cv2.cvtColor(a, cv2.COLOR_BGR2BGRA))

    def raw(self, i):
        return self._load(i)

    def at(self, t):
        return self._get(int(clamp(round(t * self.fps), 0, self.n - 1)))


# ------------------------------------------------------------------ type
class Face:
    """A font file, optionally at chosen variable axes: Face('LeagueGothic.ttf', wdth=80)."""

    def __init__(self, file, **axes):
        path = file if os.path.isabs(file) else os.path.join(HERE, 'fonts', file)
        self.tf = skia.Typeface.MakeFromFile(path)
        with open(path, 'rb') as f:
            self.hbf = hb.Font(hb.Face(f.read()))
        self.upem = self.hbf.face.upem
        if axes:
            self.hbf.set_variations({k: float(v) for k, v in axes.items()})
            VP = skia.FontArguments.VariationPosition
            # Skia only keeps a pointer to these, so they must stay alive until makeClone has read them.
            at = VP.Coordinates([VP.Coordinate(int.from_bytes(k.encode(), 'big'), float(v)) for k, v in axes.items()])
            pos, args = VP(at), skia.FontArguments()
            args.setVariationDesignPosition(pos)
            self.tf = self.tf.makeClone(args)
            self._keep = (at, pos, args)
            self._same_widths(file)
        self._run = functools.lru_cache(maxsize=512)(self._make)

    def _same_widths(self, name):
        """The drawn letters and the space given to them come from two libraries: make sure both use the same axes."""
        f = skia.Font(self.tf, self.upem)
        f.setHinting(skia.FontHinting.kNone)
        f.setLinearMetrics(True)
        ids = [i for i in (self.hbf.get_nominal_glyph(ord(ch)) for ch in 'mnoaeHR') if i]
        for i, w in zip(ids, f.getWidths(ids)):
            if abs(w - self.hbf.get_glyph_h_advance(i)) > self.upem * .012:
                raise RuntimeError(f'{name}: the letters are drawn at other axes than they are spaced')

    def run(self, text, size, track=0.0):
        """Shaped text (kerning, Hindi conjuncts). track = extra letter space in thousandths of the size."""
        return self._run(text, float(size), float(track))

    def _make(self, text, size, track):
        return Run(self, text, size, track)

    def fit(self, text, width, track=0.0, most=2000):
        """The run whose visible ink is exactly `width` wide."""
        r = self.run(text, 200, track)
        return self.run(text, min(most, 200 * width / r.ink.width()), track)


class Run:
    def __init__(self, face, text, size, track):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face.hbf, buf, {'kern': True, 'liga': track == 0})
        k = size / face.upem
        self.text, self.size, self.face = text, size, face
        self.font = skia.Font(face.tf, size)
        self.font.setSubpixel(True)
        self.font.setEdging(skia.Font.Edging.kAntiAlias)
        self.font.setHinting(skia.FontHinting.kNone)
        x, self.items = 0.0, []
        for inf, pos in zip(buf.glyph_infos, buf.glyph_positions):
            self.items.append((inf.codepoint, x + pos.x_offset * k, -pos.y_offset * k, pos.x_advance * k, inf.cluster))
            x += pos.x_advance * k + track * size / 1000
        self.w = x - (track * size / 1000 if self.items else 0)
        self.path = skia.Path()
        self.paths = []
        for gid, gx, gy, adv, _ in self.items:
            p = self.font.getPath(gid)
            p = p if p is not None else skia.Path()
            self.paths.append(p)
            q = skia.Path(p)
            q.offset(gx, gy)
            self.path.addPath(q)
        self.ink = self.path.computeTightBounds() if self.items else skia.Rect.MakeEmpty()
        b = skia.TextBlobBuilder()
        try:
            b.allocRunPos(self.font, [i[0] for i in self.items], [skia.Point(i[1], i[2]) for i in self.items])
            self.blob = b.make()
        except Exception:
            self.blob = None

    @property
    def cap(self):
        """Height of the visible ink."""
        return self.ink.height()


# ------------------------------------------------------------------ drawing surface
class G:
    def __init__(self, c):
        self.c = c

    @contextmanager
    def at(self, x=0.0, y=0.0, k=1.0, r=0.0, kx=1.0, ky=1.0, ax=0.0, ay=0.0, skew=0.0):
        """Move/scale/rotate everything inside. (ax, ay) is the point that lands on (x, y)."""
        self.c.save()
        self.c.translate(x, y)
        if r:
            self.c.rotate(r)
        if skew:
            self.c.skew(skew, 0)
        self.c.scale(k * kx, k * ky)
        self.c.translate(-ax, -ay)
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def tilt(self, x, y, rx=0.0, ry=0.0, rz=0.0, k=1.0, d=1900.0, z=0.0):
        """Tilt in 3D about (x, y), degrees. d = camera distance; z moves towards the viewer."""
        self.c.save()
        a, b, c = (math.radians(v) for v in (rx, ry, rz))
        X = np.array([[1, 0, 0, 0], [0, math.cos(a), -math.sin(a), 0], [0, math.sin(a), math.cos(a), 0], [0, 0, 0, 1.0]])
        Y = np.array([[math.cos(b), 0, math.sin(b), 0], [0, 1, 0, 0], [-math.sin(b), 0, math.cos(b), 0], [0, 0, 0, 1.0]])
        Z = np.array([[math.cos(c), -math.sin(c), 0, 0], [math.sin(c), math.cos(c), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])
        S = np.diag([k, k, 1, 1.0])
        T = np.eye(4); T[2, 3] = -z
        Pm = np.eye(4); Pm[3, 2] = 1 / d
        A = np.eye(4); A[0, 3], A[1, 3] = x, y
        B = np.eye(4); B[0, 3], B[1, 3] = -x, -y
        m = A @ Pm @ T @ X @ Y @ Z @ S @ B
        self.c.concat(skia.Matrix.MakeAll(*[float(m[i, j]) for i in (0, 1, 3) for j in (0, 1, 3)]))
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def layer(self, a=1.0, blend=None, blur=0.0, filt=None, cf=None, box=None):
        """Draw a group, then put it down as one picture."""
        if isinstance(blur, tuple) or blur > 0:
            bx, by = blur if isinstance(blur, tuple) else (blur, blur)
            if bx > 0 or by > 0:
                filt = skia.ImageFilters.Blur(bx, by, skia.TileMode.kDecal, filt)
        p = P('#000000', clamp(a), blend=blend, filt=filt, cf=cf)
        self.c.saveLayer(skia.Rect.MakeLTRB(*box) if box else None, p)
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def clip(self, path=None, box=None, r=0, out=False):
        self.c.save()
        op = skia.ClipOp.kDifference if out else skia.ClipOp.kIntersect
        if path is not None:
            self.c.clipPath(path, op, True)
        else:
            self.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(*box), r, r), op, True) if hasattr(self.c, 'clipRRect') else self.c.clipRect(skia.Rect.MakeLTRB(*box), op, True)
        try:
            yield self
        finally:
            self.c.restore()

    def fill(self, c='#000000', a=1.0, **k):
        self.c.drawPaint(P(c, a, **k))

    def img(self, im, x=W / 2, y=H / 2, w=None, h=None, a=1.0, ax=.5, ay=.5, sharp=False, **k):
        """Picture with its (ax, ay) point at (x, y); give a width or a height."""
        if a <= 0:
            return
        s = w / im.w if w else h / im.h if h else 1.0
        ww, hh = im.w * s, im.h * s
        self.c.drawImageRect(im.im, skia.Rect.MakeWH(im.w, im.h), skia.Rect.MakeXYWH(x - ax * ww, y - ay * hh, ww, hh), SHARP if sharp and s > 1 else SMOOTH, P('#ffffff', clamp(a), **k))

    def cover(self, im, k=1.0, x=0.0, y=0.0, r=0.0, a=1.0, fx=.5, fy=.5, **kw):
        """Fill the frame with a picture, keeping its (fx, fy) point near the middle."""
        s = max(W / im.w, H / im.h)
        ox = clamp(W / 2 - fx * im.w * s, W - im.w * s, 0)
        oy = clamp(H / 2 - fy * im.h * s, H - im.h * s, 0)
        with self.at(W / 2 + x, H / 2 + y, k, r, ax=W / 2, ay=H / 2):
            self.c.drawImageRect(im.im, skia.Rect.MakeWH(im.w, im.h), skia.Rect.MakeXYWH(ox, oy, im.w * s, im.h * s), SMOOTH, P('#ffffff', clamp(a), **kw))

    def box(self, l, t, r, b, c='#ffffff', a=1.0, rr=0, **k):
        q = P(c, a, **k)
        self.c.drawRoundRect(skia.Rect.MakeLTRB(l, t, r, b), rr, rr, q) if rr else self.c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), q)

    def dot(self, x, y, r, c='#ffffff', a=1.0, **k):
        self.c.drawCircle(x, y, r, P(c, a, **k))

    def line(self, x0, y0, x1, y1, c='#ffffff', a=1.0, w=3, **k):
        self.c.drawLine(x0, y0, x1, y1, P(c, a, w=w, **k))

    def path(self, p, c='#ffffff', a=1.0, trim=None, **k):
        """trim=(from, to) draws only that part of the line, for draw-on effects."""
        if trim is not None:
            a0, a1 = clamp(trim[0]), clamp(trim[1])
            if a1 - a0 <= 1e-4:
                return
            if a0 > 0 or a1 < 1:
                k['effect'] = skia.TrimPathEffect.Make(a0, a1)
        self.c.drawPath(p, P(c, a, **k))

    def text(self, run, x, y, c='#ffffff', a=1.0, align='c', **k):
        """One line of text on baseline y."""
        if a <= 0:
            return
        x -= {'l': 0, 'c': run.w / 2, 'r': run.w}[align]
        if run.blob is not None and run.size < 160 and not k.get('w'):
            self.c.drawTextBlob(run.blob, x, y, P(c, clamp(a), **k))
        else:
            with self.at(x, y):
                self.c.drawPath(run.path, P(c, clamp(a), **k))

    def letters(self, run, x, y, fn, align='c', c='#ffffff', **k):
        """Text drawn letter by letter. fn(i, n) returns dx, dy, scale, degrees, alpha for each.
        In Hindi a "letter" is a whole syllable, so vowel signs travel with the letter they belong to."""
        x -= {'l': 0, 'c': run.w / 2, 'r': run.w}[align]
        if not hasattr(run, 'sylls'):
            d = {}
            for j, it in enumerate(run.items):
                d.setdefault(it[4], []).append(j)
            run.sylls = [d[q] for q in sorted(d)]
        n = len(run.sylls)
        for i, g in enumerate(run.sylls):
            dx, dy, s, r, a = fn(i, n)
            if a <= 0 or s <= 0:
                continue
            x0 = min(run.items[j][1] for j in g)
            x1 = max(run.items[j][1] + run.items[j][3] for j in g)
            with self.at(x + (x0 + x1) / 2 + dx, y + dy, s, r, ax=(x0 + x1) / 2, ay=0):
                for j in g:
                    with self.at(run.items[j][1], run.items[j][2]):
                        self.c.drawPath(run.paths[j], P(c, clamp(a), **k))


# ------------------------------------------------------------------ shaders
class Shader:
    """An SkSL shader:  Shader(code).make(dict(img=some_shader), amount=.5, size=(1080, 1920))"""

    def __init__(self, code):
        r = skia.RuntimeEffect.MakeForShader(code)
        self.e = r[0] if isinstance(r, tuple) else r
        if self.e is None:
            raise ValueError(f'shader did not compile: {r}')

    def make(self, children=None, **u):
        b = skia.RuntimeEffectBuilder(self.e)
        for k, v in u.items():
            b.setUniform(k, [float(x) for x in v] if isinstance(v, (tuple, list)) else float(v))
        for k, v in (children or {}).items():
            b.setChild(k, v)
        return b.makeShader()


FINISH = '''
uniform shader img; uniform shader noise;
uniform float2 res; uniform float2 ca; uniform float vig; uniform float grain; uniform float flash; uniform float fade;
half4 main(float2 p){
  float2 d=(p-res*.5)/res;
  half3 c=half3(img.eval(p+ca*(.35+dot(d,d)*2.6)).r, img.eval(p).g, img.eval(p-ca*(.35+dot(d,d)*2.6)).b);
  c*=half(1.0-vig*smoothstep(.12,.85,dot(d,d)*2.0));
  half l=dot(c,half3(.3,.59,.11));
  c+=half((noise.eval(p).r-.5)*grain*(1.0-.55*abs(l*2.0-1.0)));
  c=mix(c,half3(1.0),half(flash)); c*=half(1.0-fade);
  return half4(clamp(c,0,1),1);
}'''


# ------------------------------------------------------------------ the stage
class Stage:
    """Owns the graphics chip. finish(t) may return dict(ca=(x,y), vig=, grain=, flash=, fade=) for time t."""

    def __init__(self, scale=1.0, finish=None):
        self.k = scale
        self.w, self.h = int(round(W * scale / 2)) * 2, int(round(H * scale / 2)) * 2
        self.finish = finish or (lambda t: {})
        self.ctx = None
        try:
            import glfw
            if not glfw.init():
                raise RuntimeError('no window system')
            glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
            glfw.window_hint(glfw.STENCIL_BITS, 8)
            self._win = glfw.create_window(64, 64, '', None, None)
            glfw.make_context_current(self._win)
            self.ctx = Img.ctx = skia.GrDirectContext.MakeGL()
        except Exception as e:
            print('note: drawing without the graphics chip, this will be slow:', e, file=sys.stderr)
        srgb, line = skia.ColorSpace.MakeSRGB(), skia.ColorSpace.MakeSRGBLinear()

        def surf(w, h, ct, cs):
            info = skia.ImageInfo.Make(w, h, ct, skia.kPremul_AlphaType, cs)
            return skia.Surface.MakeRenderTarget(self.ctx, skia.Budgeted.kNo, info) if self.ctx else skia.Surface.MakeRaster(info)
        self.sub = surf(self.w, self.h, skia.kRGBA_8888_ColorType, srgb)
        self.acc = surf(self.w, self.h, skia.kRGBA_F16_ColorType, line)
        self.fin = surf(self.w, self.h, skia.kRGBA_8888_ColorType, srgb)
        self.mini = surf(90, 160, skia.kRGBA_8888_ColorType, srgb)
        self.minfo = skia.ImageInfo.Make(90, 160, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.oinfo = skia.ImageInfo.Make(self.w, self.h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        r = np.random.default_rng(7)
        self.noise = []
        for _ in range(6):
            n = r.normal(0, 1, (1024, 1024)).astype(np.float32)
            n = .55 * n + 2 * gaussian_filter(n, 1.1, mode='wrap')
            n = np.clip(127.5 + n * 34, 0, 255).astype(np.uint8)
            self.noise.append(Img(np.dstack([n] * 3)))
        self.shader = Shader(FINISH)

    def _tiny(self, draw, t):
        c = self.mini.getCanvas()
        c.clear(0xff000000)
        c.save()
        c.scale(90 / W, 160 / H)
        draw(G(c), t)
        c.restore()
        a = np.empty((160, 90, 4), np.uint8)
        self.mini.readPixels(self.minfo, a, 90 * 4, 0, 0)
        return a[..., :3].astype(np.int16)

    def samples(self, draw, t, open_):
        """How many sub-frames this moment needs: about one for every 3 pixels that things travel while the shutter is open."""
        a, b = self._tiny(draw, t - open_ / 2).astype(np.float32).mean(2), self._tiny(draw, t + open_ / 2).astype(np.float32).mean(2)
        gy, gx = np.gradient(cv2.GaussianBlur((a + b) / 2, (0, 0), .7))
        g = np.hypot(gx, gy)
        d = cv2.GaussianBlur(np.abs(a - b), (0, 0), .7)
        m = g > 6
        if m.sum() < 40 or d.max() < 1.5:
            return 1 if d.max() < 1.5 else 4
        px = float(np.percentile(d[m] / (g[m] + 2), 96)) * W / 90
        return int(clamp(math.ceil(px / 3.0), 1 if px < .4 else 3, 26))

    def frame(self, draw, t, shutter=.5, n=None):
        """The finished frame at time t, as an (h, w, 4) array."""
        open_ = shutter / FPS
        Clock.now = t
        n = n or self.samples(draw, t, open_)
        A = self.acc.getCanvas()
        A.clear(0)
        add = P('#ffffff', 1 / n, blend='add')
        c = self.sub.getCanvas()
        for i in range(n):
            tt = t + ((i + .5) / n - .5) * open_
            c.save()
            c.clear(0xff000000)
            c.scale(self.k, self.k)
            draw(G(c), tt)
            c.restore()
            im = self.sub.makeImageSnapshot()
            A.drawImage(im, 0, 0, skia.SamplingOptions(), add)
            del im
        f = dict(ca=(0, 0), vig=.18, grain=.085, flash=0, fade=0)
        f.update(self.finish(t))
        fi = int(round(t * FPS))
        nz = self.noise[fi % 6]
        m = skia.Matrix()
        m.postTranslate(float(rnd('gx', fi) * 1024), float(rnd('gy', fi) * 1024))
        src = self.acc.makeImageSnapshot().makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
        sh = self.shader.make(dict(img=src, noise=nz.im.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(), m)),
                              res=(self.w, self.h), ca=[v * self.k for v in f['ca']], vig=f['vig'], grain=f['grain'], flash=f['flash'], fade=f['fade'])
        self.fin.getCanvas().drawPaint(skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kSrc))
        o = np.empty((self.h, self.w, 4), np.uint8)
        self.fin.readPixels(self.oinfo, o, self.w * 4, 0, 0)
        self.n = n
        return o

    def still(self, draw, t, path, n=6):
        a = self.frame(draw, t, n=n)
        cv2.imencode(os.path.splitext(path)[1], a[..., [2, 1, 0]], [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(path)

    def sheet(self, draw, times, path, cols=6, cw=300, n=4):
        """A contact sheet of moments, for looking at the motion."""
        ch = round(cw * H / W)
        rows = math.ceil(len(times) / cols)
        S = np.full((rows * (ch + 24), cols * (cw + 6), 3), 30, np.uint8)
        for i, t in enumerate(times):
            a = cv2.resize(self.frame(draw, t, n=n)[..., [2, 1, 0]], (cw, ch), interpolation=cv2.INTER_AREA)
            x, y = (i % cols) * (cw + 6), (i // cols) * (ch + 24)
            S[y + 22:y + 22 + ch, x:x + cw] = a
            cv2.putText(S, f'{t:.2f}', (x + 6, y + 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 230, 255), 1, cv2.LINE_AA)
        cv2.imencode('.jpg', S, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(path)

    def render(self, draw, t0, t1, path, shutter=.5, codec=None, quiet=False):
        """Render t0..t1 to a video without sound."""
        import time
        n0, n1 = round(t0 * FPS), round(t1 * FPS)
        enc = codec or ['-c:v', 'h264_qsv', '-global_quality', '19', '-preset', 'medium']
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{self.w}x{self.h}', '-r', str(FPS), '-i', '-', '-an',
                               '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=nv12', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *enc, path], stdin=subprocess.PIPE)
        q = queue.Queue(maxsize=6)

        def feed():
            while (a := q.get()) is not None:
                ff.stdin.write(a.tobytes())
            ff.stdin.close()
        th = threading.Thread(target=feed)
        th.start()
        s, tot = time.time(), 0
        for i in range(n0, n1):
            q.put(self.frame(draw, i / FPS, shutter))
            tot += self.n
        q.put(None)
        th.join()
        if ff.wait():
            raise RuntimeError('the video encoder failed')
        d = time.time() - s
        if not quiet:
            print(f'{path}: {n1 - n0} frames in {d:.0f}s ({d / max(1, n1 - n0) * 1000:.0f} ms each, {tot / max(1, n1 - n0):.1f} sub-frames on average)')
