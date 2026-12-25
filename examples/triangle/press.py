"""A tiny print shop: draw flat artwork, then give it paper, uneven ink and a cut edge."""
import os, sys, math
sys.path.insert(0, os.path.expanduser('~/.claude/skills/reel/motion'))
import cv2, numpy as np, skia
from fx import Face, G, P, lin, rad
import paper as PP
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, 'art')
HD, HM, HW = Face('Archivo.ttf', wdth=62, wght=900), Face('Archivo.ttf', wdth=84, wght=900), Face('Archivo.ttf', wdth=125, wght=900)
TX, TB, SE, HAND = Face('Archivo.ttf', wdth=84, wght=470), Face('Archivo.ttf', wdth=84, wght=760), Face('DMSerif-I.ttf'), Face('JustMe.ttf')
INK, CREAM, NEWS, BLUE, RED, YEL = '#1B1815', '#F6F0E2', '#E9E1D0', '#2348B8', '#E8452C', '#EDB02E'
W2 = lambda s: s.replace(' ', '  ')                                              # narrow black type needs wider word gaps
def surf(w, h, c=None):
    s = skia.Surface(int(w), int(h)); g = G(s.getCanvas()); g.c.clear(0)
    if c: g.fill(c)
    return s, g
def arr(s): 
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) / 255; al = a[..., 3:]; return np.where(al > 0, a[..., :3], 0), a[..., 3]
def inky(rgb, seed=1, amount=1.0):
    """Ink never lies perfectly flat: a fine mottle, a few specks where the paper shows."""
    h, w = rgb.shape[:2]; r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2); m = cv2.resize(r.normal(0, 1, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    f = 1 + amount * (.075 * n / n.std() * .5 + .030 * m); sp = (cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0) > .92)[..., None] * .35 * amount
    return np.clip(rgb * f[..., None] * (1 - sp) + np.array([.95, .92, .85], np.float32) * sp, 0, 1)
def on_paper(rgb, al, seed=1):
    """Artwork on a sheet with real fibre in it."""
    h, w = al.shape; t = PP.stock(w, h, '#FFFFFF', .9, .16, seed); return np.clip(rgb * (t / t.mean()), 0, 1)
def save(n, rgb, al):
    cv2.imencode('.png', PP.rgba(np.clip(rgb, 0, 1), np.clip(al, 0, 1))[..., [2, 1, 0, 3]])[1].tofile(os.path.join(A, n + '.png'))
def show(names, out, bg=(120, 150, 130), h=420):
    T = []
    for n in names:
        o = cv2.imread(os.path.join(A, n + '.png'), -1).astype(np.float32); k = h / o.shape[0]; k = min(k, 900 / o.shape[1]); o = cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); l = o[..., 3:] / 255
        q = np.full((h + 16, o.shape[1] + 16, 3), bg, np.float32); y = (h - o.shape[0]) // 2 + 8; q[y:y + o.shape[0], 8:-8] = o[..., :3] * l + q[y:y + o.shape[0], 8:-8] * (1 - l); T.append(q)
    rows, cur, w = [], [], 0
    for t in T:
        if w + t.shape[1] > 1900 and cur: rows.append(cur); cur, w = [], 0
        cur.append(t); w += t.shape[1]
    rows.append(cur); M = max(sum(t.shape[1] for t in r) for r in rows)
    cv2.imwrite(os.path.join(HERE, 'work', out), np.vstack([np.hstack(r + [np.full((h + 16, M - sum(t.shape[1] for t in r), 3), bg, np.float32)]) for r in rows]).astype(np.uint8), [1, 90])
