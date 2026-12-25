"""Checks a finished designed reel, then makes sheets to look at. Numbers first, eyes second."""
import json, os, re, subprocess, sys
import numpy as np
import cv2

SR = 16000


def sound(f, *flt):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', *flt, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def lag(a, b, t, d=2.2, reach=.12):
    """How late b is against a around time t, in ms, and how sure we are."""
    from scipy.signal import correlate
    i, j, w = int(t * SR), int((t + d) * SR), int(reach * SR)
    if i - w < 0 or j + w > len(b) or j > len(a):
        return None
    x, y = a[i:j], b[i - w:j + w]
    if np.sqrt((x ** 2).mean()) < 2e-3:
        return None
    c = correlate(y, x, 'valid', method='fft')
    n = np.sqrt(np.convolve(y ** 2, np.ones(len(x)), 'valid').clip(1e-9) * (x ** 2).sum())
    q = c / n
    return (q.argmax() - w) / SR * 1000, float(q.max())


def main(folder, video):
    v = video if os.path.isabs(video) else os.path.join(folder, video)
    bad = 0

    def line(ok, text):
        nonlocal bad
        bad += not ok
        print(('ok    ' if ok else 'LOOK  ') + text)
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,nb_read_packets:format=duration,size', '-of', 'json', v], capture_output=True, text=True).stdout)
    s = next(x for x in j['streams'] if x['codec_type'] == 'video')
    sec = float(j['format']['duration'])
    line((s['width'], s['height']) == ((540, 960) if 'preview' in os.path.basename(video) else (1080, 1920)) and s['r_frame_rate'] == '30/1', f"{s['width']}x{s['height']} at {s['r_frame_rate']} frames a second, {sec:.1f} s, {int(j['format']['size']) / 1e6:.0f} MB")
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    e = e[e.rindex('Summary:'):]
    I, pk = float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
    line(abs(I + 14) < 1.0 and pk <= -.9, f'loudness {I:.1f} LUFS (Instagram plays about -14), highest peak {pk:.1f} dB')
    src, dry = os.path.join(folder, 'edited', 'edited.mp4'), os.path.join(folder, 'mix-nomusic.wav')
    if os.path.exists(src):
        a, b = sound(src, '-af', 'highpass=f=150,lowpass=f=4000'), sound(dry if os.path.exists(dry) else v, '-af', 'highpass=f=150,lowpass=f=4000')
        L = [x for x in (lag(a, b, t) for t in np.linspace(1, max(1.1, len(a) / SR - 3.5), 9)) if x and x[1] > .35]
        if L:
            m = float(np.median([x[0] for x in L]))
            line(abs(m) < 12, f'voice is {abs(m):.0f} ms {"late" if m > 0 else "early"} against the lips ({len(L)} places checked)')
        else:
            line(False, 'could not compare the voice with the lips: check it by ear')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'scale=72:128:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    f = np.frombuffer(p.stdout.read(), np.uint8).reshape(-1, 128, 72).astype(np.float32)
    d1 = np.abs(np.diff(f, axis=0)).mean((1, 2))
    d2 = np.abs(f[2:] - f[:-2]).mean((1, 2))
    fl = [i + 1 for i in range(len(d2)) if min(d1[i], d1[i + 1]) > 14 and d2[i] < .35 * min(d1[i], d1[i + 1])]
    line(not fl, 'no stray single frames' if not fl else 'single frames that jump out and back at ' + ', '.join(f'{i / 30:.2f}' for i in fl[:8]) + ' (fine if it is a flash you meant)')
    dark = [i for i in range(len(f)) if f[i].max() < 26]
    runs = []
    for i in dark:
        if runs and i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    if runs:
        print('note  black from ' + ', '.join(f'{a / 30:.2f} to {b / 30 + 1 / 30:.2f}' for a, b in runs))
    still, k = [], 0
    for i, x in enumerate(list(d1) + [99]):
        if x < .25:
            k += 1
        else:
            if k >= 24:
                still.append((i - k, i))
            k = 0
    line(not still, 'something is always moving' if not still else 'nothing moves from ' + ', '.join(f'{a / 30:.1f} to {b / 30:.1f}' for a, b in still))
    big = [i + 1 for i in range(len(d1)) if d1[i] > 26 and (i == 0 or d1[i - 1] < .55 * d1[i])]
    print(f'note  {len(big)} hard changes of picture, one every {sec / max(1, len(big)):.1f} s')
    out = os.path.splitext(v)[0]
    n = int(np.ceil(sec / 11))
    for i in range(n):
        ss = i * 11
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', '11', '-i', v, '-vf',
                        f"fps=5,scale=186:-2:in_color_matrix=bt709:out_color_matrix=bt601,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='%{{pts\\:flt\\:{ss}}}':fontcolor=yellow:borderw=2:fontsize=17:x=4:y=4,tile=11x5:padding=3", '-frames:v', '1', '-q:v', '3', f'{out}-sheet{i + 1}.jpg'], check=True)
    print(f'{n} sheets to look at: {os.path.basename(out)}-sheet1.jpg ...')
    print('all good' if not bad else f'{bad} thing(s) to look into')


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]), sys.argv[2])
