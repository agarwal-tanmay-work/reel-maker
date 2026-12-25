"""Props, part 5: tear-off calendar, the builder's record, legal papers, brass meter, painted wall."""
from press import *
import json
MON = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
def sheet(n, w, h, draw, seed=1, c=CREAM, torn=''):
    s, g = surf(w, h, c); draw(g); r, _ = arr(s); r = on_paper(inky(r, seed, .7), np.ones((h, w)), seed); e = PP.edge(w, h, 1.2, seed, torn, 12)
    d = cv2.distanceTransform((e > .5).astype(np.uint8), cv2.DIST_L2, 3); save(n, r * (1 - .10 * np.exp(-d / 3))[..., None], e)
def month(i):
    def d(g):
        g.box(0, 0, 780, 74, RED if i % 2 else BLUE); q = HD.fit(MON[i], 640) if MON[i] != 'JUL' else HD.fit(MON[i], 560); z = min(1, 380 / q.cap); q = HD.run(MON[i], q.size * z); g.text(q, 390, 520, INK)
        for k in range(1, 31): c, r = (k + i * 3 - 1) % 7, (k + i * 3 - 1) // 7 - (i * 3) // 7; g.text(TB.run(str(k), 40), 84 + c * 102, 620 + r * 62, RED if c == 0 else INK)
    return d
for i in range(12): sheet(f'cal_{i}', 780, 940, month(i), 20 + i)
def wait(g): g.box(0, 0, 780, 74, RED); q = HD.fit('WAIT', 690); g.text(q, 390, 610, RED); g.text(SE.run('(holiday)', 92), 390, 790, INK)
sheet('cal_wait', 780, 940, wait, 40)
s, g = surf(840, 96, '#3A2417'); [g.dot(60 + i * 80, 50, 13, '#0E0906') or g.dot(60 + i * 80, 46, 8, '#C9A74B') for i in range(10)]; r, a = arr(s); save('cal_bar', inky(r, 3), a)
# ---- the record: THE BUILDER, "Track Record"
def tower(g, x, y, k, c):                                                        # half a building and a crane, as it has been since 2014
    for f in range(9):
        if f < 7 or f == 7: g.box(x, y - f * 62 * k, x + (300 if f < 6 else 170) * k, y - f * 62 * k + 9 * k, c)
        if f < 7: [g.box(x + q * 72 * k, y - (f + 1) * 62 * k, x + q * 72 * k + 11 * k, y - f * 62 * k, c) for q in range(5 if f < 5 else 3)]
    for q in range(6): g.line(x + 20 * q * k + 6, y - 434 * k, x + 20 * q * k + 6, y - (470 + 14 * (q % 3)) * k, c, 3 * k)
    cx = x + 400 * k; g.line(cx, y, cx, y - 720 * k, c, 15 * k); [g.line(cx - 12 * k, y - j * 40 * k, cx + 12 * k, y - (j + 1) * 40 * k, c, 4 * k) for j in range(18)]; g.line(cx + 130 * k, y - 668 * k, cx - 400 * k, y - 668 * k, c, 10 * k); g.line(cx, y - 740 * k, cx - 330 * k, y - 668 * k, c, 4 * k); g.line(cx, y - 740 * k, cx + 120 * k, y - 668 * k, c, 4 * k); g.box(cx + 74 * k, y - 662 * k, cx + 130 * k, y - 610 * k, c); g.line(cx - 250 * k, y - 668 * k, cx - 250 * k, y - 560 * k, c, 3 * k); g.line(cx - 262 * k, y - 556 * k, cx - 238 * k, y - 556 * k, c, 10 * k)
def sleeve(g):
    g.box(0, 0, 1000, 1000, YEL); g.dot(700, 668, 236, RED); tower(g, 356, 986, .80, INK); q = HD.fit(W2('THE BUILDER'), 900); g.text(q, 50, 60 + q.cap, INK, align='l'); q2 = SE.run('Track Record', 128); g.text(q2, 50, 60 + q.cap + 124, CREAM, align='l'); g.text(q2, 50, 60 + q.cap + 124, INK, .0, align='l')
    for i, l in enumerate(('GREATEST', 'DELAYS', 'VOL. 1')): g.text(HD.run(l, 74), 50, 800 + i * 74, INK, align='l')
sheet('sleeve', 1000, 1000, sleeve, 50, YEL)
s, g = surf(960, 960); g.dot(480, 480, 476, '#15120F'); rr = np.random.default_rng(5)
for q in range(236, 470, 5): g.dot(480, 480, q, '#2C2723' if q % 3 else '#38322C', w=1.6)
for q in (300, 366, 426): g.dot(480, 480, q, '#070605', w=8)
g.dot(480, 480, 228, RED); g.dot(480, 480, 218, CREAM, .9, w=3); q = HD.run(W2('TRACK RECORD'), 58); g.text(q, 480, 372, CREAM); g.text(SE.run('side A', 44), 480, 424, CREAM)
for i, l in enumerate(('1. Ready by March', '2. Ready by June', '3. Ready soon, sir')): g.text(TB.run(l, 38), 480, 552 + i * 44, CREAM)
g.dot(480, 480, 13, '#E9E1D0'); r, a = arr(s); save('disc', r, a)
# ---- papers
LEGAL = 'WHEREAS the Seller says the property is wonderful, and WHEREAS the Buyer has heard this before, both parties agree to read every page of this document, including this one. The Seller confirms that the land is his, that the plan is approved and that the approval is not a photocopy of somebody else’s. The Buyer confirms that he has asked twice. Water, power, parking and the sun shall be delivered in working order. Delays shall be explained in writing and not over tea. '
def para(g, x, y, w, n, z=25):
    L, cur, k = [], '', 0; q = (LEGAL * 4).split(' ')
    while len(L) < n:
        if TX.run((cur + ' ' + q[k]).strip(), z).w > w: L.append(cur); cur = ''
        else: cur = (cur + ' ' + q[k]).strip(); k += 1
    for i, l in enumerate(L): g.text(TX.run(l, z), x, y + i * z * 1.42, INK, .82, align='l')
def paper(title, body):
    def d(g): g.box(38, 38, 802, 1062, INK, .7, w=3); q = HD.run(W2(title), 92); q = q if q.w < 680 else HD.fit(W2(title), 680); g.text(q, 420, 160, INK); g.line(110, 196, 730, 196, INK, 3); body(g)
    return d
def plan(g):
    b = lambda *q: g.box(*q, INK, w=9); b(120, 270, 720, 900); g.line(420, 270, 420, 620, INK, 9); g.line(120, 560, 560, 560, INK, 9); g.line(560, 560, 560, 900, INK, 9); g.line(420, 430, 720, 430, INK, 9)
    for t, x, y in (('BED', 270, 430), ('BED', 570, 360), ('HALL', 330, 740), ('KITCHEN', 572, 505), ('BATH', 640, 740)): g.text(TB.run(t, 34), x, y, INK)
    for x, y, w, h in ((300, 552, 70, 20), (412, 330, 20, 70), (552, 640, 20, 70)): g.box(x, y, x + w, y + h, CREAM)
    g.line(120, 950, 720, 950, INK, 3); [g.line(x, 936, x, 964, INK, 3) for x in (120, 420, 720)]; g.text(TX.run('not to scale of price', 30), 420, 1004, INK)
def agree(g): para(g, 96, 262, 650, 13); g.line(110, 930, 560, 930, INK, 4); g.text(TB.run('Buyer signs here', 30), 110, 974, INK, align='l'); g.text(HD.run('X', 62), 82, 926, RED)
sheet('doc_title', 840, 1100, paper('TITLE DEED', lambda g: para(g, 96, 262, 650, 21)), 60); sheet('doc_plan', 840, 1100, paper('APPROVED PLAN', plan), 61); sheet('doc_agree', 840, 1100, paper('SALE AGREEMENT', agree), 62)
# ---- meter: one strip of rolling numbers, and the brass case
s, g = surf(110, 11 * 150, '#F3EAD3')
for i in range(11): q = HM.run(str(i % 10), 132); g.text(q, 55, i * 150 + 75 + q.cap / 2, INK)
r, a = arr(s); save('digits', inky(r, 7, .6), a)
s, g = surf(1010, 330); g.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(4, 4, 1006, 326), 40, 40), P(shader=lin(0, 0, 0, 330, [(0, '#F0D48A', 1), (.16, '#C99B3C', 1), (.55, '#A87A26', 1), (.86, '#C99B3C', 1), (1, '#7C5614', 1)]))); g.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(16, 16, 994, 314), 32, 32), P('#5A3D0C', .8, w=5))
for x, y in ((46, 46), (964, 46), (46, 284), (964, 284)): g.dot(x, y, 15, '#6B4A12'); g.dot(x - 2, y - 3, 11, '#E3BC62'); g.line(x - 8, y + 4, x + 6, y - 8, '#6B4A12', 4)
g.text(HM.run('₹', 150), 100, 165 + 50, '#3A2606'); g.box(160, 78, 952, 252, '#000000', blend='cut', rr=12); r, a = arr(s); save('meter', inky(r, 8, .5), a)
# ---- painted wall, and where its bricks are
BW, BH = 1080, 760; bh, bw = 95, 216; s, g = surf(BW, BH, '#6E6256'); rb, B = np.random.default_rng(4), []
for j in range(8):
    for i in range(-1, 6):
        x = i * bw + (bw // 2 if j % 2 else 0); c = rb.choice(['#A8452F', '#B4513A', '#9A3D2A', '#BC5C41']); g.box(x + 5, j * bh + 5, x + bw - 5, j * bh + bh - 5, c, rr=5); B.append((x + 5, j * bh + 5, bw - 10, bh - 10))
r, a = arr(s); r = inky(r, 9, 1.6); s, g = surf(BW, BH); g.box(0, 118, BW, 652, CREAM); q = HD.fit('QUALITY', 980); q = HD.run('QUALITY', q.size * min(1, 380 / q.cap) * .95, 14); g.text(q, 540, 385 + q.cap / 2, BLUE); p, pa = arr(s)
n = cv2.GaussianBlur(rb.normal(0, 1, (BH, BW)).astype(np.float32), (0, 0), 2.2); n /= n.std(); worn = cv2.GaussianBlur(rb.normal(0, 1, (BH, BW)).astype(np.float32), (0, 0), 14); worn /= worn.std(); pa = pa * np.clip(1.02 + .10 * n - .22 * np.clip(worn - .9, 0, 2), .25, 1); L = r.mean(2); L = np.clip(L / np.median(L), .72, 1.10)[..., None]; r = r * (1 - pa[..., None] * .95) + p * L * pa[..., None] * .95
save('wall', r, a); json.dump(B, open(os.path.join(A, 'wall.json'), 'w'))
show(['cal_2', 'cal_wait', 'cal_bar', 'sleeve', 'disc', 'doc_title', 'doc_plan', 'doc_agree', 'meter', 'wall'], 'props2.jpg', h=520)
