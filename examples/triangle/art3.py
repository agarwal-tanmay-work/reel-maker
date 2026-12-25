"""Props, part 3: the Sunday property page. Every advertisement is made up."""
import os, sys, json
sys.path.insert(0, os.path.expanduser('~/.claude/skills/reel/motion'))
import cv2, numpy as np, skia
from fx import Face, G, P, lin
import paper as PP
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, 'art')
HD, HW, TX, TB, SE = Face('Archivo.ttf', wdth=62, wght=900), Face('Archivo.ttf', wdth=100, wght=900), Face('Archivo.ttf', wdth=84, wght=470), Face('Archivo.ttf', wdth=84, wght=760), Face('Playfair-I.ttf')
W, H = 2200, 3300; CW, GUT, X0, Y0 = 395, 26, 60, 330
sf = skia.Surface(W, H); g = G(sf.getCanvas()); INK, WHITE = '#000000', '#FFFFFF'; g.fill(WHITE)
AD = {k: (h, b) for k, h, b in [
 ('perfect', 'PERFECT DEAL', '3 BHK corner flat, park facing, two balconies. Great, cheap AND immediate possession. Come and see it before it wakes up.'),
 ('sea', 'SEA VIEW', '2 BHK, 14th floor. Sea visible from kitchen window (stand on stool, lean left). Serious buyers only.'),
 ('metro', 'NEAR METRO', '1 BHK, walking distance from metro station. Station expected shortly. Brisk walkers preferred.'),
 ('ready', 'READY TO MOVE', 'Spacious 2 BHK, ready to move. Lift, water and walls to follow.'),
 ('abroad', 'OWNER GOING ABROAD', 'Urgent sale. Owner has been going abroad since March. Price slightly negotiable, owner is not.'),
 ('plot', 'PLOT FOR SALE', '200 sq yd, clear title, 40 ft road (coming). Fruit trees. One goat included.'),
 ('furn', 'FULLY FURNISHED', '1 RK with chair.'), ('brok', 'NO BROKERAGE*', '*Brokerage extra.'),
 ('lux', 'LUXURY LIVING', '4 BHK penthouse, Italian marble, infinity pool (seasonal). Price on request. Please sit down before requesting.'),
 ('vaastu', 'VAASTU PERFECT', 'East facing, north facing, also slightly west facing. Ring after 7 pm.'),
 ('herit', 'HERITAGE BUNGALOW', 'Built to last, and it has. Original doors, original windows, original leaks.'),
 ('park', 'PARKING INCLUDED', '2 BHK with covered parking for one scooter or two ambitious cycles.'),
 ('quiet', 'QUIET LANE', 'Peaceful locality. Wedding hall next door is closed on Tuesdays.'),
 ('inv', "INVESTORS' CHOICE", 'Price doubles every year, says the person selling it.'),
 ('grd', 'GROUND FLOOR', 'Garden access. Garden belongs to neighbour. Neighbour is nice.'),
 ('shop', 'SHOP FOR SALE', '120 sq ft on main road. Heavy footfall, mostly at the bus stop.'),
 ('let', 'TO LET', 'Family, bachelors, pets, everyone welcome. Nobody has come yet.'),
 ('want', 'WANTED', '2 BHK. Great, cheap, quick. Will settle for any two.'),
 ('farm', 'FARMHOUSE', '1 acre, mango trees, swimming pool in monsoon.'),
 ('off', 'OFFICE SPACE', '900 sq ft, plug and play. Plug missing.'),
 ('stu', 'STUDIO FLAT', 'Bed, kitchen and bath all within reach. Ideal for one thin person.'),
 ('lake', 'LAKE VIEW', 'Available July to September.'), ('corner', 'CORNER PLOT', 'All four corners included.'),
 ('top', 'TOP FLOOR', 'Terrace rights. Pigeon rights under discussion.'), ('urg', 'URGENT', 'Selling because of reasons. Call.'),
 ('gym', 'WITH GYM', 'Society gym, one dumb-bell, sharing basis.'), ('view', 'OPEN VIEW', 'Nothing in front. Tower coming in front.'),
 ('new', 'NEW LAUNCH', 'Bookings open. Ground also open, please watch your step.')]}
COL = [[('abroad', 'n'), ('ready', 'r'), ('plot', 'b'), ('vaastu', 'n'), ('herit', 'pd'), ('quiet', 'n'), ('brok', 'r'), ('let', 'b'), ('grd', 'n'), ('stu', 'n'), ('corner', 'r'), ('gym', 'n'), ('view', 'b')],
       [('lux', 'pb'), ('furn', 'n'), ('sea', 'b'), ('inv', 'r'), ('shop', 'n'), ('off', 'n'), ('farm', 'pc'), ('top', 'n'), ('park', 'b'), ('urg', 'r'), ('lake', 'n'), ('new', 'n')],
       [('quiet', 'n'), ('want', 'b'), ('park', 'r'), ('grd', 'n'), ('vaastu', 'n'), ('corner', 'n'), ('perfect', 'X'), ('new', 'n'), ('view', 'r'), ('plot', 'n'), ('gym', 'n'), ('urg', 'b')],
       [('new', 'r'), ('shop', 'b'), ('stu', 'n'), ('farm', 'n'), ('metro', 'b'), ('off', 'r'), ('herit', 'n'), ('let', 'n'), ('lux', 'pa'), ('abroad', 'n'), ('furn', 'b'), ('top', 'n')],
       [('gym', 'b'), ('lake', 'r'), ('view', 'n'), ('inv', 'n'), ('abroad', 'b'), ('plot', 'pd'), ('brok', 'n'), ('corner', 'n'), ('shop', 'r'), ('ready', 'n'), ('want', 'n'), ('park', 'b')]]
box = {}; r = np.random.default_rng(8)
def wrap(face, z, txt, w):
    o, cur = [], ''
    for q in txt.split(' '):
        if cur and face.run(cur + ' ' + q, z).w > w: o.append(cur); cur = q
        else: cur = (cur + ' ' + q).strip()
    return o + [cur]
def ad(key, kind, x, y):
    h, b = AD[key]; pad = 16 if kind in 'bX' else 0; w = CW - 2 * pad; top = y; y += pad
    if kind[0] == 'p':
        im = cv2.imread(os.path.join(A, f'house_{kind[1]}.jpg'), 0); q = im[int(.055 * im.shape[0]):int(.9 * im.shape[0]), int(.045 * im.shape[1]):int(.955 * im.shape[1])]; ph = int(CW * q.shape[0] / q.shape[1])
        q = cv2.resize(q, (CW, ph), interpolation=cv2.INTER_AREA); q = np.clip((q.astype(np.float32) - 40) * 1.35, 0, 255).astype(np.uint8)
        g.c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([q, q, q, np.full_like(q, 255)])), colorType=skia.kRGBA_8888_ColorType), x, y); g.box(x, y, x + CW, y + ph, INK, w=3); y += ph + 12
    z = {'X': 112, 'r': 50}.get(kind, 46 + 8 * (r.random() > .5)); f = HD
    h = h.replace(' ', '  '); run = f.run(h, z)
    if run.w > w - (20 if kind == 'r' else 0): run = f.fit(h, w - (20 if kind == 'r' else 0))
    ch = run.cap
    if kind == 'r': g.box(x, y, x + CW, y + ch + 26, INK); g.text(run, x + 12, y + 13 + ch, WHITE, align='l'); y += ch + 26
    else: g.text(run, x + pad, y + ch + 4, INK, align='l'); y += ch + 8
    zb = 38 if kind == 'X' else 28; lead = zb * 1.2; y += 6
    for ln in wrap(TX, zb, b, w): y += lead; g.text(TX.run(ln, zb), x + pad, y - 6, INK, align='l')
    y += lead; g.text(TB.run('Ph. 98xxx xxx' + str(r.integers(10, 99)), zb * .92), x + pad, y - 6, INK, align='l'); y += 4 + pad
    if kind in 'bX': g.box(x + 2, top + 2, x + CW - 2, y, INK, w=4 if kind == 'b' else 8)
    if kind == 'X': g.box(x + 13, top + 13, x + CW - 13, y - 11, INK, w=2)
    box.setdefault(key, (x, top, x + CW, y)); return y
g.text(SE.fit('The Sunday Property Page', 1560), W / 2, 196, INK); g.line(X0, 236, W - X0, 236, INK, 7); g.line(X0, 292, W - X0, 292, INK, 3)
g.text(TB.run('CLASSIFIEDS', 32), X0, 276, INK, align='l'); g.text(TB.run('GREAT  ·  CHEAP  ·  QUICK', 32), W / 2, 276, INK); g.text(TB.run('PAGE 3', 32), W - X0, 276, INK, align='r')
for i, c in enumerate(COL):
    x, y, k = X0 + i * (CW + GUT), Y0, 0
    if i: g.line(x - GUT / 2, Y0 - 20, x - GUT / 2, H - 60, INK, 2)
    while y < H - 330:
        key, kind = c[k % len(c)]; kind = kind if k < len(c) or kind != 'X' else 'n'
        y = ad(key, kind, x, y) + 20; g.line(x + 90, y - 10, x + CW - 90, y - 10, INK, 2) if kind == 'n' else None; k += 1
a = 255 - sf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), .7) / 255
n = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.3); a = np.clip(a * (.90 + .22 * n), 0, .93)
bg = PP.stock(W, H, '#E9E1D0', 1.1, .7, 21); ghost = cv2.GaussianBlur(a[:, ::-1], (0, 0), 2.4)[..., None] * .075; bg = bg * (1 - ghost)
o = bg * (1 - a[..., None]) + np.array([27, 24, 21], np.float32) / 255 * a[..., None]
cv2.imencode('.jpg', (np.clip(o, 0, 1) * 255).astype(np.uint8)[..., ::-1], [1, 93])[1].tofile(os.path.join(A, 'page.jpg')); json.dump({k: [int(q) for q in v] for k, v in box.items()}, open(os.path.join(A, 'page.json'), 'w'))
cv2.imwrite(os.path.join(HERE, 'work', 'page.jpg'), cv2.resize((np.clip(o, 0, 1) * 255).astype(np.uint8)[..., ::-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 86]); print({k: box[k] for k in ('perfect', 'sea', 'metro', 'ready', 'want')})
