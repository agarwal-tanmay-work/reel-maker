from s3 import *
# ---- letters that turn to stone
class Chisel:
    def __init__(s,run,seed=9,step=9.0,coarse=21.0,amp=23.0):
        r=np.random.default_rng(seed); s.c=[]; s.run=run
        for (gid,gx,gy,adv,_),p in zip(run.items,run.paths):
            m=skia.PathMeasure(p,False); 
            while True:
                L=m.getLength()
                if L>30:
                    n=max(12,int(L/step)); d=np.linspace(0,L,n,endpoint=False); q=[m.getPosTan(float(u)) for u in d]; pt=np.array([(a[0].fX,a[0].fY) if isinstance(a[0],skia.Point) else (a[0][0],a[0][1]) for a in q]); tg=np.array([(a[1].fX,a[1].fY) if hasattr(a[1],'fX') else (a[1][0],a[1][1]) for a in q])
                    k=max(5,int(L/coarse)); v=np.where(r.random(k)<.74,r.uniform(-.08,.04,k),-r.uniform(.35,1.0,k)); f=np.interp(np.linspace(0,k,n,endpoint=False),np.arange(k+1),np.r_[v,v[0]]); g2=np.interp(np.linspace(0,k*2.6,n,endpoint=False),np.arange(int(k*2.6)+2),r.normal(0,.05,int(k*2.6)+2))
                    turn=1-np.clip((tg*np.roll(tg,1,0)).sum(1),-1,1); hard=turn>.12; w=np.ones(n)
                    for z in np.where(hard)[0]:
                        for e_ in range(-4,5): w[(z+e_)%n]=min(w[(z+e_)%n],abs(e_)/5)      # leave the corners alone, or chips turn into spikes
                    s.c.append((pt+np.array([gx,gy]),np.c_[tg[:,1],-tg[:,0]]*((f+g2)*amp*w)[:,None]))
                if not m.nextContour(): break
        s.pts=np.vstack([c[0] for c in s.c])
    def path(s,p):
        q=skia.Path(); q.setFillType(skia.PathFillType.kEvenOdd)
        for a,o in s.c: q.addPoly([skia.Point(float(x),float(y)) for x,y in a+o*p],True)
        return q
NEART=Img('art/near.jpg'); ROUGH=LGc.fit('ROUGHER',985); CH=Chisel(ROUGH); RH=ROUGH.cap
_r4=np.random.default_rng(21); NC=64; CI=_r4.integers(0,len(CH.pts),NC); CT=_r4.uniform(14.70,15.42,NC); CV=_r4.normal(0,120,(NC,2)); CS=_r4.gamma(3,4.6,NC)+6; CR=_r4.uniform(-420,420,NC); CP=[np.c_[np.cos(a),np.sin(a)]*_r4.uniform(.55,1.0,len(a))[:,None] for a in [np.sort(_r4.uniform(0,6.283,6)) for _ in range(NC)]]
CAP4=Caption([(14.10,14.70,"and it's a much",[14.12,14.22,14.36,14.44]),(14.98,16.50,'surface than we were expecting.',[15.02,15.40,15.60,15.74,15.90]),
 (16.56,17.44,'Originally,',[16.58]),(17.44,18.42,'we had expected to be able',[17.24,17.36,17.50,17.80,17.90,18.08]),(18.42,19.12,'to find a',[18.30,18.46,19.00])],size=62)
def s3c(g,t):
    k=kf(t,(14.0,.655),(16.53,.685,linear))*(1+.02*(1-span(t,14.72,15.1,out))*(t>=14.72)); a,b,c=shake(t,14.72,12,9,15,6); hx,hy=540+wob(t,3,.3)*5,Speaker.low(k)+7+wob(t,4,.3)*4
    g.fill('#07080B'); top=1920-2160*k
    with g.at(540+a,960+b,1,c,ax=540,ay=960):
        SP.room_(g,t,k,hx,hy,blur=9,gain=.92,fade=(top+10,top+420)); g.fill(shader=lin(0,700,0,1500,[(0,'#07080B',0),(1,'#07080B',.4)]))
        realben(g,540+wob(t,7,.2)*6,372,1320,1.6+.5*(t-14),0,.62); g.fill(shader=lin(0,300,0,1000,[(0,'#07080B',0),(1,'#07080B',.92)]))
        SP.room_(g,t,k,hx,hy,blur=9,gain=.92,fade=(top+10,top+420))
        p=span(t,14.70,15.36); st=round(p*9)/9; x,y=540-ROUGH.w/2,792
        def T(i,n): s=spring(t-14.62-i*.016,2.7,.62); return 0,(1-s)*420,1,0,1 if t>14.62+i*.016 else 0
        with g.clip(box=(-300,-300,1400,y+16)):
            if t>14.62 and st==0: g.letters(ROUGH,540,y,T,c=WHITE)
            elif st>0:
                q=CH.path(st)
                with g.at(x,y):
                    with g.at(5,9): g.path(q,'#000000',.55,blur=14)
                    g.path(q,WHITE); 
                    with g.clip(q): g.c.drawRect(skia.Rect.MakeLTRB(-60,-RH-60,ROUGH.w+60,60),P(a=clamp(st*1.15),shader=NEART.shader(-300,-900,.42),cf=tone(1.05,contrast=.62,lift=.30)))
                    with g.clip(q):
                        with g.at(-3,-4): g.path(q,'#FFFFFF',.55*st,w=5)
        for i in range(NC):
            d=t-CT[i]
            if 0<d<1.5:
                px,py=CH.pts[CI[i]]; X=x+px+CV[i,0]*d; Y=y+py+(CV[i,1]-90)*d+1150*d*d
                with g.at(X,Y,CS[i],CR[i]*d): g.c.drawPath((lambda z:(z.addPoly([skia.Point(float(u),float(v)) for u,v in CP[i]],True),z)[1])(skia.Path()),P(('#D9D8D2','#A9A8A2','#83827E')[i%3]))
        SP.her_(g,t,k,hx,hy); CAP4.draw(g,t,1512,plate=.35)
# ---- the 25-metre circle, drawn behind her like a compass drawing
RX,RY,RR=540,628,428; R25=Mark(ring(RX,RY,RR,None,6,4,140),19,71,wob=2.0); N25=LG.run('25 m',430,0); RAD=TY.run('radius',44)
def cam4(t): return kf(t,(16.5,.90),(18.22,.93,linear),(18.66,.605,swift),(20.9,.628,linear))
C3=Mark(ring(-92,66,268,41,-150,22),12,77,wob=1.6)
def callback(g,t):
    p=spring(t-16.86,1.8,.66); q=span(t,18.14,18.46,inn)
    if p<=0 or q>=1: return
    x,y,k=540,lerp(2350,1262,p)+900*q,.80
    expect_card(g,t,x,y,k,lerp(10,2.6,p)-10*q,.22)
    with g.at(x,y,k,2.6-10*q): C3.draw(g,span(t,17.52,17.92,inout),t)
def s4a(g,t):
    z=span(t,20.40,20.86,bezier(.7,0,.9,.5)); K=math.exp(1.9*z); g.fill('#07080B')
    with g.at(540,640,K,-7*z,ax=540,ay=640):
        k=cam4(t); hx,hy=540+wob(t,3,.3)*5,Speaker.low(k)+7+wob(t,4,.3)*4; top=1920-2160*k
        SP.room_(g,t,k,hx,hy,blur=9,gain=lerp(.95,.72,span(t,18.3,18.8)),fade=(top+10,top+420) if top>-10 else None); 
        p=span(t,18.44,19.12,bezier(.45,.05,.3,1))
        if p>0:
            ang=math.radians(6+360*p); R25.draw(g,p,t); ex,ey=RX+RR*math.cos(ang),RY+RR*math.sin(ang)
            g.line(RX,RY,ex,ey,WHITE,.95,w=5); g.dot(RX,RY,11,WHITE); g.dot(ex,ey,9,WHITE,1-span(t,19.1,19.3))
        g.letters(N25,540,596,lambda i,n:(0,(1-spring(t-19.12-i*.03,2.6,.58))*300,1,0,span(t,19.12+i*.03,19.17+i*.03)),c=WHITE)
        with g.at(RX+206,RY+24,1,6): slip(g,RAD,0,0,0,span(t,19.94,20.12,out),seed=12)
        SP.her_(g,t,k,hx,hy)
    callback(g,t)
    if t<20.4: CAP4.draw(g,t,1512,plate=.55)
# ---- looking for somewhere to land
NEAR=Img('art/near.jpg'); MS=1.15; RW=166
HOP=[(20.78,(1880,1040)),(22.62,(1665,372)),(23.06,(1262,1015)),(23.50,(1795,1530)),(23.98,(2235,1125))]; XT=[None,22.90,23.34,23.78,24.52]
RG=[Mark(ring(0,0,RW,None,-90+40*i,22),19,81+i,wob=1.6) for i in range(5)]; XM=[[Mark(q,29,91+i*2+j) for j,q in enumerate(cross(0,0,205))] for i in range(5)]
def ringpos(t):
    p=HOP[0][1]; h=0.0
    for (t0,a),(t1,b) in zip(HOP,HOP[1:]):
        u=span(t,t1-.20,t1,inout); p=lerp(p,b,u) if u>0 else p; h=max(h,math.sin(math.pi*u)) if 0<u<1 else h
    return p,h
TAGN=TY.run('TAG = touch-and-go',50); ZERO=TY.run('safe sites found: 0',50)
CAP5=Caption([(20.92,21.62,'that could be safe',[20.92,21.04,21.18,21.32]),(21.62,22.40,'to TAG in,',[21.72,21.88,22.16]),(22.40,23.04,'and when we got there,',[22.44,22.54,22.66,22.76,22.92]),(23.04,23.58,'we found that',[23.08,23.22,23.40]),(23.58,24.50,"there weren't sites",[23.56,23.68,23.92]),(24.50,25.45,'large enough.',[24.56,24.78])],size=62)
def s4b(g,t):
    z=span(t,20.62,21.10,out); cx,cy=kf(t,(20.6,(1880,1070)),(22.44,(1872,1056),linear),(22.70,(1722,870),inout),(22.90,(1718,866),linear),(23.16,(1395,985),inout),(23.34,(1392,990),linear),(23.60,(1680,1290),inout),(23.80,(1684,1292),linear),(24.08,(2090,1130),inout),(24.66,(2096,1132),linear),(25.10,(1760,1085),swift),(25.5,(1752,1085),linear)); s=kf(t,(20.6,MS),(24.66,MS*1.03,linear),(25.10,.925,swift),(25.5,.94,linear))*lerp(.52,1,z); a,b,c=0,0,0
    for q in [20.90]+[x for x in XT if x]: u=shake(t,q,13,11,16,q); a+=u[0]; b+=u[1]; c+=u[2]
    g.fill('#050609')
    with g.at(540+a,960+b,s,c-5*(1-z),ax=cx,ay=cy):
        g.c.drawImage(NEAR.im,0,0,SMOOTH,P(cf=tone(.86,contrast=1.05,tint=(1.0,.985,.96))))
        for i in range(1,5):
            if t>=XT[i]-.02:
                with g.at(*HOP[i][1]): RG[i].draw(g,1,t,'#C9C6BC',.62); XM[i][0].draw(g,span(t,XT[i],XT[i]+.06),t); XM[i][1].draw(g,span(t,XT[i]+.05,XT[i]+.12),t)
        (px,py),h=ringpos(t); d=t-20.78; live=not any(XT[i] and HOP[i][0]-.02<=t and t>=XT[i] and (i==4 or t<HOP[i+1][0]-.20) for i in range(1,5))
        drop=lerp(4.2,1,span(t,20.70,20.90,inn)); al=span(t,20.70,20.80)
        if live and al>0:
            with g.at(px,py,drop*(1+.13*h)): RG[0].draw(g,1,t,ORANGE,al); g.dot(0,0,7,ORANGE,al); 
        # touch-and-go: down, tap, straight back up
        tap=kf(t,(21.05,1),(21.70,.9,inout),(21.93,0,inn),(22.30,.95,out),(22.42,1)); ca=span(t,21.02,21.22)*(1-span(t,22.44,22.62))
        if ca>0:
            sx,sy=px+20+230*tap,py-10-330*tap
            g.c.drawOval(skia.Rect.MakeXYWH(px-70+60*tap,py-28+40*tap,170,74),P('#000000',(.75-.45*tap)*ca,blur=6+22*tap)); 
            dd=t-21.93
            if 0<dd<.7:
                for i in range(46): an=6.283*rnd('ta',i); v=(60+210*rnd('tv',i))*(1-math.exp(-5*dd)); g.dot(px+math.cos(an)*v,py+math.sin(an)*v*.8,3+4*rnd('ts',i),'#D8D6CE',(1-dd/.7)*.9)
            CRAFT.draw(g,sx,sy-60,318+70*tap,-4+6*tap,.5+.6*tap,ca,ay=.62)
    g.fill(shader=lin(0,1150,0,1920,[(0,'#000000',0),(1,'#000000',.55)]))
    with g.clip(box=(0,0,1080,1920)):
        slip(g,TAGN,540,300-420*span(t,22.40,22.58,inn),1.6,span(t,21.62,21.86,out),seed=13)
        j=sum(math.exp(-16*(t-q))*math.sin((t-q)*60)*7 for q in XT if q and t>=q); slip(g,ZERO,540+j,268,-2+j*.2,span(t,22.62,22.84,out),seed=14)
    CAP5.draw(g,t,1512,plate=.55)
def mid(g,t):
    c=shot(t)
    if c<14.02: s3b(g,t)
    elif c<14.24:
        p=span(t,14.02,14.24,swift)
        with g.at(0,-1920*p): s3b(g,min(t,14.07))
        with g.at(0,1920*(1-p)):
            with g.clip(box=(0,0,1080,1920)): s3c(g,t)
    elif c<16.53: s3c(g,t)
    elif c<20.72: s4a(g,t)
    else: s4b(g,t)
if __name__=='__main__':
    import sys; S=Stage(.5); A=sys.argv[1]
    if A=='a': S.sheet(mid,[14.05,14.12,14.18,14.4,14.64,14.70,14.78,14.95,15.15,15.4,15.8,16.3,16.6,17.6],'s4a.jpg',cols=7,cw=270,n=4)
    if A=='b': S.sheet(mid,[18.3,18.45,18.6,18.8,19.0,19.15,19.25,19.6,20.2,20.5,20.65,20.71,20.76,20.85],'s4b.jpg',cols=7,cw=270,n=4)
    if A=='c': S.sheet(mid,[21.0,21.4,21.8,21.92,22.0,22.2,22.52,22.7,22.95,23.0,23.3,23.42,23.6,23.8,24.0,24.4,24.56,24.62,24.9,25.3,25.4],'s4c.jpg',cols=7,cw=270,n=4)
