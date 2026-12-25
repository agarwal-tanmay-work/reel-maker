"""Sound tools: cues placed on the reel's clock, a small synth for original music, ducking and mastering."""
import numpy as np, os, subprocess
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, lfilter, fftconvolve, resample_poly
SR=48000
HERE=os.path.dirname(os.path.abspath(__file__)); SFX=os.path.join(HERE,'sfx')
db=lambda d:10**(d/20)
_c={}
def load(f):
    if f not in _c:
        p=f if os.path.exists(f) else os.path.join(SFX,f+'.wav'); sr,x=wavfile.read(p); x=x.astype(np.float32)/(32768 if x.dtype==np.int16 else 1); x=np.repeat(x[:,None],2,1) if x.ndim==1 else x; assert sr==SR; _c[f]=x
    return _c[f]
def bp(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def fade(x,a=.003,b=.02):
    x=x.copy(); n=min(len(x)//2,max(1,int(a*SR))); m=min(len(x)//2,max(1,int(b*SR))); w=np.ones(len(x)); w[:n]=np.linspace(0,1,n); w[-m:]*=np.linspace(1,0,m)**1.5; return x*w[:,None]
def pitch(x,r): 
    if abs(r-1)<.005: return x
    n=int(len(x)/r); i=np.linspace(0,len(x)-1.001,n); k=i.astype(int); f=(i-k)[:,None]; return (x[k]*(1-f)+x[np.minimum(k+1,len(x)-1)]*f).astype(np.float32)
def ir(sec=1.6,seed=1,bright=5200,pre=.012):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; x=r.normal(0,1,(n,2))*np.exp(-6.2*t/sec)[:,None]; x=bp(x,160,bright,1); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return (x/np.sqrt((x**2).sum(0))).astype(np.float32)
ROOM,HALL=ir(.45,2,6500,.004),ir(2.8,3,4600,.02)
class Track:
    def __init__(s,sec): s.x=np.zeros((int(sec*SR)+SR,2),np.float32); s.n=int(sec*SR)
    def add(s,x,t,g=0.0,pan=0.0):
        i=int(round(t*SR)); x=x*db(g)*np.array([min(1,1-pan),min(1,1+pan)],np.float32)
        if i<0: x=x[-i:]; i=0
        m=min(len(x),len(s.x)-i)
        if m>0: s.x[i:i+m]+=x[:m]
    def cue(s,name,t,g=0.0,a=0.0,b=None,r=1.0,pan=0.0,lo=None,hi=None,fi=.003,fo=.03,peak=None,wet=0.0,rev=False):
        """name: recording; a..b: the part of it; r: speed; peak: put the loudest moment (seconds into the part) at t."""
        x=load(name)[int(a*SR):int(b*SR) if b else None]; x=pitch(x,r); x=x[::-1] if rev else x; x=bp(x,lo,hi) if lo or hi else x; x=fade(x,fi,fo)
        if wet: y=fftconvolve(np.vstack([x,np.zeros((len(ROOM),2),np.float32)]),ROOM,axes=0)[:len(x)+len(ROOM)]; y[:len(x)]+=x*(1-wet*.3); x=(y*np.array([1]) if wet>=1 else y*wet+np.vstack([x,np.zeros((len(ROOM),2),np.float32)])*(1-wet)).astype(np.float32)
        s.add(x,t-(peak/r if peak else 0),g,pan)
# ---------------------------------------------------------------- synth
def env(n,a,d,p=1.0): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)/d)**p
def boom(f0=95,f1=38,dur=1.3,d=.38,click=.35,seed=0):
    """A felt-it-in-the-chest hit: falling sine, a little drive, a soft knock at the front."""
    n=int(dur*SR); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*19); x=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,d); x=np.tanh(x*1.9)/1.25; r=np.random.default_rng(seed); k=bp(r.normal(0,1,(n,1)),120,1900)[:,0]*env(n,.0008,.018)*click; return np.repeat((x+k)[:,None],2,1).astype(np.float32)
def knock(seed=0,f=170,d=.05,g=1.0):
    n=int(.32*SR); r=np.random.default_rng(seed); t=np.arange(n)/SR; x=np.sin(2*np.pi*f*t*(1+.6*np.exp(-t*70)))*env(n,.001,d)+bp(r.normal(0,1,(n,1)),200,2600)[:,0]*env(n,.0006,.013)*.6; return np.repeat((x*g)[:,None],2,1).astype(np.float32)
def air(dur,peak=.6,lo=250,hi=5200,seed=0,shape=2.2):
    """A whoosh made from filtered air, loudest at `peak` of the way through."""
    n=int(dur*SR); r=np.random.default_rng(seed); x=r.normal(0,1,(n,2)); u=np.linspace(0,1,n); e=np.where(u<peak,(u/peak)**shape,((1-u)/(1-peak))**(shape*.8)); o=np.zeros((n,2)); K=6
    for k in range(K):
        c=lo*(hi/lo)**((k+.5)/K); y=bp(x,c/1.35,c*1.35,1); pos=(k+.5)/K; o+=y*(np.exp(-((u/peak if peak else u)-pos*1.05)**2/.12)*.8+.25)[:,None]
    o*=e[:,None]; return (o/np.abs(o).max()*.8).astype(np.float32)
def pluck(f,dur=1.4,bright=.5,damp=.996,seed=0,body=True):
    """A plucked string (Karplus-Strong): sounds like a muted guitar or harp rather than a beep."""
    n=int(dur*SR); r=np.random.default_rng(seed); N=SR/f-.5; I=int(N); fr=N-I; e=np.zeros(n); b=r.uniform(-1,1,I+1); b=lfilter([1-.75*(1-bright)],[1,-.75*(1-bright)],b); e[:I+1]=b-b.mean(); a=np.zeros(I+3); a[0]=1; a[I]-=damp*.5*(1-fr); a[I+1]-=damp*.5; a[I+2]-=damp*.5*fr; y=lfilter([1],a,e); y=bp(y[:,None],f*.7,5200)[:,0]; 
    if body: y=y+.35*bp(y[:,None],170,420)[:,0]
    y*=np.minimum(1,np.arange(n)/60)*np.minimum(1,(n-np.arange(n))/2400); return np.repeat((y/np.abs(y).max()*.7)[:,None],2,1).astype(np.float32)
def pad(freqs,dur,a=.8,rel=.8,cut=900,seed=0,move=.12):
    """A warm held chord: detuned saws through a slowly moving filter."""
    n=int(dur*SR); t=np.arange(n)/SR; r=np.random.default_rng(seed); o=np.zeros((n,2))
    for f in freqs:
        for ch in (0,1):
            for d in (-.004,0,.0045): ph=r.uniform(0,1); x=2*((f*(1+d+r.normal(0,.0006))*t+ph)%1)-1; o[:,ch]+=x
    lo=bp(o,45,cut*.6,2); hi=bp(o,45,cut*1.7,2); m=(.5+.5*np.sin(2*np.pi*move*t+seed))[:,None]; o=lo*(1-m*.6)+hi*m*.6; o*=(np.minimum(1,t/a)*np.minimum(1,(dur-t)/rel))[:,None]; return (o/np.abs(o).max()*.5).astype(np.float32)
def shaker(seed=0,g=1.0): n=int(.09*SR); r=np.random.default_rng(seed); x=bp(r.normal(0,1,(n,2)),5200,12500)*env(n,.012,.020)[:,None]; return (x*.5*g).astype(np.float32)
def kick(): return boom(125,46,.42,.13,.5,3)
N_=dict(C=0,Cs=1,D=2,Ef=3,E=4,F=5,Fs=6,G=7,Af=8,A=9,Bf=10,B=11)
def hz(n,o): return 440*2**((N_[n]+12*(o+1)-69)/12)
def follow(v,at=.012,rl=.22):
    """Loudness of the voice over time, for ducking."""
    e=np.abs(v).max(1); h=240; m=e[:len(e)//h*h].reshape(-1,h).max(1); o=np.zeros_like(m); y=0
    ka,kr=np.exp(-h/SR/at),np.exp(-h/SR/rl)
    for i,q in enumerate(m): y=q+(y-q)*(ka if q>y else kr); o[i]=y
    return np.interp(np.arange(len(e)),np.arange(len(o))*h,o)
def master(x,out,lufs=-14,ceiling=-1.3):
    """Bring the mix to Instagram's level: one clean gain change, then a gentle limiter for the peaks."""
    def loud(f): 
        t=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; t=t[t.rindex('Summary:'):]; import re; return float(re.search(r'I:\s+(-?[\d.]+)',t)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',t)[1]),float(re.search(r'LRA:\s+(-?[\d.]+)',t)[1])
    x=np.tanh(x*.9)/.9; wavfile.write('_m.wav',SR,x.astype(np.float32)); g=lufs-loud('_m.wav')[0]
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i','_m.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit={db(ceiling-.25):.4f}:attack=2:release=60:level=false,aresample={SR}','-c:a','pcm_s16le',out],check=True); L=loud(out)
        if abs(L[0]-lufs)<.25: break
        g+=lufs-L[0]
    return dict(loudness=L[0],peak=L[1],range=L[2])
