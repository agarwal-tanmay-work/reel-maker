"""soundkit: every sound a designed reel needs, placed by time. Recordings are public domain (CC0) or Pixabay-licensed; the music is composed here, so nothing can be claimed.

    from soundkit import *
    s = Mix(END, 'edited/edited.mp4')
    s.whip(3.2); s.thud(3.45); s.stroke(5.1)      # sound lands exactly at that time
    s.bright(0, 9.4); s.weight(9.4, 12)           # music, section by section
    s.save()                                      # mix.wav and mix-nomusic.wav
"""
import json, os
import audio
from audio import *
from scipy.signal import sosfiltfilt


def ride(v, reach=5.0, firm=.8):
    """An engineer's hand on the fader: soft phrases come up and loud ones down, slowly, so words keep their accents."""
    h = SR // 100
    p = (v.mean(1) ** 2)[:len(v) // h * h].reshape(-1, h).mean(1)
    win = lambda n: np.hanning(n) / np.hanning(n).sum()
    lev = 10 * np.log10(np.convolve(p, win(61), 'same') + 1e-9)
    on = lev > np.percentile(lev, 95) - 15
    if not on.any():
        return np.ones(len(v))
    want = 10 * np.log10((10 ** (lev[on] / 10)).mean())
    i = np.arange(len(lev))
    g = np.interp(i, i[on], np.clip((want - lev[on]) * firm, -reach, reach))      # pauses keep the gain of their neighbours
    g = np.convolve(np.pad(g, 40, 'edge'), win(81), 'valid')
    return np.interp(np.arange(len(v)) / h, i + .5, db(g))


def carve(m, e, deep=.70, wide=.35):
    """Make room for the voice inside the music: where speech lives (250 to 4200 Hz) it steps far back, bass and air only a little."""
    mid = sosfiltfilt(butter(2, [250, 4200], 'bp', fs=SR, output='sos'), m, axis=0)
    return (m - mid) * (1 - wide * e)[:, None] + mid * (1 - deep * e)[:, None]


def buried(v, o, need=4.0):
    """Words that are less than `need` dB above everything else, in the range that carries speech. Uses words.json."""
    if not os.path.exists('words.json'):
        return []
    W = json.load(open('words.json', encoding='utf-8'))
    W = W if isinstance(W, list) else W.get('words', [])
    b = butter(2, [300, 4000], 'bp', fs=SR, output='sos')
    a, c = (sosfilt(b, x.mean(1)) ** 2 for x in (v, o))
    out = []
    for w in W:
        i, j = int(w['start'] * SR), max(int(w['end'] * SR), int((w['start'] + .12) * SR))
        if len(a[i:j]):
            r = 10 * np.log10((a[i:j].mean() + 1e-12) / (c[i:j].mean() + 1e-12))
            if r < need:
                out.append((w['start'], str(w.get('word', w.get('text', ''))).strip(), round(float(r), 1)))
    return out


class Mix:
    def __init__(s, end, voice='edited/edited.mp4', voice_lufs=-16, seed=6):
        s.end, s.r = end, np.random.default_rng(seed)
        s.V, s.F, s.M, s.H, s.C = (Track(end) for _ in range(5))      # voice, effects, music, music's echo, real recordings
        s.quiet = []
        if voice:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voice, '-vn', '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s16le', '_voice.wav'], check=True)
            x = load('_voice.wav')
            import re
            t = subprocess.run(['ffmpeg', '-hide_banner', '-i', '_voice.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
            s.V.add(x, 0, voice_lufs - float(re.search(r'I:\s+(-?[\d.]+)', t[t.rindex('Summary:'):])[1]))

    # ---------------- things on paper
    def paper(s, t, g=-6, pan=0, speed=1.0):
        """A sheet sliding in or landing."""
        s.F.cue('slide1', t - .05, g + 12, .28, .95, r=speed, pan=pan, wet=.2)
        s.F.add(knock(3, 120, .035, .6), t + .06, g - 8, pan)

    def slip(s, t, g=-11, pan=0):
        """A small label."""
        s.F.cue('envelope', t - .02, g + 10, .36, .72, r=1.15 + .2 * s.r.random(), pan=pan, wet=.25)

    def tear(s, t, g=0):
        """A page ripped open, with the weight under it."""
        s.F.cue('tear1', t, g + 7, .20, 1.22, r=1.05, fo=.08)
        s.F.cue('tear3', t, g + 4, .35, 1.65, r=1.35, pan=-.3, fo=.2)
        s.F.add(boom(80, 40, 1.2, .75, .45, 6), t + .03, g)
        s.F.cue('hf_impact-bass-2', t + .03, g - 15, 0, 1.6, fo=1.3)

    def tape(s, t, pan=0):
        s.F.cue('tear1', t - .01, -6, .55, .66, r=1.25, pan=pan, fo=.02)
        s.F.add(knock(40, 230, .02, .5), t, -13, pan)

    # ---------------- marks
    def stroke(s, t, d=.14, g=-5, pan=0):
        """One marker stroke lasting d: ticks, crosses, underlines."""
        a = (.53, 1.77, 3.28, 4.59, 5.81, 6.99)[int(s.r.integers(6))]
        s.F.cue('circle2', t, g + 13, a, a + .45, r=min(3.2, .45 / d), pan=pan, fo=.02, lo=300)

    def circle(s, t, d=.45, g=0, pan=0):
        s.F.cue('circle2', t, g + 13, .53, 1.02, r=.49 / d, pan=pan, lo=240)

    def scribble(s, t, g=0):
        s.F.cue('scribble', t, g + 3, .08, .46, fo=.04)
        s.F.add(knock(9, 110, .05, .7), t + .08, g - 10)

    def write(s, t, d=.4, g=-14, pan=0):
        """Handwriting for d seconds."""
        a = .1 + s.r.random() * 1.2
        s.F.cue('scribble', t, g + 4, a, a + d, pan=pan, r=1.05, fo=.05, lo=500)

    def type(s, t, n, each=.034, g=-4):
        for i in range(n):
            s.F.cue('hf_key-press', t + i * each - .075, g, .07, .3, r=.95 + .15 * s.r.random(), pan=-.2 + .4 * i / max(1, n))

    # ---------------- weight and movement
    def thud(s, t, g=-3, f=95, d=.38):
        """Something heavy lands. f lower = bigger."""
        s.F.add(boom(f, 40, 1.2, d, .45, int(t * 100)), t, g)

    def letters(s, t, n, gap=.028, g=-13):
        """Big letters arriving one after another."""
        for i in range(n):
            s.F.add(knock(int(t * 50) + i, 150 + 9 * i, .03, .5), t + .02 + i * gap, g, -.4 + .8 * i / max(1, n))

    def whip(s, t, g=-10, d=.42, peak=.55, pan=0, low=260, high=5600):
        """Air rushing past, loudest at t. Longer and lower for big moves."""
        s.F.add(air(d, peak, low, high, int(t * 100) % 997), t - d * peak, g, pan)

    def dive(s, t, g=-5, d=.95):
        """The long fall before t."""
        s.F.add(air(d, .86, 140, 7000, 14, 2.8), t - .86 * d, g)
        s.F.cue('hf_whoosh-cinematic', t, g - 8, 1.2, 3.6, peak=1.3)

    def swell(s, t, d=.6, g=-13):
        """A breath in that ends at t."""
        s.F.add(air(d, .97, 300, 6500, 12, 3.2), t - d * .97, g)

    def impact(s, t, g=0):
        """The biggest hit. Once or twice in a reel."""
        s.F.add(boom(120, 40, 1.6, .9, .45, 15), t, g + 4)
        s.F.cue('hf_impact-bass-2', t, g - 9, 0, 2.4, fo=2.0)

    def rocks(s, t, g=-4, n=3):
        for i in range(n):
            a = (.42, .95, 1.45)[i % 3]
            s.F.cue('gravel', t + i * .05, g, a, a + .17, r=.55 + .35 * s.r.random(), pan=s.r.uniform(-.5, .5), fo=.06, wet=.35)

    def crumble(s, t, d=.9, g=-6):
        s.F.cue('sand1', t, g + 10, 1.0, 3.2, r=.9, fi=.03, fo=.7, lo=300)
        for i in range(int(d / .075)):
            a = (.42, .95, 1.45)[i % 3]
            s.F.cue('gravel', t + i * .075 + s.r.uniform(0, .03), g - 1 - i * .7, a, a + .12, r=1.0 + s.r.random() * .9, pan=s.r.uniform(-.7, .7), wet=.3)

    def pour(s, t0, t1, g=-2):
        """Sand, rice, coffee."""
        s.F.cue('sand2', t0, g + 10, .35, 2.35, r=2.0 / max(.4, t1 - t0 + .35), fi=.12, fo=.5, lo=350)

    def rumble(s, t0, t1, g=-1, low=38, high=None):
        """A real rocket launch recorded at Cape Canaveral: engines, storms, anything huge."""
        x = load('rocket')[int(1 * SR):int((1 + t1 - t0) * SR)]
        s.F.add(fade(bp(x, low, high), .08, min(.8, (t1 - t0) * .4)), t0, g)

    def shutter(s, t, g=-10, pan=0):
        s.F.cue('shutter', t, g, .05, .26, pan=pan)

    def pop(s, t, g=-12):
        s.F.cue('hf_pop', t - .06, g, .08, .4, r=.8)

    def buzz(s, t, g=-14):
        """Wrong answer."""
        n = int(.17 * SR)
        u = np.arange(n) / SR
        x = bp((np.sign(np.sin(2 * np.pi * 98 * u)) * .6 + np.sign(np.sin(2 * np.pi * 104 * u)) * .4)[:, None], 70, 900)[:, 0] * env(n, .004, .09)
        s.F.add(np.repeat(x[:, None], 2, 1).astype(np.float32), t, g)

    def ding(s, t, g=-8, f=1568):
        """A counter bell: ready, right answer, oven timer."""
        n = int(2.2 * SR)
        u = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * k * u + k) * np.exp(-u / d) for k, a, d in ((1, 1, .62), (2.01, .5, .40), (2.98, .28, .26), (4.2, .16, .15), (5.4, .10, .09)))
        x *= np.minimum(1, u / .0015)
        s.F.add(np.repeat((x * .32)[:, None], 2, 1).astype(np.float32), t, g, .12)

    def crunch(s, t, g=-1):
        """One good bite."""
        for i, (d, r) in enumerate(((0, 1.25), (.035, 1.7), (.07, 1.1), (.12, 2.0), (.17, 1.5))):
            a = (.95, .42, 1.45)[i % 3]
            s.F.cue('gravel', t + d, g - i * 1.6, a, a + .15, r=r, pan=(-.2, .25, 0)[i % 3], lo=500, fo=.05)

    def clang(s, t, g=-6, f=190, d=.8, pan=0):
        """Steel on steel: a girder, a gate, a big tool put down. f lower = heavier."""
        n = int(2.4 * SR)
        u = np.arange(n) / SR
        r = np.random.default_rng(int(t * 100))
        x = sum(a * np.sin(2 * np.pi * f * k * q * u + r.uniform(0, 6)) * np.exp(-u / (d * e)) for k, a, e in ((1, .8, 1), (2.756, 1, .62), (5.404, .72, .40), (8.933, .42, .24), (13.34, .22, .14)) for q in (1, 1.0043))
        x = x * np.minimum(1, u / .0008) * .16 + bp(r.normal(0, 1, (n, 1)), 900, 6500)[:, 0] * np.exp(-u / .012) * .30
        x = np.repeat(np.tanh(x * 1.5)[:, None], 2, 1).astype(np.float32)
        y = fftconvolve(np.vstack([x, np.zeros((len(ROOM), 2), np.float32)]), ROOM, axes=0)[:len(x) + len(ROOM)] * .30
        y[:len(x)] += x
        s.F.add(y.astype(np.float32), t, g, pan)
        s.F.add(boom(f * .55, 38, .9, .22, .3, int(t * 90)), t, g - 2)

    def creak(s, t0, t1, g=-10, f=1.0, up=True):
        """Something large and tired starts to give way. Wood at f=1, metal at f=2."""
        n = int((t1 - t0) * SR)
        r = np.random.default_rng(int(t0 * 77))
        x, i, v = np.zeros(n), 0, 0.0
        while i < n:
            u = i / n
            x[i] = (.5 + .5 * r.random()) * np.sin(np.pi * min(1, u * 1.05)) ** .5
            i += int(SR / (f * (26 + 60 * (u if up else 1 - u)) * r.uniform(.72, 1.35)))
        y = sum(a * bp(x[:, None], c * f / 1.12, c * f * 1.12, 2)[:, 0] for c, a in ((330, 1.0), (760, .8), (1450, .55), (2600, .25)))
        y = y / (np.abs(y).max() + 1e-9) * .8
        s.F.add(np.repeat(y[:, None], 2, 1).astype(np.float32), t0, g)

    def printer(s, t0, t1, g=-12):
        """A little bill printer: motor and print head."""
        n = int((t1 - t0 + .03) * SR)
        u, r = np.arange(n) / SR, np.random.default_rng(int(t0 * 50))
        h = bp(r.normal(0, 1, (n, 1)), 1500, 6200)[:, 0] * (.35 + .65 * (np.sin(2 * np.pi * 61 * u) > .1))
        m = np.sign(np.sin(2 * np.pi * 212 * u)) * .16 + np.sin(2 * np.pi * 424 * u) * .12
        x = (h * .55 + m) * np.minimum(1, u / .006) * np.minimum(1, (n / SR - u) / .02)
        s.F.add(np.repeat(x[:, None], 2, 1).astype(np.float32), t0, g)

    def crackle(s, t0, t1, g=-16):
        """An old record: the needle drops, then dust."""
        s.F.add(knock(7, 82, .05, .9), t0, g + 7)
        n = int((t1 - t0) * SR)
        r = np.random.default_rng(int(t0 * 31))
        x = np.zeros((n, 2))
        for c in (0, 1):
            k = r.integers(0, n, int(26 * (t1 - t0)))
            x[k, c] = r.gamma(1.2, .5, len(k)) * r.choice([-1, 1], len(k))
        x = bp(x, 900, 7000) * 2.2 + bp(r.normal(0, 1, (n, 2)), 500, 6000) * .012
        s.F.add(fade(x.astype(np.float32), .01, .05), t0 + .04, g + 8)

    def crickets(s, t0, t1, g=-16):
        """Nobody for miles."""
        n = int((t1 - t0) * SR)
        u = np.arange(n) / SR
        x = np.zeros((n, 2))
        for f, w, c, q in ((4350, 2.6, 0, 0), (4720, 2.2, 1, .17)):
            e = (np.sin(2 * np.pi * 31 * u) > -.2) * np.clip(np.sin(2 * np.pi * w * (u + q)) * 3, 0, 1)
            x[:, c] += np.sin(2 * np.pi * f * u) * np.convolve(e, np.ones(90) / 90, 'same')
        x = x * .75 + x[:, ::-1] * .25
        s.F.add(fade(x.astype(np.float32), .08, .10), t0, g)

    def motor(s, t0, t1, g=-18, f=74):
        """A crane working."""
        n = int((t1 - t0) * SR)
        u = np.arange(n) / SR
        w = f * (1 + .10 * np.minimum(1, u / .3)) * (1 + .01 * np.sin(2 * np.pi * 5 * u))
        ph = 2 * np.pi * np.cumsum(w) / SR
        x = bp((np.sign(np.sin(ph)) * .5 + np.sign(np.sin(ph * 2.01)) * .3 + np.sin(ph * 9.1) * .25)[:, None], 60, 1500)
        s.F.add(fade(np.repeat(x, 2, 1).astype(np.float32), .08, .12), t0, g)

    def clock(s, t, g=-9):
        """One tick."""
        s.F.add(knock(3, 1850, .006, .8), t, g)
        s.F.add(knock(4, 760, .012, .5), t + .012, g - 3)

    def ticks(s, t0, t1, n=13, g=-13):
        """A counter running."""
        for i in range(n):
            s.F.add(knock(90 + i, 420 + 22 * i, .010, .55), t0 + (t1 - t0) * (i / n) ** .8, g)

    def clip(s, file, t, a, b, g=0, lo=None, hi=None):
        """A real recording of your own, from a to b seconds, placed at t."""
        if not file.endswith('.wav'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', file, '-vn', '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s16le', '_clip.wav'], check=True)
            audio._c.pop('_clip.wav', None)
            file = '_clip.wav'
        s.C.add(fade(bp(load(file)[int(a * SR):int(b * SR)], lo, hi), .04, .5), t, g)

    # ---------------- music: plucked strings, soft pads, a felt drum
    BPM = 106.0

    def _p(s, t, n, o, g=-18, d=1.3, br=.45, pan=0, dm=.9955):
        x = pluck(hz(n, o), d, br, dm, int(t * 997) % 9973)
        s.H.add(x, t, g + 10, pan)
        s.M.add(x, t, g + 6, pan)

    def _pad(s, notes, t0, t1, g, a=.5, rel=.7, cut=900, seed=1):
        s.M.add(pad([hz(n, o) for n, o in notes], t1 - t0, a, rel, cut, seed), t0, g)

    def _k(s, t, g=-14):
        s.M.add(kick(), t, g + 6)

    def _sh(s, t, g=-24):
        s.M.add(shaker(int(t * 1000) % 9999), t, g + 8, .25)

    def bright(s, t0, t1, key='F'):
        """Tidy and confident: plans, introductions, how it should have gone."""
        b, k = 60 / s.BPM, _up(key)
        ch = [(k(0), k(7), k(4)), (k(5), k(9), k(0)), (k(7), k(2), k(11))]
        i = 0
        while t0 + i * b / 2 < t1:
            t, c = t0 + i * b / 2, ch[(i // 8) % 3]
            if i % 8 == 0:
                s._pad([(c[0], 2), (c[1], 3), (c[2], 3)], t, min(t1 + .3, t + 4 * b + .4), -25, .4, .5, 1100, i)
            n = (c[0], c[1], c[2], c[1])[i % 4]
            s._p(t, n, (3, 4, 4, 4)[i % 4] if n in ('C', 'D', 'E', 'F', 'Cs', 'Ef') or i % 4 == 0 else 3, -15 + (1.5 if i % 4 == 0 else 0), .8, .55, (-.25, .25)[i % 2], .993)
            if i % 4 == 0:
                s._p(t, c[0], 2, -13, 1.0, .3, 0, .994)
                if i >= 8:
                    s._k(t, -17)
            s._sh(t, -22 + (0 if i % 2 else 3))
            s._sh(t + b / 4, -27)
            i += 1

    def tense(s, t0, t1, key='D'):
        """Something is wrong: a dry tick over a low held note."""
        b, k = 60 / s.BPM, _up(key)
        s._pad([(k(0), 2), (k(3), 3), (k(7), 2)], t0, t1 + .3, -19, .8, .5, 620, 6)
        i = 0
        while t0 + i * b / 2 < t1:
            t = t0 + i * b / 2
            s._p(t, k((0, 0, 7, 0, 3, 0, 7, 0)[i % 8]), (3, 3, 2, 3, 3, 3, 2, 3)[i % 8], -18 + (2 if i % 4 == 0 else 0), .55, .28, (-.2, .2)[i % 2], .990)
            s._sh(t + b / 4, -26)
            if i % 4 == 0:
                s._k(t, -15)
            i += 1

    def sparse(s, t0, t1, key='G'):
        """Tiptoeing, with room for jokes."""
        b, k = 60 / s.BPM, _up(key)
        s._pad([(k(0), 1), (k(7), 2)], t0, t1 + .3, -19, .3, .4, 420, 7)
        i = 0
        while t0 + i * b < t1:
            t = t0 + i * b
            s._p(t, k((0, 7, 3, 7)[i % 4]), (2, 3, 3, 3)[i % 4], -15, .5, .35, 0, .988)
            if t + b / 2 < t1:
                s._p(t + b / 2, k((7, 0, 7, 0)[i % 4]), 3, -20, .4, .3, .3, .988)
            if i % 2 == 0:
                s._k(t, -17)
            i += 1

    def rise(s, t0, t1, key='D'):
        """Working it out: the tune climbs and fills up."""
        b, k = 60 / s.BPM, _up(key)
        pr, i = [(0, 3, 7), (8, 0, 3), (3, 7, 10), (10, 2, 5)], 0
        while t0 + i * b / 2 < t1:
            t, c, z = t0 + i * b / 2, [k(n) for n in pr[(i // 8) % 4]], min(3, i // 8)
            if i % 8 == 0:
                s._pad([(c[0], 2), (c[1], 3), (c[2], 3)], t, min(t1 + .2, t + 4 * b + .5), -21 + z * .6, .25, .5, 900 + 250 * z, 8 + i)
                s._p(t, c[0], 2, -12, 1.6, .3, 0, .996)
            n = c[(0, 1, 2, 1)[i % 4]]
            s._p(t, n, 4 if i % 4 and n in ('C', 'Cs', 'D', 'Ef', 'E', 'F') else 3, -17 + z * .8, .8, .45 + .05 * z, (-.3, .3)[i % 2], .993)
            s._sh(t, -24 + z)
            s._sh(t + b / 4, -27 + z)
            if i % 4 == 0:
                s._k(t, -14)
            i += 1

    def weight(s, t0, t1, key='D'):
        """After the turn in the story: no tune, only depth."""
        k = _up(key)
        s._pad([(k(0), 1), (k(0), 2), (k(6), 2)], t0, t1, -12, .05, .4, 420, 5)

    def open(s, t0, t1, key='D'):
        """It worked. A major chord opens up, with the drum."""
        b, k = 60 / s.BPM, _up(key)
        m = (t0 + t1) / 2
        s._pad([(k(0), 2), (k(7), 2), (k(0), 3), (k(4), 3), (k(7), 3)], t0, m + .7, -9, .03, .7, 1900, 36)
        s._pad([(k(5), 2), (k(0), 3), (k(5), 3), (k(9), 3)], m, t1 + .7, -10, .03, .7, 1900, 37)
        i = 0
        while t0 + i * b / 2 < t1:
            n = (0, 7, 0, 4, 7, 0, 5, 9)[i % 8]
            s._p(t0 + .05 + i * b / 2, k(n), (4, 4, 5, 5, 4, 5, 4, 4)[i % 8], -11, 1.6, .6, (-.3, .3)[i % 2], .9965)
            if i % 2 == 0:
                s._k(t0 + i * b / 2, -9)
            i += 1

    def button(s, t, key='D'):
        """The last note."""
        k = _up(key)
        for j, (n, o) in enumerate(((0, 2), (0, 3), (7, 3), (0, 4), (4, 4))):
            s._p(t + j * .018, k(n), o, -10, 2.4, .5, -.3 + .15 * j, .997)

    def silence(s, t0, t1):
        """The music stops dead at t0 and may come back at t1. Nothing says 'listen' like it."""
        s.quiet.append((t0, t1))

    # ---------------- out
    def save(s, music=-3.0, effects=-5.5):
        n = len(s.M.x)
        T = np.arange(n) / SR
        wet = fftconvolve(s.H.x, HALL, axes=0)[:n].astype(np.float32)
        mus = s.M.x * .9 + wet * .38
        fx = s.F.x + fftconvolve(bp(s.F.x, 180, None), HALL, axes=0)[:n].astype(np.float32) * .055
        voice = s.V.x * ride(s.V.x)[:, None].astype(np.float32)
        e = np.clip(follow(voice) / .16, 0, 1)
        e = np.maximum(e, np.r_[e[int(.08 * SR):], np.zeros(int(.08 * SR))])      # step back just before they speak
        e2 = np.clip(follow(s.C.x) / .30, 0, 1)                                     # a real recording is a second speaker: all else steps back
        mus = carve(mus, np.maximum(e, e2))
        fx *= (1 - .55 * e2)[:, None].astype(np.float32)
        real = s.C.x + .45 * sosfiltfilt(butter(2, [1100, 3800], 'bp', fs=SR, output='sos'), s.C.x, axis=0)
        gate = np.ones(n)
        for a, b in s.quiet:
            m = (T >= a) & (T < b)
            gate[m] = np.exp(-(T[m] - a) * 30)
        tail = np.clip((s.end - T) / .5, 0, 1)
        if np.abs(voice).max() > 0:
            bad = buried(voice, (fx * (1 - .22 * e)[:, None] + real) * db(effects) + mus * gate[:, None] * db(music))
            print('every word stands clear of the music and effects' if not bad else 'HARD TO HEAR: ' + ', '.join(f'"{w}" at {t:.2f} ({d} dB)' for t, w, d in bad) + '. Lower or move the sounds there')
        o = {}
        for name, m in (('mix.wav', 1), ('mix-nomusic.wav', 0)):
            x = voice + (fx * (1 - .22 * e)[:, None] + real) * db(effects) + (mus * gate[:, None] * db(music) if m else 0)
            o[name] = master((x * tail[:, None])[:int(s.end * SR)], name)
            print(name, o[name])
        for f in ('_m.wav', '_voice.wav', '_clip.wav'):
            if os.path.exists(f):
                os.remove(f)
        return o


NAMES = ('C', 'Cs', 'D', 'Ef', 'E', 'F', 'Fs', 'G', 'Af', 'A', 'Bf', 'B')


def _up(key):
    i = NAMES.index(key)
    return lambda n: NAMES[(i + n) % 12]
