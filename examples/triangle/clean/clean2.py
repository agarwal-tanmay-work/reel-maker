"""Later takes, fast: Python only touches the caption box; ffmpeg lays the bare wall and the cleaned box over the original.  clean2.py T0 T1 OUT"""
import sys, subprocess, numpy as np, cv2
SRC = 'source/friend-original.mp4'; t0, t1, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
X, Y, W, H = 226, 1296, 600, 128; K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '3', '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC, '-vf', f'fps=30,crop={W}:{H}:{X}:{Y},scale=in_color_matrix=bt709:in_range=tv,format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
fc = (f'[0:v]fps=30[a];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[w];[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[b];'
      f'[a][w]overlay=0:0:eof_action=repeat[c];[c][b]overlay={X}:{Y}:eof_action=pass,format=nv12[v]')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-threads', '3', '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC, '-i', 'work/wall-b.png', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-filter_complex', fc, '-map', '[v]', '-r', '30', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'h264_qsv', '-global_quality', '15', '-preset', 'medium', out], stdin=subprocess.PIPE)
n = 0
while len(b := dec.stdout.read(W * H * 3)) == W * H * 3:
    c = np.frombuffer(b, np.uint8).reshape(H, W, 3); L = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.int16)
    m = ((L[..., 2] - 128) - 1.05 * np.maximum(L[..., 1] - 128, 0) > 11).astype(np.uint8); m[:14] = 0; m[-6:] = 0
    nn, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.isin(lab, [q for q in range(1, nn) if st[q, 4] > 18]).astype(np.uint8)
    if keep.sum() > 120:
        k = cv2.dilate(keep, K); q = cv2.inpaint(c, k, 6, cv2.INPAINT_TELEA); s = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.8)[..., None]
        c = np.clip(c * (1 - s) + (q + np.random.default_rng(n).normal(0, 1.4, (H, W))[..., None]) * s, 0, 255).astype(np.uint8)
    enc.stdin.write(c.tobytes()); n += 1
enc.stdin.close(); print(out, n, 'boxes, encoder said', enc.wait())
