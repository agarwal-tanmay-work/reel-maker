import os, sys, math
sys.path.insert(0, os.path.expanduser('~/.claude/skills/reel/motion'))
import cv2, numpy as np
import paper as PP
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
save = lambda n, a: cv2.imencode('.png', a[..., [2, 1, 0, 3]])[1].tofile(os.path.join(A, n + '.png'))
r = np.random.default_rng(4)
# egg: the real egg's skin on an egg-shaped cut
im = cv2.imread(os.path.join(A, 'eggs.jpg'))[1140:1990, 1815:2625, ::-1].astype(np.float32) / 255
H, W = 900, 720
im = cv2.resize(im, (W, H))
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
v = (Y - H * .515) / (H * .465)
w = W * .47 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) * (1 + .16 * v)
al = np.clip((w - np.abs(X - W / 2)) / 1.5, 0, 1)
save('egg', PP.cut(np.clip(im * 1.12, 0, 1), al, 13, 2.4, 5))
# cookie: clean crumb from the photo, with a baked rim and a slightly wobbly edge
im = cv2.imread(os.path.join(A, 'cookie.jpg'))[700:1580, 1400:2280, ::-1].astype(np.float32) / 255
H = W = 960
im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32) - H / 2
t = np.arctan2(Y, X)
R = W * .465 * (1 + .012 * np.sin(5 * t + 1) + .009 * np.sin(9 * t) + .006 * np.sin(17 * t + 2))
d = np.hypot(X, Y) / R
rim = np.clip((d - .80) / .20, 0, 1)[..., None] ** 1.6
im = im * (1 - rim * np.array([.30, .42, .55], np.float32)) * 1.06
save('cookie', PP.cut(np.clip(im, 0, 1), np.clip((R - np.hypot(X, Y)) / 1.5, 0, 1), 13, 2.4, 8))
# butter: a block with one slice coming off
c = np.ones((620, 1000, 3), np.float32)
a = np.zeros((620, 1000), np.float32)
def poly(p, col):
    m = np.zeros((620 * 2, 1000 * 2), np.uint8)
    cv2.fillPoly(m, [(np.array(p) * 2).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (1000, 620), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    c[:] = c * (1 - m) + PP.hexc(col) * m
    a[:] = np.maximum(a, m[..., 0])
def block(x, y, w, d, h):
    dx, dy = d * .62, -d * .42
    poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], '#F7D667')
    poly([(x, y), (x + dx, y + dy), (x + w + dx, y + dy), (x + w, y)], '#FFEBA0')
    poly([(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + dy + h), (x + w, y + h)], '#E2B743')
block(300, 250, 470, 250, 230)
block(110, 290, 70, 250, 230)
n = cv2.GaussianBlur(r.normal(0, 1, a.shape).astype(np.float32), (0, 0), 2) * .04
save('butter', PP.cut(np.clip(c * (1 + n[..., None]), 0, 1), a, 13, 2.6, 6))
# chocolate chips: each one a little drop with a light side and a dark side, on a dark heap so no paper shows between them
c[:] = 1
a[:] = 0
def drop(x, y, s, tone):
    v = np.linspace(0, 1, 40)
    half = s * (1 - v) ** .60 * (1 - .10 * np.sin(math.pi * v))
    up = y - 1.18 * s * v
    lean = .13 * s * v ** 3
    q = np.linspace(0, math.pi, 30)
    foot = np.c_[x + s * np.cos(q), y + .36 * s * np.sin(q)]
    def shape(l, r, grow=0.):
        return np.r_[np.c_[x + lean + (r * half + grow), up - grow * .6], np.c_[x + lean + (l * half - grow), up - grow * .6][::-1]]
    poly(np.r_[foot[:1] + (7, 0), foot + (0, 7), foot[-1:] - (7, 0), shape(-1, 1, 7)[::-1]], '#24100A')
    poly(foot, tone[0])
    poly(shape(-1, 1), tone[0])
    poly(np.r_[shape(.30, 1), [(x + .30 * s, y)]], tone[1])
    poly(foot[foot[:, 0] > x + .30 * s - 2], tone[1])
    k = slice(5, 26)
    poly(np.r_[np.c_[x + lean[k] - .50 * half[k], up[k]], np.c_[x + lean[k] - .74 * half[k], up[k]][::-1]], tone[2])
D, E, F_ = ('#5A2D1B', '#40200F', '#A0674A'), ('#4C2415', '#361809', '#8A553B'), ('#653522', '#48240F', '#AF7657')
poly([(150, 330), (300, 190), (470, 130), (690, 180), (860, 330), (800, 470), (500, 520), (220, 480)], '#24100A')
for x, y, s, tone in ((470, 190, 104, E), (300, 285, 112, D), (650, 275, 116, F_), (160, 400, 104, E), (480, 370, 124, F_), (820, 392, 110, D), (320, 480, 118, D), (650, 490, 126, E)):
    drop(x, y, s, tone)
save('chips', PP.cut(np.clip(c * (1 + n[..., None]), 0, 1), a, 13, 2.6, 7))
T = []
for k in ('flour', 'egg', 'butter', 'chips', 'cookie', 'earth'):
    q = cv2.imread(os.path.join(A, k + '.png'), -1)
    l = q[..., 3:] / 255.
    q = (q[..., :3] * l + np.array([42, 64, 229]) * (1 - l)).astype(np.uint8)
    s = 300 / max(q.shape[:2])
    q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    o = np.full((306, 306, 3), (42, 64, 229), np.uint8)
    o[:q.shape[0], :q.shape[1]] = q
    T.append(o)
cv2.imwrite(os.path.join(A, '..', 'art-sheet.jpg'), np.hstack(T))
