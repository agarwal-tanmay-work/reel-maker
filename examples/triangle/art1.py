"""Props, part 1: the catalogue houses, cut out and reprinted in ink, and the same house after thirty monsoons."""
import os, sys, math
sys.path.insert(0, os.path.expanduser('~/.claude/skills/reel/motion'))
import cv2, numpy as np
import paper as PP
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
save = lambda n, a: cv2.imencode('.png', a[..., [2, 1, 0, 3]])[1].tofile(os.path.join(A, n + '.png'))
INK, STOCK = np.array([25, 22, 19], np.float32) / 255, np.array([246, 241, 228], np.float32) / 255
SPOT = dict(blue=(35, 72, 184), red=(232, 69, 44), yel=(237, 176, 46))
K = 1.5                                            # working size: 1500 px wide pages
def page(k):
    im = cv2.imread(os.path.join(A, f'house_{k}.jpg'), 0)
    return cv2.resize(im, (int(1000 * K), int(650 * K)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
P = dict(
    a=[(103, 316), (112, 300), (176, 138), (397, 138), (397, 86), (431, 86), (431, 140), (552, 143), (552, 94), (584, 94), (584, 112), (593, 107), (648, 146), (806, 149), (908, 322), (900, 330), (843, 330), (843, 542), (700, 551), (664, 553), (510, 553), (470, 546), (330, 542), (240, 546), (160, 536), (160, 320)],
    b=[(118, 352), (140, 330), (140, 304), (152, 296), (211, 292), (212, 279), (226, 279), (229, 296), (246, 298), (247, 243), (211, 234), (277, 107), (284, 107), (284, 80), (300, 68), (318, 80), (321, 109), (668, 131), (668, 118), (682, 109), (698, 118), (699, 139), (716, 147), (808, 237), (800, 244), (769, 248), (769, 326), (837, 326), (838, 311), (847, 309), (856, 322), (856, 347), (869, 361), (860, 369), (858, 463), (756, 492), (560, 494), (440, 484), (215, 482), (138, 464), (136, 367), (121, 357)],
    c=[(178, 314), (344, 126), (362, 124), (300, 200), (425, 73), (543, 117), (668, 109), (668, 62), (711, 62), (711, 105), (747, 100), (755, 94), (833, 345), (824, 352), (796, 340), (796, 432), (640, 490), (582, 496), (446, 494), (318, 492), (236, 486), (222, 474), (226, 326), (196, 324)],
    d=[(154, 232), (238, 214), (349, 110), (416, 100), (416, 66), (456, 66), (456, 100), (606, 83), (686, 130), (753, 262), (742, 267), (713, 258), (713, 288), (782, 335), (778, 342), (750, 344), (752, 514), (640, 520), (530, 502), (408, 480), (300, 478), (262, 512), (178, 514), (178, 462), (212, 436), (212, 330), (208, 322), (212, 240), (158, 240)])
def mask(k, im):
    """Start from a rough outline drawn by eye, let the picture's own edges pull it into place."""
    h, w = im.shape; p = (np.array(P[k]) * K).astype(np.int32); m0 = np.zeros((h, w), np.uint8); cv2.fillPoly(m0, [p], 1)
    e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    m = np.full((h, w), cv2.GC_BGD, np.uint8); m[cv2.dilate(m0, e(9)) > 0] = cv2.GC_PR_BGD; m[m0 > 0] = cv2.GC_PR_FGD; m[cv2.erode(m0, e(15)) > 0] = cv2.GC_FGD
    c = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR); cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 2, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8); f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_CLOSE, e(9)), cv2.MORPH_OPEN, e(7))
    n, l, st, _ = cv2.connectedComponentsWithStats(f); return cv2.GaussianBlur((l == 1 + np.argmax(st[1:, 4])).astype(np.float32), (0, 0), 1)
def ink(im, lo=.20, hi=.80, g=1.12):
    d = np.clip((hi - im) / (hi - lo), 0, 1) ** g                                   # how much ink
    return STOCK * (1 - d[..., None]) + INK * d[..., None], d
def spot(rgb, d, poly, c, dx=5, dy=4, a=.92):
    """A flat colour printed under the black, a touch out of register, the way cheap presses do."""
    h, w = d.shape; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [((np.array(poly) * K) + (dx, dy)).astype(np.int32)], 255, cv2.LINE_AA)
    n = np.clip(cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1) * .5 + .93, .7, 1)
    m = (m / 255. * a * n)[..., None]; return rgb * (1 - m) + rgb * (np.array(SPOT[c], np.float32) / 255) * 1.03 * m
def crop(o):
    y, x = np.where(o[..., 3] > 8); return o[max(0, y.min() - 2):y.max() + 3, max(0, x.min() - 2):x.max() + 3]
ROOF = dict(a=([(103, 312), (178, 138), (806, 149), (905, 320), (592, 110), (276, 318)], 'blue'), b=([(212, 232), (280, 106), (716, 146), (806, 238), (380, 210), (290, 118)], 'red'),
            c=([(178, 314), (344, 126), (543, 117), (755, 94), (660, 312), (390, 258)], 'yel'), d=([(154, 232), (349, 110), (606, 83), (560, 200), (300, 226)], 'blue'))
T = []
for k in 'abcd':
    im = page(k); al = mask(k, im); rgb, d = ink(im); rgb = spot(rgb, d, *ROOF[k])
    o = crop(PP.cut(np.clip(rgb, 0, 1), al, 11, 2.4, 3)); save('h_' + k, o); T.append(o)
if __name__ == '__main__':
    S = []
    for o in T:
        s = 640 / o.shape[1]; q = cv2.resize(o, (640, int(o.shape[0] * s)), interpolation=cv2.INTER_AREA).astype(np.float32); l = q[..., 3:] / 255; b = np.full((520, 660, 3), (120, 170, 150), np.float32); h = min(520, q.shape[0]); b[:h, 10:650] = q[:h, :, :3] * l[:h] + b[:h, 10:650] * (1 - l[:h]); S.append(b[..., ::-1])
    cv2.imwrite(os.path.join(A, '..', 'work', 'h.jpg'), np.vstack([np.hstack(S[:2]), np.hstack(S[2:])]).astype(np.uint8), [1, 90])
