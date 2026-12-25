"""The cut: drop one filler line, and leave a second of air after "impossible" for the triangle to fall open."""
import json, subprocess, numpy as np
from scipy.io import wavfile
F = 30
#        from-frame, to-frame (clip) ; hold = repeat the last frame that many times
CUT = [(0, 120, 0), (195, 1466, 30), (1467, 1492, 28)]
r, v = wavfile.read('work/voice.wav'); v = v[:, 0].astype(np.float32); s = r // F
env = lambda a, b: ' '.join(f'{20*np.log10(np.sqrt((v[int(q*r):int((q+.02)*r)]**2).mean())+1e-6):.0f}' for q in np.arange(a, b, .02))
print('around 3.86-4.10:', env(3.86, 4.10)); print('around 6.40-6.64:', env(6.40, 6.64)); print('around 48.70-49.0:', env(48.70, 49.0))
A, vf, n, at = [], [], 0, []
for i, (a, b, h) in enumerate(CUT):
    x = v[a * s:b * s].copy(); k = int(.012 * r)
    if i == 0: e = int(3.965 * r); x[e:] = 0; x[e - k:e] *= np.linspace(1, 0, k)
    x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    A += [x, np.zeros(h * s, np.float32)]; at.append((a / F, b / F, (n - a) / F)); n += b - a + h
    vf.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS' + (f',tpad=stop_mode=clone:stop_duration={h / F}' if h else '') + f'[v{i}]')
y = np.concatenate(A); wavfile.write('work/cut.wav', r, np.stack([y, y], 1)); END = n / F; print('length', END, 'moves', at)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'clip.mp4', '-i', 'work/cut.wav', '-filter_complex', ';'.join(vf) + ';' + ''.join(f'[v{i}]' for i in range(len(vf))) + f'concat=n={len(vf)}:v=1:a=0,fps=30[v]', '-map', '[v]', '-map', '1:a',
                '-c:v', 'h264_qsv', '-global_quality', '15', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', 'edited/edited.mp4'], check=True)
d = json.load(open('work/transcript.json', encoding='utf-8')); FIX = {('take', 28): 'check', ('properties', 15): "property's", ('builders', 28): "builder's", ('hard', 44): 'hard-earned', ('Well', 34): 'Well,'}
W = []
for w in d['words']:
    t0, t1 = w['start'], w['end']; m = next(((a, b, o) for a, b, o in at if a - .02 <= t0 < b), None)
    if m is None or (4.0 <= t0 < 6.5): continue
    txt = w.get('w', '').strip(); txt = FIX.get((txt, int(t0)), txt)
    if txt == 'earned': W[-1]['end'] = round(t1 + m[2], 2); continue
    W.append(dict(word=txt, raw=w.get('w', '').strip(), start=round(max(0, t0 + m[2]), 2), end=round(t1 + m[2], 2)))
json.dump(dict(span=[0, round(END, 2)], cuts=[4.0, 46.37, 47.37], words=W), open('words.json', 'w', encoding='utf-8'), indent=1)
print(' '.join(f"{w['word']}[{w['start']}]" for w in W))
