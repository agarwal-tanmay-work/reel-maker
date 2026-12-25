"""Props, part 2: the same house, thirty monsoons later."""
import art1 as Q
from art1 import *
rs = np.random.default_rng(11)
im = page('a'); h, w = im.shape; al0 = mask('a', im)
save('front', PP.cut(np.clip(spot(ink(im)[0], ink(im)[1], *ROOF['a']), 0, 1), al0, 11, 2.4, 3))          # whole canvas, so it lines up with the ruin
S = lambda p: (np.array(p, float) * K)
def rough(p, amp=5, step=11):
    p = S(p); o = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = max(2, int(np.hypot(*(b - a)) / step)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; q = a + (b - a) * t; q[1:] += rs.normal(0, amp, (n - 1, 2)); o.append(q)
    return np.vstack(o).astype(np.int32)
# it leans and sags
Y, X = np.mgrid[0:h, 0:w].astype(np.float32); x, y = X / K, Y / K
dy = 30 * np.exp(-((x - 285) / 95) ** 2) * np.clip((330 - y) / 150, 0, 1) + 13 * np.exp(-((x - 770) / 70) ** 2) * np.clip((330 - y) / 120, 0, 1)
dx = -np.clip((y - 330) / 210, 0, 1) * 17 * np.clip((x - 640) / 120, 0, 1) + np.clip((330 - y) / 220, 0, 1) * 9
g = cv2.remap(im, X - dx * K, Y - dy * K, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# damp and dirt
low = cv2.GaussianBlur(rs.normal(0, 1, (h // 8, w // 8)).astype(np.float32), (0, 0), 6); low = cv2.resize(low / low.std(), (w, h), interpolation=cv2.INTER_CUBIC)
run = cv2.resize(cv2.GaussianBlur(rs.normal(0, 1, (12, w // 5)).astype(np.float32), (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC); run /= run.std()
g = np.clip(g * (.86 + .10 * low + .10 * np.minimum(run, 0)), 0, 1)
ln = lambda a, b, c, t: cv2.line(g, tuple(int(v) for v in S(a)), tuple(int(v) for v in S(b)), c, max(1, int(t * K)), cv2.LINE_AA)
def hole(p, bones=(), c=.05):
    q = rough(p); cv2.fillPoly(g, [q], c, cv2.LINE_AA); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [q], 1)
    keep = g.copy()
    for a, b, t in bones: ln(a, b, .06, t + 3); ln(a, b, .62, t)
    g[m == 0] = keep[m == 0]; cv2.polylines(g, [q], True, .85, 2, cv2.LINE_AA)
hole([(196, 196), (262, 188), (330, 214), (346, 262), (300, 296), (214, 290), (176, 250)], [((x0, 176), (x0 - 52, 312), 6) for x0 in (222, 262, 302, 342, 382)] + [((170, 232), (350, 238), 4)])
hole([(664, 186), (704, 208), (742, 252), (726, 286), (676, 270), (652, 226)], [((656, 176), (742, 290), 6), ((690, 180), (690, 290), 5)])
hole([(772, 196), (822, 206), (850, 262), (818, 286), (782, 262)], [((764, 190), (846, 290), 6), ((800, 190), (872, 296), 6)])
for a, b, c, d in ((256, 330, 318, 434), (576, 346, 624, 440), (695, 350, 744, 432), (526, 206, 582, 252), (592, 206, 645, 252), (466, 346, 514, 420), (258, 490, 316, 520)):       # glass gone
    cv2.rectangle(g, tuple(int(v) for v in S((a + 5, b + 5))), tuple(int(v) for v in S((c - 5, d - 5))), .06, -1)
    for _ in range(3): p = S((rs.uniform(a + 8, c - 8), rs.choice([b + 6, d - 6]))); cv2.fillPoly(g, [np.int32([p, p + rs.normal(0, 22, 2), p + rs.normal(0, 26, 2)])], .42, cv2.LINE_AA)
def plank(a, b, t=11, c=.70): ln(a, b, .05, t + 4); ln(a, b, c, t); ln(a, b, c * .82, 1.4)
plank((246, 352), (330, 398)); plank((248, 416), (328, 366)); plank((566, 372), (634, 418)); plank((520, 236), (590, 214), 8); plank((688, 414), (752, 372))
plank((598, 556), (742, 336), 12, .60); plank((330, 548), (420, 470), 10, .52)                                                               # what fell down
def crack(p, t=2.4, depth=0):
    p = np.array(p, float); d = rs.uniform(0, 6.28); o = [p]
    for _ in range(rs.integers(7, 13)): d += rs.normal(0, .55); p = p + 13 * np.array([math.cos(d) * .55, abs(math.sin(d)) + .35]); o.append(p.copy())
    q = (np.array(o) * K).astype(np.int32); cv2.polylines(g, [q + 2], False, .8, 1, cv2.LINE_AA); cv2.polylines(g, [q], False, .04, max(1, int(t * K)), cv2.LINE_AA)
    if depth < 1:
        for r in o[2::3]: crack(r, t * .6, depth + 1)
for p in ((206, 330), (352, 350), (420, 300), (610, 256), (820, 350), (560, 300), (480, 262)): crack(p)
PR = [(103, 318), (114, 300), (158, 186), (182, 178), (204, 190), (238, 186), (282, 206), (322, 200), (352, 178), (397, 152), (398, 124), (408, 130), (416, 112), (424, 128), (431, 118), (431, 150), (500, 152), (552, 146), (556, 130), (566, 136), (578, 118), (593, 107), (648, 146), (686, 178), (716, 172), (742, 198), (770, 186), (808, 160), (846, 226), (874, 262), (906, 322), (898, 332), (846, 332), (832, 542), (700, 551), (664, 553), (510, 553), (470, 546), (330, 542), (240, 546), (160, 536), (160, 320)]
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [rough(PR, 3.2, 14)], 1)
weeds = np.zeros((h, w), np.uint8)
for _ in range(620):                                                                                                                       # weeds
    x0 = rs.uniform(140, 860); y0 = 552 + rs.normal(0, 5); hh = rs.gamma(3, 9) * (1.6 if rs.random() < .12 else 1); b = rs.normal(0, .45)
    q = np.array([[x0 + b * hh * (t ** 2), y0 - hh * t] for t in np.linspace(0, 1, 7)]) * K
    cv2.polylines(g, [q.astype(np.int32)], False, float(rs.choice([.05, .10, .30])), int(rs.integers(1, 4)), cv2.LINE_AA); cv2.polylines(weeds, [q.astype(np.int32)], False, 1, 4)
m = np.maximum(m, cv2.morphologyEx(weeds, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
rgb, d = ink(g, .16, .80, 1.0); worn = np.clip(.52 + .34 * low, 0, .8)
flat = spot(rgb, d, *ROOF['a']); rgb = rgb * (1 - worn[..., None]) + flat * worn[..., None]
rgb = rgb * np.array([1.0, .965, .87], np.float32)
save('ruin', PP.cut(np.clip(rgb, 0, 1), cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8), 11, 2.4, 5))
if __name__ == '__main__':
    B = []
    for n in ('front', 'ruin'):
        o = cv2.imread(os.path.join(A, n + '.png'), -1).astype(np.float32); l = o[..., 3:] / 255; B.append((o[..., :3] * l + np.array([150, 170, 120]) * (1 - l)).astype(np.uint8))
    cv2.imwrite(os.path.join(A, '..', 'work', 'ruin.jpg'), cv2.resize(np.hstack(B), None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA), [1, 90])
