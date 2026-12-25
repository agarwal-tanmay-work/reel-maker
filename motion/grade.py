"""Relight the speaker and the room separately. Works on uint8 RGB through lookup tables, so it is quick."""
import numpy as np, cv2
def curve(gain=1.0,toe=0.0,shoulder=.85,gamma=1.0,contrast=0.0):
    x=np.linspace(0,1,256); l=x**2.2*gain; l=np.where(l>shoulder,shoulder+(1-shoulder)*(1-np.exp(-(l-shoulder)/(1-shoulder))),l)
    y=np.clip(l,0,1)**(1/2.2*gamma); y=y+contrast*(y-.5)*(1-np.abs(2*y-1))*1.0; return np.clip(y*(1-toe)+toe*x,0,1)
def grade(im,gain,sat,wb,contrast,shadow=(0,0,0),high=(0,0,0)):
    c=curve(gain,contrast=contrast); o=np.empty_like(im)
    for i in range(3):
        y=np.clip(c*wb[i],0,1); y=y+shadow[i]*(1-y)**3+high[i]*y**2; o[...,i]=cv2.LUT(im[...,i],np.clip(y*255+.5,0,255).astype(np.uint8))
    if sat!=1:
        g=cv2.cvtColor(o,cv2.COLOR_RGB2GRAY); o=cv2.addWeighted(o,sat,cv2.merge([g,g,g]),1-sat,0)
    return o
HER = dict(gain=1.0, sat=1.0, wb=(1.0, 1.0, 1.0), contrast=.22, shadow=(.006, .008, .014), high=(.008, .003, -.010))
ROOM = dict(gain=.62, sat=.68, wb=(.95, .96, 1.05), contrast=.20, shadow=(.008, .011, .022), high=(0, 0, 0))


def tables(o):
    """The three 256-step lookup tables for a grade."""
    c, T = curve(o['gain'], contrast=o['contrast']), []
    for i in range(3):
        y = np.clip(c * o['wb'][i], 0, 1)
        y = y + o['shadow'][i] * (1 - y) ** 3 + o['high'][i] * y ** 2
        T.append((np.clip(y, 0, 1) * 255 + .5).astype(np.uint8))
    return T


def fit(frames, masks):
    """Exposure from the footage itself: lift a dim face, leave a well-lit one alone, keep the room a step darker."""
    y = np.concatenate([(f[..., 0] * .2126 + f[..., 1] * .7152 + f[..., 2] * .0722)[m > 200] for f, m in zip(frames, masks)]) / 255
    b = np.concatenate([(f[..., 0] * .2126 + f[..., 1] * .7152 + f[..., 2] * .0722)[m < 30] for f, m in zip(frames, masks)]) / 255
    face = float(np.percentile(y, 72))
    g = float(np.clip((.50 / max(face, .05)) ** 2.2, .85, 2.6))
    room = float(np.median(b)) if len(b) else .3
    r = float(np.clip((min(.26, room * 1.05) / max(room, .03)) ** 2.2, .25, 1.15))
    return dict(her=dict(HER, gain=round(g, 3)), room=dict(ROOM, gain=round(r, 3)))
