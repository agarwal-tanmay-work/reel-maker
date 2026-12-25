"""Undo the old edit: take the burnt-in captions off, and put the bare wall back where pictures popped up.  clean.py plate | clean.py T0 T1 OUT"""
import sys, subprocess, numpy as np, cv2
SRC, W, H = 'source/friend-original.mp4', 1080, 1920
JOIN = 3.94                                     # a different take before this
def grab(t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(H, W, 3)
if sys.argv[1] == 'plate':
    from concurrent.futures import ThreadPoolExecutor
    a, b = [.02, .10, .18, 2.02, 2.08, 3.72, 3.80], [4.05, 5.7, 6.1, 10.6, 11.4, 15.3, 16.4, 17.6, 23.4, 24.2, 29.0, 31.8, 42.8, 48.3]
    with ThreadPoolExecutor(4) as ex: F = list(ex.map(grab, a + b))
    for n, k, y in (('a', F[:len(a)], 720), ('b', F[len(a):], 720)):
        m = np.median(np.stack([f[:y] for f in k]), 0).astype(np.uint8); np.save(f'work/wall-{n}.npy', m); cv2.imwrite(f'work/wall-{n}.jpg', cv2.resize(m, None, fx=.5, fy=.5))
        print(n, 'spread', np.stack([f[:560] for f in k]).astype(np.float32).std(0).mean().round(2))
    sys.exit()
t0, t1, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
wall = {n: np.load(f'work/wall-{n}.npy').astype(np.float32) for n in 'ab'}
def ramp(y0, y1): return np.clip((y1 - np.arange(720)) / (y1 - y0), 0, 1)[:, None, None].astype(np.float32)
R = dict(a=ramp(652, 672), b=ramp(604, 622))
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)); Y0, Y1, X0, X1 = 1296, 1424, 226, 826
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC, '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=nv12', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'h264_qsv', '-global_quality', '15', '-preset', 'medium', out], stdin=subprocess.PIPE)
def find(f):
    c = f[Y0:Y1, X0:X1]; L = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.int16); yel = (L[..., 2] - 128) - 1.05 * np.maximum(L[..., 1] - 128, 0)
    m = (yel > 11).astype(np.uint8); m[:14] = 0; m[-6:] = 0
    nn, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.isin(lab, [q for q in range(1, nn) if st[q, 4] > 18]).astype(np.uint8)
    return cv2.dilate(keep, K) if keep.sum() > 120 else None
i, fr, mk = 0, [], []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); n = 'a' if t0 + i / 30 < JOIN else 'b'
    top = f[:720].astype(np.float32); yy = slice(*((655, 690) if n == 'a' else (606, 640)))
    gl, gr = (np.clip(np.median(top[yy, q], (0, 1)) / np.maximum(np.median(wall[n][yy, q], (0, 1)), 1), .9, 1.1) for q in (slice(0, 210), slice(860, 1040)))
    gain = gl + (gr - gl) * np.clip((np.arange(W) - 210) / 650, 0, 1)[None, :, None]
    f[:720] = np.clip(top * (1 - R[n]) + wall[n] * gain * R[n], 0, 255).astype(np.uint8)
    i += 1
    if t0 >= JOIN - .02:                         # later takes: nothing to borrow, so write each frame as it comes
        k = find(f)
        if k is not None:
            c = f[Y0:Y1, X0:X1]; q = cv2.inpaint(c, k, 6, cv2.INPAINT_TELEA); s_ = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.8)[..., None]
            f[Y0:Y1, X0:X1] = np.clip(c * (1 - s_) + (q + np.random.default_rng(i).normal(0, 1.4, c.shape[:2])[..., None]) * s_, 0, 255).astype(np.uint8)
        enc.stdin.write(f.tobytes())
    else:
        fr.append(f); mk.append(find(f))
T = [t0 + j / 30 for j in range(i)]
# The first instant has no caption, so the real collar is visible there. The clip-on mic shows how the shirt moved since.
first = grab(0.0); MX0, MY0, MX1, MY1 = 562, 1352, 616, 1432
tm = cv2.cvtColor(first[MY0:MY1, MX0:MX1], cv2.COLOR_BGR2GRAY); src0 = first.astype(np.float32); last = [0.0, 0.0]
def mic(f):
    x, y = int(MX0 + last[0]) - 34, int(MY0 + last[1]) - 34; w = cv2.cvtColor(f[y:y + MY1 - MY0 + 68, x:x + MX1 - MX0 + 68], cv2.COLOR_BGR2GRAY)
    r = cv2.matchTemplate(w, tm, cv2.TM_CCOEFF_NORMED); _, v, _, (px, py) = cv2.minMaxLoc(r)
    sub = lambda l, c, r_: 0 if abs(l - 2 * c + r_) < 1e-6 else .5 * (l - r_) / (l - 2 * c + r_)
    dx = sub(r[py, px - 1], v, r[py, px + 1]) if 0 < px < r.shape[1] - 1 else 0; dy = sub(r[py - 1, px], v, r[py + 1, px]) if 0 < py < r.shape[0] - 1 else 0
    if v > .5: last[:] = [x + px + dx - MX0, y + py + dy - MY0]
    return v
for j, f in enumerate(fr):
    k = mk[j]; g = f.copy()
    if k is not None:
        c = f[Y0:Y1, X0:X1]; q = cv2.inpaint(c, k, 6, cv2.INPAINT_TELEA)
        if T[j] < JOIN:
            v = mic(f); M_ = np.float32([[1, 0, last[0]], [0, 1, last[1]]])
            p = cv2.warpAffine(src0, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[Y0:Y1, X0:X1]
            ok = (k == 0).astype(np.float32)[..., None]; d = np.clip(c.astype(np.float32) - p, -14, 14) * ok          # small difference in light
            p = p + cv2.GaussianBlur(d, (0, 0), 14) / (cv2.GaussianBlur(ok, (0, 0), 14)[..., None] + .02)
            q = np.clip(p, 0, 255)
            if j % 20 == 0: print(f'{T[j]:.2f}s mic {v:.2f} moved {last[0]:+.1f} {last[1]:+.1f}')
        s_ = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.8)[..., None]
        grain = np.random.default_rng(j).normal(0, 1.4, c.shape[:2])[..., None]
        g[Y0:Y1, X0:X1] = np.clip(c * (1 - s_) + (q + grain) * s_, 0, 255).astype(np.uint8)
    enc.stdin.write(g.tobytes())
enc.stdin.close(); enc.wait(); print(out, i, 'frames')
