from soundkit import *
END = 49.7
s = Mix(END, 'edited/edited.mp4')
F = s.F.cue
# --- never earn money
s.paper(.05, -5); s.whip(.22, -5, .42, .55); s.letters(.26, 5, .03, -12); s.thud(.44, -7, 96, .3); s.slip(.77, -7); s.thud(1.05, -3, 84, .4); s.letters(1.03, 5, .012, -16)
s.letters(1.84, 5, .05, -17); s.whip(2.08, -15, .5, .7)
s.whip(2.52, -9, .55, .8); s.clang(2.62, -10, 205); s.letters(2.54, 5, .02, -14)
s.whip(2.95, -9, .55, .8); s.clang(3.04, -10, 235, pan=.2); s.whip(3.40, -8, .7, .82, low=170); s.clang(3.48, -8, 150, .34); s.thud(3.48, -2, 78, .3)
# --- three names
s.paper(3.99, -19)
for t, g in ((4.23, -5), (4.74, 0), (5.28, 0)): s.thud(t, -6 + g, 124, .2); s.slip(t, -8 + g); s.clang(t, -19 + g, 300, .4)
s.clang(5.93, -20, 260, .4); s.whip(6.16, -15, .5, .5); s.paper(6.2, -8); s.thud(6.30, -10, 120, .18); s.clang(6.52, -17, 170); s.slip(7.10, -6); s.slip(7.24, -13)
for i in range(12): F('tear1', 7.79 + i * .033, -9 - (i % 3), .50 + .04 * (i % 4), .64 + .04 * (i % 4), r=1.25 + .05 * (i % 5), pan=(-.4, .4)[i % 2], fo=.03)
s.whip(8.02, -12, .5, .5); s.thud(8.20, -9, 130, .15); s.clock(8.30, -7); s.clock(8.55, -7)
# --- hunting
s.paper(8.78, -9); s.whip(9.06, -15, .2); s.whip(9.33, -13, .25); s.circle(9.36, .30, -4); s.whip(9.92, -10, .42)
for t in (8.80, 8.89, 9.08, 9.17): s.stroke(t, .09, -8)
for i in range(9): s.stroke(9.98 + .075 * i, .13, -13, pan=-.4 + .1 * i)
for i in (0, 1, 4, 6, 7): s.slip(10.09 + .075 * i, -12, pan=.3 * (-1) ** i)
s.pop(11.46, -7); s.pop(11.78, -5)
# --- the street
s.whip(12.29, -12, .3, .5); s.paper(12.36, -14)
for t, g in ((12.52, -8), (13.30, -8), (14.06, -5), (14.92, -12)): s.slip(t, g)
s.whip(13.22, -14, .28); s.whip(14.00, -14, .28); s.buzz(14.12, -19); s.circle(14.34, .26, -6); s.write(14.56, .16, -13); s.whip(14.92, -12, .4); s.circle(15.18, .52, -7); s.write(15.0, .8, -18)
# --- the false front
s.whip(16.16, -10, .32, .7); s.thud(16.23, -10, 104, .22); s.slip(16.92, -6); s.creak(17.58, 17.92, -9, 1.0); s.whip(18.06, -7, .5, .85, low=150); s.thud(18.14, 1, 74, .55); F('hf_impact-bass-2', 18.14, -13, 0, 1.4, fo=1.0); s.crumble(18.17, .45, -10); s.rocks(18.30, -10, 3)
# --- cheap and quick, on hooks
s.motor(18.56, 19.98, -20); s.clang(19.26, -10, 215); s.clang(19.94, -13, 185, .4); s.clang(20.10, -20, 420, .4)
for t, p in ((20.38, -.3), (20.52, .3), (20.66, -.2)): s.whip(t + .08, -10, .22, .5, p); F('tear1', t, -10, .55, .72, r=1.1, pan=p, fo=.03)
s.clang(20.54, -12, 165); s.crumble(20.46, .35, -13)
# --- far, falling, forgotten
s.whip(21.64, -8, .6, .5, .2); s.whip(22.16, -8, .55, .5, -.2); s.whip(22.56, -7, .6, .5); s.pop(22.97, -5); s.thud(22.97, -11, 170, .12); s.write(23.0, .18, -14); s.crickets(22.72, 23.34, -13)
s.paper(23.32, -11); s.crumble(23.70, .55, -5); s.rocks(23.76, -3, 3); s.rocks(23.94, -5, 3); s.thud(23.78, -6, 90, .3); s.thud(24.02, -9, 80, .25)
for i in range(5): s.write(24.28 + .22 * i, .18, -13, -.4 + .2 * i); s.stroke(24.40 + .22 * i, .13, -15)
# --- the record and the papers
s.whip(25.94, -13, .3); s.thud(26.0, -6, 130, .2); s.paper(26.0, -9); s.paper(26.52, -10, speed=.8); s.whip(26.96, -13, .35); s.crackle(26.88, 27.44, -15)
for t in (27.52, 27.74, 27.98): s.paper(t, -9); s.thud(t, -8, 140, .15)
s.whip(28.64, -13, .4); s.write(29.16, .42, -8)
# --- great and quick, and the price
s.whip(30.36, -9, .6, .82); s.clang(30.46, -7, 200); s.whip(31.33, -6, .24, .8, .3); s.clang(31.36, -4, 180, .9); s.thud(31.36, -4, 84, .3)
s.thud(32.76, -8, 118, .18); s.clang(32.76, -20, 360, .4); s.ticks(32.62, 33.32, 30, -16); s.ding(33.35, -7, 1568)
# --- the bill
for a, b in ((33.42, 33.60), (33.62, 33.74), (34.42, 34.53), (35.52, 35.63), (35.98, 36.09), (36.12, 36.94)): s.printer(a, b, -17)
s.pop(33.80, -8); s.write(33.68, .32, -16); s.write(34.42, .34, -16); s.write(34.86, .34, -16); s.thud(35.62, -4, 116, .22); s.slip(35.62, -7); s.ding(36.02, -16, 1318)
s.whip(36.93, -9, .32, .6); s.paper(36.90, -7); s.whip(37.54, -14, .22); s.slip(37.66, -7); s.thud(37.54, -8, 110, .22); s.thud(39.10, -6, 106, .24)
# --- what each pair costs
s.paper(39.70, -11)
for t, p in ((40.12, 0), (40.44, -.4), (40.70, .4)): s.stroke(t, .2, -9, p); s.write(t + .12, .28, -13, p)
# --- all three, and the walk around it
s.whip(43.62, -11, .5, .8, -.3); s.clang(43.72, -13, 205, .4); s.whip(43.93, -11, .5, .8, .3); s.clang(44.02, -13, 235, .4); s.whip(44.34, -9, .6, .84, low=160); s.clang(44.42, -9, 150, .36); s.thud(44.42, 0, 74, .4); s.ding(44.56, -24, 2093); s.ding(44.70, -25, 2637)
s.creak(45.12, 46.10, -8, 1.7, False); s.rumble(45.2, 46.5, -9, 34, 150); s.ticks(46.16, 46.46, 9, -19); s.write(46.24, .30, -15); s.thud(46.63, -1, 78, .5)
s.paper(47.40, -13); s.whip(48.28, -9, .45, .5); s.shutter(48.40, -5); s.thud(48.50, -12, 120, .15); s.whip(49.42, -9, .42, .5); s.paper(49.36, -10)
# --- music: it listens to the story. One key (D minor and its major) and one steady beat from the first note to the last.
BT = 60 / s.BPM; B = lambda t: .36 + round((t - .36) / BT) * BT
s.tense(B(.36), 2.1, 'D'); s.swell(3.44, .9, -15)
s.bright(B(4.02), 7.76, 'F'); s.silence(8.20, 8.74); s.rise(B(8.80), 10.86, 'D'); s.sparse(B(10.94), 12.26, 'D'); s.bright(B(12.30), 16.10, 'F'); s.sparse(B(16.22), 17.70, 'D'); s.silence(17.78, 18.50)
s.tense(B(18.58), 20.36, 'D'); s.tense(B(21.08), 22.66, 'D'); s.silence(22.74, 23.32); s.sparse(B(24.26), 25.76, 'D'); s.sparse(B(25.84), 27.42, 'D'); s.rise(B(27.48), 29.68, 'D')
s.tense(B(29.74), 32.58, 'D'); s.bright(B(33.44), 36.80, 'F'); s.sparse(B(37.0), 39.62, 'D'); s.rise(B(39.70), 41.42, 'D')
s._pad([('D', 2), ('A', 2), ('D', 3)], 41.44, 43.50, -23, .5, .5, 700, 4)
s.swell(44.40, .9, -14); s.open(44.42, 45.10, 'D'); s.silence(45.10, 46.60); s.button(46.64, 'D'); s.bright(B(47.40), 48.44, 'D'); s.button(48.50, 'D')
s.save()
