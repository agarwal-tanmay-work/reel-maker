from s4 import *
TL=[Sprite(f'tile{i}',16) for i in range(4)]; NFT=LG.run('NFT',560,6); NFTx=TY.run('= steering by photo',50); NOT=HN.run('(not that kind of NFT)',88); REH=TY.run('REHEARSAL, 11 AUG 2020',46)
TP=[(300,640,-5,25.46),(778,610,4,25.58),(322,1068,3.5,25.70),(790,1086,-4,25.82)]
_pr=[((206,560),(690,1010)),((262,706),(742,1160)),((388,618),(868,1074)),((352,770),(834,1222)),((232,650),(716,1102))]
MT=[(Mark(ring(0,0,21,None,40*i,20,30),6,160+i,wob=.8),Mark(ring(0,0,21,None,70*i,20,30),6,170+i,wob=.8)) for i in range(5)]
def match(g,t):
    for i,(a,b) in enumerate(_pr):
        t0=26.04+i*.085; p=span(t,t0,t0+.12)
        if p<=0: continue
        with g.at(*a): MT[i][0].draw(g,p,t)
        with g.at(*b): MT[i][1].draw(g,span(t,t0+.10,t0+.22),t)
        q=span(t,t0+.06,t0+.20,inout); dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); u0,u1=22/L,lerp(22/L,1-22/L,q)
        if q>0: g.line(a[0]+dx*u0,a[1]+dy*u0,a[0]+dx*u1,a[1]+dy*u1,ORANGE,.95,w=5)
CAP6=Caption([(25.45,26.44,'And in our last rehearsal,',[25.48,25.60,25.68,25.78,25.98]),(26.44,27.54,'we saw NFT come in',[26.46,26.54,26.74,27.14,27.38])],size=62)
CAP7=Caption([(27.54,28.86,'within two meters',[27.56,27.84,28.16]),(28.86,29.56,'of the TAG site,',[28.88,29.00,29.10,29.34]),
 (29.56,30.62,'which is really impressive',[29.60,29.78,29.94,30.24]),(30.62,31.44,'when you consider that',[30.61,30.70,30.79,31.10]),(31.44,32.66,'our original design was to come',[31.30,31.50,31.84,32.20,32.40,32.52]),(32.66,33.90,'within 25 meters.',[32.68,32.86,33.40])],size=62)
def s5a(g,t):
    """The real photo catalogue it steers by."""
    d=t-25.4; k=1+.02*d; a,b,c=shake(t,26.76,20,9,15,5)
    with g.at(540+a,960+b,k,-.6+.5*d+c,ax=540,ay=960):
        g.c.drawImage(PAD.im,-300,-1180,SMOOTH,P())
        for i,(x,y,r,t0) in enumerate(TP):
            p=span(t,t0,t0+.20,out)
            if p>0: TL[i].draw(g,lerp(x+(900 if i%2 else -900),x,p),lerp(y+500,y,p),432,lerp(r+40*(1 if i%2 else -1),r,p),(1-p)*.9+.06)
        match(g,t)
        slip(g,REH,540,300,-1.6,span(t,25.92,26.14,out),seed=15)
        if t>26.62:
            q=span(t,26.64,26.78,inn); s=lerp(2.6,1,q)
            with g.at(540,1040,s,-3,ax=540,ay=1040):
                al=span(t,26.64,26.70)
                with g.layer(.5*al,blur=16): g.text(NFT,552,1052,'#000000')
                g.text(NFT,540,1040,ORANGE,al)
            slip(g,NFTx,548,1140,-3,span(t,26.84,27.02,out),seed=16); 
            hand(g,NOT,540,1386,-3,span(t,27.0,27.22,linear),INK,'c',t)
    CAP6.strip(g,t,1512)
SITE=Img('art/site.jpg'); R2=Mark(ring(0,0,218,None,-60,20),18,72,wob=2.0); RBIG=Mark(ring(0,0,RW,None,-60,20),19,73); TWO=LG.run('2 m',560,0); SITEN=TY.run('TAG site',46)
YOU=HN.run('you, for scale',70)
_fig=[Mark(q,8,120+i,wob=.9,taper=.8) for i,q in enumerate([ring(0,0,19,None,0,20,30),[(19,0),(96,3)],[(40,1),(66,-34)],[(40,1),(70,33)],[(96,3),(158,-22)],[(96,3),(160,24)]])]
_da=HN.run('*',10)
def s5b(g,t):
    """One long dive: the 25 m circle flies past, a 2 m one is left."""
    p=span(t,27.50,28.02,bezier(.5,.02,.15,1)); a,b,c=shake(t,27.88,20,9,15,8); hold=1+.035*max(0,t-28.0); g.fill('#0A0A0B'); L=math.exp(math.log(17)*p)
    with g.at(540+a,1010+b,1,c+lerp(-26,2,p)):
        with g.at(0,0,1.05*L*hold,ax=2235,ay=1125) as _: g.c.drawImage(NEAR.im,0,0,SMOOTH,P(cf=tone(.8,tint=(1,.985,.96))))
        f=span(p,.42,.70)
        if f>0:
            with g.at(0,0,1.26*hold*L/17,ax=1830,ay=905): g.c.drawImage(SITE.im,0,0,SMOOTH,P(a=f,cf=tone(.70,contrast=1.1,tint=(1,.985,.96))))
        if p<.8:
            with g.at(0,0,1.05*L): RBIG.draw(g,1,t,ORANGE,1-span(p,.55,.8))
        q=spring(t-27.84,2.4,.5)
        if q>0:
            with g.at(0,0,q*hold):
                R2.draw(g,1,t); g.dot(0,0,10,ORANGE); g.line(0,0,218*math.cos(.10),218*math.sin(.10),WHITE,.95,w=5)
                if t>28.22:
                    with g.at(6,-52,1,3):
                        for i,m in enumerate(_fig): m.draw(g,span(t,28.22+i*.055,28.34+i*.055),t,WHITE,grain=False)
    g.fill(shader=lin(0,0,0,900,[(0,'#000000',.62),(1,'#000000',0)])); g.fill(shader=lin(0,1200,0,1920,[(0,'#000000',0),(1,'#000000',.6)]))
    v=int(round(lerp(25,2,span(t,27.52,27.88,inout)))); 
    with g.at(540+a*.5,690+b*.5):
        r=LG.run(f'{v} m',560,0) if v!=2 else TWO; k=spring(t-27.86,2.6,.5) if t>27.86 else .72; o=span(t,27.50,27.60)
        with g.at(0,0,k):
            with g.layer(.55*o,blur=20): g.text(r,8,10,'#000000')
            g.text(r,0,0,ORANGE if v==2 else WHITE,o)
    hand(g,YOU,560,1300,-3,span(t,28.56,28.86,linear),WHITE,'c',t)
    CAP7.draw(g,t,1512,plate=.5)
D2=LG.run('25 m',360,0); D1=HN.run('2 m',104); GOAL=TY.run('the design goal:',48); DOTR=42.0
BIGR=Mark(ring(0,0,525,None,-100,14,170),20,74,wob=2.2)
IMP=Mark([(0,0),(90,-6),(200,5),(322,-4)],11,181,wob=1.4)
def s5c(g,t):
    k=kf(t,(29.55,.86),(30.60,.895,linear),(31.06,.612,swift),(33.9,.640,linear)); hx,hy=540+wob(t,3,.3)*5,Speaker.low(k)+7+wob(t,4,.3)*4; a,b,c=shake(t,32.90,16,9,15,3); top=1920-2160*k; g.fill('#07080B'); cx,cy=540,600
    with g.at(540+a,960+b,1,c,ax=540,ay=960):
        SP.room_(g,t,k,hx,hy,blur=9,gain=lerp(.95,.70,span(t,30.6,31.1)),fade=(top+10,top+420) if top>-10 else None)
        q=spring(t-32.84,1.7,.62)
        if t>32.84:
            with g.at(cx,cy,q):
                g.dot(0,0,525,ORANGE,.13); BIGR.draw(g,1,t)
            g.letters(D2,cx,cy-118,lambda i,n:(0,(1-spring(t-32.86-i*.03,2.6,.6))*-160,1,0,span(t,32.86+i*.03,32.91+i*.03)),c=WHITE)
        d=spring(t-30.98,2.4,.45)
        if d>0:
            g.dot(cx,cy,DOTR*d,ORANGE); hand(g,D1,cx+66,cy+34,-4,span(t,31.12,31.34,linear),WHITE,'l',t)
        slip(g,GOAL,540,262,-1.5,span(t,31.52,31.74,out)*(t<32.82),seed=17)
        SP.her_(g,t,k,hx,hy)
    CAP7.draw(g,t,1512,plate=.45)
    if 30.2<t<30.60:
        r=[AR.run(w,62).w for w in('which','is','really','impressive')]; sp=62*.27; tot=sum(r)+3*sp; x0=540-tot/2+sum(r[:3])+3*sp
        with g.at(x0,1538,r[3]/322): IMP.draw(g,span(t,30.24,30.42),t)
# ---- the real thing
class Seq(Frames):
    def at(s,t): return s._get(int(clamp(math.floor(t*30+1e-6),0,s.n-1))+1)
SAM=Seq('br/sam_%04d.jpg',156,30); CHR=Seq('br/cheer_%04d.jpg',96,30)
OCT=TY.run('20 OCT 2020',84); REAL=HN.run('for real this time',104); CRED=TY.run('SamCam, actual images',40); TDN=LG.fit('TOUCHDOWN',1010); ONE=LG.run('1 m',620,0); OFFT=TY.run('from the bullseye',56); PLAN=TY.run('(the plan was 25)',46)
T0,T1,T2,T3=34.86,36.34,37.56,38.70; CONTACT=54/30     # moment the arm meets the surface in the clip
def s6(g,t):
    c_=shot(t)
    if c_<T0:
        g.fill('#060607'); s=''.join('20 OCT 2020'[:int(clamp((t-34.02)/.034,0,11))])
        if s: g.text(TY.run(s,84),540-OCT.w/2,900,WHITE,1,'l')
        if 34.02<t<34.5 and int(t*12)%2: g.box(540-OCT.w/2+TY.run(s or ' ',84).w+8,838,540-OCT.w/2+TY.run(s or ' ',84).w+46,908,WHITE,.9)
        hand(g,REAL,540,1040,-3,span(t,34.40,34.74,linear),ORANGE,'c',t)
    elif c_<T2:
        d=t-T1; e=c_-T1; ft=CONTACT+e*.9 if e>=0 else CONTACT-.03+e*1.0; im=SAM.at(ft); a,b,c=shake(t,T1,40,5.5,13,4); pre=span(t,T0,T1,linear); z=lerp(1.02,1.26,pre**1.6) if e<0 else 1.12+.10*math.exp(-5*d)+.07*d; j=(wob(t,11,6)*7*pre,wob(t,12,6)*7*pre) if e<0 else (0,0)
        g.cover(im,z,a+j[0],b+j[1],c,cf=tone(1.0,contrast=1.06))
        if e>=0:
            d=max(0,d)
            with g.at(540+a*.6,960+b*.6,1+.04*d,ax=540,ay=960):
                L=lambda i,n:(0,0,lerp(1.5,1,span(d,.02+i*.012,.20+i*.012,out)),0,span(d,.02+i*.012,.07+i*.012)); g.letters(TDN,540,700,L,c=ORANGE)
                with g.layer(1,'screen'): g.cover(im,z/(1+.04*d)*1.0,0,0,0,cf=skia.ColorFilters.Compose(tone(1.9,lift=-.95),tone(1.0,sat=0)))
        else: slip(g,CRED,318,1500,-1.5,span(t,T0+.06,T0+.26,out),seed=18)
    elif c_<T3:
        d=max(0,t-T2); a,b,c=shake(t,T2,16,9,14,7); g.cover(CHR.at(1.86+(c_-T2)*.98),1.03+.07*d+.10*math.exp(-9*d),a,b,c,cf=tone(1.02,sat=.80,contrast=1.05)); g.fill(shader=lin(0,0,0,1100,[(0,'#000000',.55),(1,'#000000',0)]))
        with g.layer(.6*span(d,.10,.2),blur=22): g.text(ONE,540+8,640+10,'#000000')
        g.letters(ONE,540,640,lambda i,n:(0,(1-spring(d-.10-i*.03,2.6,.55))*-420,1,0,span(d,.10+i*.03,.15+i*.03)),c=ORANGE)
        slip(g,OFFT,540,735,-2,span(d,.34,.52,out),seed=19); slip(g,PLAN,628,818,1.4,span(d,.56,.74,out),seed=20)
    else: endcard(g,t)
EH=LG.run('EXPECTATIONS',178,6); EL=[TY.run(s,66) for s in('fine sand','no big rocks','25 m to land in')]; NEWL=HN.run('land on it anyway',112); RCUT=Sprite('realcut',24); SK=[Mark([(0,0),(l.w*.33,-7),(l.w*.66,5),(l.w+40,-5)],15,130+i) for i,l in enumerate(EL)]; XK=[[Mark(q,11,140+i*2+j) for j,q in enumerate(cross(0,0,52))] for i in range(3)]; BT=Mark(tick(0,0,120),24,150,wob=1.4); FIN=TY.run('footage: NASA / Goddard / Univ. of Arizona / Lockheed Martin',27)
CARDL=Sprite('cardL',26)
def endcard(g,t):
    d=t-T3; a,b,c=shake(t,T3+.17,20,9,14,6); u,v,w=shake(t,40.02,16,10,15,2); a+=u; b+=v; c+=w
    with g.at(540+a,960+b,1+.014*d,.8-.3*d+c,ax=540,ay=960):
        g.c.drawImage(PAD.im,-300,-600,SMOOTH,P(cf=tone(.93)))
        p=span(d,0,.18,inn); s=lerp(1.7,1,p)
        u2=span(d,.02,.42,out); RCUT.draw(g,lerp(1500,770,u2),lerp(2400,1660,u2),1060,lerp(40,9,u2)+.5*d,.12); CARDL.draw(g,540,800,985*s,lerp(-14,-2,p),(1-p)*1.4+.10)
        if p>=1:
            u3=span(t,39.30,40.00,bezier(.35,.05,.6,.95)); bo=-46*math.exp(-6*max(0,t-40.0))*abs(math.sin((t-40.0)*9)) if t>40.0 else 0; lx,ly=lerp(1240,700,u3),lerp(150,1262,u3**1.35)+bo
            if t>40.0:
                dd=t-40.0
                for i in range(54): an=math.pi+math.pi*rnd('la',i); v=(70+260*rnd('lv',i))*(1-math.exp(-4.5*dd)); g.dot(lx+math.cos(an)*v,1330+math.sin(an)*v*.42+120*dd*dd,4+5*rnd('ls',i),('#6d6c68','#a9a8a2','#3f3e3b')[i%3],max(0,1-dd/.85)*.9)
            CRAFT_LAST=(lx,ly,lerp(26,-3,u3))
            with g.at(540,800,1.02,-2):
                g.text(EH,-405,-205,INK,align='l')
                for i,l in enumerate(EL):
                    y=-92+i*104; g.text(l,-300,y+20,INK,.93,'l'); g.box(-405,y-32,-350,y+23,INK,.9,rr=5,w=4.5); t0=39.02+i*.13
                    with g.at(-378,y-4): XK[i][0].draw(g,span(t,t0,t0+.05),t); XK[i][1].draw(g,span(t,t0+.04,t0+.09),t)
                    with g.at(-316,y+2): SK[i].draw(g,span(t,t0+.03,t0+.13),t)
                y=-92+3*104+22; hand(g,NEWL,-300,y+24,-1,span(t,39.52,39.92,linear),INK,'l',t); g.box(-405,y-34,-350,y+21,INK,span(t,39.46,39.54),rr=5,w=4.5)
                with g.at(-372,y-16): BT.draw(g,span(t,39.98,40.08),t)
            CRAFT.draw(g,CRAFT_LAST[0],CRAFT_LAST[1],330,CRAFT_LAST[2],.55*(1-u3)+.10)
    g.text(FIN,540,1850,'#ffffff' if False else INK,.55*span(t,39.9,40.3))
def last(g,t):
    c=shot(t)
    if c<25.45: s4b(g,t)
    elif c<27.44: s5a(g,t)
    elif c<27.60:
        p=span(t,27.44,27.60,inn)
        with g.at(300,640,1+4.2*p,-10*p,ax=300,ay=640): s5a(g,t)
        if p>.55:
            with g.layer(span(p,.55,1)): s5b(g,t)
    elif c<29.55: s5b(g,t)
    elif c<33.88: s5c(g,t)
    else: s6(g,t)
if __name__=='__main__':
    import sys; S=Stage(.5); A=sys.argv[1]
    if A=='a': S.sheet(last,[25.5,25.62,25.75,26.0,26.3,26.7,26.78,27.0,27.3,27.5,27.57,27.62,27.7,27.78,27.86,27.95,28.1,28.4,28.7,29.1,29.4],'s5a.jpg',cols=7,cw=270,n=4)
    if A=='b': S.sheet(last,[29.6,30.4,30.75,31.0,31.2,31.6,32.4,32.95,33.0,33.1,33.4,33.8,33.9,34.2],'s5b.jpg',cols=7,cw=270,n=4)
    if A=='c': S.sheet(last,[34.5,34.8,34.95,35.6,36.2,36.32,36.36,36.42,36.5,36.7,37.1,37.5,37.6,37.75,37.95,38.3,38.65,38.8,38.92,39.1,39.3,39.45,39.7,39.95,40.05,40.2,40.6],'s5c.jpg',cols=9,cw=210,n=4)
