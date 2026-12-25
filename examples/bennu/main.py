from s5 import *
END=41.0
def reel(g,t):
    c=shot(t)
    if c<3.12: return s1(g,t)
    if c<3.52:
        p=span(t,3.12,3.44,inn); q=span(t,3.26,3.50)
        if q<1:
            with g.at(540,1556,1+5.0*p,8*p,ax=540,ay=1556): s1(g,t)
        if q>0:
            z=lerp(.50,1,span(t,3.24,3.62,out))
            with g.layer(span(q,0,.75)):
                g.fill('#E3E6D8')
                with g.at(540,960,z,-7*(1-z)*2,ax=540,ay=960): s2(g,t)
        return
    if c<12.72: return s3a(g,t)
    if c<25.32: return mid(g,t)
    if c<25.52:
        s4b(g,t); y=1920*(1-span(t,25.32,25.52,bezier(.55,0,.2,1)))
        g.fill(shader=lin(0,y-190,0,y,[(0,'#000000',0),(1,'#000000',.55)]))
        with g.at(0,y):
            with g.clip(box=(0,0,1080,1960)): s5a(g,t)
        return
    last(g,t)
PAPER_T=((3.30,11.12),(25.42,27.55),(38.70,99))
def finish(t):
    pap=any(a<=t<b for a,b in PAPER_T); ca=0.0
    for t0,amp,dc in ((.88,5,9),(3.42,9,7),(7.83,6,9),(11.0,5,8),(12.72,14,9),(13.18,7,9),(13.64,7,9),(14.13,10,9),(14.72,5,9),(18.45,5,9),(20.72,13,8),(26.78,6,9),(27.70,13,6),(32.95,6,8),(36.34,22,5),(37.56,7,9),(38.88,5,9)):
        d=t-t0; ca+=amp*(math.exp(-dc*d) if d>=0 else math.exp(26*d))
    fl=.0 if t<36.33 else max(0,.80*(1-(t-36.33)/.13)); return dict(ca=(ca,ca*.25),vig=.11 if pap else .20,grain=.055 if pap else .070,flash=fl,fade=span(t,40.80,41.0) if False else 0)
if __name__=='__main__':
    import sys,time; A=sys.argv
    if A[1]=='r':   # render start end out scale
        k=float(A[5]); S=Stage(k,finish); enc=['-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p'] if len(A)<7 else ['-c:v','libx264','-preset','superfast','-crf','10','-pix_fmt','yuv420p']; S.render(reel,float(A[2]),float(A[3]),A[4],codec=enc)
    if A[1]=='s':   # sheet t0 t1 step out cols
        S=Stage(.5,finish); n=int(round((float(A[3])-float(A[2]))/float(A[4])))+1; S.sheet(reel,[float(A[2])+i*float(A[4]) for i in range(n)],A[5],cols=int(A[6]),cw=int(A[7]) if len(A)>7 else 230,n=4)
    if A[1]=='p': S=Stage(1.0,finish); S.still(reel,float(A[2]),A[3],n=8)
