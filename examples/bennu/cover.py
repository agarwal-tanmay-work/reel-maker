from main import *
import os
S=Stage(1.0,lambda t:dict(vig=.16,grain=.05))
T1=LG.fit('BENNU',990); T2=AR.run('did not read the plan',74)
def cov(g,t):
    t=2.62; k=.70; hx,hy=540,Speaker.low(k)+6; g.fill('#07080B'); im=BEN.at(2.0); bw=1290
    g.c.drawImageRect(im.im,skia.Rect.MakeWH(im.w,im.h),skia.Rect.MakeXYWH(540-bw/2,470-bw*.472,bw,bw*.9446),SMOOTH,P(cf=tone(1.35,contrast=1.12),blend='screen'))
    SP.room_(g,t,k,hx,hy,blur=8,gain=.86,fade=(420,840)); g.text(T1,540,836,ORANGE); SP.her_(g,t,k,hx,hy)
    g.box(540-T2.w/2-44,1336,540+T2.w/2+44,1452,'#000000',.45,blur=18); q=skia.Path(); q.addPoly([skia.Point(540-T2.w/2-42,1332),skia.Point(540+T2.w/2+44,1326),skia.Point(540+T2.w/2+38,1444),skia.Point(540-T2.w/2-38,1448)],True); g.path(q,'#FAF9F3'); g.text(T2,540,1412,INK)
S.still(cov,2.62,'cover.jpg',n=2)
