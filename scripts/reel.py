"""Helper for /reel: the steps between "raw phone clip" and "ready to post" that the other tools don't cover.
Everything runs on this computer. The original clip is only ever read, never changed.

  reel.py check                            is everything installed, and is there room to work
  reel.py prep FOLDER CLIP [CLIP ...]      upright, natural colour, steady frame rate, 1080x1920 -> FOLDER/clip.mp4
                                           CLIP can be a part: "talk.mp4@31.0-34.2" "talk.mp4" puts that line first
  reel.py listen FOLDER                    after transcribing: find pauses the speech tool hid inside words, and fix the times
  reel.py cut FOLDER [--plan]              follow FOLDER/edit.json; --plan only writes FOLDER/edited/edit-plan.md
  reel.py words FOLDER                     word times on the edited clock -> FOLDER/words.json
  reel.py study --out DIR REEL [REEL ...]  measure how reels the user loves are paced, with frame sheets to look at
  reel.py captions FOLDER [look options]   FOLDER/captions.ass, with a sheet of sample frames to look at
  reel.py piece FOLDER A B NAME            the part from A to B seconds, for an effect recipe -> FOLDER/pieces/NAME.mp4
  reel.py build FOLDER OUT.mp4 [--zoom START-END:1.14[:slow]] [--put FILE@START[-END]] [--sound NAME@TIME[:dB]]
                                           zooms, cutaways, captions and sound in one pass -> the file to post
  reel.py cover FOLDER TIME "LINE / LINE"  the sharpest frame near TIME with a short title -> FOLDER/cover.jpg
  reel.py qa VIDEO [--expect SECONDS]      last technical check, with sheets of the whole reel and of both sides of every cut
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
CUTTER = os.path.join(HERE, "..", "..", "video-editing-skill", "scripts")
W, H = 1080, 1920
LUFS, PEAK = -14.0, -1.5
TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
FILLERS = {"um", "umm", "uh", "uhm", "er", "erm", "hmm", "mm"}          # never shown in captions
# words that can sound like a single held tone, so never taken for an um on their own
ONE_SOUND = set("""a ah aah eh oh o or er are our hour i you ooh aw ha hi hey he her him who how all on in an am own ear air aim mm
aa ae e hai ho hoon haan na main mein ye yeh wo woh aur आ ए ओ ऐ औ ई हाँ हां है हो हूँ हूं ना मैं में ये वो और""".split())
SMALL = set("""a an the and or but of to in on at by for with from is are was were be it its i i'm i've my you your we our they their
he she his her that this as if so not do does did can could will would just into than then there how what after before when while
because which who where why until about every some any no more very really never always don't didn't can't won't let's""".split())
# these always lead into the next word, even across a pause
LEADS = set("a an the and or but of to in on at by for with from my your our their his her because if when while as so".split())
# these belong to the word before them: verb parts in English, "hai", "ka", "ko" and so on in Hindi
PARTS = set("""out up off down away back over hoon hu hai hain ho tha thi ka ki ke ko se mein ne bhi tak wala wali wale
है हैं हूँ हूं हो था थी थे का की के को से में ने पर भी तक वाला वाली वाले""".split())
CLAUSES = set("""and but because so if when while although aur lekin magar kyunki agar jab phir isliye taaki
और लेकिन मगर क्योंकि अगर जब फिर इसलिए ताकि""".split())                         # these start a new thought
OBJECTS = {"it", "you", "me", "him", "her", "them", "us", "this", "that"}
OPENERS = set("""and but or so because to that which who with for of in on at by from as if when while where how what why is are was were
into than then about like every until after before without aur lekin magar kyunki agar jab phir isliye taaki toh
और लेकिन मगर क्योंकि अगर जब फिर इसलिए ताकि तो""".split())                                       # a new phrase usually starts on one of these
GRID_TOP = 240                                                           # the profile grid shows only the middle 1080x1440
SAFE_W = 900                                                             # text wider than this gets too close to the edges
BURN = "ass=captions.ass:fontsdir=fonts"                                  # run from the reel's folder
SOUNDS = os.path.join(HERE, "..", "..", "media-use", "audio", "assets", "sfx")
LUTS = {"arib-std-b67": "hlg_to_sdr.cube", "smpte2084": "pq_to_sdr.cube"}


def stop(msg):
    raise SystemExit("STOP: " + msg)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        stop(f"{os.path.basename(cmd[0])} failed: {r.stderr.strip()[-700:]}")
    return r


def info(path):
    if not os.path.isfile(path):
        stop(f"can't find the file {path}")
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        stop(f"{path} has no picture in it")

    def rate(s):
        n, _, m = (s or "0/1").partition("/")
        return float(n) / float(m or 1) if float(m or 1) else 0.0
    # newer ffmpeg keeps "filmed upright" in side data, older files in a tag
    turn = next((s["rotation"] for s in v.get("side_data_list", []) if "rotation" in s), v.get("tags", {}).get("rotate", 0))
    w, h = v["width"], v["height"]
    if int(float(turn)) % 180:
        w, h = h, w
    total = float(d["format"].get("duration", 0) or 0)
    return {"w": w, "h": h, "fps": rate(v.get("avg_frame_rate")) or rate(v.get("r_frame_rate")), "seconds": total,
            "v_seconds": float(v.get("duration", total) or total), "a_seconds": float(a.get("duration", total) or total) if a else 0.0,
            "vcodec": v["codec_name"], "pix": v.get("pix_fmt"), "trc": v.get("color_transfer", ""),
            "acodec": a["codec_name"] if a else None, "arate": int(a.get("sample_rate", 0)) if a else 0,
            "mbps": float(d["format"].get("bit_rate", 0) or 0) / 1e6}


def encoder(quality):
    """Intel's video chip when it works (many times faster on a small laptop), otherwise x264."""
    t = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=size=320x320:duration=0.1",
                        "-c:v", "h264_qsv", "-f", "null", "-"], capture_output=True)
    if t.returncode == 0:
        return ["-c:v", "h264_qsv", "-preset", "medium", "-global_quality", str(quality), "-profile:v", "high",
                "-g", "30", "-pix_fmt", "nv12", *TAGS]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(quality), "-profile:v", "high",
            "-g", "30", "-pix_fmt", "yuv420p", *TAGS]


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-sn", "-dn", "-af",
             f"loudnorm=I={LUFS}:TP={PEAK}:LRA=11:print_format=json", "-f", "null", "-"])
    return {k: float(x) for k, x in json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]).items()
            if k != "normalization_type"}


def grab(path, times, vf, folder, cwd=None):
    """Save single frames as folder/0.png, 1.png ... three at a time. vf(t) gives the filter for the frame at t."""
    def one(job):
        n, t = job
        subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{t:.3f}", "-i", os.path.abspath(path), "-frames:v", "1", "-vf", vf(t),
                        os.path.join(folder, f"{n}.png")], capture_output=True, cwd=cwd)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, enumerate(times)))


YUNET = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "motion", "models", "yunet.onnx")


def face_in(im, finder=None):
    """(centre x, top, chin) of the biggest face in a picture, in its pixels, or None."""
    import cv2
    h, w = im.shape[:2]
    if os.path.exists(YUNET):
        s = 480 / max(h, w)
        q = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        d = cv2.FaceDetectorYN.create(YUNET, "", (q.shape[1], q.shape[0]), 0.6)
        found = d.detect(q)[1]
        if found is None:
            return None
        x, y, fw, fh = max(found, key=lambda f: f[2] * f[3])[:4] / s
        return float(x + fw / 2), float(y), float(y + fh)
    finder = finder or cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
    boxes = finder.detectMultiScale(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 1.1, 5, minSize=(40, 40))
    if not len(boxes):
        return None
    x, y, fw, fh = max(boxes, key=lambda b: b[2] * b[3])
    return float(x + fw / 2), float(y), float(y + fh)


def faces(path, seconds, n=5):
    """[(centre x, top, chin)] as fractions of the picture, from n frames. Odd ones out (a pattern on a shirt) are dropped."""
    try:
        import cv2
    except ImportError:
        return []
    found = []
    with tempfile.TemporaryDirectory() as tmp:
        grab(path, [seconds * (i + 0.5) / n for i in range(n)], lambda t: "scale=540:-2", tmp)
        for i in range(n):
            f = os.path.join(tmp, f"{i}.png")
            im = cv2.imread(f) if os.path.exists(f) else None
            q = face_in(im) if im is not None else None
            if q:
                found.append((q[0] / im.shape[1], q[1] / im.shape[0], q[2] / im.shape[0]))
    if len(found) < 2:
        return []
    mid, tall = statistics.median(f[0] for f in found), statistics.median(f[2] - f[1] for f in found)
    return [f for f in found if abs(f[0] - mid) < 0.2 and 0.6 < (f[2] - f[1]) / tall < 1.6]


def sheet(path, out, times, cols=6, width=200, burn="", cwd=None, labels=None):
    """One picture with labelled frames, so the video can be looked over at a glance."""
    from PIL import Image, ImageDraw, ImageFont
    i = info(path)
    height = round(width * i["h"] / i["w"])
    try:
        font = ImageFont.truetype("arialbd.ttf", 17)
    except OSError:
        font = ImageFont.load_default(17)
    rows = -(-len(times) // cols)
    page = Image.new("RGB", (cols * (width + 6) + 6, rows * (height + 30) + 6), "#202020")
    d = ImageDraw.Draw(page)
    with tempfile.TemporaryDirectory() as tmp:
        grab(path, times, lambda t: (f"setpts=PTS-STARTPTS+{t:.3f}/TB,{burn}," if burn else "") + f"scale={width}:{height}", tmp, cwd)
        for n, t in enumerate(times):
            f = os.path.join(tmp, f"{n}.png")
            x, y = 6 + (n % cols) * (width + 6), 6 + (n // cols) * (height + 30)
            if os.path.exists(f):
                page.paste(Image.open(f).convert("RGB"), (x, y))
            else:
                d.text((x + 8, y + 8), "NO FRAME", fill="red", font=font)
            d.text((x + 3, y + height + 5), labels[n] if labels else f"{t:.1f}s", fill="white", font=font)
    page.save(out, quality=88)
    return out


# ------------------------------------------------------------------------------------------ commands
def check(_):
    import ctypes
    import importlib.util
    home, bad = os.path.expanduser("~"), 0

    def line(ok, name, fix=""):
        nonlocal bad
        bad += not ok
        print(("ok       " if ok else "MISSING  ") + name + ("" if ok or not fix else f"  ->  {fix}"))
    line(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg")
    if shutil.which("ffmpeg"):
        fast = "h264_qsv" in encoder(20)
        print(("ok       " if fast else "note     ") + ("Intel fast video encoder" if fast else "no Intel encoder, exports will be slow"))
    for pip, mod in (("pillow", "PIL"), ("numpy", "numpy"), ("faster-whisper", "faster_whisper"),
                     ("opencv-python-headless<5", "cv2"), ("rembg[cpu]", "rembg"),
                     ("scipy", "scipy"), ("skia-python", "skia"), ("uharfbuzz", "uharfbuzz"), ("glfw", "glfw")):
        line(importlib.util.find_spec(mod), mod, f'"{sys.executable}" -m pip install "{pip}"')
    hub = os.path.join(home, ".cache", "huggingface", "hub")
    have = [m for m in ("base.en", "base", "small.en", "small") if os.path.isdir(os.path.join(hub, "models--Systran--faster-whisper-" + m))]
    line(have, "speech model " + ", ".join(have), "downloads once on first use (145 MB)")
    line(os.path.exists(os.path.join(home, ".u2net", "u2net_human_seg.onnx")), "cut-out model", "downloads once on first use (176 MB)")
    motion = os.path.join(os.path.dirname(HERE), "motion")
    line(all(os.path.exists(os.path.join(motion, *f)) for f in (("run.py",), ("models", "rvm_mobilenetv3_fp32.onnx"), ("models", "yunet.onnx"), ("fonts", "LeagueGothic.ttf"), ("sfx", "tear1.wav"), ("tex", "Paper001_1K-JPG_Color.jpg"))),
         "motion engine", "files are missing from " + motion)
    line(all(os.path.exists(os.path.join(ASSETS, f)) for f in LUTS.values()), "colour tables", f'"{sys.executable}" "{os.path.join(HERE, "make_luts.py")}" "{ASSETS}"')
    node = shutil.which("node")
    print(f"{'ok      ' if node and shutil.which('hyperframes') else 'note    '} HyperFrames"
          + ("" if node and shutil.which("hyperframes") else " not found: custom graphics are off, everything else works"))

    class Mem(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in "total avail a b c d e".split()]
    if sys.platform == "win32":
        m = Mem(n=ctypes.sizeof(Mem))
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        print(f"{'ok      ' if m.avail > 1.2e9 else 'LOW     '} free memory {m.avail / 1e9:.1f} GB"
              + ("" if m.avail > 1.2e9 else ": ask the user to close other programs (code editors, browser tabs) first"))
        class Power(ctypes.Structure):
            _fields_ = [("mains", ctypes.c_byte), ("flag", ctypes.c_byte), ("percent", ctypes.c_byte), ("saver", ctypes.c_byte), ("left", ctypes.c_ulong), ("full", ctypes.c_ulong)]
        w = Power()
        ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(w))
        if w.mains == 0:
            print(f"LOW      on battery at {w.percent}%: rendering is about three times slower and may stop halfway. Ask the user to plug in first")
        else:
            print(f"ok       plugged in, battery {w.percent}%")
    free = shutil.disk_usage(home).free / 1e9
    print(f"{'ok      ' if free > 5 else 'LOW     '} free disk {free:.0f} GB")
    sys.exit(1 if bad else 0)


def curve(path, start=0.0, seconds=None):
    """Loudness in dB of every 10 ms, slightly smoothed. Sampled high enough to hear an "s"."""
    import numpy as np
    part = ["-ss", f"{start:.3f}"] + (["-t", f"{seconds:.3f}"] if seconds else [])
    r = subprocess.run(["ffmpeg", "-v", "error", *part, "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float64) / 32768
    n = len(x) // 160
    return 10 * np.log10(np.convolve((x[:n * 160].reshape(n, 160) ** 2).mean(1), np.ones(3) / 3, "same") + 1e-9) if n else np.zeros(0)


def sounds(path, start=0.0, seconds=None, said=None, db=None):
    """[[from, to]] in seconds: every stretch with a voice-level sound. said(n) can point out the frames that hold words."""
    import numpy as np
    db = curve(path, start, seconds) if db is None else db
    n = len(db)
    if not n:
        return []
    level = float(np.percentile(db[said(n)] if said else db[db > db.max() - 35], 75))
    edges = np.flatnonzero(np.diff(np.concatenate([[0], (db > level - 13).astype(int), [0]])))
    return [[start + s / 100, start + e / 100] for s, e in zip(edges[::2], edges[1::2]) if e - s >= 4]      # a click isn't speech


def into_pause(path, t, total, name, notes):
    """A part must not start or end while someone is talking, or a scrap of the wrong word stays at the join."""
    a = max(0.0, t - 1.5)
    runs = sounds(path, a, min(total, t + 1.5) - a)
    if not any(p - 0.02 < t < q + 0.02 for p, q in runs):
        return t
    gaps = [(p[1] + q[0]) / 2 for p, q in zip(runs, runs[1:]) if q[0] - p[1] >= 0.1]
    near = min(gaps, key=lambda g: abs(g - t), default=None)
    if near is None or abs(near - t) > 0.8:
        notes.append(f"{name}: someone is talking at {t:.2f} s and there is no pause nearby. Pick another time for that end of the part")
        return t
    notes.append(f"{name}: moved {t:.2f} s to {near:.2f} s, into the pause, because someone was talking there")
    return near


def slice_of(spec):
    """FILE, or FILE@START-END for a part of it: ("a.mp4", 3.0, 5.5)"""
    if os.path.isfile(spec):
        return spec, None, None
    path, _, when = spec.rpartition("@")
    if not os.path.isfile(path):
        stop(f"can't find {path or spec}")
    return (path, *window(when))


def clean_copy(spec, out, crop_x, fps, notes):
    """One uniform file: the editing tools misread rotated, HDR and variable-frame-rate phone clips."""
    clip, start, end = slice_of(spec)
    i, name = info(clip), os.path.basename(clip)
    if start is not None:
        if start >= i["v_seconds"]:
            stop(f"{name} is only {i['v_seconds']:.1f} s long")
        start, end = into_pause(clip, start, i["v_seconds"], name, notes), into_pause(clip, min(end, i["v_seconds"]), i["v_seconds"], name, notes)
        i["v_seconds"] = min(end, i["v_seconds"]) - start
    if not i["acodec"]:
        stop(f"{name} has no sound, so there is nothing to cut to. Check it's the right file.")
    x = crop_x
    if i["w"] / i["h"] > W / H + 0.02:                  # wider than a reel: keep the face in the picture
        if x is None:
            sw, f = i["w"] * H / i["h"], faces(clip, i["seconds"])
            x = min(1, max(0, (statistics.median(k[0] for k in f) * sw - W / 2) / (sw - W))) if f else None
            notes.append(f"{name}: cropped to upright around the face" if f else f"{name}: cropped to the middle because no face was "
                         "found. LOOK at a frame, and rerun with --crop-x 0 to 1 if it's off")
        if i["w"] > i["h"]:
            notes.append(f"{name}: filmed sideways, so the crop loses sharpness. Film upright next time")
    x = 0.5 if x is None else x
    vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}:(iw-{W})*{x:.4f}:(ih-{H})/2",
          "setsar=1", f"fps={fps}"]
    if i["trc"] in LUTS:
        if not os.path.exists(os.path.join(ASSETS, LUTS[i["trc"]])):
            stop("the colour tables are missing: reel.py check shows the command that makes them")
        vf += ["scale=in_color_matrix=bt2020:in_range=tv:out_range=pc", "format=gbrp10le", f"lut3d=file={LUTS[i['trc']]}:interp=tetrahedral",
               "setparams=color_primaries=bt709:color_trc=bt709"]
        notes.append(f"{name}: converted the phone's HDR colour to normal colour")
    vf += ["scale=out_color_matrix=bt709:out_range=tv", "format=yuv420p",
           "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"]
    part = [] if start is None else ["-ss", f"{start:.3f}", "-t", f"{end - start:.3f}"]
    run(["ffmpeg", "-v", "error", "-y", "-hwaccel", "auto", "-threads", "4", *part, "-i", os.path.abspath(clip), "-map", "0:v:0", "-map", "0:a:0",
         "-vf", ",".join(vf), "-fps_mode", "cfr", *encoder(16), "-af", "aresample=48000:async=1:first_pts=0", "-c:a", "pcm_s16le",
         "-ac", "2", "-shortest", "-map_metadata", "-1", out], cwd=ASSETS)
    o = info(out)
    if abs(o["v_seconds"] - i["v_seconds"]) > 0.25:
        stop(f"the clean copy of {name} is {o['v_seconds']:.1f} s but the original is {i['v_seconds']:.1f} s: footage went missing")
    return i


def prep(a):
    os.makedirs(a.folder, exist_ok=True)
    out, notes, marks, lengths, clock = os.path.abspath(os.path.join(a.folder, "clip.mp4")), [], [], [], 0.0
    if any(os.path.abspath(slice_of(c)[0]) == out for c in a.clips):
        stop("choose a different folder: this would write over the original clip")
    first = info(slice_of(a.clips[0])[0])["fps"]
    fps = min((24000 / 1001, 24, 25), key=lambda f: abs(f - first)) if 22 < first < 26.5 else 30
    with tempfile.TemporaryDirectory(dir=a.folder) as tmp:
        for n, c in enumerate(a.clips):
            part = os.path.abspath(os.path.join(tmp, f"{n}.mov"))
            i = clean_copy(c, part, a.crop_x, fps, notes)
            marks.append(f"{clock:.1f} s: {os.path.basename(c)} ({i['w']}x{i['h']}, {i['fps']:.4g} fps)")
            lengths.append(info(part)["v_seconds"])
            clock += lengths[-1]
        with open(os.path.join(tmp, "list.txt"), "w", encoding="utf-8") as f:       # exact lengths keep every frame on the grid
            f.writelines(f"file '{n}.mov'\nduration {x:.6f}\n" for n, x in enumerate(lengths))
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c:v", "copy", "-af",
             "aresample=48000:async=1:min_hard_comp=0.005:first_pts=0", "-c:a", "aac", "-b:a", "256k",
             "-movflags", "+faststart", out], cwd=tmp)
    o, L = info(out), loudness(out)
    if abs(o["v_seconds"] - clock) > 0.25:
        stop(f"clip.mp4 is {o['v_seconds']:.1f} s but should be {clock:.1f} s: footage went missing")
    if L["input_i"] < -33:
        notes.append(f"the voice is very quiet ({L['input_i']:.0f} LUFS). It will be raised, but room noise comes up too: hold the phone closer next time")
    if L["input_tp"] > -0.1:
        notes.append("the sound hits the limit in places and may crackle: tell the user to listen to it")
    with open(os.path.join(a.folder, "joins.json"), "w", encoding="utf-8") as f:
        json.dump([round(sum(lengths[:n]), 4) for n in range(1, len(lengths))], f)
    print(f"clip.mp4: {o['seconds']:.1f} s, {W}x{H}, {o['fps']:.4g} fps. Starts at:")
    for m in marks + notes:
        print(" - " + m)
    print(out)


def listen(a):
    """Repair the word times by listening. The speech tool often stretches a word over the pause that follows it, and then
    the cutting tool can't see that pause and captions stay up too long."""
    import numpy as np
    path, clip = os.path.join(a.folder, "work", "transcript.json"), os.path.join(a.folder, "clip.mp4")
    with open(path, encoding="utf-8") as f:
        t = json.load(f)
    if t.get("listened"):                                              # run twice? start again from what the speech tool wrote
        with open(path + ".original", encoding="utf-8") as f:
            t = json.load(f)
    else:
        shutil.copy(path, path + ".original")
    t["listened"] = True
    ws, total = t["words"], info(clip)["seconds"]

    def said(n):
        m = np.zeros(n, bool)
        for w in ws:
            m[int(w["start"] * 100):int(w["end"] * 100) + 1] = True
        return m
    runs = sounds(clip, said=said)
    ums, drawls = find_ums(ws, runs, clip)
    pauses = [(p[1], q[0]) for p, q in zip(runs, runs[1:]) if q[0] - p[1] >= 0.3]
    marked = [(w["start"], w["end"]) for w in ws if w.get("found")]
    sound = lambda s, e: (sum(max(0, min(e, q) - max(s, p)) for p, q in runs)                # real speech only
                          - sum(max(0, min(e, q) - max(s, p)) for p, q in marked))
    fixed = []
    for s, e in pauses:
        for i, w in enumerate(ws):
            if w["end"] <= s + 0.05 or w["start"] >= e - 0.03 or w.get("found"):
                continue
            old = (w["start"], w["end"])
            if sound(w["start"] - 0.06, s) >= 0.05:                    # the word was said before the pause
                w["end"] = round(s, 3)
                if i + 1 < len(ws) and old[1] > e and 0 <= ws[i + 1]["start"] - e < 0.35:
                    ws[i + 1]["start"] = round(e, 3)
            elif w["end"] > e:                                         # it only starts after the pause
                w["start"] = round(e, 3)
            else:
                print(f"no sound under \"{w['w']}\" at {w['start']:.2f} s: probably never said. Check the words around it")
                continue
            w["start"] = min(w["start"], w["end"] - 0.02)
            if i and s - 0.35 < old[0] < s:
                fixed.append(f"{s:.2f}-{e:.2f} hidden in \"{w['w']}\"")
    for i, w in enumerate(ws):                                         # a word marked as over while it can still be heard
        nxt = ws[i + 1]["start"] if i + 1 < len(ws) else total
        tail = next((q for p, q in runs if p < w["end"] < q), None)
        if tail and 0.03 < min(tail, nxt) - w["end"] <= 0.4:
            w["end"] = round(min(tail, nxt), 3)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(t, f, indent=1, ensure_ascii=False)
    print(f"{len(pauses)} pauses of 0.3 s or more. Found inside words and repaired: " + (", ".join(fixed) or "none"))
    print(f"ums the speech tool left out, now marked so the cut removes them: {', '.join(ums) or 'none'}")
    print(f"drawn-out words or glued ums that get shorter: {', '.join(drawls) or 'none'}")
    odd = [(max(p, a1["end"]), min(q, b1["start"])) for a1, b1 in zip(ws, ws[1:]) for p, q in runs
           if min(q, b1["start"] - 0.08) - max(p, a1["end"] + 0.08) >= 0.18]
    print("sound with no word (um, laugh, breath, noise?): " + (", ".join(f"{s:.2f}-{e:.2f}" for s, e in odd) or "none"))
    slow = [f"\"{w['w']}\" {w['start']:.2f}-{w['end']:.2f}" for w in ws if w["end"] - w["start"] > 0.3 + 0.075 * len(re.sub(r"[^\w]", "", w["w"]))]
    print("drawn-out words, sometimes hiding an um: " + (", ".join(slow) or "none"))


# a held tone can't be the end or the start of these: "it", "job", "like" / "so", "but", "the"
HARD_END = re.compile(r"([bckpqtx]|[^aeioun]d|[^n]g)e?$|[कखगघचछजझटठडढतथदधपफबभ]$")
HARD_START = re.compile(r"[bcdfghjkpqstx]|[कखगघचछजझटठडढतथदधपफबभशषसह]")


def held(path):
    """[(from, to)]: voiced sounds that stay the same for a moment. That's what an "um" or "uh" is, and normal speech hardly ever does it.
    The speech tool leaves most of them out and stretches the words next to them instead."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    n = (len(x) - 400) // 160
    if n < 50:
        return []
    power = np.concatenate([np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 400)[::160][k:k + 2000] * np.hanning(400), 512)) ** 2
                            for k in range(0, n, 2000)])[:n]
    hz = np.fft.rfftfreq(512, 1 / 16000)
    mel = np.linspace(2595 * np.log10(1 + 80 / 700), 2595 * np.log10(1 + 7600 / 700), 26)
    e = 700 * (10 ** (mel / 2595) - 1)
    bands = np.array([np.maximum(0, np.minimum((hz - a) / (b - a), (c - hz) / (c - b))) for a, b, c in zip(e, e[1:], e[2:])])
    tone = 10 * np.log10(power @ bands.T + 1e-7)
    tone -= tone.mean(1, keepdims=True)                                # its colour, whatever the loudness
    tone = np.apply_along_axis(lambda c: np.convolve(c, np.ones(3) / 3, "same"), 0, tone)
    db = 10 * np.log10(power.sum(1) + 1e-9)
    voiced = 10 * np.log10((power[:, (hz > 80) & (hz < 1000)].sum(1) + 1e-9) / (power[:, hz > 3000].sum(1) + 1e-9)) > 4
    change = np.pad(np.abs(tone[4:] - tone[:-4]).mean(1), 2, mode="edge")
    still = voiced & (db > np.percentile(db[db > db.max() - 35], 75) - 15) & (change < 3.0)
    edge = np.flatnonzero(np.diff(np.concatenate([[0], still.astype(int), [0]])))
    out = []
    for a, b in zip(edge[::2], edge[1::2]):
        if out and a - out[-1][1] <= 2:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [((a - 2) / 100 + 0.0125, (b + 2) / 100 + 0.0125) for a, b in out if b - a >= 12]


def find_ums(ws, runs, clip):
    """Mark the ums the speech tool left out, and take their time back from the words that swallowed them.
    A clipped word is worse than a leftover "uh". So a held sound goes completely only if it can't be part of the word next to it.
    Where it could be ("sooo", "home", "aaand"), a tenth of a second stays with the word and only the excess is marked."""
    sound = lambda s, e: sum(max(0, min(e, q) - max(s, p)) for p, q in runs)
    joined = []                                                        # a gap under 0.1 s is a "t" or a "p", not a pause
    for p, q in runs:
        if joined and p - joined[-1][1] < 0.1:
            joined[-1][1] = q
        else:
            joined.append([p, q])
    ums, drawls = [], []
    for a, b in held(clip):
        near = [w for w in ws if w["start"] < b - 0.02 and w["end"] > a + 0.02]
        written = next((w for w in near if bare(w["w"]) in FILLERS), None)
        if written:                                                    # the speech tool heard this one; just place it exactly
            written["start"], written["end"], written["found"] = round(a, 3), round(b, 3), True
            continue
        p, q = next(((p, q) for p, q in joined if p < b and q > a), (a, b))
        glued_left, glued_right = p < a - 0.05, q > b + 0.05
        if glued_left and glued_right and any(w["start"] <= a - 0.05 and w["end"] >= b + 0.05 for w in near):
            continue                                                   # the middle of one word, drawn out on purpose: "reeeally"
        sides = [(sound(w["start"], a), sound(b, w["end"]), w) for w in near]
        alone = not glued_left and not glued_right and (q - p) - (b - a) < 0.05            # nothing but one held tone between pauses
        if any(left + right < 0.05 and not (alone and bare(w["w"]) not in ONE_SOUND) for left, right, w in sides):
            continue                                                   # nothing else to be heard in that word: this is the word
        for left, right, w in sides:                                   # which side of the held sound was the word really on?
            if left > right or (left == right and glued_left):
                w["end"] = round(max(w["start"] + 0.02, a), 3)
            else:
                w["start"] = round(min(w["end"] - 0.02, b), 3)
        before = [w for w in ws if w["start"] < a and not w.get("found")]
        after = [w for w in ws if w["end"] > b and not w.get("found")]
        s, e = a, b
        if glued_left and before and not HARD_END.search(bare(before[-1]["w"])):
            s = a + 0.1                                                # the word ends in a sound people draw out
        if glued_right and after:
            until = min(q, after[1]["start"] if len(after) > 1 else q)
            if until - b < max(0.07, 0.035 * len(bare(after[0]["w"]))) or not HARD_START.match(bare(after[0]["w"])):
                e = b - 0.1                                            # it starts with a sound people draw out, or too little would be left
        whole = (s, e) == (a, b)
        if e - s < (0.12 if whole else 0.2):                           # shaving less off a drawl isn't worth a visible jump
            for w in near:                                             # leave everything as it was heard
                w["end"] = round(b, 3) if w["end"] == round(a, 3) else w["end"]
                w["start"] = round(a, 3) if w["start"] == round(b, 3) else w["start"]
            continue
        for w in near:
            if w["end"] == round(a, 3):
                w["end"] = round(s, 3)
            elif w["start"] == round(b, 3):
                w["start"] = round(e, 3)
        beside = f"{s:.2f}-{e:.2f} ({before[-1]['w'] if before else 'start'} _ {after[0]['w'] if after else 'end'})"
        (ums if whole else drawls).append(beside)
        ws.append({"w": "um" if whole else "(drawl)", "start": round(s, 3), "end": round(e, 3), "found": True})
        ws.sort(key=lambda w: w["start"])
    return ums, drawls


def around(runs, db, before_end, gone_start, gone_end, after_start):
    """Where the sounds really are around a word that goes: (last kept word ends, the removed bit starts, it ends, next kept word starts).
    Glued to a neighbour? Then the edge is the quietest spot between them."""
    import numpy as np

    def dip(a, b):
        i, j = max(0, int(a * 100)), max(1, int(b * 100))
        return (i + int(np.argmin(db[i:j + 1]))) / 100 if len(db[i:j + 1]) else (a + b) / 2

    middle = (gone_start + gone_end) / 2

    def edge(left_ends, right_starts):                                 # the silence between two words, if there is one
        a, b = min(left_ends, right_starts) - 0.12, max(left_ends, right_starts) + 0.12
        a, b = (a, min(b, middle)) if right_starts <= middle else (max(a, middle), b)
        gaps = [(p[1], q[0]) for p, q in zip(runs, runs[1:]) if p[1] < b and q[0] > a and q[0] - p[1] >= 0.03]
        if gaps:
            return max(gaps, key=lambda g: min(g[1], b) - max(g[0], a))
        t = dip(min(left_ends, right_starts) - 0.06, max(left_ends, right_starts) + 0.06)
        return t, t
    end, gone_from = edge(before_end, gone_start) if before_end is not None else (None, gone_start)
    gone_to, start = edge(gone_end, after_start) if after_start is not None else (gone_end, None)
    return end, gone_from, gone_to, start


def cut(a):
    """Run the installed cutting tool with two things improved. It plays the voice 30 ms late, and wherever words go (an um, a stutter, a first take) it
    keeps a short beat out of the gap, and when the um is glued to a word that beat is a scrap of the um, or nothing is cut at
    all. Here the voice is moved back in time, and the beat only ever comes from real silence."""
    import importlib.util
    found = importlib.util.spec_from_file_location("edit_video", os.path.join(CUTTER, "edit_video.py"))
    tool = importlib.util.module_from_spec(found)
    found.loader.exec_module(tool)
    clip, first_plan, first_mark, first_chain = os.path.join(a.folder, "clip.mp4"), tool.plan_spans, tool.mark, tool.audio_chain
    db = curve(clip)
    joins = []
    if os.path.exists(os.path.join(a.folder, "joins.json")):
        with open(os.path.join(a.folder, "joins.json"), encoding="utf-8") as f:
            joins = exact_cuts(clip, json.load(f), info(clip)["fps"])

    def mark(words, spec):                                             # ums found by ear go too, even glued on both sides
        reason, maybe = first_mark(words, spec)
        for i, w in enumerate(words):
            if w.get("found") and reason[i] is None and not any(s - 0.02 <= w["start"] and w["end"] <= e + 0.02 for s, e in spec.get("keep", [])):
                reason[i] = "filler"
        return reason, maybe

    def plan(words, reason, spec, total, fps, *rest):
        import numpy as np
        spans, log = first_plan(words, reason, spec, total, fps, *rest)
        said = np.zeros(len(db), bool)
        for w in words:
            said[int(w["start"] * 100):int(w["end"] * 100) + 1] = True
        runs, style = sounds(clip, said=lambda n: said, db=db), tool.PRESETS.get(spec.get("style", "youtube"), tool.PRESETS["youtube"])
        kept = [i for i, r in enumerate(reason) if r is None]
        gone = [[p[1], q[0]] for p, q in zip(spans, spans[1:])]
        first, last = spans[0][0], spans[-1][1]
        for i, j in zip(kept, kept[1:]):
            if j == i + 1 or words[j]["start"] - words[i]["end"] > 60:
                continue
            end, from_, to, start = around(runs, db, words[i]["end"], words[i + 1]["start"], words[j - 1]["end"], words[j]["start"])
            beat = style["end"] if words[i]["w"][-1:] in ".?!" else style["mid"]
            left, right = max(0, from_ - end), max(0, start - to)
            keep_left = min(left, 0.6 * beat)
            keep_right = min(right, beat - keep_left)
            keep_left = min(left, beat - keep_right)
            s, e = round((end + keep_left) * fps) / fps, round((start - keep_right) * fps) / fps
            if e > start + 0.008:
                e -= 1 / fps                                           # never into the next word
            for t in joins:                                            # don't leave a sliver of the old shot next to a join
                s, e = (t if 0 < s - t < 0.25 else s), (t if 0 < t - e < 0.25 else e)
            gone = [g for g in gone if g[1] <= words[i]["end"] - 0.05 or g[0] >= words[j]["start"] + 0.05]
            what = " ".join(w["w"] for w in words[i + 1:j])
            log = [x for x in log if not (x[3] and x[0] < words[j]["start"] and x[1] > words[i]["end"])]
            if e - s < 1.5 / fps:
                print(f"NOTE: \"{what}\" at {words[i + 1]['start']:.2f} s is too short and too glued to its neighbours to cut cleanly, so it stays")
                continue
            gone.append([s, e])
            log.append((s, e, ", ".join(sorted({reason[k].split(":")[0] for k in range(i + 1, j)})), what))
        if kept[0] > 0:                                                # an um before the very first word
            _, _, to, start = around(runs, db, None, words[0]["start"], words[kept[0] - 1]["end"], words[kept[0]]["start"])
            first = max(first, round((start - min(max(0, start - to), 0.12)) * fps) / fps)
        if kept[-1] < len(words) - 1:                                  # and one after the very last
            _, from_, _, _ = around(runs, db, words[kept[-1]]["end"], words[kept[-1] + 1]["start"], words[-1]["end"], None)
            last = min(last, round((from_ - 0.02) * fps) / fps)
        edges, out = first, []
        for s, e in sorted(gone):
            if e <= first or s >= last:
                continue
            if s - edges > 0.5 / fps:
                out.append((edges, s))
            edges = max(edges, e)
        out.append((edges, last))
        with open(os.path.join("edited", "kept.json"), "w", encoding="utf-8") as f:
            json.dump([[round(x, 3), round(y, 3)] for x, y in out], f)
        glued = [f"\"{w['w']}\" {w['start']:.2f}" for w, r in zip(words, reason) if r is None and bare(w["w"]) in FILLERS]
        if glued:
            print("still in, said in one breath with the words around it (add to \"cut\" if it bothers you): " + ", ".join(glued))
        return out, sorted(log)
    def chain(*given):                                                 # its limiter and noise reduction hold the voice back: bring it back to the lips
        c = first_chain(*given)
        late = 0.005 + (0.025 if any(x.startswith("afftdn") for x in c) else 0)
        return c + [f"atrim=start={late}", "asetpts=PTS-STARTPTS", f"apad=pad_dur={late}"]
    tool.plan_spans, tool.mark, tool.audio_chain = plan, mark, chain
    here = os.getcwd()
    os.chdir(a.folder)
    try:
        sys.argv = ["edit_video.py", "edit.json", "--transcript", "work/transcript.json", "--out", "edited"] + (["--plan"] if a.plan else [])
        tool.main()
    finally:
        os.chdir(here)


def exact_cuts(video, times, fps, reach=4):
    """The frame where the picture really changes near each expected cut. One frame off shows as a flash of the wrong framing."""
    import numpy as np

    def one(t):
        first = max(0, round(t * fps) - reach - 1)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, first - 0.5) / fps:.4f}", "-i", video, "-frames:v", str(2 * reach + 2),
                              "-vf", "scale=90:160:flags=area,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                             capture_output=True).stdout               # passthrough: otherwise the first frame can come twice
        f = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(int)
        change = [float(np.abs(f[i] - f[i - 1]).mean()) for i in range(1, len(f))]
        top = sorted(change)[-2:]
        if len(top) < 2 or top[1] < max(1.5, 1.6 * top[0]):
            return t                                                   # no clear jump: keep the sum
        return (first + 1 + change.index(max(change))) / fps

    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(one, times))


def words(a):
    with open(os.path.join(a.folder, "work", "transcript.json"), encoding="utf-8") as f:
        t = json.load(f)
    with open(os.path.join(a.folder, "edited", "manifest.json"), encoding="utf-8") as f:
        spans = json.load(f)["kept_spans"]
    want, got = sum(e - s for s, e in spans), info(os.path.join(a.folder, "edited", "edited.mp4"))
    if abs(got["v_seconds"] - want) > 0.12 or abs(got["a_seconds"] - want) > 0.12:
        stop(f"edited.mp4 has {got['v_seconds']:.1f} s of picture and {got['a_seconds']:.1f} s of sound, but the cut should be "
             f"{want:.1f} s. Part of the clip was lost. Run prep on the original and cut again; don't carry on with this file.")
    joins = []
    if os.path.exists(os.path.join(a.folder, "joins.json")):
        with open(os.path.join(a.folder, "joins.json"), encoding="utf-8") as f:
            joins = json.load(f)
    out, cuts, clock = [], [], 0.0
    for s, e in spans:
        cuts += [round(clock + j - s, 3) for j in joins if s + 0.05 < j < e - 0.05]
        for w in t["words"]:
            if w.get("found") or bare(w["w"]) in FILLERS:
                continue
            if s <= (w["start"] + w["end"]) / 2 < e:
                out.append({"word": w["w"], "raw": w["w"], "start": round(clock + max(w["start"], s) - s, 3),
                            "end": round(clock + min(w["end"], e) - s, 3)})
        clock += e - s
        cuts.append(round(clock, 3))
    cuts = [round(c, 4) for c in exact_cuts(os.path.join(a.folder, "edited", "edited.mp4"), cuts[:-1], got["fps"])]
    path = os.path.join(a.folder, "words.json")
    if os.path.exists(path):
        shutil.copy2(path, os.path.join(a.folder, "words.before.json"))
        print("NOTE: this replaces words.json. Fixes you made earlier are in words.before.json; make them again.")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"span": [0, round(clock, 3)], "cuts": cuts, "words": out}, f, indent=1, ensure_ascii=False)
    print("Read every word. Fix any mistake in words.json (keep the times) before making captions:")
    print(" ".join(w["word"] for w in out))
    print(f"{len(out)} words, {clock:.1f} s. Cuts at: " + (" ".join(f"{c:.2f}" for c in cuts) or "none"))
    print(path)


def movement(path, fps=30):
    """(small grey frames, how much each one differs from the one before). The picture is compared in 16 bands from top to
    bottom and the middle value counts, so a caption or sticker appearing isn't taken for a cut."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"fps={fps:.5f},scale=90:160:flags=area,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.int16)
    return f, np.median(np.abs(np.diff(f, axis=0)).reshape(-1, 16, 10, 90).mean((2, 3)), axis=1)


def jumps(f, d):
    """[(frame number, whole picture new?)] for every hard change: cutaways, jump cuts and sudden zooms."""
    import numpy as np
    out = []
    for i, x in enumerate(d):
        near = np.concatenate([d[max(0, i - 5):max(0, i - 1)], d[i + 2:i + 6]])
        if x < 1.2 or (len(near) and x < 2 * near.max()) or (out and i + 1 - out[-1][0] < 7):
            continue
        k = i + int(np.argmax(d[i:i + 2])) + 1                         # first frame of the new picture
        old, new = f[max(0, k - 2)] - f[max(0, k - 2)].mean(), f[min(len(f) - 1, k + 1)] - f[min(len(f) - 1, k + 1)].mean()
        alike = float((old * new).sum() / (np.sqrt((old ** 2).sum() * (new ** 2).sum()) + 1e-6))
        out.append((k, alike < 0.25))
    return out


def flashes(d):
    """Frame numbers where the picture jumps twice within five frames: a sliver of the wrong shot that viewers feel as a glitch."""
    import numpy as np
    strong = [i + 1 for i, x in enumerate(d) if x > max(2.5, 4 * float(np.median(d[max(0, i - 8):i + 9])) + 1)]
    return [x for x, y in zip(strong, strong[1:]) if y - x <= 5]


def study(a):
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for n, p in enumerate(a.reels, 1):
        i = info(p)
        found = jumps(*movement(p))
        cuts, new = [k / 30 for k, _ in found], [k for k, whole in found if whole]
        shots = [y - x for x, y in zip([0] + cuts, cuts + [i["seconds"]])]
        hook = [t for t in (0.1, 0.5, 1, 1.5, 2, 3) if t < i["seconds"]]
        rest = [3 + (i["seconds"] - 3.3) * k / 17 for k in range(1, 18)] if i["seconds"] > 5 else []
        rows.append({"file": os.path.basename(p), "seconds": round(i["seconds"], 1), "cuts": len(cuts),
                     "same_shot_cuts_or_zooms": len(cuts) - len(new), "changes_to_another_picture": len(new),
                     "cuts_per_minute": round(len(cuts) / i["seconds"] * 60, 1), "typical_shot_seconds": round(statistics.median(shots), 1),
                     "longest_shot_seconds": round(max(shots), 1), "first_cut_at": round(cuts[0], 1) if cuts else None,
                     "cuts_at": " ".join(f"{t:.1f}" for t in cuts), "sheet": sheet(p, os.path.join(a.out, f"reference-{n}.jpg"), hook + rest)})
    with open(os.path.join(a.out, "study.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
    print(json.dumps(rows, indent=1, ensure_ascii=False))
    print("Now look at each sheet: caption size, place, font and case, colours, framing, what appears and how often.")


def bare(w):
    return re.sub(r"[^\w'\u0900-\u0963\u0966-\u097f]", "", w).lower()      # keeps Hindi vowel signs


def screens(words, cuts, most, chars):
    """Group words the way a person phrases them: never across a pause, a sentence end or a cut, and not ending on
    a small word like "the". "break": true on a word in words.json forces a new screen after it. Random line breaks
    are the quickest way to spot automatic captions."""
    def pair(c, j):                                    # "piece by piece", "one on one": don't split
        return any(0 < k < len(c) - 1 and bare(c[k - 1]["word"]) == bare(c[k + 1]["word"]) for k in (j - 1, j))
    clauses, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        n = words[i + 1] if i + 1 < len(words) else None
        gap = n["start"] - w["end"] if n else 9
        if (n is None or w.get("break") or re.search(r"[.!?,;:\u2026\u0964]$", w["word"]) or gap > (0.9 if pair(words, i + 1) else 0.35)
                or any(w["start"] < c <= n["start"] + 0.05 for c in cuts)):
            clauses.append(cur)
            cur = []
            while (n and gap <= 1 and len(clauses[-1]) > 1 and bare(clauses[-1][-1]["word"]) in LEADS and re.search(r"\w$", clauses[-1][-1]["word"])
                   and not clauses[-1][-1].get("break") and not any(clauses[-1][-1]["start"] < c <= n["start"] + 0.05 for c in cuts)):
                cur.insert(0, clauses[-1].pop())                       # "team to ... plan": the "to" belongs to what comes next
    out = []
    for c in clauses:
        best, back = [0.0] + [1e9] * len(c), [0] * (len(c) + 1)
        for j in range(1, len(c) + 1):
            for i in range(max(0, j - most * 2), j):
                text, more = " ".join(w["word"] for w in c[i:j]), j < len(c)
                load = sum(0.5 if len(bare(w["word"])) <= 3 else 1 for w in c[i:j])   # short words read faster
                if load > most + 0.5 and j - i > 1:
                    continue
                cost = best[i] + 1 + max(0, len(text) - chars) * 0.4 + 0.002 * (len(text) - chars * 0.65) ** 2
                if more:
                    after, last, prev = bare(c[j]["word"]), bare(c[j - 1]["word"]), bare(c[j - 2]["word"]) if j - i > 1 else "and"
                    if last in OBJECTS and prev not in OPENERS:                       # "use it", "let me": a fine place to stop
                        cost += 0 if after in OPENERS else 0.3
                    elif after not in CLAUSES:                                        # "what the goal is | and ..." reads fine
                        cost += 1.5 * (last in SMALL or last in CLAUSES)
                    cost += 1.2 * (after in PARTS) + 1.5 * pair(c, j)
                    cost -= 0.9 if after in CLAUSES else 0.45 if after in OPENERS else 0      # a natural place to breathe
                cost += 0.5 * any(bare(w["word"]) in CLAUSES for w in c[i + 1:j - 1])  # running past an "and"
                cost += 0.6 * (j - i == 1 and len(c) > 1 and len(text) < 6)           # a lonely short word
                cost += 0.7 * (c[j - 1]["end"] - c[i]["start"] < 0.3)                 # gone before it's read
                if cost < best[j]:
                    best[j], back[j] = cost, i
        j, groups = len(c), []
        while j:
            groups.append(c[back[j]:j])
            j = back[j]
        out += groups[::-1]
    return out


def window(text):
    m = re.fullmatch(r"([\d.]+)-([\d.]+)", text)
    if not m or float(m[2]) <= float(m[1]):
        stop(f"write a time range as START-END in seconds, like 3.2-5.0 (got {text})")
    return float(m[1]), float(m[2])


def colour(h):
    return "&H00" + h[4:6] + h[2:4] + h[0:2]


def plain_text(t):
    return t.replace("{", "(").replace("}", ")").replace("\\", "/")


def script(folder, name, look, lines):
    """Write a subtitle file. FFmpeg's text engine draws it: fast, any installed font, and Hindi joins correctly."""
    with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nYCbCr Matrix: {look.get('matrix', 'TV.709')}\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
                "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                f"Style: C,{look['font']},{look['size']},{colour(look['color'])},{colour(look['color'])},&H00000000,&H00000000,"
                f"{-1 if look['bold'] else 0},0,0,0,100,100,{look['spacing']},0,1,0,0,5,0,0,0,1\n\n[Events]\n"
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(lines) + "\n")


def drawn(text, x, y, look, start="0:00:00.00", end="9:00:00.00", plain=None):
    """The text with a soft dark glow behind it, not a hard outline."""
    out = []
    if look["shadow"] > 0:
        al, size = f"&H{int(255 * (1 - look['shadow'])):02X}&", look["size"]
        out.append(f"Dialogue: 0,{start},{end},C,,0,0,0,,{{\\pos({x:.0f},{y + size * 0.06:.0f})\\1c&H000000&\\3c&H000000&\\1a{al}\\3a{al}"
                   f"\\bord{size * 0.06:.1f}\\blur{size * 0.14:.1f}}}{plain or text}")
    return out + [f"Dialogue: 1,{start},{end},C,,0,0,0,,{{\\pos({x:.0f},{y:.0f})}}{text}"]


def family_of(font, folder):
    """An installed font's name, or a font file copied next to the reel so the text engine can find it."""
    if not os.path.isfile(font):
        return font
    from PIL import ImageFont
    os.makedirs(os.path.join(folder, "fonts"), exist_ok=True)
    shutil.copy(font, os.path.join(folder, "fonts"))
    return ImageFont.truetype(font, 20).getname()[0]


def measure(texts, look, folder):
    """(widths of the texts in pixels, the font that was really used)"""
    from PIL import Image
    row, big = int(look["size"] * 2), 4000
    lines = [f"Dialogue: 0,0:00:00.00,9:00:00.00,C,,0,0,0,,{{\\pos({big // 2},{row * (n + 0.5):.0f})}}{t}" for n, t in enumerate(texts)]
    script(folder, "measure.ass", dict(look, color="FFFFFF"), lines)
    path = os.path.join(folder, "measure.ass")
    with open(path, encoding="utf-8") as f:
        text = f.read().replace(f"PlayResX: {W}", f"PlayResX: {big}").replace(f"PlayResY: {H}", f"PlayResY: {row * len(texts)}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-v", "info", "-f", "lavfi", "-i", f"color=black:s={big}x{row * len(texts)}:d=0.1", "-vf",
                        "ass=measure.ass:fontsdir=fonts", "-frames:v", "1", "measure.png"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=folder)
    if r.returncode:
        stop("the text could not be drawn: " + r.stderr[-300:])
    with Image.open(os.path.join(folder, "measure.png")) as im:
        g = im.convert("L").point(lambda v: 255 if v > 60 else 0)
        boxes = [g.crop((0, row * n, big, row * (n + 1))).getbbox() for n in range(len(texts))]
    for f in ("measure.ass", "measure.png"):
        os.remove(os.path.join(folder, f))
    used = sorted({u for _, u in re.findall(r"fontselect: \(([^,]+),[^)]*\) -> ([^,\n]+)", r.stderr)})
    return [b[2] - b[0] if b else 0 for b in boxes], ", ".join(used) or "unknown"


def captions(a):
    video = os.path.abspath(a.base or os.path.join(a.folder, "edited", "edited.mp4"))
    with open(os.path.join(a.folder, "words.json"), encoding="utf-8") as f:
        d = json.load(f)
    words, total, cuts, skip = d["words"], info(video)["seconds"], d.get("cuts", []), [window(x) for x in a.skip]
    look = {"font": family_of(a.font, a.folder), "size": a.size, "color": a.color, "bold": a.bold, "spacing": a.spacing, "shadow": a.shadow}
    if a.y == "auto":
        f = faces(video, total, 8)
        chin = max(k[2] for k in f) if f else None
        y = min(0.66, max(0.56, chin + 0.075)) if f else 0.64
        print(f"chin at {chin:.0%} of the height, captions at {y:.0%}" if f else "no face found: captions at 64%, check the sheet")
        if f and y - chin < 0.05:
            print("the face is low or fills the frame, so the captions sit close to the chin: check the sheet")
    else:
        y = float(a.y)
        if not 0.14 <= y <= 0.68:
            print("note: Instagram's own buttons and text cover the top 14% and the bottom third")
    case = {"upper": str.upper, "lower": str.lower, "as-is": str}[a.case]
    words = [w for w in words if not any(x <= (w["start"] + w["end"]) / 2 < b for x, b in skip)]
    cuts = sorted(cuts + [x for x, _ in skip])                       # a caption stops where a graphic with its own words starts
    groups = screens(words, cuts, a.words, a.chars)

    shown = []
    for n, g in enumerate(groups):
        s, e = g[0]["start"], g[-1]["end"] + 0.25
        if n + 1 < len(groups):
            nxt = groups[n + 1][0]["start"]
            e = nxt if nxt - g[-1]["end"] < 0.45 else min(e, nxt)
        e = min([e, total] + [c for c in cuts if s + 0.05 < c < e])
        s = max([s] + [b for x, b in skip if x <= s < b])
        raw = [(plain_text(re.sub(r"[.,;:\u2026\u0964\"\u201c\u201d]+$", "", w["word"])), w.get("accent")) for w in g]
        plain = " ".join(case(t) for t, _ in raw)
        fancy = " ".join(f"{{\\1c{colour(a.accent)}&}}{case(t)}{{\\1c{colour(a.color)}&}}" if k and a.accent else case(t) for t, k in raw)
        shown.append((s, e, plain, fancy))
    if not shown:
        stop("no captions were made: check words.json")
    wide, used = measure(sorted({x[2] for x in shown}, key=len)[-6:], look, a.folder)
    print(f"font asked for: {look['font']}, font used: {used}. If they don't match, the font isn't installed and a plain one was used instead.")
    if max(wide) > SAFE_W:
        look["size"] = int(a.size * SAFE_W / max(wide))
        print(f"size lowered from {a.size} to {look['size']} so the longest line stays on the screen (or use a smaller --chars)")
    lines = [d for s, e, plain, fancy in shown for d in drawn(fancy, W // 2, y * H, look, stamp_of(s), stamp_of(e), plain)]
    script(a.folder, "captions.ass", look, lines)
    print(f"{len(shown)} screens: " + " | ".join(x[2] for x in shown))
    pick = [shown[round(k * (len(shown) - 1) / 11)] for k in range(12)] if len(shown) > 12 else shown
    print("Look at this sheet: " + sheet(video, os.path.join(a.folder, "captions-sheet.jpg"), [(x[0] + x[1]) / 2 for x in pick],
                                         width=260, burn=BURN, cwd=a.folder))


def cover(a):
    """The sharpest frame near a moment, with a short title where it doesn't touch the face."""
    import cv2
    video = os.path.abspath(a.base or os.path.join(a.folder, "edited", "edited.mp4"))
    out, best = os.path.join(a.folder, "cover.jpg"), None
    with tempfile.TemporaryDirectory(dir=a.folder) as tmp:
        run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a.time - 0.3):.3f}", "-t", "0.6", "-i", video, "-q:v", "1", os.path.join(tmp, "%03d.png")])
        for f in sorted(os.listdir(tmp)):
            g = cv2.imread(os.path.join(tmp, f), cv2.IMREAD_GRAYSCALE)
            sharp = cv2.Laplacian(g[int(H * 0.15):int(H * 0.6)], cv2.CV_64F).var()
            if best is None or sharp > best[0]:
                best = (sharp, os.path.join(tmp, f))
        if best is None:
            stop("there is no picture at that time")
        q = face_in(cv2.resize(cv2.imread(best[1]), (540, 960)))
        boxes = [(q[0] - 1, q[1], 2, q[2] - q[1])] if q else []
        lines = [plain_text(t.strip()) for t in a.title.split("/") if t.strip()]
        look = {"font": family_of(a.font, a.folder), "size": 100, "color": a.color, "bold": a.bold, "spacing": a.spacing, "shadow": a.shadow,
                "matrix": "None"}                                    # the video setting turns white grey on a still picture
        wide, used = measure(lines, look, a.folder)
        look["size"] = min(230, int(100 * SAFE_W / max(wide)))
        tall = len(lines) * look["size"] * 0.98
        if a.y != "auto":
            mid = float(a.y) * H
        elif len(boxes):
            _, fy, _, fh = (2 * v for v in max(boxes, key=lambda b: b[2] * b[3]))
            hair, chin = fy - fh * 0.38, fy + fh * 1.02
            above = hair - GRID_TOP
            mid = GRID_TOP + above / 2 if above > tall * 1.08 else chin + fh * 0.12 + tall / 2
        else:
            mid = H * 0.68
        mid = min(max(mid, GRID_TOP + tall / 2 + 20), H - GRID_TOP - tall / 2 - 20)   # the profile grid cuts off the top and bottom
        ass = [d for n, t in enumerate(lines) for d in drawn(t, W // 2, mid - tall / 2 + look["size"] * 0.98 * (n + 0.5), look)]
        script(a.folder, "cover.ass", look, ass)
        run(["ffmpeg", "-v", "error", "-y", "-i", best[1], "-vf", "ass=cover.ass:fontsdir=fonts", "-frames:v", "1", "-q:v", "2", "-update", "1",
             "cover.jpg"], cwd=a.folder)
        os.remove(os.path.join(a.folder, "cover.ass"))
    print(f"font used: {used}. Title {look['size']} px, centred at {mid / H:.0%} of the height" + ("" if len(boxes) else ". NO FACE FOUND: check it covers nothing"))
    print(f"Look at it, eyes and expression too: {out}")


def piece(a):
    os.makedirs(os.path.join(a.folder, "pieces"), exist_ok=True)
    out, src = os.path.join(a.folder, "pieces", a.name), os.path.join(a.folder, "edited", "edited.mp4")
    fps = info(src)["fps"]
    start, end = round(a.start * fps) / fps, round(a.end * fps) / fps      # whole frames, so the effect goes back exactly where it came from
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, start - 0.25 / fps):.4f}", "-i", src, "-t", f"{end - start:.4f}",
         *encoder(16), "-c:a", "aac", "-b:a", "256k", out + ".mp4"])
    with open(os.path.join(a.folder, "words.json"), encoding="utf-8") as f:
        words = [dict(w, start=round(max(0, w["start"] - start), 3), end=round(min(end, w["end"]) - start, 3)) for w in json.load(f)["words"]
                 if start <= (w["start"] + w["end"]) / 2 < end]
    with open(out + ".words.json", "w", encoding="utf-8") as f:
        json.dump({"span": [0, round(end - start, 3)], "words": words}, f, indent=1, ensure_ascii=False)
    print(" ".join(f"{w['word']}@{w['start']:.2f}" for w in words))
    print(f"{out}.mp4 and {out}.words.json. Put the finished effect back with: build ... --put FILE@{start:.3f}")


def seconds_of(stamp):
    h, m, s = stamp.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def stamp_of(t):
    c = max(0, round(t * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def phrases(folder):
    """[(start, end, text)] of the captions on screen."""
    with open(os.path.join(folder, "captions.ass"), encoding="utf-8") as f:
        rows = [line.rstrip("\n").split(",", 9) for line in f if line.startswith("Dialogue: 1,")]
    return [(seconds_of(r[1]), seconds_of(r[2]), re.sub(r"\{.*?\}", "", r[9])) for r in rows]


def to_phrase(t, shown, hard, total):
    """A framing change belongs exactly on a cut if there is one nearby, else on the start of a phrase."""
    cut = min(hard, key=lambda c: abs(c - t), default=None)
    if cut is not None and abs(cut - t) <= 0.35:
        return cut
    near = min((p[0] for p in shown), key=lambda p: abs(p - t), default=None)
    if near is not None and abs(near - t) <= 0.3:
        return near
    inside = [p for p in shown if p[0] + 0.3 < t < p[1] - 0.12]
    if inside and 0.1 < t < total - 0.1:
        after = [p[0] for p in shown if p[0] > t]
        print(f"NOTE: the framing changes in the middle of \"{inside[0][2]}\" at {t:.2f} s. Better at {inside[0][0]:.2f}"
              + (f" or {after[0]:.2f}" if after else ""))
    return t


def trim_captions(folder, edges, fps):
    """End a caption exactly at a cut when it would hang over it by a few frames."""
    with open(os.path.join(folder, "captions.ass"), encoding="utf-8") as f:
        lines = f.read().split("\n")
    for n, line in enumerate(lines):
        if line.startswith("Dialogue:"):
            r = line.split(",", 9)
            s, e = seconds_of(r[1]), seconds_of(r[2])
            for c in edges:
                if s + 0.3 < c < e + 0.02 and e - c <= 0.3:
                    e = c - 0.5 / fps                                  # half a frame early, or rounding shows it one frame too long
                elif s - 0.02 < c < e and c - s <= 0.12:
                    s = c - 0.5 / fps
            lines[n] = ",".join([r[0], stamp_of(s), stamp_of(e)] + r[3:])
    with open(os.path.join(folder, "captions.build.ass"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def build(a):
    base, out = os.path.abspath(a.base or os.path.join(a.folder, "edited", "edited.mp4")), os.path.abspath(a.out)
    i = info(base)
    if out == base:
        stop("give the final file a different name")
    fps, snap = i["fps"], lambda t: round(t * i["fps"]) / i["fps"]
    cmd, graph, last, n, mixed = ["ffmpeg", "-v", "error", "-y", "-i", base], [], "[0:v]", 0, []
    if not a.no_captions and not os.path.exists(os.path.join(a.folder, "captions.ass")):
        stop("make the captions first (reel.py captions), or add --no-captions")
    edges = []                                                         # every hard change of picture
    if not a.base and os.path.exists(os.path.join(a.folder, "words.json")):
        with open(os.path.join(a.folder, "words.json"), encoding="utf-8") as f:
            edges = json.load(f).get("cuts", [])
    shown, moves, puts = [] if a.no_captions else phrases(a.folder), [], []
    for spec in a.put:
        path, _, when = spec.rpartition("@")
        s, _, e = when.partition("-")
        s, still = snap(float(s)), path.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))
        if not os.path.isfile(path):
            stop(f"can't find {path}")
        if still and not e:
            stop(f"say how long the photo stays: {path}@{s:g}-{s + 2:g}")
        e = snap(float(e)) if e else i["seconds"]
        if not still:
            e = min(e, snap(s + info(path)["v_seconds"]))
        if not 0 <= s < e <= i["seconds"] + 0.05:
            stop(f"{spec} doesn't fit inside the {i['seconds']:.1f} s video")
        puts.append((path, s, e, still))
        edges += [s, e]
    if a.zoom:                                                         # around the face, so the person stays put while the frame tightens
        f = faces(base, i["seconds"], 8)
        cx, cy = (statistics.median(k[0] for k in f), statistics.median((k[1] + k[2]) / 2 for k in f)) if f else (0.5, 0.38)
    for z, spec in enumerate(a.zoom):
        parts = spec.split(":")
        (s, e), amount, how = window(parts[0]), float(parts[1]) if len(parts) > 1 else 1.14, parts[2] if len(parts) > 2 else ""
        if i["seconds"] - e < 0.4:                                     # nearly at the end: hold it to the very last frame
            e = i["seconds"]
        s, e = (snap(to_phrase(min(t, i["seconds"]), shown, edges, i["seconds"])) if 0 < t < i["seconds"] else snap(min(t, i["seconds"])) for t in (s, e))
        moves += [e] if how else [s, e]
        if not 1 < amount <= 1.35 or how not in ("", "slow") or e <= s:
            stop(f"write a zoom as START-END:1.14 or START-END:1.12:slow, up to 1.35 before it looks blurry (got {spec})")
        grow = f"(1-cos(PI*clip((on-{round(s * fps)})/{round((e - s) * fps)},0,1)))/2" if how else "1"
        k = f"(1-1/(1+{amount - 1:.4f}*{grow}))"
        left, right, top, bottom = f"{cx * W:.1f}*{k}", f"W-{(1 - cx) * W:.1f}*{k}", f"{cy * H:.1f}*{k}", f"H-{(1 - cy) * H:.1f}*{k}"
        graph.append(f"{last}perspective=x0='{left}':y0='{top}':x1='{right}':y1='{top}':x2='{left}':y2='{bottom}':x3='{right}':y3='{bottom}':"
                     f"sense=source:interpolation=cubic:eval=frame:enable='between(t,{s - 0.002:.4f},{e - 0.5 / fps:.4f})'[z{z}]")
        last = f"[z{z}]"
        print(f"{'slow push in' if how else 'closer framing'} to {amount:g}x: {s:.2f}-{e:.2f} s")
    for path, s, e, still in puts:
        n += 1
        cmd += (["-loop", "1", "-framerate", f"{fps:.5f}", "-t", f"{e - s:.4f}"] if still
                else ["-c:v", "libvpx-vp9"] if path.lower().endswith(".webm") else []) + ["-i", os.path.abspath(path)]   # keeps see-through parts
        graph += [f"[{n}:v]fps={fps:.5f},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,"
                  f"crop={W}:{H},setsar=1,format=yuva420p,trim=duration={e - s:.4f},setpts=PTS-STARTPTS+round({s:.5f}/TB)[p{n}]",
                  f"{last}[p{n}]overlay=eof_action=pass:enable='between(t,{s - 0.002:.4f},{e - 0.5 / fps:.4f})'[v{n}]"]
        last = f"[v{n}]"
        print(f"cutaway {os.path.basename(path)}: {s:.2f}-{e:.2f} s")
    if not a.no_captions:
        trim_captions(a.folder, edges + moves, fps)
    graph.append(f"{last}{'null' if a.no_captions else BURN.replace('captions.ass', 'captions.build.ass')},format=nv12[v]")
    for spec in a.sound:
        name, _, when = spec.rpartition("@")
        t, _, db = when.partition(":")
        path = name if os.path.isfile(name) else os.path.join(SOUNDS, name + ".mp3")
        if not os.path.isfile(path):
            stop(f"no sound called {name}. Built in: " + ", ".join(sorted(f[:-4] for f in os.listdir(SOUNDS) if f.endswith(".mp3"))))
        n += 1
        cmd += ["-i", os.path.abspath(path)]
        graph.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={float(db or -20)}dB,adelay={round(float(t) * 1000)}:all=1[s{n}]")
        mixed.append(f"[s{n}]")
    if mixed:
        graph.append(f"[0:a]aformat=channel_layouts=stereo[voice];[voice]{''.join(mixed)}amix=inputs={len(mixed) + 1}:duration=first:normalize=0[a]")
    first = out + ".part.mp4"
    run(cmd + ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]" if mixed else "0:a:0", "-r", f"{fps:.5f}", *encoder(18),
               *(["-c:a", "aac", "-b:a", "256k", "-ar", "48000"] if mixed else ["-c:a", "copy"]), "-map_metadata", "-1", "-movflags", "+faststart", first],
        cwd=a.folder)
    if not a.no_captions:
        os.remove(os.path.join(a.folder, "captions.build.ass"))
    L = loudness(first)
    if abs(L["input_i"] - LUFS) > 1 or L["input_tp"] > -1 or i["acodec"] != "aac":
        run(["ffmpeg", "-v", "error", "-y", "-i", first, "-c:v", "copy", "-af",
             f"loudnorm=I={LUFS}:TP={PEAK}:LRA=11:measured_I={L['input_i']}:measured_TP={L['input_tp']}:measured_LRA={L['input_lra']}:"
             f"measured_thresh={L['input_thresh']}:offset={L['target_offset']}:linear=true,aresample=48000", "-c:a", "aac", "-b:a", "256k",
             "-movflags", "+faststart", out])
        os.remove(first)
        print("sound levelled for Instagram")
    else:
        os.replace(first, out)
    if abs(info(out)["v_seconds"] - i["v_seconds"]) > 0.12:
        stop(f"the final file is {info(out)['v_seconds']:.1f} s but should be {i['v_seconds']:.1f} s")
    print(out)


def qa(a):
    i, L, bad = info(a.video), loudness(a.video), []

    def line(ok, text):
        print(("PASS   " if ok else "CHECK  ") + text)
        if not ok:
            bad.append(text)
    line((i["w"], i["h"]) == (W, H), f"size {i['w']}x{i['h']}")
    line(23.9 <= i["fps"] <= 60.1, f"{i['fps']:.4g} frames a second")
    line(i["vcodec"] == "h264" and i["pix"] == "yuv420p" and i["acodec"] == "aac", f"format {i['vcodec']} {i['pix']} + {i['acodec']}")
    line(3 <= i["seconds"] <= 180, f"length {i['seconds']:.1f} s")
    line(abs(i["v_seconds"] - i["a_seconds"]) <= 0.12, f"picture {i['v_seconds']:.2f} s, sound {i['a_seconds']:.2f} s")
    if a.expect:
        line(abs(i["v_seconds"] - a.expect) <= 0.35, f"planned length {a.expect:.1f} s, got {i['v_seconds']:.1f} s")
    line(-16 <= L["input_i"] <= -12.5 and L["input_tp"] <= -0.5, f"loudness {L['input_i']:.1f} LUFS, loudest peak {L['input_tp']:.1f} dB")
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-vf", "scale=270:-2,blackdetect=d=0.1:pix_th=0.08,freezedetect=n=-60dB:d=1.2",
               "-af", "silencedetect=noise=-40dB:d=0.8", "-f", "null", "-"]).stderr
    black = re.findall(r"black_start:([\d.]+)", log)
    line(not black, "black frames: " + (", ".join(f"{float(t):.1f}s" for t in black) or "none"))
    froze = re.findall(r"freeze_start: ([\d.]+)", log)
    line(not froze, "picture stands still: " + (", ".join(f"{float(t):.1f}s" for t in froze) + " (fine if it's a photo on purpose)" if froze else "nowhere"))
    quiet = re.findall(r"silence_start: (-?[\d.]+)", log)
    line(not quiet, "dead air: " + (", ".join(f"{max(0, float(t)):.1f}s" for t in quiet) or "none"))
    f, d = movement(a.video, i["fps"])
    slip, cuts = flashes(d), [k for k, _ in jumps(f, d)]
    line(not slip, "one-frame flashes: " + (", ".join(f"{k / i['fps']:.2f}s" for k in slip) or "none"))
    n, name = min(24, max(6, round(i["seconds"] / 1.5))), os.path.splitext(a.video)[0]
    print("Look at every frame on these sheets before saying it's done:")
    print("  the whole reel: " + sheet(a.video, name + "-sheet.jpg", [0.05] + [i["seconds"] * k / n for k in range(1, n)]))
    if cuts:                                                           # the last frame before each cut next to the first one after it
        pairs = [(k + side, f"{k / i['fps']:.2f} {what}") for k in cuts[:24] for side, what in ((-1.5, "before"), (-0.5, "after"))]
        print(f"  both sides of its {len(cuts)} cuts: "
              + sheet(a.video, name + "-cuts.jpg", [max(0, k) / i["fps"] for k, _ in pairs], cols=8, labels=[text for _, text in pairs]))
    print("RESULT: " + ("all technical checks passed" if not bad else f"{len(bad)} to look at"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("check").set_defaults(go=check)
    q = s.add_parser("prep"); q.add_argument("folder"); q.add_argument("clips", nargs="+"); q.add_argument("--crop-x", type=float); q.set_defaults(go=prep)
    q = s.add_parser("listen"); q.add_argument("folder"); q.set_defaults(go=listen)
    q = s.add_parser("cut"); q.add_argument("folder"); q.add_argument("--plan", action="store_true"); q.set_defaults(go=cut)
    q = s.add_parser("words"); q.add_argument("folder"); q.set_defaults(go=words)
    q = s.add_parser("study"); q.add_argument("reels", nargs="+"); q.add_argument("--out", required=True); q.set_defaults(go=study)
    q = s.add_parser("captions"); q.add_argument("folder"); q.add_argument("--base")
    q.add_argument("--font", default="Franklin Gothic Demi Cond", help="the name of an installed font, or a font file"); q.add_argument("--bold", action="store_true")
    q.add_argument("--size", type=int, default=88); q.add_argument("--spacing", type=float, default=0)
    q.add_argument("--case", choices=["as-is", "upper", "lower"], default="as-is")
    q.add_argument("--color", default="FFFFFF"); q.add_argument("--accent", help='colour for words marked "accent": true in words.json')
    q.add_argument("--shadow", type=float, default=0.6, help="0 none, 1 strong"); q.add_argument("--y", default="auto", help="auto, or 0-1 down the screen")
    q.add_argument("--words", type=int, default=4, help="most words at once"); q.add_argument("--chars", type=int, default=25, help="widest line, in letters")
    q.add_argument("--skip", action="append", default=[], metavar="START-END", help="no captions here (a title or graphic is up)"); q.set_defaults(go=captions)
    q = s.add_parser("cover"); q.add_argument("folder"); q.add_argument("time", type=float); q.add_argument("title", help='"FIRST LINE / SECOND LINE"')
    q.add_argument("--base"); q.add_argument("--font", default="Franklin Gothic Demi Cond"); q.add_argument("--bold", action="store_true")
    q.add_argument("--spacing", type=float, default=0); q.add_argument("--color", default="FFFFFF"); q.add_argument("--shadow", type=float, default=0.6)
    q.add_argument("--y", default="auto", help="auto, or the title's middle, 0-1 down the screen"); q.set_defaults(go=cover)
    q = s.add_parser("piece"); q.add_argument("folder"); q.add_argument("start", type=float); q.add_argument("end", type=float); q.add_argument("name"); q.set_defaults(go=piece)
    q = s.add_parser("build"); q.add_argument("folder"); q.add_argument("out"); q.add_argument("--base"); q.add_argument("--no-captions", action="store_true")
    q.add_argument("--zoom", action="append", default=[], metavar="START-END:1.14[:slow]", help="closer framing from a cut, or a slow push in")
    q.add_argument("--put", action="append", default=[], metavar="FILE@START[-END]"); q.add_argument("--sound", action="append", default=[], metavar="NAME@TIME[:dB]")
    q.set_defaults(go=build)
    q = s.add_parser("qa"); q.add_argument("video"); q.add_argument("--expect", type=float); q.set_defaults(go=qa)
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a.go(a)


if __name__ == "__main__":
    main()
