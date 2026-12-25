from s1 import *
PAD=Img('art/pad.jpg'); LB=Sprite('launch_base',24); RK=Sprite('rocket',14); SMK=Sprite('smoke',16); SAND=Sprite('sandbennu',26); BOOT=Sprite('boot',26); CRAFT=Sprite('craft',22); TP1,TP2=Sprite('tape1',8),Sprite('tape2',8)
PTS=getattr(skia.Canvas.PointMode,'kPoints',None) or skia.Canvas.PointMode.kPoints_PointMode
BX=850                                           # middle of the paper, in board units
LAUNCH_Y,BEN_Y=3560,1700
BEF=LG.run('BEFORE',200,2); LAU=LG.run('LAUNCH',200,2)
def slip(g,run,x,y,r=0,p=1.0,lift=.12,pad=(26,16),c='#F8F7F0',ink=INK,seed=1):
    """A typed label on its own strip of paper."""
    if p<=0: return
    w,h=run.w+2*pad[0],run.size*.74+2*pad[1]
    with g.at(x,y,1,r):
        with g.clip(box=(-w/2-60,-h/2-60,-w/2-60+(w+120)*p,h/2+80)):
            q=skia.Path(); z=[rnd(seed,i)*5-2.5 for i in range(8)]; q.addPoly([skia.Point(-w/2+z[0],-h/2+z[1]),skia.Point(w/2+z[2],-h/2+z[3]),skia.Point(w/2+z[4],h/2+z[5]),skia.Point(-w/2+z[6],h/2+z[7])],True)
            with g.at(5,8+10*lift): g.path(q,'#000000',.34,blur=9)
            with g.at(2,3): g.path(q,'#000000',.25,blur=2)
            g.path(q,c); g.text(run,0,run.size*.25,ink)
def hand(g,run,x,y,r=0,p=1.0,c=ORANGE,align='l',t=0):
    """Handwriting that appears as if written."""
    if p<=0: return
    ox={'l':0,'c':-run.w/2,'r':-run.w}[align]; jx,jy=rnd('hx',int(t*8)%3)*2-1,rnd('hy',int(t*8)%3)*2-1
    with g.at(x+jx,y+jy,1,r):
        with g.clip(box=(ox-20,-run.size*1.1,ox-20+(run.w+40)*p,run.size*.5)): g.text(run,ox,0,c,align='l',w=None)
def board(g): g.c.drawImage(PAD.im,0,0,SMOOTH,P())
# camera over the sheet of paper: (x, y, zoom, degrees)
def cam2(t):
    x=kf(t,(3.2,BX),(4.32,BX),(5.02,BX,swift),(11.6,BX+6,linear)); y=kf(t,(3.2,3330),(4.28,3300,linear),(5.05,BEN_Y+296,swift),(9.12,BEN_Y+290,linear),(9.62,BEN_Y+26,swift),(11.6,BEN_Y+20,linear))
    z=kf(t,(3.2,.97),(4.28,1.0,linear),(5.05,1.0,swift),(7.70,1.04,linear),(9.12,1.06,linear),(9.62,1.10,swift),(11.6,1.17,linear)); r=kf(t,(3.2,-1.2),(4.28,-.4,linear),(5.05,.8,swift),(7.7,-.2,linear),(9.3,.5,linear)); return x+wob(t,5,.25)*5,y+wob(t,6,.25)*5,z,r
def flame(g,y0,y1,x,t):
    """Exhaust that joins the climbing rocket to the smoke, cut from paper."""
    if y1<=y0+4: return
    f=.94+.08*rnd('fl',int(t*30)); q=skia.Path(); a,b=66,66+min(60,(y1-y0)*.075); q.addPoly([skia.Point(x-a*f,y0-8),skia.Point(x+a*f,y0-8),skia.Point(x+b*f,y1),skia.Point(x-b*f,y1)],True)
    g.path(q,'#F8F7F2',w=16); g.path(q,shader=lin(0,y0,0,y0+1500,[(0,'#FFFEFA'),(.22,'#FFF4DC'),(.6,'#FFD79A'),(1,'#F4A75C')]))
def launch(g,t):
    k=800/960; ig=span(t,3.66,3.80); sx,sy,sr=(wob(t,1,16)*5*ig*(1-span(t,4.5,5)),wob(t,2,15)*5*ig*(1-span(t,4.5,5)),0)
    lift=0 if t<3.80 else 1500*(t-3.80)**2.15+120*(t-3.80)
    with g.at(BX+sx,LAUNCH_Y+sy,1,-2.2):
        g_=g; LB.draw(g,0,0,800,0,.06)
        with g.at(-400,-LB.h*k/2,k):              # units of the print from here on
            top=12.9-lift; rh=RK.h*.9018
            for s,(ox,gy,sc,d) in enumerate(((-230,90,.80,.10),(250,70,.86,.16))):   # extra smoke building up behind
                p=spring(t-3.70-d,1.3,.7)
                if p>0: SMK.draw(g,480+ox*p,1045+gy-60*p,932*sc*(.55+.5*p),(-3+6*s)*p,.18,ay=1.0,ax=.5,shade=0)
            if lift>0: flame(g,top+(int(530*998/600)+19)*.9018-16,884,530,t)
            RK.draw(g,480,top,934,.6*math.sin(t*31)*(t>3.75),.06+.5*span(t,3.8,4.4),ay=0,cf=tone(1.0+.05*rnd('rk',int(t*30))))
            p=span(t,3.68,4.6,out_soft); SMK.draw(g,480+8*p,1040+14*p,932.5*(1+.17*p),0,.10+.1*p,ay=1.0,shade=0)
    for i,(run,a,yy) in enumerate(((BEF,3.44,2880),(LAU,3.72,2880))):
        x=BX-27-58 if i==0 else BX-27+58; al='r' if i==0 else 'l'
        g.letters(run,x,yy,lambda j,n:(0,(1-spring(t-a-j*.018,2.8,.6))*-190,1,(1-spring(t-a-j*.018,2.8,.6))*(-14 if j%2 else 12),span(t,a+j*.018,a+j*.018+.05)),al,c=INK)
D8=TY.run('8 SEPT 2016',46); D8b=TY.run('CAPE CANAVERAL',46)
# ---- outline and pouring sand
_a=cv2.imread('art/sandbennu.png',-1)[...,3]; _c=max(cv2.findContours((cv2.erode(_a,np.ones((25,25)))>120).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float); _i=int(np.argmin(_c[:,0]+.6*_c[:,1])); _c=np.roll(_c,-_i,0); _c=np.vstack([_c,_c[:30]])
OUTL=Mark(_c[::6],15,61,wob=2.6); BW=820; BK=BW/SAND.w
YT,YB=float(_c[:,1].min()),float(_c[:,1].max())
_wid=[(np.where(_a[y]>120)[0].min(),np.where(_a[y]>120)[0].max()) if (_a[y]>120).any() else (600,700) for y in range(_a.shape[0])]
SA,SB=5.92,7.16
def level(t): return lerp(YB+40,YT-60,span(t,SA+.16,SB,bezier(.35,.1,.45,1)))
def heap(x,t): return 70*np.cos((x-676)/300)*(1-span(t,SB-.35,SB))+9*np.sin(x/37+t*7)+6*np.sin(x/17-t*9)
_g=np.random.default_rng(12); NG=5200; GT=_g.uniform(SA,SB-.05,NG); GX=np.clip(_g.normal(0,.30,NG),-1,1); GV=_g.uniform(.9,1.1,NG); GS=_g.integers(0,3,NG); GD=_g.normal(0,1,NG)
def grains(g,t):
    lv=level(t); on=(t>GT)&(t<GT+.80); 
    if not on.any(): return
    d=t-GT[on]; y0=-1250.0; y=y0+1300*d*GV[on]+.5*8200*d*d; yy=int(clamp(lv,YT,YB)); l,r=_wid[yy]; x=(l+r)/2+GX[on]*(r-l)*.46*np.clip(.35+d*1.5,0,1)+GD[on]*7; ok=y<lv-heap(x,t)+8
    for s,(w,c) in enumerate(((9.0,'#8C6E45'),(11.5,'#B8955F'),(7.5,'#5A472E'))):
        m=ok&(GS[on]==s)
        if m.any(): g.c.drawPoints(PTS,[skia.Point(float(a),float(b)) for a,b in zip(x[m],y[m])],P(c,w=w))
def sandben(g,t,x,y,bw=BW,fill=True,r=0):
    k=bw/SAND.w
    if t>=SB or not fill: SAND.draw(g,x,y,bw,r,.10); return
    with g.at(x,y,k,r,ax=SAND.w/2,ay=SAND.h/2):
        if t>SA:
            q=skia.Path(); lv=level(t); xs=np.linspace(-40,SAND.w+40,70); ys=lv-heap(xs,t); q.moveTo(-40,SAND.h+80)
            for a,b in zip(xs,ys): q.lineTo(float(a),float(b))
            q.lineTo(SAND.w+40,SAND.h+80); q.close()
            with g.clip(q): SAND.draw(g,SAND.w/2,SAND.h/2,SAND.w,0,.10)
        OUTL.draw(g,span(t,4.86,5.62,inout),t,INK)
        grains(g,t)
WE=HN.run('what we expected',84); AR1=Mark([(0,-8),(44,-6),(78,18),(88,62)],9,62); AR1h=Mark([(58,34),(90,70),(116,26)],9,63)
def sticker(g,t,x,y,k,r=0,border=13,lift=.35):
    """Her, cut out of a photo print and stuck on the page. (x,y) = middle of the bottom edge."""
    im=SP.get(t)[1]; kk=k/SP.P; r+=.35*(rnd('st',int(t*8))-.5)
    with g.at(x,y,kk,r,ax=1240*SP.P,ay=im.h):
        b=border/kk; w=skia.ColorFilters.Matrix([0,0,0,0,.972,0,0,0,0,.968,0,0,0,0,.945,0,0,0,3.2,-.55])
        g.c.drawImage(im.im,0,0,SMOOTH,P('#000000',filt=skia.ImageFilters.DropShadowOnly((10+26*lift)/kk,(14+40*lift)/kk,(9+20*lift)/kk,(9+20*lift)/kk,0x70000000)))
        g.c.drawImage(im.im,0,0,SMOOTH,P(cf=w,filt=skia.ImageFilters.Dilate(b,b)))
        g.c.drawImage(im.im,0,0,SMOOTH,P(cf=skia.ColorFilters.Compose(tone(1.12,sat=.86,contrast=1.04),SP.her)))
# ---- the footprint
MOON=LG.run('THE MOON',330,2); AP=TY.run('APOLLO 11, 1969',46); FR=Mark(ring(0,0,205,250,-120,26),15,64,wob=2.2)
PB=np.random.default_rng(8); PN=520; PA=PB.uniform(0,2*math.pi,PN); PV=PB.gamma(2.2,330,PN); PS=PB.integers(0,3,PN)
def boot(g,t,x,y):
    a=t-7.66
    if a<0 or t>9.62: return
    off=span(t,9.20,9.52,inn); x-=1500*off; y-=700*off
    p=clamp(a/.17); k=lerp(1.75,1,p**2.2); lift=(1-p**2.2)*1.6; r=lerp(-11,-2.4,p**1.6)-26*off
    if p>=1:
        d=a-.17; e=1-math.exp(-5.2*d)
        if d<1.0:
            X=np.cos(PA)*(470+PV*e*1.0)+x; Y=np.sin(PA)*(480+PV*e*1.0)+y+190*d*d
            for s,(w,c) in enumerate(((6,'#8E7450'),(8,'#BFA57C'),(5,'#5E4B33'))): m=PS==s; g.c.drawPoints(PTS,[skia.Point(float(u),float(v)) for u,v in zip(X[m],Y[m])],P(c,1-span(d,.35,1.0),w=w))
    BOOT.draw(g,x,y,1010*k,r,clamp(lift,0,1.6)*.8+.06)
    with g.at(x,y,1,r):
        FR.draw(g,span(t,8.24,8.62,inout),t) if False else None
        with g.at(40,118): FR.draw(g,span(t,8.22,8.60,inout),t)
        sh=span(t,8.70,8.95)
        if sh>0:
            with g.clip(box=(-466,-466,466,466)): g.fill(shader=lin(0,-466,0,40,[(0,'#000000',.80*sh),(1,'#000000',0)]))
            with g.layer(.6*sh,blur=12): g.letters(MOON,0,-196,lambda j,n:(0,(1-spring(t-8.76-j*.022,2.6,.6))*230,1,0,span(t,8.76+j*.022,8.80+j*.022)),c='#000000')
        g.letters(MOON,0,-206,lambda j,n:(0,(1-spring(t-8.76-j*.022,2.6,.6))*230,1,0,span(t,8.76+j*.022,8.80+j*.022)),c='#FFFFFF')
    for sp,px,py,rr,tt in ((TP1,-440,-470,-41,8.00),(TP2,452,-452,38,8.12)):
        q=span(t,tt,tt+.10,inn)
        if q>0: sp.draw(g,x+px,y+py,lerp(330,236,q),rr+(1-q)*14,(1-q)*.9)
CAP2=Caption([(3.98,5.02,'we expected that',[4.26,4.42,4.74]),(5.02,6.02,'the surface of Bennu would be',[5.02,5.12,5.36,5.54,5.84,5.98]),(6.02,7.60,'covered in a fine-grained material',[6.12,6.42,6.52,6.70,7.08]),(7.60,8.22,'much like',[7.64,7.90]),(8.22,9.28,'the surface of the moon',[8.22,8.32,8.58,8.70,8.84])],size=60)
ARR=TY.run('ARRIVAL, 3 DEC 2018',44)
def arrive(g,t):
    """The spacecraft slides in along a dotted path."""
    p=span(t,9.36,10.06,out_soft)
    if p<=0: return
    A,B,C=(BX-760,BEN_Y+900),(BX-520,BEN_Y-330),(BX+292,BEN_Y-352); f=lambda u:((1-u)**2*A[0]+2*u*(1-u)*B[0]+u*u*C[0],(1-u)**2*A[1]+2*u*(1-u)*B[1]+u*u*C[1])
    for i in range(34):
        u=i/34
        if u<p-.05: a,b=f(u),f(u+.014); g.line(*a,*b,INK,.85,w=6)
    x,y=f(p); s=1-spring(t-10.02,2.2,.4) if t>10.02 else 0; CRAFT.draw(g,x+wob(t,8,.5)*5,y+wob(t,9,.5)*6,lerp(620,372,p),lerp(-34,8,p)+3*s,.5)
    slip(g,ARR,BX-176,BEN_Y+378,-3,span(t,9.92,10.12,out),seed=8)
def s2(g,t):
    """Before launch: what they pictured. 3.2-9.3"""
    x,y,z,r=cam2(t); sx,sy,sr=shake(t,7.83,26,8,14,3)
    with g.at(540+sx,960+sy,z,r+sr,ax=x,ay=y):
        board(g)
        if t<5.1: launch(g,t); slip(g,D8,BX-226,4040,-3.5,span(t,3.52,3.72,out),seed=3); slip(g,D8b,BX+150,4082,1.6,span(t,3.62,3.86,out),seed=4)
        if t>4.4:
            sandben(g,t,BX,BEN_Y,BW)
            hand(g,WE,BX-436,BEN_Y-440,-5,span(t,5.10,5.62,linear),INK,'l',t)
            with g.at(BX+70,BEN_Y-462): AR1.draw(g,span(t,5.60,5.76),t,INK); AR1h.draw(g,span(t,5.74,5.86),t,INK)
            boot(g,t,BX,BEN_Y+40)
            arrive(g,t)
            q=0 if t>9.4 else spring(t-4.96,1.7,.68); d=span(t,9.12,9.34,inn)
            if q>0: sticker(g,t,BX+10,BEN_Y+1300+950*(1-q)+1100*d,.475,(1-q)*7-1.2)
    if 7.84<t<9.6: slip(g,AP,300-1500*span(t,9.20,9.52,inn),1105-700*span(t,9.20,9.52,inn),-4,span(t,8.34,8.54,out),seed=5)
    CAP2.strip(g,t,1500)
if __name__=='__main__':
    import sys; S=Stage(.5)
    if sys.argv[1]=='a': S.sheet(s2,[3.4,3.5,3.6,3.75,3.85,4.0,4.15,4.3,4.45,4.6,4.75,4.9,5.05,5.2],'s2a.jpg',cols=7,cw=270,n=4)
    if sys.argv[1]=='b': S.sheet(s2,[5.4,5.7,6.0,6.2,6.45,6.7,6.95,7.2,7.6,7.72,7.8,7.86,7.95,8.1,8.3,8.5,8.8,8.95,9.1,9.25],'s2b.jpg',cols=7,cw=270,n=4)
