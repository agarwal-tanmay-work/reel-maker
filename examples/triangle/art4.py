"""Props, part 4: beams, crane hook, price tags, pen, milestones, barricade tape."""
from press import *
def dots(g, w, h, c, a, up=True):                                                # a halftone shade creeping in from one long edge
    for j in range(0, 9):
        y = h - 9 - j * 13 if up else 9 + j * 13; rr = 6.2 * (1 - j / 9) ** .8
        for i in range(int(w / 13) + 2): g.dot(i * 13 + (6.5 if j % 2 else 0), y, rr, c, a)
def beam(n, word, c, ink, dark):
    for kind in ('plain', 'label'):
        s, g = surf(1560, 260, c); dots(g, 1560, 260, dark, .55)
        for x in (52, 1508):
            for y in (58, 202): g.dot(x, y, 17, dark, .9); g.dot(x - 3, y - 4, 13, c); g.line(x - 9, y + 3, x + 7, y - 7, dark, 4)
        if kind == 'label':
            q = HW.run(word, 214); q = q if q.w < 1330 else HW.fit(word, 1330); g.text(q, 780 + 5, 130 + q.cap / 2 + 4, dark, .55); g.text(q, 780, 130 + q.cap / 2, ink)
        g.box(0, 0, 1560, 6, dark, .55); g.box(0, 254, 1560, 260, dark, .8); r, a = arr(s); save(f'beam_{n}_{kind}', inky(r, 3), a)
    s, g = surf(260, 260, c); g.box(3, 3, 257, 257, dark, .8, w=7); g.box(46, 46, 214, 214, dark, .55); r, a = arr(s); save(f'beam_{n}_end', inky(r, 4), a)
beam('great', 'GREAT', BLUE, CREAM, '#0E2160'); beam('cheap', 'CHEAP', RED, CREAM, '#7E1A0B'); beam('quick', 'QUICK', YEL, INK, '#8A5C08')
# crane hook
s, g = surf(360, 620); g.line(180, 0, 180, 80, INK, 16); g.box(70, 66, 290, 262, YEL, rr=26); 
with g.clip(box=(70, 66, 290, 262), r=26):
    for i in range(-3, 7): p = skia.Path(); p.addPoly([skia.Point(70 + i * 62, 262), skia.Point(100 + i * 62, 262), skia.Point(180 + i * 62, 66), skia.Point(150 + i * 62, 66)], True); g.path(p, INK)
g.box(70, 66, 290, 262, INK, w=9, rr=26); g.dot(180, 164, 34, CREAM); g.dot(180, 164, 34, INK, w=9); g.dot(180, 164, 10, INK); g.box(158, 262, 202, 330, INK)
p = skia.Path(); p.moveTo(180, 322); p.cubicTo(180, 380, 262, 392, 262, 468); p.cubicTo(262, 548, 200, 590, 146, 574); p.cubicTo(96, 560, 78, 512, 92, 470); g.path(p, INK, w=44); r, a = arr(s); r = np.where(a[..., None] > 0, r, .1); save('hook', *[inky(r, 5, .7), a])
# tags on string
def tag(n, w, h, c, lines, ink, tilt=0, back=None):
    s, g = surf(w, h); p = skia.Path(); q = h * .26; p.addPoly([skia.Point(q, 4), skia.Point(w - 6, 4), skia.Point(w - 6, h - 4), skia.Point(q, h - 4), skia.Point(5, h * .72), skia.Point(5, h * .28)], True); g.path(p, c); g.path(p, ink, .35, w=5)
    g.dot(h * .23, h / 2, h * .085, '#000000', blend='cut'); g.dot(h * .23, h / 2, h * .115, ink, .75, w=h * .035)
    cx = (q + w) / 2 + h * .06; f = HD.run(W2(lines), h * .78); f = f if f.w < w - q - h * .44 else HD.fit(W2(lines), w - q - h * .44); g.text(f, cx, h / 2 + f.cap / 2 if '₹' not in lines else h / 2 + f.cap * .47, ink)
    r, a = arr(s); save(n, on_paper(inky(np.where(a[..., None] > 0, r, 1), 6, .7), a, 7), cv2.GaussianBlur(a, (0, 0), .6))
tag('tag_cheap', 820, 340, '#E5C68A', 'CHEAP!', RED); tag('tag_dear', 820, 340, '#E5C68A', '₹₹₹₹₹', RED)
tag('tag_2', 330, 176, CREAM, '₹₹', INK); tag('tag_2b', 330, 176, CREAM, '₹₹', INK); tag('tag_5', 430, 176, CREAM, '₹₹₹₹', RED)
# the pen every Indian school bag had: white barrel, coloured cap
for n, c, d in (('pen_red', RED, '#8E1F10'), ('pen_blue', BLUE, '#10245F')):
    s, g = surf(1000, 96); g.fill(shader=None, c='#00000000')
    def bar(x0, x1, y0, y1, c0, c1): 
        g.c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(shader=lin(0, y0, 0, y1, [(0, c0, 1), (.28, '#FFFFFF', 1), (.62, c0, 1), (1, c1, 1)])))
    bar(150, 800, 20, 76, '#F1EEE6', '#A9A498'); p = skia.Path(); p.addPoly([skia.Point(152, 20), skia.Point(152, 76), skia.Point(48, 56), skia.Point(48, 40)], True); g.path(p, c); p = skia.Path(); p.addPoly([skia.Point(50, 41), skia.Point(50, 55), skia.Point(6, 50), skia.Point(6, 46)], True); g.path(p, '#B9A46A')
    g.c.drawRect(skia.Rect.MakeLTRB(800, 14, 990, 82), P(shader=lin(0, 14, 0, 82, [(0, c, 1), (.25, '#FFFFFF', 1), (.5, c, 1), (1, d, 1)]))); g.text(TB.run('fine carbure', 24), 480, 57, c, .8); r, a = arr(s); save(n, r, a)
# milestones
for i, km in enumerate((5, 25, 60)):
    s, g = surf(420, 560); p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(20, 14, 400, 900), 170, 170))
    with g.clip(p): g.fill(CREAM); g.box(0, 0, 420, 232, YEL); g.box(0, 228, 420, 238, INK, .8)
    g.path(p, INK, w=9); q = HD.run('CITY', 120); g.text(q, 210, 196, INK); q = HD.run(f'{km}', 230); g.text(q, 210, 440, INK); g.text(TB.run('km', 62), 210, 520, INK); r, a = arr(s); save(f'mile_{i}', on_paper(inky(np.where(a[..., None] > 0, r, 1), 9 + i), a, 3), a)
# barricade tape, long enough to cross the frame twice
s, g = surf(3000, 132, CREAM)
for i in range(-1, 26): p = skia.Path(); p.addPoly([skia.Point(i * 124, 132), skia.Point(i * 124 + 62, 132), skia.Point(i * 124 + 132, 0), skia.Point(i * 124 + 70, 0)], True); g.path(p, RED)
q = HD.run(W2('BE CAREFUL'), 92)
for i in range(5): x = 330 + i * 600; g.box(x - q.w / 2 - 26, 10, x + q.w / 2 + 26, 122, CREAM); g.text(q, x, 66 + q.cap / 2, RED)
r, a = arr(s); sh = np.linspace(1.03, .84, 132)[:, None, None]; save('tape', inky(r * sh, 12, .6), a)
show(['beam_great_label', 'beam_cheap_label', 'beam_quick_label', 'beam_quick_plain', 'beam_great_end', 'hook', 'tag_cheap', 'tag_dear', 'tag_2', 'tag_5', 'pen_red', 'mile_0', 'mile_2', 'tape'], 'props1.jpg', h=300)
