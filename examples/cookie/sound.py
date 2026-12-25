from soundkit import *
END = 17.4
s = Mix(END, 'edited/edited.mp4')
# Earth is sort of like baking
s.thud(.06, -4, 90, .3); s.letters(0, 5); s.paper(.22, -8); s.write(.26, .34, -15); s.letters(.64, 6, .03, -19); s.thud(.70, -13, 110, .2)
s.whip(1.62, -9, .3)
for t in (1.72, 2.28, 2.68, 3.02):
    s.thud(t + .15, -4, 120, .22); s.paper(t + .15, -10); s.write(t + .32, .2, -17)
s.letters(3.18, 11, .02, -14)
s.whip(4.72, -6, 1.0, .82, low=180, high=5200); s.whip(5.03, -12, .3)
# the oven
s.paper(5.34, -9); s.thud(5.66, -1, 88, .30); s.letters(5.56, 4); s.ticks(5.80, 6.50, 15, -11); s.ding(6.60, -9)
s.thud(7.02, -11, 120, .2); s.swell(7.36, .5, -14); s.whip(7.46, -7, .5, .6); s.thud(7.64, 0, 92, .42); s.crumble(7.66, .3, -12)
s.write(8.26, .28, -12); s.letters(8.54, 14, .03, -15); s.letters(8.98, 6); s.thud(9.02, -5, 100, .3)
# or banana bread
s.whip(9.67, -7, .34); s.letters(10.40, 6); s.letters(10.60, 5); s.write(10.46, .5, -11); s.write(10.95, .4, -14)
# but you don't know
s.whip(11.44, -7, .34); s.paper(11.62, -10)
for t in (12.24, 12.52, 12.86, 13.40):
    s.pop(t + .02, -8); s.thud(t + .02, -9, 130, .16)
# the same is true with the Earth
s.whip(14.20, -7, .34); s.whip(15.24, -9, 1.0, .84, low=180, high=5200); s.thud(15.31, 0, 90, .42); s.letters(15.24, 5)
s.write(15.80, .44, -11); s.crunch(16.02, 2); s.thud(16.40, -1, 100, .34)
# music: cheerful, then puzzled, then cheerful again
s.bright(0, 9.58, 'G'); s.sparse(11.46, 14.1, 'E'); s.bright(14.22, 16.2, 'G'); s.button(16.40, 'G')
s.silence(9.62, 11.44)
s.save()
