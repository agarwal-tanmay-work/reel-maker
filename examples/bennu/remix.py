import sys, os, importlib.util
sys.argv = ['x']
import mix as X
from audio import *
from scipy.signal import sosfiltfilt
sys.path.insert(1, os.path.expanduser('~/.claude/skills/reel/motion'))
sp = importlib.util.spec_from_file_location('sk', os.path.expanduser('~/.claude/skills/reel/motion/soundkit.py')); sk = importlib.util.module_from_spec(sp); sp.loader.exec_module(sk)
V1 = X.V.x * sk.ride(X.V.x)[:, None].astype(np.float32)
e = np.clip(follow(V1) / .16, 0, 1); k = int(.08 * SR); e = np.maximum(e, np.r_[e[k:], np.zeros(k)])
# the real radio call gets its own fader: everything else steps back while mission control speaks
C = Track(X.END); lv = bp(load('seg/live.wav'), 150, 7500); C.add(fade(lv[int(7.36 * SR):int(11.32 * SR)], .05, 1.5), 36.40, 12.5)
C = C.x[:len(X.F.x)]; others = X.fx - C
T_ = np.arange(len(C)) / SR; e2 = np.clip(follow(C) / .30, 0, 1) * ((T_ > 36.42) & (T_ < 38.75))
pres = sosfiltfilt(butter(2, [1100, 3800], 'bp', fs=SR, output='sos'), C, axis=0).astype(np.float32)      # a little more consonant
fx = (others * (1 - .22 * e)[:, None] * (1 - .55 * e2)[:, None] + C + .45 * pres) * db(-5.5)
mus = sk.carve(X.music, np.maximum(e, e2)) * X.gate[:, None] * db(-3)
cut = lambda x: (x * X.end[:, None])[:int(X.END * SR)]
print('hard to hear:', sk.buried(V1, fx + mus) or 'nothing')
print('with music', master(cut(V1 + fx + mus), 'mix2.wav')); print('without', master(cut(V1 + fx), 'mix2_nomusic.wav'))
# the voice must not have moved in time against the old mix
from scipy.io import wavfile
a, b = (wavfile.read(f)[1].astype(np.float32).mean(1) for f in ('mix.wav', 'mix2.wav')); s0 = 13 * SR; n = 6 * SR
x, y = a[s0:s0 + n], b[s0:s0 + n]; c = [float((x[2000:-2000] * y[2000 + q:len(y) - 2000 + q]).sum()) for q in range(-600, 601)]; print('moved by', (int(np.argmax(c)) - 600) / SR * 1000, 'ms')
