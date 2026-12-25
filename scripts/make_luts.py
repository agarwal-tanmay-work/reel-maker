"""Build the two colour tables that turn phone HDR video into normal (SDR, Rec.709) video.

    python make_luts.py ASSETS_DIR

hlg_to_sdr.cube : iPhone and most Android HDR (HLG, Rec.2020)
pq_to_sdr.cube  : HDR10 / HDR10+ (PQ, Rec.2020)

HDR "white" (203 nits, ITU-R BT.2408) becomes normal white. Everything up to bright skin passes through
unchanged and only the highlights are rolled off, so faces keep their natural colour and contrast.
"""
import os
import sys

import numpy as np

SIZE = 33
WHITE = 203.0          # nits: HDR reference white
KNEE = 0.80            # display-linear level where the highlight roll-off starts
BT2020_TO_709 = np.array([[1.660491, -0.587641, -0.072850],
                          [-0.124550, 1.132900, -0.008349],
                          [-0.018151, -0.100579, 1.118730]])


def hlg_to_nits(v, peak=1000.0):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    scene = np.where(v <= 0.5, v * v / 3.0, (np.exp((v - c) / a) + b) / 12.0)
    luma = (scene * [0.2627, 0.6780, 0.0593]).sum(-1, keepdims=True)
    return peak * np.power(np.maximum(luma, 1e-9), 0.2) * scene


def pq_to_nits(v):
    m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
    p = np.power(v, 1 / m2)
    return 10000.0 * np.power(np.maximum(p - c1, 0) / (c2 - c3 * p), 1 / m1)


def to_sdr(nits):
    rgb = (nits / WHITE) @ BT2020_TO_709.T
    # pull colours Rec.709 can't show toward grey just enough to fit, instead of clipping a channel (keeps the hue)
    luma = np.maximum((rgb * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True), 1e-9)
    low = rgb.min(-1, keepdims=True)
    rgb = luma + (rgb - luma) * np.where(low < 0, luma / np.maximum(luma - low, 1e-9), 1.0)
    # roll off highlights on the brightest channel, scaling all three together (keeps the hue)
    top = np.maximum(rgb.max(-1, keepdims=True), 1e-9)
    rolled = np.where(top <= KNEE, top, KNEE + (1 - KNEE) * (1 - np.exp(-(top - KNEE) / (1 - KNEE))))
    return np.power(np.clip(rgb * rolled / top, 0, 1), 1 / 2.4)


def write(path, title, decode):
    g = np.linspace(0, 1, SIZE)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")      # .cube order: red changes fastest
    out = to_sdr(decode(np.stack([r, gr, b], -1).reshape(-1, 3)))
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {SIZE}\n')
        f.writelines(f"{x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in out)


if __name__ == "__main__":
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    write(os.path.join(folder, "hlg_to_sdr.cube"), "HLG Rec.2020 to SDR Rec.709", hlg_to_nits)
    write(os.path.join(folder, "pq_to_sdr.cube"), "PQ Rec.2020 to SDR Rec.709", pq_to_nits)
    print("wrote hlg_to_sdr.cube and pq_to_sdr.cube to", folder)
