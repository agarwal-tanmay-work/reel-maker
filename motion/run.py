"""Make a designed reel from FOLDER/scenes.py (and FOLDER/sound.py).

  run.py FOLDER plates [VIDEO]              cut the speaker out of every frame (default edited/edited.mp4, else clip.mp4)
  run.py FOLDER sheet T0 T1 STEP OUT.jpg    a sheet of moments, quick and half size        [--cols 8]
  run.py FOLDER still T OUT.jpg             one frame at full size
  run.py FOLDER cover T [OUT.jpg]           the cover: draws cover(g, t) from scenes.py with their face at time T
  run.py FOLDER sound                       run sound.py -> mix.wav and mix-nomusic.wav
  run.py FOLDER preview                     the whole reel at half size, with sound -> preview.mp4
  run.py FOLDER final                       the whole reel at full size -> final.mp4 and final-nomusic.mp4
  run.py FOLDER patch T0 T1 [T0 T1 ...]     after a small change: draw only those seconds again and rebuild both files
  run.py FOLDER mix                         after a change to the sound only: put the new sound under the same picture
  run.py FOLDER check [VIDEO]               voice against lips, loudness, flash frames, plus sheets to look at

scenes.py must define  reel(g, t)  and  END , and may define  finish(t)  and  cover(g, t).
"""
import argparse, importlib.util, json, math, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def ff(*a, **k):
    return subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True, **k)


def scenes(folder):
    os.environ['REEL_FOLDER'] = folder
    os.chdir(folder)
    sys.path.insert(1, folder)
    spec = importlib.util.spec_from_file_location('scenes', os.path.join(folder, 'scenes.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def empty_room(out, n):
    """The room without the person: what is seen behind them at other moments, and a soft guess for what never is."""
    import cv2, numpy as np
    tot = cnt = None
    for i in range(0, n, max(1, n // 40)):
        r = lambda d, f: cv2.imdecode(np.fromfile(os.path.join(out, 'half', d, '%05d.jpg' % i), np.uint8), f)
        im, a = r('room', 1).astype(np.float32), r('edge', 0)
        m = (cv2.dilate(a, np.ones((25, 25), np.uint8)) < 20).astype(np.float32)[..., None]
        tot, cnt = (im * m, m) if tot is None else (tot + im * m, cnt + m)
    v, w = tot, np.minimum(cnt, 1)
    v = v / np.maximum(cnt, 1)
    fill, k = v * w, w
    for s in (9, 21, 45, 90, 180):                       # let the surroundings flow into the gap, near ones first
        b, c = cv2.GaussianBlur(v * w, (0, 0), s), cv2.GaussianBlur(w, (0, 0), s)
        c = c[..., None] if c.ndim == 2 else c
        g = b / np.maximum(c, 1e-3)
        u = np.clip((c - .06) / .1, 0, 1) * (1 - k)
        fill, k = fill + g * u, k + u
    mean = (tot.sum((0, 1)) / max(1.0, float(cnt.sum()))) * .8
    fill = fill + mean * (1 - k)
    soft = cv2.GaussianBlur(w, (0, 0), 6)
    soft = (soft[..., None] if soft.ndim == 2 else soft) * w
    cv2.imencode('.jpg', np.clip(v * soft + fill * (1 - soft), 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(os.path.join(out, 'empty.jpg'))


def plates(folder, video=None):
    """Free video matting (RobustVideoMatting) on the processor. Holds steady from frame to frame and keeps hair."""
    from concurrent.futures import ThreadPoolExecutor
    import cv2, numpy as np, onnxruntime as ort
    import grade
    video = video or next(p for p in (os.path.join(folder, 'edited', 'edited.mp4'), os.path.join(folder, 'clip.mp4')) if os.path.exists(p))
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', video], capture_output=True, text=True).stdout)
    w, h, sec = j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])
    if h > 1920:
        w, h = round(w * 1920 / h / 2) * 2, 1920
    out = os.path.join(folder, 'plates')
    for d in ('room', 'her', 'edge'):
        os.makedirs(os.path.join(out, d), exist_ok=True)
        os.makedirs(os.path.join(out, 'half', d), exist_ok=True)
    mh = 1152 if h >= 1152 else h // 32 * 32
    mw = round(w * mh / h / 32) * 32
    so = ort.SessionOptions()
    so.intra_op_num_threads = 4
    net = ort.InferenceSession(os.path.join(HERE, 'models', 'rvm_mobilenetv3_fp32.onnx'), so, providers=['CPUExecutionProvider'])
    # start a few frames early so the cut-out has settled by frame 0
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps=30,scale={w}:{h}:flags=bicubic', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    size, jobs, pool = w * h * 3, [], ThreadPoolExecutor(3)

    def save(path, a, q):
        cv2.imencode('.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, q])[1].tofile(path)

    def post(i, im, a, f):
        a = np.clip(cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
        f = cv2.resize(f, (w, h), interpolation=cv2.INTER_LINEAR) * 255
        m = np.clip((a - .90) / .09, 0, 1)[..., None]
        her = np.clip(f * (1 - m) + im * m, 0, 255).astype(np.uint8)
        for d, x, q in (('room', im, 90), ('her', her, 93), ('edge', (a * 255).astype(np.uint8), 94)):
            save(os.path.join(out, d, '%05d.jpg' % i), x, q)
            save(os.path.join(out, 'half', d, '%05d.jpg' % i), cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 90)
    r, i, t0, warm, keep = [np.zeros((1, 1, 1, 1), np.float32)] * 4, 0, time.time(), [], []
    ds = np.array([min(1.0, 400 / max(mw, mh))], np.float32)

    def infer(im, r):
        x = np.ascontiguousarray(cv2.resize(im, (mw, mh), interpolation=cv2.INTER_AREA)[..., ::-1].transpose(2, 0, 1)[None]).astype(np.float32) / 255
        f, a, *r = net.run(None, dict(src=x, r1i=r[0], r2i=r[1], r3i=r[2], r4i=r[3], downsample_ratio=ds))
        return a[0, 0].copy(), np.ascontiguousarray(f[0].transpose(1, 2, 0)[..., ::-1]), r
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        if i == 0:
            for _ in range(4):
                _, _, r = infer(im, r)
        a, f, r = infer(im, r)
        if i % 12 == 0:
            keep.append((cv2.resize(im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA)))
        jobs.append(pool.submit(post, i, im, a, f))
        while len(jobs) > 5:
            jobs.pop(0).result()
        i += 1
        if i % 150 == 0:
            print(f'{i} of about {round(sec * 30)} frames, {time.time() - t0:.0f} s', flush=True)
    for q in jobs:
        q.result()
    # where the head is and how big: hair top from the cut-out, face from the picture
    det = cv2.FaceDetectorYN.create(os.path.join(HERE, 'models', 'yunet.onnx'), '', (320, 320), .6)
    box, tops, side = [], [], 0
    for im, a in keep:
        det.setInputSize((im.shape[1], im.shape[0]))
        fs = det.detect(im)[1]
        rows = np.where((a > .5).sum(1) > w / 4 * .06)[0]
        side += (a[h // 8:, :3].max() > .5) or (a[h // 8:, -3:].max() > .5)
        if fs is not None and len(rows):
            q = max(fs, key=lambda v: v[2] * v[3])
            box.append((q[0] + q[2] / 2, q[9], q[1] + q[3]))        # middle of the face, tip of the nose, chin
            tops.append(rows[0])
    if box:
        cx, cy, chin = np.median(np.array(box), 0) * 4
        top = float(np.median(tops)) * 4
        head = [round(float(cx), 1), round(float(cy), 1), round(float(max(chin - top, 60)), 1)]
    else:
        head = [w / 2, h * .36, h * .30]
        print('no face found: guessing where the head is. Look at a sheet before going on.')
    m = dict(w=w, h=h, n=i, head=head, touches=bool(side > len(keep) * .2), source=os.path.basename(video),
             grade=grade.fit([k[0][..., ::-1] for k in keep], [(k[1] * 255).astype(np.uint8) for k in keep]))
    json.dump(m, open(os.path.join(out, 'plates.json'), 'w'), indent=1)
    empty_room(out, i)
    tiles = []
    for im, a in keep[::max(1, len(keep) // 8)][:8]:
        A = a[..., None]
        x = np.hstack([im, (im * A + np.array([60, 150, 40]) * (1 - A)).astype(np.uint8)])
        tiles.append(cv2.resize(x, (360, round(360 * x.shape[0] / x.shape[1]))))
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(os.path.join(folder, 'plates-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)]))
    print(f"{i} frames in {time.time() - t0:.0f} s. Head {head[2] / h:.0%} of the frame height, {'shoulders reach the sides' if m['touches'] else 'clear of the sides'}. Look at plates-sheet.jpg")


def halves(folder, k, names, fast):
    """Two parts at once: that is as much as 8 GB of memory likes."""
    m = scenes(folder)
    cut = float(round(m.END / 2))                                   # whole seconds, so `patch` can swap any second later
    env = dict(os.environ, REEL_HALF='1' if fast else '0')
    ps = [subprocess.Popen([sys.executable, os.path.join(HERE, 'run.py'), folder, '_part', str(a), str(b), n, str(k)], env=env) for (a, b), n in zip(((0, cut), (cut, m.END)), names)]
    if any([p.wait() for p in ps]):
        sys.exit('a part failed to render: see the message above')
    with open('_join.txt', 'w') as f:
        f.writelines(f"file '{n}'\n" for n in names)
    return m


def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return int(r.stdout.strip().strip(','))


MASTER = '-c:v libx264 -preset superfast -crf 10 -g 30 -keyint_min 30 -sc_threshold 0 -bf 0 -pix_fmt yuv420p'.split()


def swap(m, stage, times):
    """Draw whole seconds again and put them into master.mp4, which has a clean cutting point at every second."""
    total, spans = round(m.END * 30), []
    for t0, t1 in sorted(zip(times[::2], times[1::2])):
        a, b = max(0, math.floor(t0 + 1e-6)), math.ceil(t1 - 1e-6)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    bits, at = [], 0
    for a, b in spans + [[None, None]]:
        end = total if a is None else a * 30
        if end > at:
            ff('-ss', f'{at / 30:.4f}', '-i', 'master.mp4', '-frames:v', str(end - at), '-c', 'copy', '-avoid_negative_ts', 'make_zero', f'_k{at}.mp4')
            bits.append((f'_k{at}.mp4', end - at))
        if a is not None:
            at = min(b * 30, total)
            stage.render(m.reel, a, at / 30, f'_p{a}.mp4', codec=MASTER)
            bits.append((f'_p{a}.mp4', at - a * 30))
    for n, want in bits:
        if frames(n) != want:
            sys.exit(f'{n} has {frames(n)} frames instead of {want}: run final')
    with open('_join.txt', 'w') as f:
        f.writelines(f"file '{n}'\n" for n, _ in bits)
    ff('-f', 'concat', '-i', '_join.txt', '-c', 'copy', '_master.mp4')
    if frames('_master.mp4') != total:
        sys.exit('the pieces do not add up: run final')
    os.replace('_master.mp4', 'master.mp4')
    for n, _ in bits:
        os.remove(n)


def finish_files(end):
    enc = '-c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart'.split()
    ff('-i', 'master.mp4', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', *enc, '-c:a', 'aac', '-b:a', '256k', '-t', str(end), 'final.mp4')
    ff('-i', 'final.mp4', '-i', 'mix-nomusic.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', str(end), '-movflags', '+faststart', 'final-nomusic.mp4')
    print('final.mp4 and final-nomusic.mp4 are ready')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder')
    ap.add_argument('what', choices=['plates', 'sheet', 'still', 'cover', 'sound', 'preview', 'final', 'patch', 'mix', 'check', '_part'])
    ap.add_argument('rest', nargs='*')
    ap.add_argument('--cols', type=int, default=8)
    a = ap.parse_args()
    F = os.path.abspath(a.folder)
    if a.what == 'plates':
        return plates(F, a.rest[0] if a.rest else None)
    if a.what == 'sound':
        os.environ['REEL_FOLDER'] = F
        os.chdir(F)
        return subprocess.run([sys.executable, 'sound.py'], env=dict(os.environ, PYTHONPATH=HERE), check=True)
    if a.what == 'sheet':
        os.environ['REEL_HALF'] = '1'
        m = scenes(F)
        from fx import Stage
        t0, t1, st = map(float, a.rest[:3])
        n = int(round((t1 - t0) / st)) + 1
        return Stage(.5, getattr(m, 'finish', None)).sheet(m.reel, [t0 + i * st for i in range(n)], a.rest[3], cols=a.cols, cw=round(1900 / a.cols), n=4)
    if a.what == 'still':
        m = scenes(F)
        from fx import Stage
        return Stage(1.0, getattr(m, 'finish', None)).still(m.reel, float(a.rest[0]), a.rest[1], n=8)
    if a.what == 'cover':
        m = scenes(F)
        from fx import Stage
        return Stage(1.0, lambda t: dict(vig=.14, grain=.05)).still(m.cover, float(a.rest[0]), a.rest[1] if len(a.rest) > 1 else 'cover.jpg', n=2)
    if a.what == '_part':
        m = scenes(F)
        from fx import Stage
        t0, t1, out, k = float(a.rest[0]), float(a.rest[1]), a.rest[2], float(a.rest[3])
        codec = MASTER if k == 1 else '-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p'.split()
        return Stage(k, getattr(m, 'finish', None)).render(m.reel, t0, t1, out, codec=codec)
    if a.what == 'preview':
        m = halves(F, .5, ('_a.mp4', '_b.mp4'), True)
        au = ['-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k'] if os.path.exists('mix.wav') else []
        ff('-f', 'concat', '-i', '_join.txt', *au, '-c:v', 'copy', '-t', str(m.END), 'preview.mp4')
        print('preview.mp4 is ready')
    if a.what == 'final':
        m = halves(F, 1.0, ('_a1.mp4', '_b1.mp4'), False)
        ff('-f', 'concat', '-i', '_join.txt', '-c', 'copy', 'master.mp4')
        for n in ('_a1.mp4', '_b1.mp4'):
            os.remove(n)
        finish_files(m.END)
    if a.what == 'patch':
        m = scenes(F)
        from fx import Stage
        if not os.path.exists('master.mp4') or abs(frames('master.mp4') - round(m.END * 30)) > 1:
            sys.exit('the length changed or master.mp4 is gone, so a patch would not fit: run final')
        swap(m, Stage(1.0, getattr(m, 'finish', None)), [float(v) for v in a.rest])
        finish_files(m.END)
    if a.what == 'mix':
        finish_files(scenes(F).END)
    if a.what == 'check':
        import check
        check.main(F, a.rest[0] if a.rest else 'final.mp4')


if __name__ == '__main__':
    main()
