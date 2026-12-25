"""The impossible triangle, as real beams in three dimensions.

Three square beams, each n cubes long, laid end to end along x, then y, then z. Seen from exactly (1,1,1) the far
end and the near end fall on the same spot, so the open shape looks like a closed triangle. The last beam's end is cut
to a point along the line of sight, which is what makes the last corner look joined. Walk around it and it falls open.
"""
import math
import numpy as np
import skia
from fx import *

S2, S3, S6 = math.sqrt(2), math.sqrt(3), math.sqrt(6)
R0, U0, D0 = np.array([-1, 1, 0]) / S2, np.array([-1, -1, 2]) / S6, np.array([1, 1, 1]) / S3


def rot(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


class Cam:
    """yaw and pitch away from the one spot where the triangle closes; roll turns the picture; p adds perspective."""

    def __init__(self, x, y, k, yaw=0.0, pitch=0.0, roll=0.0, p=0.0, about=(0, 0, 0)):
        q = math.radians(roll - 90)
        r, u = R0 * math.cos(q) - U0 * math.sin(q), R0 * math.sin(q) + U0 * math.cos(q)
        M = np.stack([r, u, D0])                                              # world -> screen axes (right, up, towards us)
        cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        X = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        self.M, self.x, self.y, self.k, self.p, self.c = X @ Y @ M, x, y, k, p, np.asarray(about, float)

    def see(self, P):
        v = (np.asarray(P, float) - self.c) @ self.M.T
        f = 1 / (1 - self.p * v[:, 2:3] / 30)
        return np.c_[self.x + v[:, 0:1] * self.k * f, self.y - v[:, 1:2] * self.k * f], v[:, 2]

    def world(self, right=0, up=0, near=0):
        """A shift on the screen (in cubes) as a shift in the world."""
        return self.M.T @ np.array([right, up, near], float)

    def faces(self, n):
        return float(self.M[2] @ n)


class Beam:
    """One beam. axis 0, 1, 2 = its place in the chain. skins: pictures for its long sides, keyed by the side's outward axis ('+x', '-y', ...)."""

    def __init__(self, axis, n, skin, tones=(1.0, .86, .60)):
        self.a, self.n, self.skin, self.tones = axis, n, skin, tones
        self.read = 0 if axis == 2 else 2                                     # the sides that carry the word
        self.o = [np.array([0, 0, 0.]), np.array([n, 0, 0.]), np.array([n, n, 0.])][axis]
        self.notch = axis == 2

    def solid(self):
        """Faces as (outward normal, corners in world space, texture corner order or None)."""
        n, a = self.n, self.a
        b, c = [(1, 2), (0, 2), (0, 1)][a]                                   # the two short directions
        e = np.eye(3)
        at = lambda t, u, v: self.o + e[a] * t + e[b] * u + e[c] * v
        F = []
        for s, (q, u0) in {(1, b): (b, 1), (-1, b): (b, 0), (1, c): (c, 1), (-1, c): (c, 0)}.items():
            sign, ax = s
            pt = (lambda t, w: at(t, u0, w)) if ax == b else (lambda t, w: at(t, w, u0))
            quad = [pt(0, 0), pt(n, 0), pt(n, 1), pt(0, 1)]
            cut = None
            if self.notch and sign < 0:
                cut = [pt(0, 0), pt(n - 1, 0), pt(n, 1), pt(0, 1)]
            F.append((e[ax] * sign, quad, cut, ax, 'side'))
        F.append((-e[a], [at(0, 0, 0), at(0, 1, 0), at(0, 1, 1), at(0, 0, 1)], None, a, 'end'))
        if self.notch:
            F.append(((e[a] - e[b]) / S2, [at(n - 1, 0, 0), at(n, 1, 0), at(n, 1, 1)], None, a, 'cut'))
            F.append(((e[a] - e[c]) / S2, [at(n - 1, 0, 0), at(n, 0, 1), at(n, 1, 1)], None, a, 'cut'))
        else:
            F.append((e[a], [at(n, 0, 0), at(n, 1, 0), at(n, 1, 1), at(n, 0, 1)], None, a, 'end'))
        return F

    def draw(self, g, cam, move=(0, 0, 0), turn=None, light=1.0, a=1.0, edge=None, flat=None, label=True):
        """move = shift in world units; turn = a rotation matrix about the beam's own middle."""
        mid = self.o + np.eye(3)[self.a] * self.n / 2 + (1 - np.eye(3)[self.a]) * .5
        R = np.eye(3) if turn is None else turn
        L = []
        for nrm, quad, cut, ax, kind in self.solid():
            m = R @ nrm
            if cam.faces(m) <= 1e-3:
                continue
            tr = lambda Q: (np.asarray(Q) - mid) @ R.T + mid + np.asarray(move, float)
            s, z = cam.see(tr(quad))
            sc = cam.see(tr(cut))[0] if cut is not None else s
            L.append((0 if kind == 'cut' else 1, z.mean(), m, s, sc, ax, kind))
        L.sort(key=lambda q: (q[0], q[1]))
        for _, _, m, s, sc, ax, kind in L:
            lit = self._light(m) * light
            pth = skia.Path()
            pth.addPoly([skia.Point(float(u), float(v)) for u, v in sc], True)
            if flat:
                g.path(pth, flat, a)
                continue
            im = self.skin['end'] if kind != 'side' else self.skin['label' if label and ax == self.read else 'plain']
            cf = tone(gain=lit, sat=1.0 + .10 * (1 - lit))
            with g.clip(pth):
                if kind == 'side':
                    self._lay(g, im, s, cf, a)
                else:
                    x0, y0 = s.min(0)
                    k = max(np.ptp(s[:, 0]), np.ptp(s[:, 1]), 1) / im.w
                    with g.at(float(x0), float(y0), k):
                        g.c.drawImage(im.im, 0, 0, SMOOTH, P(a=a, cf=cf))
            if edge:
                g.path(pth, edge[0], edge[1] * a, w=edge[2])

    def _light(self, m):
        """Three tones, one for each way a side can face. Turning a beam slides it from one tone to the next."""
        t = self.tones
        w = np.abs(m) ** 2
        return float((w * np.array([t[1], t[2], t[0]])).sum() / max(w.sum(), 1e-6)) * (1.0 if m.sum() > -.2 else .8)

    def _lay(self, g, im, s, cf, a):
        """Stretch the long picture over the side, the right way up for the way this beam is read."""
        order = [0, 1, 2, 3] if self.a == 2 else [1, 0, 3, 2]
        q = [s[i] for i in order]
        d = lambda i, j, k: (q[j][0] - q[i][0]) * (q[k][1] - q[i][1]) - (q[j][1] - q[i][1]) * (q[k][0] - q[i][0])
        if d(0, 1, 2) < 0:                                                    # the side is seen with its other edge up: flip, so words never read backwards
            q = [q[3], q[2], q[1], q[0]]
        m = skia.Matrix()
        src = [skia.Point(0, 0), skia.Point(im.w, 0), skia.Point(im.w, im.h), skia.Point(0, im.h)]
        m.setPolyToPoly(src, [skia.Point(float(u), float(v)) for u, v in q])
        g.c.save()
        g.c.concat(m)
        g.c.drawImage(im.im, 0, 0, SMOOTH, P(a=a, cf=cf))
        g.c.restore()


def centre(n):
    """The middle of the triangle, as seen from the magic spot."""
    P = np.array([[0, 0, 0], [n, 0, 0], [n, n, 0]], float) + .5
    return P.mean(0)
