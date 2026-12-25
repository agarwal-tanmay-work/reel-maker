from s2 import *
class Still:
    def __init__(s,n): s.i=Img(f'art/{n}.jpg')
SLAB,SKY,RUB=Img('art/slab.jpg'),Img('art/skyline.jpg'),Img('art/rubble.jpg')
_m=cv2.imread('art/skyline_a.png',0); _s=cv2.imread('art/skyline.jpg',0); SKYF=Img(np.dstack([_s,_s,_s,_m]))
_r3=np.random.default_rng(44); STARS=[(float(a),float(b),float(c),float(d)) for a,b,c,d in zip(_r3.uniform(-100,1180,150),_r3.uniform(-100,2020,150),_r3.gamma(1.6,.55,150)+.5,_r3.uniform(.15,.75,150))]
def space(g,k=1.0,a=1.0):
    g.fill('#050609'); g.fill(shader=rad(700,500,1300,[(0,'#141a26',.9),(1,'#050609',0)]))
    with g.at(540,960,k,ax=540,ay=960):
        for x,y,r,o in STARS: g.dot(x,y,r,'#E8ECF5',o*a)
def realben(g,x,y,w,ft,r=0,gain=1.55):
    im=BEN.at(ft); k=w/1300
    with g.at(x,y,k,r,ax=650,ay=614): g.c.drawImage(im.im,0,0,SMOOTH,P(cf=tone(gain,contrast=1.14,tint=(1,.988,.965)),blend='lighten'))
# ---- the rip
TR0=10.96
def _edge(seed,x0,x1,amp):
    r=np.random.default_rng(seed); from scipy.ndimage import gaussian_filter1d as g1
    y=np.arange(-160,2090,9.0); n=len(y); z=g1(r.normal(0,1,n),16)*16**.5*amp*1.5+g1(r.normal(0,1,n),4)*4**.5*amp*.55+r.normal(0,1,n)*amp*.11; return y,np.linspace(x0,x1,n)+z,g1(r.normal(0,1,n),3)*3**.5
EY,EX,EN=_edge(5,640,452,15)
def _poly(x,y,side):
    q=skia.Path(); far=-700 if side<0 else 1780; q.moveTo(far,-160)
    for a,b in zip(x,y): q.lineTo(float(a),float(b))
    q.lineTo(far,2090); q.close(); return q
_lip={-1:20+EN*13,1:7+EN[::-1]*5}
HL={s:_poly(EX,EY,s) for s in(-1,1)}
def _lipath(s):
    q=skia.Path(); w=np.clip(_lip[s],1.5,60); q.moveTo(float(EX[0]),float(EY[0]))
    for a,b in zip(EX,EY): q.lineTo(float(a),float(b))
    for a,b,c in zip(EX[::-1],EY[::-1],w[::-1]): q.lineTo(float(a+s*c),float(b))
    q.close(); return q
LIP={s:_lipath(s) for s in(-1,1)}
def rip(g,t,under,over):
    """Tear the page `over` open from top to bottom to show what is `under` it."""
    d=t-TR0
    if d<=0: return over(g,t)
    under(g,t)
    if d>.86: return
    a=span(d,0,.24,bezier(.5,.05,.7,.6)); fly=span(d,.17,.80,bezier(.55,.02,.75,.55)); jx=rnd('rp',int(t*30))*5*(1-fly)
    for s in(-1,1):
        th=s*(5.4*a+13*fly); px,py=float(EX[-1]),2060.0
        with g.at(px+s*(14*a+1120*fly)+jx*s,py+190*fly,1+.05*fly,th,ax=px,ay=py):
            with g.at(18*(1+fly),26*(1+fly)): g.path(HL[s],'#000000',.62,blur=30+20*fly)
            with g.clip(HL[s]): over(g,min(t,TR0+.02))
            with g.at(-s*2,3): g.path(LIP[s],'#000000',.30,blur=5)
            g.path(LIP[s],'#FBFAF4')
def bpos(t):
    x,y,z,r=cam2(t); return 540+(BX-x)*z,960+(BEN_Y-y)*z,BW*z
CAP3=Caption([(9.28,10.44,'When we got to Bennu,',[9.34,9.46,9.56,9.70,9.86]),(10.44,11.60,'we found, to our surprise,',[10.46,10.60,10.78,10.90,11.02])],size=62)
CAP3b=Caption([(11.60,12.62,"that instead it's covered in",[11.48,11.64,11.92,12.10,12.42])],size=62)
def under(g,t):
    x0,y0,w0=bpos(TR0+.02); d=max(0,t-TR0); p=spring(d-.02,1.6,.55); k=1+.16*p+.055*max(0,d-.3); dive=span(t,12.30,12.78,bezier(.75,0,.9,.55)); K=k*math.exp(3.0*dive); space(g,1+.03*d+1.2*dive)
    fx,fy=.30,.36       # where on the asteroid we dive in
    with g.at(540,960,1,ax=540,ay=960):
        cx,cy=lerp(x0,540,span(d,0,.8,out_soft)),lerp(y0,850,span(d,0,.8,out_soft)); w=w0*1300/1352*K; ox,oy=fx*w*.5*(1-1/math.exp(3.0*dive))*1.0,fy*w*.47*(1-1/math.exp(3.0*dive))
        realben(g,cx-ox,cy-oy,w,.85+d*.62,8*dive,1.62)
def page(g,t):
    s2(g,t); 
def s3a(g,t):
    rip(g,t,under,page)
    if t<11.60: CAP3.strip(g,t,1512)
    else: CAP3b.draw(g,t,1512)
# ---- the surface
ROCKY=LG.fit('ROCKY',1000)
def full(g,im,fx,k,t0,t,sh=16,push=.10,r=0,y=0,blend=None,gain=1.0):
    """A landscape photo filling the upright frame around horizontal position fx, with a hit as it lands."""
    a,b,c=shake(t,t0,sh,10,15,2); d=t-t0; s=1920/im.h*k*(1+push*d+.10*math.exp(-13*d)); g.c.save()
    with g.at(540+a,960+b+y,s,r+c,ax=fx*im.w,ay=im.h/2): g.c.drawImage(im.im,0,0,SMOOTH,P(cf=tone(gain),blend=blend))
    g.c.restore()
CAP3c=Caption([(12.64,13.2,'a lot of',[12.68,12.80,13.02]),(13.64,14.08,'material',[13.62])],size=62)
def s3b(g,t):
    c_=shot(t)
    if c_<13.18: full(g,SLAB,.70,1.0,12.72,t,20,.16,gain=1.05)
    elif c_<13.64:
        d=t-13.18; a,b,c=shake(t,13.18,18,10,15,2); space(g); s=.60*(1+.09*d+.05*math.exp(-13*d)); w=SKY.w
        with g.at(560+a,1920+b+26,s,c,ax=1900,ay=SKY.h):
            yb=SKY.h-1420+0
            with g.at(1900-40/s,SKY.h-690/s): g.letters(ROCKY,0,0,lambda i,n:(0,(1-spring(d-.0-i*.02,2.8,.58))*520,1,0,1),c=ORANGE) if False else None
        with g.at(540+a,1920+b,1+.05*d,c,ax=540,ay=1920):
            g.letters(ROCKY,540,1178,lambda i,n:(0,(1-spring(d+.02-i*.022,2.7,.60))*640,1,0,1),c=ORANGE)
        with g.at(560+a,1920+b+26,s,c,ax=1900,ay=SKY.h): g.c.drawImage(SKYF.im,0,0,SMOOTH,P(cf=tone(1.05)))
    else: full(g,RUB,.62,1.15,13.64,t,20,.22,4,gain=1.05)
    g.fill(shader=lin(0,1180,0,1920,[(0,'#000000',0),(1,'#000000',.62)])); CAP3c.draw(g,t,1512,plate=.62)
if __name__=='__main__':
    import sys; S=Stage(.5); f=lambda g,t:(s3a(g,t) if t<12.72 else s3b(g,t))
    if sys.argv[1]=='a': S.sheet(f,[9.3,9.45,9.6,9.8,10.0,10.3,10.8,10.98,11.02,11.07,11.12,11.17,11.24,11.32,11.42,11.55,11.8,12.2,12.45,12.6,12.68],'s3a.jpg',cols=7,cw=270,n=4)
    if sys.argv[1]=='b': S.sheet(f,[12.70,12.74,12.8,13.0,13.17,13.2,13.24,13.3,13.4,13.6,13.66,13.75,13.9,14.05],'s3b.jpg',cols=7,cw=270,n=4)
