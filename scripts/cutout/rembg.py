"""A light stand-in for the rembg package, used when a cut-out recipe runs with PYTHONPATH pointing at this folder.

The recipes call rembg.new_session() and rembg.remove(). The real package loads a lot it doesn't need here, which is slow
on a small laptop. This runs the same free model file directly, sharpens the edge against the real picture, drops loose
bits of background, and keeps the edge steady from one frame to the next. It also swaps Pillow's pixel-by-pixel fill, which
the recipes use to pick out the person, for an instant one: that fill took 5-12 seconds a frame here.
"""
import os

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw

SIDE, MEAN, STD = 320, np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)


slow_fill = ImageDraw.floodfill


def quick_fill(image, xy, value, border=None, thresh=0):
    if image.mode != "L" or border is not None or thresh:
        return slow_fill(image, xy, value, border, thresh)
    a = np.array(image)
    cv2.floodFill(a, None, (int(xy[0]), int(xy[1])), int(value))
    image.paste(Image.fromarray(a))


ImageDraw.floodfill = quick_fill


class Session:
    def __init__(self, model):
        home = os.environ.get("U2NET_HOME", os.path.join(os.path.expanduser("~"), ".u2net"))
        options = ort.SessionOptions()
        options.intra_op_num_threads = int(os.environ.get("CUTOUT_THREADS", max(1, (os.cpu_count() or 4) // 2)))
        self.net = ort.InferenceSession(os.path.join(home, model + ".onnx"), options, providers=["CPUExecutionProvider"])
        self.last_small, self.last_mask = None, None


def new_session(model="u2net_human_seg", *_, **__):
    return Session(model)


def refine(rgb, mask, radius=10, eps=1e-4):
    """Guided filter: pulls the soft low-resolution edge onto the real edge in the picture (hair, shoulders)."""
    g, box = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, lambda x: cv2.boxFilter(x, -1, (radius * 2 + 1,) * 2)
    mg, mm = box(g), box(mask)
    a = (box(g * mask) - mg * mm) / (box(g * g) - mg * mg + eps)
    return np.clip(box(a) * g + box(mm - a * mg), 0, 1)


def person(mask):
    """Only the biggest connected shape: loose bits of background go."""
    n, labels, stats, _ = cv2.connectedComponentsWithStats((mask > 0.35).astype(np.uint8))
    if n <= 2:
        return mask
    keep = labels == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return mask * cv2.dilate(keep.astype(np.uint8), np.ones((9, 9), np.uint8))


def remove(img, session=None, only_mask=False, **_):
    session = session or Session("u2net_human_seg")
    rgb = np.asarray(img.convert("RGB"))
    small = cv2.resize(rgb, (SIDE, SIDE), interpolation=cv2.INTER_AREA).astype(np.float32)
    x = ((small / max(small.max(), 1e-6) - MEAN) / STD).transpose(2, 0, 1)[None]
    p = session.net.run(None, {session.net.get_inputs()[0].name: x})[0][0, 0]
    p = (p - p.min()) / max(p.max() - p.min(), 1e-6)
    if session.last_small is not None:                       # where the picture hardly moved, the edge shouldn't either
        moved = cv2.GaussianBlur(np.abs(small - session.last_small).mean(2), (0, 0), 4)
        trust = np.clip(moved / 14, 0.35, 1)
        p = trust * p + (1 - trust) * session.last_mask
    session.last_small, session.last_mask = small, p
    p = np.clip((p - 0.45) / 0.4, 0, 1)                      # half-guessed background goes, instead of showing as a ghost
    h, w = rgb.shape[:2]
    half = (w // 2, h // 2)
    m = refine(cv2.resize(rgb, half, interpolation=cv2.INTER_AREA), person(cv2.resize(p.astype(np.float32), half, interpolation=cv2.INTER_CUBIC)))
    m = np.clip((cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC) - 0.12) / 0.76, 0, 1)
    mask = Image.fromarray((m * 255).astype(np.uint8), "L")
    if only_mask:
        return mask
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out
