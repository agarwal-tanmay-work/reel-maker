import sys
from audio import *
END=41.0; V=Track(END); F=Track(END); M=Track(END); H=Track(END)
v=load('voice.wav'); V.add(v,-.0299,0)      # the clean-up filters delay the voice by just under a frame
rr=np.random.default_rng(6)
def slip(t,g=-9,p=0): F.cue('envelope',t-.02,g+10,.36,.72,r=1.15+.2*rr.random(),pan=p,wet=.25)
def paper(t,g=-6,p=0,r=1.0): F.cue('slide1',t-.05,g+12,.28,.95,r=r,pan=p,wet=.2); F.add(knock(3,120,.035,.6),t+.06,g-8,p)
def stroke(t,d=.14,g=-6,p=0,k=0): a=(.53,1.77,3.28,4.59,5.81,6.99)[k%6]; F.cue('circle2',t,g+13,a,a+.45,r=.45/d if .45/d<3.2 else 3.2,pan=p,fo=.02,lo=300)
def thud(t,g=-4,f=95,d=.38,s=0): F.add(boom(f,40,1.2,d,.45,s),t,g)
def whip(t,g=-10,d=.42,pk=.55,p=0,lo=260,hi=5600,s=1): F.add(air(d,pk,lo,hi,s),t-d*pk,g,p)
def write(t,d,g=-14,p=0): F.cue('scribble',t,g+4,.1+rr.random()*1.2,.1+1.3+d,pan=p,r=1.05,fo=.05,lo=500); 
def rocks(t,g=-6,n=1): 
    for i in range(n): a=(.42,.95,1.45)[i%3]; F.cue('gravel',t+i*.05,g,a,a+.17,r=.55+.35*rr.random(),pan=rr.uniform(-.5,.5),fo=.06,wet=.35)
# ------------------------------------------------ 1. hook
whip(.10,-13,.5,.25); whip(.80,-15,.3,.6); thud(.89,-3,110,.42); F.cue('hf_impact-bass-1',.89,-15,0,.9,fo=.7)
for i in range(5): F.add(knock(i,150+12*i,.03,.5),.90+i*.03,-13,-.4+.2*i)
paper(1.45,-5); 
for i,t in enumerate((1.62,1.80,1.98)): stroke(t,.13,-4,-.2,i)
F.cue('scribble',2.80,3,.08,.46,r=1.0,fo=.04); F.add(knock(9,110,.05,.7),2.88,-10)
F.add(air(.62,.78,200,7000,4,2.6),3.44-.62*.78,-7)
# ------------------------------------------------ 2. the plan
thud(3.45,-7,85,.22); paper(3.48,-6); 
for i in range(6): F.add(knock(20+i,190+9*i,.022,.5),3.47+i*.018,-14,-.5+.05*i); F.add(knock(30+i,170+9*i,.022,.5),3.75+i*.018,-14,.2+.05*i)
slip(3.60,-12,-.3); slip(3.74,-12,.3)
x=load('rocket')[:int(2.3*SR)].copy(); n=len(x); u=np.arange(n)/SR; x=x*(np.minimum(1,u/.10)*np.exp(-np.maximum(0,u-.85)*2.4))[:,None]; F.add(fade(bp(x,38,None),.01,.4),3.74,-1); F.add(boom(70,34,1.8,.8,.1,8),3.80,-8)
F.add(air(.9,.62,180,3600,7),4.72-.56,-11); F.cue('lines',4.86,5,.47,1.62,r=1.5,pan=.05,lo=250); paper(5.04,-10,.1); write(5.10,.5,-18,-.3); stroke(5.62,.12,-12,.2,3)
F.cue('sand2',5.98,8,.35,2.35,r=1.12,fi=.12,fo=.5,lo=350)
whip(7.74,-9,.3,.8,0,220,4200,9); thud(7.83,1,90,.5,5); rocks(7.83,0,2); F.cue('sand1',7.86,2,1.1,2.4,r=1.1,fi=.01,fo=.8,lo=600); paper(7.84,-6)
for t,p in ((8.10,-.5),(8.22,.5)): F.cue('tear1',t-.09,-6,.55,.66,r=1.25,pan=p,fo=.02); F.add(knock(40,230,.02,.5),t,-13,p)
F.cue('circle2',8.22,14,.53,1.02,r=1.15,lo=250); slip(8.44,-13,-.3)
for i in range(7): F.add(knock(50+i,140+9*i,.03,.5),8.80+i*.022,-14,-.45+.15*i)
paper(9.24,-7,-.4,1.2); whip(9.36,-9,.42,.5,-.3)
F.add(air(.8,.45,300,3000,11,1.6),9.72-.36,-19,.2); slip(10.0,-13,-.3); stroke(10.02,.1,-16,.4,2)
F.add(air(.62,.97,300,6500,12,3.2),10.97-.60,-13)
# ------------------------------------------------ 3. the rip
F.cue('tear1',10.95,7,.20,1.22,r=1.05,fo=.08); F.cue('tear3',10.96,4,.35,1.65,r=1.35,pan=-.3,fo=.2); thud(10.99,0,80,.75,6); F.cue('hf_impact-bass-2',10.99,-15,0,1.6,fo=1.3); whip(11.42,-10,.5,.4)
F.add(air(.95,.86,140,7000,14,2.8),12.72-.82,-5); F.cue('hf_whoosh-cinematic',12.72,-13,1.2,3.6,peak=1.3)
thud(12.72,0,95,.4,7); rocks(12.72,1,3); thud(13.18,0,105,.42,8); rocks(13.18,1,3); F.cue('hf_impact-bass-1',13.18,-14,0,.6,fo=.5); thud(13.64,-3,90,.3,9); rocks(13.64,1,3)
whip(14.14,-7,.36,.5); 
for i in range(7): F.add(knock(60+i,140+8*i,.03,.5),14.66+i*.016,-13,-.45+.15*i)
thud(14.72,-7,90,.3,10); F.cue('sand1',14.74,4,1.0,3.2,r=.9,fi=.03,fo=.7,lo=300)
for i in range(11): F.cue('gravel',14.74+i*.075+rr.uniform(0,.03),-7-i*.7,(.42,.95,1.45)[i%3],(.42,.95,1.45)[i%3]+.12,r=1.0+rr.random()*.9,pan=rr.uniform(-.7,.7),wet=.3)
# ------------------------------------------------ 4. looking for a place to land
F.add(knock(70,95,.05,.6),16.54,-15); paper(16.92,-7); F.cue('circle2',17.52,13,1.77,2.28,r=1.2,lo=250); paper(18.24,-13,0,1.3); whip(18.44,-11,.55,.55); F.cue('circle2',18.44,14,3.28,3.79,r=.74,lo=220); 
for i in range(4): F.add(knock(75+i,125+14*i,.05,.8),19.15+i*.03,-8)
thud(19.16,-9,95,.25); slip(20.04,-13,.3)
F.add(air(.62,.72,180,6500,16,2.4),20.74-.45,-6); thud(20.90,-3,95,.34,11); rocks(20.90,-6,1); F.add(air(.4,.4,500,3000,17),21.0,-21,.4); slip(21.74,-13)
F.add(air(.24,.9,300,3400,18),21.93-.21,-13); F.add(knock(80,240,.045,1.0),21.93,-3); rocks(21.93,-8,1); F.cue('sand2',21.95,-3,.9,1.6,r=1.3,fi=.01,fo=.4); F.add(air(.36,.25,400,4200,19),22.0,-15,.3); slip(22.74,-12)
def buzz(t,g=-15):
    n=int(.17*SR); u=np.arange(n)/SR; x=np.sign(np.sin(2*np.pi*98*u))*.6+np.sign(np.sin(2*np.pi*104*u))*.4; x=bp(x[:,None],70,900)[:,0]*env(n,.004,.09); F.add(np.repeat(x[:,None],2,1).astype(np.float32),t,g)
for i,(h,xx) in enumerate(((22.52,22.90),(22.96,23.34),(23.40,23.78),(23.88,24.52))):
    whip(h,-13,.24,.5,(-.2,-.5,.1,.5)[i],400,5200,20+i); F.add(knock(84+i,170,.03,.7),h+.11,-10,(-.2,-.5,.1,.5)[i]); stroke(xx,.075,-1,(-.2,-.5,.1,.5)[i],i); stroke(xx+.06,.075,-1,(-.2,-.5,.1,.5)[i],i+2); buzz(xx+.03,-14 if i<3 else -11)
whip(24.90,-13,.55,.5)
# ------------------------------------------------ 5. two metres
paper(25.44,-3,0,.85); whip(25.42,-9,.3,.6); 
for i in range(4): F.cue('shutter',25.60+i*.12,-10,.05,.26,r=1.0+.06*i,pan=(-.4,.4,-.4,.4)[i]); paper(25.60+i*.12,-11,(-.4,.4,-.4,.4)[i],1.4)
slip(26.02,-13); [stroke(26.04+i*.085,.07,-8,-.3+.1*i,i) for i in range(5)]; whip(26.72,-15,.2,.9); thud(26.78,-2,100,.3,12); paper(26.79,-6); slip(26.94,-12); write(27.0,.22,-15)
F.add(air(.62,.62,160,7500,24,2.3),27.76-.38,-4)
for i in range(13): F.add(knock(90+i,420+22*i,.010,.55),27.54+.34*(i/13)**.8,-13)
thud(27.88,1,100,.5,13); F.cue('hf_impact-bass-1',27.88,-14,0,.8,fo=.6)
for i in range(5): stroke(28.24+i*.06,.06,-15,.15,i)
write(28.56,.3,-17); F.add(knock(99,95,.05,.6),29.56,-15); stroke(30.24,.16,-9,.1,3); whip(30.88,-12,.5,.55); F.cue('hf_pop',31.0,-12,.08,.4,r=.8); write(31.12,.2,-18); slip(31.62,-13)
F.add(air(.5,.75,120,2800,26),32.88-.37,-9); thud(32.88,-1,85,.55,14); F.cue('circle2',32.86,10,.53,1.02,r=1.4)
# ------------------------------------------------ 6. for real
for i in range(11): F.cue('hf_key-press',34.02+i*.034-.075,-4,.07,.3,r=.95+.15*rr.random(),pan=-.2+.04*i)
write(34.40,.34,-11); F.add(knock(3,80,.08,.8),34.86,-6)
x=load('rocket')[int(5*SR):int(6.6*SR)]; F.add(fade(bp(x,30,220),.05,.05),34.86,-3); F.add(air(1.5,.985,120,6500,28,2.6),36.34-1.478,-9); F.cue('hf_riser',36.34,-15,2.2,4.4,peak=2.15)
for i in range(6): F.add(boom(60,42,.3,.09,.1,i),34.95+i*.235-.012*i*i,-8+i*.8)
thud(36.34,4,120,.9,15); F.cue('hf_impact-bass-2',36.34,-9,0,2.4,fo=2.0); rocks(36.34,4,3); F.cue('sand2',36.36,9,.9,2.8,r=.95,fi=.005,fo=1.0,lo=250); rocks(36.55,-2,3); F.cue('sand1',36.6,3,.8,2.6,r=1.2,fi=.1,fo=1.2,lo=700)
lv=bp(load('seg/live.wav'),150,7500); F.add(fade(lv[int(7.36*SR):int(11.32*SR)],.05,1.5),36.40,12.5)
thud(37.57,-5,95,.35,16); 
for i in range(3): F.add(knock(110+i,130,.05,.9),37.68+i*.03,-7)
slip(38.0,-12); slip(38.22,-13,.2)
whip(38.78,-8,.3,.7); thud(38.88,0,90,.32,17); paper(38.89,-3)
for i in range(3): stroke(39.02+i*.13,.10,-1,-.1,i); stroke(39.09+i*.13,.07,-5,-.1,i+3)
F.add(air(.8,.8,300,2600,30),39.36,-19,.4); write(39.52,.42,-9,.05); stroke(39.96,.13,4,-.2,1); F.add(knock(120,130,.08,1.0),40.0,-3); F.cue('gravel',40.0,-6,.95,1.12,r=1.1); F.cue('sand2',40.02,-4,.9,1.8,r=1.3,fi=.01,fo=.6)
# ------------------------------------------------ music
BPM=106.0; b=60/BPM
def P(t,n,o,g=-18,d=1.3,br=.45,p=0,dm=.9955): H.add(pluck(hz(n,o),d,br,dm,int(t*997)%9973),t,g+10,p); M.add(pluck(hz(n,o),d,br,dm,int(t*997)%9973),t,g+6,p)
def K(t,g=-14): M.add(kick(),t,g+6)
def SH(t,g=-24,p=.25): M.add(shaker(int(t*1000)%9999),t,g+8,p)
# hook: a low held note and a dry pulse
M.add(pad([hz('D',2),hz('A',2),hz('D',3)],3.5,.02,.5,500,1),0,-19)
for i in range(6): P(.89+i*b/1,('D','D','F','D','A','D')[i],3 if i!=4 else 2,-17,1.0,.25)
# the plan: bright, tidy, a little too confident
t0=3.45; seq=[('F',3),('C',4),('A',4),('C',4),('F',4),('C',4),('A',4),('C',5)]; ch=[('F','C','A','F'),('Bf','D','F','Bf'),('C','G','E','C'),('F','C','A','F')]
M.add(pad([hz('F',2),hz('C',3),hz('A',3)],3.0,.5,.8,1100,2),t0,-25); M.add(pad([hz('Bf',2),hz('D',3),hz('F',3)],2.4,.5,.6,1100,3),t0+4*b,-25); M.add(pad([hz('C',3),hz('E',3),hz('G',3)],2.3,.4,.05,1200,4),t0+8*b,-24)
i=0
while t0+i*b/2<10.90:
    t=t0+i*b/2; c=ch[(i//8)%3 if i<24 else 2]; arp=[(c[0],3),(c[1],4 if c[1] in('C','D') else 3),(c[2],4),(c[1],4)][i%4]; P(t,arp[0],arp[1],-15+(1.5 if i%4==0 else 0),.8,.55,(-.25,.25)[i%2],.993)
    if i%4==0: P(t,c[0],2,-13,1.0,.3,0,.994)
    SH(t,-22+(3 if i%2 else 0)); SH(t+b/4,-27)
    if i%4==0 and i>=8: K(t,-17)
    i+=1
# after the rip: nothing but weight
M.add(pad([hz('D',1),hz('D',2),hz('Af',2)],3.2,.05,.4,420,5),11.0,-12)
# the problem: a tense tick
t0=14.13; M.add(pad([hz('D',2),hz('F',3),hz('A',2)],6.7,.8,.5,620,6),t0,-19); i=0
while t0+i*b/2<20.6:
    t=t0+i*b/2; P(t,('D','D','A','D','F','D','A','D')[i%8],(3,3,2,3,3,3,2,3)[i%8],-18+(2 if i%4==0 else 0),.55,.28,(-.2,.2)[i%2],.990); SH(t+b/4,-26)
    if i%4==0: K(t,-15)
    i+=1
# hunting: just footsteps of a tune, room for the jokes
t0=20.90; M.add(pad([hz('G',1),hz('D',2)],4.6,.3,.4,420,7),t0,-19); i=0
while t0+i*b<25.2: t=t0+i*b; P(t,('G','D','Bf','D')[i%4],(2,3,3,3)[i%4],-15,.5,.35,0,.988); P(t+b/2,('D','G','D','G')[i%4],3,-20,.4,.3,.3,.988); K(t,-17) if i%2==0 else None; i+=1
# it works: the same tune climbs
t0=25.46; prog=[('D','F','A'),('Bf','D','F'),('F','A','C'),('C','E','G')]; i=0
for k,c in enumerate(prog): M.add(pad([hz(c[0],2),hz(c[1],3),hz(c[2],3)],4*b+.5,.25,.5,900+250*k,8+k),t0+k*4*b,-21+k*.6) if t0+k*4*b<33.5 else None
while t0+i*b/2<33.80:
    t=t0+i*b/2; c=prog[(i//8)%4]; k=min(3,i//8); P(t,c[(0,1,2,1)[i%4]],(3,4,4,4)[i%4] if c[(0,1,2,1)[i%4]] in('C','D','E','F') else 3,-17+k*.8,.8,.45+.05*k,(-.3,.3)[i%2],.993); SH(t,-24+k); SH(t+b/4,-27+k)
    if i%4==0: K(t,-14)
    if i%8==0: P(t,c[0],2,-12,1.6,.3,0,.996)
    i+=1
# touchdown: the chord opens up
for c,t,g in ((('D',2,'A',2,'D',3,'Fs',3,'A',3),36.36,-9),(('G',2,'D',3,'G',3,'B',3),37.57,-10)): M.add(pad([hz(c[j],c[j+1]) for j in range(0,len(c),2)],1.9,.03,.7,1900,int(t)),t,g)
for i in range(4): K(36.34+i*b,-9)
for i,(n,o) in enumerate((('D',4),('A',4),('D',5),('Fs',5),('A',4),('D',5),('G',4),('B',4))): P(36.40+i*b/2,n,o,-11,1.6,.6,(-.3,.3)[i%2],.9965)
for t,ns in ((38.88,(('D',3),('A',3),('Fs',4))),(40.03,(('D',2),('D',3),('A',3),('D',4),('Fs',4)))):
    for j,(n,o) in enumerate(ns): P(t+j*.018,n,o,-10,2.4 if t>40 else 1.0,.5,-.3+.15*j,.997)
# ------------------------------------------------ put together
wet=fftconvolve(H.x,HALL,axes=0)[:len(M.x)].astype(np.float32); music=M.x*.9+wet*.38; fw=fftconvolve(bp(F.x,180,None),HALL,axes=0)[:len(F.x)].astype(np.float32); fx=F.x+fw*.055
e=follow(V.x); duck=1-.50*np.clip(e/.16,0,1); fd=1-.22*np.clip(e/.16,0,1); T=np.arange(len(music))/SR
gate=np.ones(len(T)); gate*=1-np.clip((T-10.93)/.03,0,1)*(T<10.99); gate*=np.where((T>33.86)&(T<36.33),np.exp(-np.maximum(0,T-33.86)*7),1)
gate=gate*(1-.40*np.clip((T-36.42)/.05,0,1)*np.clip((37.75-T)/.25,0,1))      # the music steps back for the real call from mission control
end=np.clip((END-T)/.5,0,1)
def build(mus,out):
    x=V.x*1.0+fx*fd[:,None]*db(-5.5)+(music*(duck*gate)[:,None]*db(mus) if mus is not None else 0); return master((x*end[:,None])[:int(END*SR)],out)
if __name__=='__main__':
    print('with music',build(-3.0,'mix.wav')); print('without',build(None,'mix_nomusic.wav'))
    L=lambda x:20*np.log10(np.sqrt((x[:int(END*SR)]**2).reshape(-1,SR//2,2).mean((1,2)))+1e-6)
    a,b_,c=L(V.x),L(fx*fd[:,None]*db(-5.5)),L(music*(duck*gate)[:,None]*db(-3)); print('t   voice  fx  music'); [print('%4.1f %5.0f %5.0f %5.0f'%(i/2,a[i],b_[i],c[i])) for i in range(0,82,2)]
