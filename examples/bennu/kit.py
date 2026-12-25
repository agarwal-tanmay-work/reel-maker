"""Shared pieces for the reel: the speaker, hand-drawn marks, captions, sprites with shadows."""
from concurrent.futures import ThreadPoolExecutor
import json, glob
from fx import *
import paper as PP
import grade as GR
INK,PAPER,ORANGE,WHITE='#111317','#EDF0E1','#FF4A1C','#F6F5EF'
_pool=ThreadPoolExecutor(3)

# ---------------------------------------------------------------- speaker
def _tables(o):
    c=GR.curve(o['gain'],contrast=o['contrast']); T=[]
    for i in range(3):
        y=np.clip(c*o['wb'][i],0,1); y=y+o['shadow'][i]*(1-y)**3+o['high'][i]*y**2; T.append((np.clip(y,0,1)*255+.5).astype(np.uint8))
    return skia.TableColorFilter.MakeARGB(np.arange(256,dtype=np.uint8),*T) if hasattr(skia,'TableColorFilter') else None
def _sat(s): return tone(sat=s)
class Speaker:
    """Her frames on the reel's clock. k is the size (screen px per 4K px); (hx,hy) is where the head centre lands."""
    HEAD=(1200.0,760.0); D=os.environ.get('PLATES','pl'); P=(960 if D=='plh' else 1920)/2160
    def __init__(s):
        s.e=json.load(open('edl.json'))['edl']; s.her=skia.ColorFilters.Compose(_sat(GR.HER['sat']),_tables(GR.HER)); s.room=skia.ColorFilters.Compose(_sat(GR.ROOM['sat']),_tables(GR.ROOM))
        s.cache={}; s.tail=9
    def name(s,t):
        t=shot(t); p=s.e[0]
        for e in s.e:
            if t>=e['t']-1e-4: p=e
        n=round(p['dur']*FPS)+s.tail; return p['name'],int(clamp(math.floor((t-p['t'])*FPS+.5+1e-6),0,n-1))
    def _load(s,key):
        j='%s_%04d.jpg'%key; r=lambda d,f:cv2.imdecode(np.fromfile(f'{s.D}/{d}/{j}',np.uint8),f)
        return [Img.bgra(cv2.cvtColor(r('bg',1),cv2.COLOR_BGR2BGRA)),Img.bgra(cut_out(r('fg',1),r('al',0)))]
    def get(s,t):
        k=s.name(t)
        if k not in s.cache: s.cache[k]=_pool.submit(s._load,k)
        for q in(1,2):
            k2=s.name(t+q/FPS)
            if k2 not in s.cache: s.cache[k2]=_pool.submit(s._load,k2)
        while len(s.cache)>5: s.cache.pop(next(iter(s.cache)))
        return s.cache[k].result() if k in s.cache else s._load(k)
    def _at(s,g,k,hx,hy,r=0): return g.at(hx,hy,k/s.P,r,ax=s.HEAD[0]*s.P,ay=s.HEAD[1]*s.P)
    def room_(s,g,t,k,hx,hy,blur=7,a=1.0,r=0,gain=1.0,fade=None):
        im=s.get(t)[0]; f=skia.ColorFilters.Compose(tone(gain=gain),s.room) if gain!=1 else s.room
        with g.layer(a):
            with s._at(g,k,hx,hy,r): g.c.drawImage(im.im,0,0,SMOOTH,P(cf=f,filt=skia.ImageFilters.Blur(blur*s.P*1.125,blur*s.P*1.125,skia.TileMode.kClamp) if blur else None))
            if fade: g.fill(shader=lin(0,fade[0],0,fade[1],[(0,'#000000',0),(1,'#000000',1)]),blend='keep')
    def her_(s,g,t,k,hx,hy,a=1.0,r=0,gain=1.0,cf=None,blend=None,filt=None):
        im=s.get(t)[1]; c=cf or (skia.ColorFilters.Compose(tone(gain=gain),s.her) if gain!=1 else s.her)
        with s._at(g,k,hx,hy,r): g.c.drawImage(im.im,0,0,SMOOTH,P(a=a,cf=c,blend=blend,filt=filt))
    @staticmethod
    def low(k): return 1920-1400*k      # head height that keeps the shot's bottom edge on the frame's bottom

# ---------------------------------------------------------------- pictures with a shadow
class Sprite:
    def __init__(s,name,blur=20):
        a=cv2.imdecode(np.fromfile(name if os.path.exists(name) else f'art/{name}.png',np.uint8),-1); s.im=Img(a[...,[2,1,0,3]]); s.w,s.h=s.im.w,s.im.h; s.sh=Img(PP.shadow(a[...,3],blur),premul=True); s.near=Img(PP.shadow(a[...,3],5),premul=True)
    def draw(s,g,x,y,w,r=0,lift=.25,a=1.0,ax=.5,ay=.5,cf=None,shade=.42,filt=None):
        """lift 0 = lying on the desk, 1 = held above it."""
        k=w/s.w
        with g.at(x,y,k,r,ax=s.w*ax,ay=s.h*ay):
            q=4.0; pad=80; rr=math.radians(r); dx,dy=(6+46*lift)/k,(9+72*lift)/k; dx,dy=dx*math.cos(rr)+dy*math.sin(rr),-dx*math.sin(rr)+dy*math.cos(rr)
            for im,al,m in ((s.near,shade*.9*(1-lift),.25),(s.sh,shade*(1-.45*lift),1.0)):
                if al>0.01: g.c.drawImageRect(im.im,skia.Rect.MakeWH(im.w,im.h),skia.Rect.MakeXYWH(-pad+dx*m,-pad+dy*m,im.w*q,im.h*q),SMOOTH,P(a=clamp(al*a)))
            g.c.drawImageRect(s.im.im,skia.Rect.MakeWH(s.w,s.h),skia.Rect.MakeWH(s.w,s.h),SMOOTH,P(a=a,cf=cf,filt=filt))

# ---------------------------------------------------------------- marks drawn by hand
_r=np.random.default_rng(3)
def _tooth():
    n=_r.normal(0,1,(512,512)).astype(np.float32); from scipy.ndimage import gaussian_filter as gf
    n=gf(n,1.0,mode='wrap')*3.2+gf(n,3.2,mode='wrap')*7; a=np.clip(.80+n*.34,0,1); a=np.where(a>.42,np.clip(a*1.25,0,1),a*.35)
    return Img(np.dstack([np.full((512,512,3),255,np.uint8),(a*255).astype(np.uint8)]))
TOOTH=_tooth()
class Mark:
    """A marker or grease-pencil stroke. pts = the centre line; p draws it on; it 'boils' slightly like hand animation."""
    def __init__(s,pts,w=12,seed=0,wob=1.6,taper=.35):
        pts=np.asarray(pts,np.float64); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; s.L=d[-1]; n=max(8,int(s.L/7)); u=np.linspace(0,d[-1],n); base=np.c_[np.interp(u,d,pts[:,0]),np.interp(u,d,pts[:,1])]; s.v=[]
        for b in range(3):
            r=np.random.default_rng(seed*31+b); from scipy.ndimage import gaussian_filter1d as g1
            j=np.c_[g1(r.normal(0,1,n),6),g1(r.normal(0,1,n),6)]*wob*2.6; ww=w*(1+g1(r.normal(0,1,n),5)*.55); e=np.minimum(np.linspace(0,1,n),np.linspace(1,0,n))*s.L; ww=ww*np.clip(e/(w*1.4),taper,1)**.6; s.v.append((base+j,ww/2))
    def path(s,p=1.0,t=0.0,fps=9,a=0.0):
        c,w=s.v[int(t*fps)%3]; n=len(c); i1=clamp(p)*(n-1); i0=int(clamp(a)*(n-1)); m=int(i1)
        if m-i0<1: return None
        q=c[i0:m+1]; ww=w[i0:m+1]
        if m<n-1: q=np.vstack([q,lerp(tuple(c[m]),tuple(c[m+1]),i1-m)]); ww=np.r_[ww,w[m+1]]
        tg=np.gradient(q,axis=0); tg/=np.maximum(np.hypot(*tg.T),1e-6)[:,None]; nm=np.c_[-tg[:,1],tg[:,0]]*ww[:,None]; L,R=q+nm,q-nm; z=skia.Path(); z.moveTo(*map(float,L[0]))
        for k in range(1,len(L)): z.lineTo(float(L[k,0]),float(L[k,1]))
        for k in range(len(R)-1,-1,-1): z.lineTo(float(R[k,0]),float(R[k,1]))
        z.close(); z.addCircle(float(q[-1,0]),float(q[-1,1]),float(ww[-1])); z.addCircle(float(q[0,0]),float(q[0,1]),float(ww[0])); return z
    def draw(s,g,p=1.0,t=0.0,c=ORANGE,a=1.0,grain=True,back=0.0,fps=9):
        z=s.path(p,t,fps,back)
        if z is None or a<=0: return
        z.setFillType(skia.PathFillType.kWinding)
        if grain: g.c.drawPath(z,P(a=a,shader=TOOTH.shader(k=.9),cf=skia.ColorFilters.Blend(col(c).toColor(),skia.BlendMode.kSrcIn)))
        else: g.path(z,c,a)
def tick(x,y,s=40): return [(x-.42*s,y-.02*s),(x-.12*s,y+.32*s),(x+.05*s,y+.08*s),(x+.55*s,y-.62*s)]
def cross(x,y,s=60): return [(x-s*.5,y-s*.48),(x+s*.5,y+s*.5)],[(x+s*.5,y-s*.5),(x-s*.48,y+s*.52)]
def ring(x,y,r,ry=None,start=-100,over=18,n=90):
    a=np.radians(np.linspace(start,start+360+over,n)); g=np.linspace(0,1,n); q=(1+.018*np.sin(a*2+1)+.02*g); return np.c_[x+r*q*np.cos(a),y+(ry or r)*q*np.sin(a)]
def scribble(x0,y0,x1,y1,n=5):
    P_=[]; 
    for i in range(n+1):
        q=i/n; P_.append((lerp(x0,x1,q)-(x1-x0)*.03,y1 if i%2 else y0)); 
    o=[]
    for a,b in zip(P_,P_[1:]):
        for q in np.linspace(0,1,14,endpoint=False): o.append((lerp(a[0],b[0],q),lerp(a[1],b[1],.5-.5*math.cos(math.pi*q))))
    return o+[P_[-1]]

# ---------------------------------------------------------------- type
LG=Face('LeagueGothic.ttf',wdth=100); LGc=Face('LeagueGothic.ttf',wdth=78); AR=Face('Archivo.ttf',wdth=88,wght=720); TY=Face('CourierPrime-B.ttf'); HN=Face('CoveredGrace.ttf')
class Caption:
    """Phrases that build word by word. items: [(start, end, 'words here', [time of each word])]"""
    def __init__(s,items,face=AR,size=58): s.i=items; s.f=face; s.z=size
    def draw(s,g,t,y=1508,c=WHITE,shadow=True,x=W/2,plate=0.0):
        for t0,t1,txt,tw in s.i:
            if not (t0-.02<=t<t1): continue
            ws=txt.split(' '); R=[s.f.run(w,s.z) for w in ws]; sp=s.z*.27; tot=sum(r.w for r in R)+sp*(len(R)-1); k=min(1,930/tot); q=x-tot*k/2; o=1-span(t,t1-.07,t1)
            if plate>0: g.box(x-tot*k/2-10,y-s.z*.78,x+tot*k/2+10,y+s.z*.16,'#000000',plate*o*span(t,t0-.02,t0+.06),rr=30,blur=26)
            for r,a0 in zip(R,tw):
                p=span(t,a0-.05,a0+.09,out_soft)
                if p>0:
                    with g.at(q,y+16*(1-p),k):
                        if shadow: g.text(r,0,3,'#000000',.55*p*o,'l',blur=9); g.text(r,0,2,'#000000',.35*p*o,'l',blur=2)
                        g.text(r,0,0,c,p*o,'l')
                q+=(r.w+sp)*k
    def strip(s,g,t,y=1508,x=W/2,c='#FAF9F3',ink=INK):
        """The same caption typed onto a strip of paper that grows with every word."""
        for t0,t1,txt,tw in s.i:
            if not (t0-.02<=t<t1): continue
            ws=txt.split(' '); R=[s.f.run(w,s.z) for w in ws]; sp=s.z*.27; tot=sum(r.w for r in R)+sp*(len(R)-1); k=min(1,900/tot); px,h=24,s.z*1.34; w=0.0; q=0.0
            for i,(r,a0) in enumerate(zip(R,tw)):
                q+=r.w+(sp if i else 0); w=lerp(w,q,span(t,a0-.07,a0+.06,out_soft)) if t<a0+.06 else q
            if w<8: return
            rr=(rnd('cs',t0)-.5)*1.5; o=span(t,t1-.05,t1,inn)
            with g.at(x-tot*k/2,y+30*o,k,rr):
                z=[rnd('ce',t0,i)*4-2 for i in range(4)]; p=skia.Path(); T,B=-s.z*.96,-s.z*.96+h; p.addPoly([skia.Point(-px,T+z[0]),skia.Point(w+px,T+z[1]),skia.Point(w+px+z[2],B+z[2]),skia.Point(-px+z[3],B+z[3])],True)
                with g.at(4,8): g.path(p,'#000000',.38*(1-o),blur=9)
                with g.at(1.5,2.5): g.path(p,'#000000',.30*(1-o),blur=1.6)
                g.path(p,c,1-o); q=0.0
                with g.clip(p):
                    for r,a0 in zip(R,tw):
                        e=span(t,a0-.05,a0+.08,out_soft); g.text(r,q,14*(1-e),ink,e*(1-o),'l'); q+=r.w+sp
