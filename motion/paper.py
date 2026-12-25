"""Paper props made from real paper scans: sheets, prints, tape, scissor cut-outs."""
import cv2, numpy as np, os
from scipy.ndimage import gaussian_filter1d
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(HERE,'tex')
rd=lambda n:cv2.imread(os.path.join(T,n+'_1K-JPG_Color.jpg'))[...,::-1].astype(np.float32)/255
_c={}
def tex(n):
    if n not in _c: _c[n]=rd(n)
    return _c[n]
def tile(a,w,h,k=1.0,ox=0,oy=0):
    s=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); H,W=s.shape[:2]
    return s[(np.arange(h)+oy)%H][:,(np.arange(w)+ox)%W]
def hexc(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)],np.float32)
def stock(w,h,colour='#EEF0E2',fibre=1.0,crumple=.5,seed=1):
    """A flat sheet of paper with real fibre and faint creases."""
    r=np.random.default_rng(seed); f=tile(tex('Paper001'),w,h,1.0,int(r.integers(1000)),int(r.integers(1000))).mean(2)
    c=tile(tex('Paper003'),w,h,1.7,int(r.integers(1700)),int(r.integers(1700))).mean(2)
    f=(f-f.mean())*2.2*fibre; c=(c-c.mean())*.55*crumple
    lo=cv2.resize(r.normal(0,1,(9,7)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*.008
    return np.clip(hexc(colour)[None,None]*(1+f+c+lo)[...,None],0,1)
def edge(w,h,rough=1.6,seed=0,torn='',depth=16):
    """Alpha of a sheet: slightly uneven sides; `torn` lists sides ripped by hand (t b l r)."""
    r=np.random.default_rng(seed); a=np.ones((h,w),np.float32); Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    def prof(n,side):
        if side in torn:
            z=gaussian_filter1d(r.normal(0,1,n),22)*22**.5*depth*.55+gaussian_filter1d(r.normal(0,1,n),5)*5**.5*depth*.2+r.normal(0,1,n)*.9; return z-z.min()+2
        z=gaussian_filter1d(r.normal(0,1,n),60)*60**.5*rough*.5; return z-z.min()+1
    for side in 'tblr':
        n=w if side in'tb' else h; p=prof(n,side).astype(np.float32)
        d=Y-p[None] if side=='t' else (h-1-Y)-p[None] if side=='b' else X-p[:,None] if side=='l' else (w-1-X)-p[:,None]
        a=np.minimum(a,np.clip(d+.5,0,1))
    return a
def fibre_edge(rgb,al,torn_w=9,seed=0):
    """Torn paper shows a pale fibrous lip along the rip."""
    r=np.random.default_rng(seed); d=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,5)
    n=cv2.GaussianBlur(r.normal(0,1,al.shape).astype(np.float32),(0,0),2.2)*4; m=np.clip((torn_w+n*2.2-d)/2.5,0,1)[...,None]
    return rgb*(1-m)+np.clip(.965+n[...,None]*.012,0,1)*m
def grid(rgb,step=36,colour='#7FA58C',a=.42,major=5,x0=0,y0=0):
    o=rgb.copy(); h,w=o.shape[:2]; c=hexc(colour)
    for ax,n,off in((1,w,x0),(0,h,y0)):
        for i,p in enumerate(range(off%step,n,step)):
            k=((p-off)//step)%major==0; s=slice(p,p+(3 if k else 1)); al=a*(1.0 if k else .62)
            if ax: o[:,s]=o[:,s]*(1-al)+c*al*o[:,s]**.3
            else: o[s]=o[s]*(1-al)+c*al*o[s]**.3
    return o
def rgba(rgb,al): return np.dstack([np.clip(rgb*255+.5,0,255),np.clip(al*255+.5,0,255)]).astype(np.uint8)
def photo(img,w,border=26,seed=3,fade=.04,ink='#17191b',ratio=None):
    """A photographic print with a white border. img is RGB 0..1."""
    h=int(w*img.shape[0]/img.shape[1]) if not ratio else int(w*ratio); p=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
    W,H=w+2*border,h+2*border; s=stock(W,H,'#F7F6F1',.5,.25,seed); r=np.random.default_rng(seed)
    g=tile(tex('Paper001'),w,h,1,5,9).mean(2,keepdims=True); p=p*(1-fade)+fade*.9; p=np.clip(p*(1+(g-g.mean())*1.3),0,1)
    s[border:border+h,border:border+w]=p; e=edge(W,H,1.0,seed); d=cv2.distanceTransform((e>.5).astype(np.uint8),cv2.DIST_L2,3)
    return rgba(s*(1-.10*np.exp(-d/3))[...,None],e)
def cut(rgb,al,border=14,poly=3.2,seed=2,white='#F8F7F2',shade=.16):
    """Scissor cut-out: a white paper margin, cut in short straight snips, around the subject. rgb/al 0..1."""
    pad=border+10; rgb=cv2.copyMakeBorder(rgb,pad,pad,pad,pad,cv2.BORDER_REPLICATE); al=cv2.copyMakeBorder(al,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*border+1,)*2); m=cv2.dilate((al>.35).astype(np.uint8),k); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*border+9,)*2))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); h,w=al.shape; big=np.zeros((h*2,w*2),np.uint8)
    for c in cs:
        if cv2.contourArea(c)>900: cv2.fillPoly(big,[cv2.approxPolyDP(c,poly,True)*2],255,cv2.LINE_AA)
    e=cv2.resize(big,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    base=stock(w,h,white,.7,.2,seed); a=al[...,None]; o=base*(1-a)+rgb*a
    d=cv2.distanceTransform((e>.5).astype(np.uint8),cv2.DIST_L2,3); return rgba(o*(1-shade*np.exp(-d/2.2))[...,None],e)
def tape(w=230,h=70,seed=4,colour='#E9DDB4'):
    r=np.random.default_rng(seed); s=stock(w,h,colour,1.2,.6,seed); Y,X=np.mgrid[0:h,0:w]
    z=lambda:np.repeat(r.integers(0,9,h//5+1),5)[:h]; l,rr=z(),z(); a=np.clip(X-l[:,None],0,1)*np.clip(w-1-X-rr[:,None],0,1)
    s*=(1+.05*np.sin(X/7.0+r.normal(0,1,w)[None]*.5))[...,None]; return rgba(s,a*.80)
def shadow(al,blur=18,down=4,pad=80):
    """A soft shadow picture, stored small."""
    a=cv2.copyMakeBorder(al.astype(np.float32),pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0); a=cv2.resize(a,None,fx=1/down,fy=1/down,interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(a,(0,0),blur/down)
    return np.dstack([np.zeros((*a.shape,3),np.uint8),np.clip(a,0,255).astype(np.uint8)])
