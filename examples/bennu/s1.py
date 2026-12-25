from kit import *
SP=Speaker()
def angry(x0,y0,x1,y1,seed,n=6):
    r=np.random.default_rng(seed); P_=[]; q=np.linspace(0,1,n+1)
    for i,u in enumerate(q): P_.append((lerp(x0,x1,u)+(26 if i%2 else -26)+r.normal(0,14),(y1 if i%2 else y0)+r.normal(0,24)))
    o=[]
    for a,b in zip(P_,P_[1:]):
        for v in np.linspace(0,1,16,endpoint=False): o.append((lerp(a[0],b[0],v),lerp(a[1],b[1],v**.9 if r.random()>.5 else v)))
    o.append(P_[-1]); from scipy.ndimage import gaussian_filter1d as g1; o=np.array(o); return np.c_[g1(o[:,0],1.6,mode='nearest'),g1(o[:,1],1.6,mode='nearest')]
BN=Frames('art/bn/%04d.jpg',190,30,keep=4)
class _B:   # Frames numbered from 1
    def at(s,t): return BN._get(int(clamp(round(t*30),0,188))+1)
BEN=_B()
CARD=Sprite('card',22)
f_=lambda t,z,tr=0:LG.run(t,z,tr)
UNF=AR.run('Unfortunately,',72); BENNU=LG.fit('BENNU',940); EXPH=LG.run('EXPECTATIONS',118,6)
LINES=[TY.run(s,45) for s in('fine sand','no big rocks','25 m to land in')]
CAP1=Caption([(1.16,3.3,'did not know about our',[1.18,1.34,1.52,1.76,1.98])],size=56)
T_=[1.62,1.80,1.98]                        # ticks go on while she says "did not know about our"
TK=[Mark(tick(0,0,46),11,40+i) for i in range(3)]
STR=Mark(angry(-350,-215,350,128,51),34,51,wob=2.0)
UL=Mark([(-250,0),(-80,7),(90,-4),(262,5)],9,52)
def expect_card(g,t,x,y,k=1.0,r=0,lift=.2,strike=0.0,ticks=(1,1,1),shadow=.42,strikep=None):
    CARD.draw(g,x,y,800*k,r,lift,shade=shadow)
    with g.at(x,y,k,r):
        g.text(EXPH,-330,-120,INK,align='l')
        for i,l in enumerate(LINES):
            yy=-60+i*64; g.text(l,-262,yy+14,INK,.93,'l'); g.box(-330,yy-20,-292,yy+18,INK,.9,rr=4,w=3.2)
            if ticks[i]>0:
                with g.at(-306,yy-6): TK[i].draw(g,ticks[i],t)
        if strike>0: STR.draw(g,strike,t)
def s1(g,t):
    """Hook. 0.00-3.35"""
    sx,sy,sr=shake(t,.90,16,8.5); k=kf(t,(0,.80),(.40,.655,out),(3.5,.690,linear)); k*=1+.022*(1-span(t,.90,1.25,out))*(t>=.90); hx=540+wob(t,1,.3)*5; hy=Speaker.low(k)+6+wob(t,2,.3)*4
    g.fill('#07080B')
    with g.at(540+sx,960+sy,1,sr,ax=540,ay=960):
        # the asteroid climbs up behind her
        by=kf(t,(0,540),(.55,430,out_soft),(3.5,392,linear)); bw=kf(t,(0,1000),(.7,1130,out_soft),(3.5,1230,linear)); dim=kf(t,(0,1.5),(.85,1.5),(1.2,1.12,out)); im=BEN.at(.6+t*.55)
        g.c.drawImageRect(im.im,skia.Rect.MakeWH(im.w,im.h),skia.Rect.MakeXYWH(540-bw/2,by-bw*.472,bw,bw*.9446),SMOOTH,P(cf=tone(dim,contrast=1.12,tint=(1.0,.985,.96)),blend='screen'))
        top=1920-2160*k
        SP.room_(g,t,k,hx,hy,blur=8,gain=.86,fade=(top+30,top+430))
        g.fill(shader=lin(0,760,0,1500,[(0,'#07080B',0),(1,'#07080B',.35)]))
        # the word stands behind her head
        if t>.80:
            def L(i,n):
                p=t-.835-i*.028; s=spring(p,2.6,.62); return 0,(1-s)*430,1,0,1.0 if p>0 else 0
            yb=782
            with g.clip(box=(-200,-200,1300,yb+14)):
                gl=.75*(1-span(t,.92,1.5))
                if gl>0:
                    with g.layer(gl,'screen',blur=26): g.letters(BENNU,540,yb,L,c=ORANGE)
                g.letters(BENNU,540,yb,L,c=ORANGE)
        SP.her_(g,t,k,hx,hy)
        # lead-in line
        y0=kf(t,(0,1262),(.60,1262),(.90,214,swift)); a=1.0; g.text(UNF,540,y0+2,'#000000',.75*a,blur=14); g.text(UNF,540,y0+2,'#000000',.5*a,blur=4); g.text(UNF,540,y0,WHITE,a)
        CAP1.draw(g,t,1268)
        # their checklist
        if t>1.30:
            p=spring(t-1.34,1.9,.62); jx,jy,jr=shake(t,2.86,14,11,15,4)
            expect_card(g,t,540+jx,lerp(2300,1556,p)+jy,.92,lerp(9,-3.2,p)+jr,kf(t,(1.34,1),(1.75,.12)),span(t,2.80,3.02,linear),[span(t,a,a+.10,linear) for a in T_])
if __name__=='__main__':
    S=Stage(.5); import sys
    S.sheet(s1,[0,.08,.3,.75,.9,1.0,1.1,1.6,2.0,2.7,2.88,2.96,3.05,3.3],'s1.jpg',cols=7,cw=270,n=4); S.still(s1,3.1,'s1_a.jpg',n=4)
