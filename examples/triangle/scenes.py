"""You can't have all three. Look: the Sunday property page."""
from base import *
import s_a as A, s_b as B, s_c as C, s_d as D

CUTS = [(4.0, A.hook), (5.72, A.named), (7.78, A.pair1), (8.76, A.calendar), (10.88, B.classifieds), (12.20, B.haggle), (12.38, lambda g, t: whip(g, t, 12.20, 12.38, B.haggle, B.street, -1, 0)), (16.22, B.street), (18.56, B.front), (21.06, B.pair2),
        (23.30, C.far), (24.24, C.wall), (25.78, C.factors), (27.44, C.record), (29.72, C.papers), (33.42, C.pair3), (36.80, C.bill), (37.06, lambda g, t: pulled(g, t, 36.80, 37.06, C.bill, C.again)), (39.68, C.again), (41.44, D.recap), (43.40, D.quiet), (47.37, D.stage), (99, D.last)]


def reel(g, t):
    c = shot(t)
    next(f for e, f in CUTS if c < e)(g, t)


def finish(t):
    return dict(ca=hits(t, (1.04, 6), (3.48, 14), (4.18, 5), (4.74, 5), (5.28, 5), (18.14, 12), (19.94, 9), (20.44, 9), (23.78, 7), (26.0, 6), (31.36, 13), (33.34, 6), (39.16, 6), (44.42, 18), (46.62, 9)), flash=max(flash(t, 4.0, .35, .10), flash(t, 44.42, .45, .12)), vig=.16, grain=.055)


# ---- the cover: run.py FOLDER cover 5.2   (counting "two" on his fingers)
CV = HD.fit(W2('PICK TWO.'), 960)


def cover(g, t):
    news(g, 0)
    g.text(CV, W / 2, 292 + CV.cap, INK)
    cam = Cam(W / 2, 900, 114, about=MID)
    with shadowed(g): set3(g, cam, ('great', 'cheap', 'quick'))
    SP.sticker(g, t, 520, 1950, .67, 0, border=14)
