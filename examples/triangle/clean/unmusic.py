"""Take the old background music out of the voice. The voice sits in the middle; the music is wider, so the side signal shows where the music is."""
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import stft, istft, butter, sosfiltfilt
from scipy.ndimage import uniform_filter, gaussian_filter
r, x = wavfile.read('work/a48.wav'); x = x.astype(np.float32) / 32768
M, S = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
N, H = 4096, 1024
f, t, m = stft(M, r, nperseg=N, noverlap=N - H); _, _, s = stft(S, r, nperseg=N, noverlap=N - H)
pm, ps = np.abs(m) ** 2, np.abs(s) ** 2
only = (t > 49.99) & (t < 50.5)                                              # the end card: music alone
ratio = gaussian_filter(np.log(pm[:, only].mean(1) + 1e-12) - np.log(ps[:, only].mean(1) + 1e-12), 6)
ratio = np.clip(ratio, 0, np.log(10 ** 1.9))
mu = np.exp(ratio)[:, None] * uniform_filter(ps, (3, 5))                      # how much music is in the middle, now
# a second guess that does not need the side signal: the level each frequency falls back to between words
fl = np.stack([np.percentile(pm[:, max(0, i - 70):i + 70], 12, axis=1) for i in range(0, pm.shape[1], 10)], 1)
fl = np.stack([np.interp(np.arange(pm.shape[1]), np.arange(0, pm.shape[1], 10), q) for q in fl]) * 1.6
noise = np.maximum(mu * 1.5, fl)
g = np.clip(1 - 1.7 * noise / (pm + 1e-12), .0, 1) ** .5
g = gaussian_filter(np.maximum(g, .06), (1.0, .8))
_, v = istft(m * g, r, nperseg=N, noverlap=N - H); v = v[:len(M)]
v = sosfiltfilt(butter(4, 95, 'hp', fs=r, output='sos'), v)
# between phrases, close the door gently
h = r // 100; e = np.sqrt((v[:len(v) // h * h].reshape(-1, h) ** 2).mean(1)); L = 20 * np.log10(e + 1e-7)
sp = np.percentile(L, 90); want = np.where(L > sp - 24, 0, np.maximum(-16, (L - (sp - 24)) * 1.2))
want = np.array([want[max(0, i - 4):i + 9].max() for i in range(len(want))]); want = np.convolve(np.pad(want, 6, 'edge'), np.hanning(13) / np.hanning(13).sum(), 'valid')
v = v * 10 ** (np.interp(np.arange(len(v)) / h, np.arange(len(want)) + .5, want) / 20)
v = v / np.abs(v).max() * .84
wavfile.write('work/voice.wav', r, np.stack([v, v], 1).astype(np.float32))
def q(z): 
    k = z[:len(z) // (h * 5) * h * 5].reshape(-1, h * 5); d = 20 * np.log10(np.sqrt((k ** 2).mean(1)) + 1e-7); return round(float(np.percentile(d, 90)), 1), round(float(np.percentile(d, 8)), 1)
print('before: loud, quiet', q(M[:int(49.8 * r)]), ' after:', q(v[:int(49.8 * r)]))
print('end card music before', round(20 * np.log10(np.sqrt((M[int(50.0 * r):int(50.5 * r)] ** 2).mean())), 1), 'after', round(20 * np.log10(np.sqrt((v[int(50.0 * r):int(50.5 * r)] ** 2).mean()) + 1e-7), 1))
