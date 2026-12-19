"""Team portraits traced by epicycle machines, one transform per member.

Every machine reproduces the same closed path z(t), 0 <= t < 2 pi, exactly
(up to truncation), and every machine is periodic in t, so a loop of one
period is seamless.

  fourier   z = sum c_n e^{int}                       circles
  laplace   z = e^{phi(t)} sum d_n e^{int}            spirals (e^{st}, Re s != 0)
  mellin    z = z0 + exp(sum c_n e^{int})             circles in log space
  toroidal  z = (p - q e^w)/(1 - e^w), w = sum ...    circles in toroidal coordinates
  xy        x = sum X_n e^{int}, y = sum Y_n e^{int}  two chains, one per coordinate
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import DOWN, LEFT, ORIGIN, RIGHT, UP, Dot, Group, VGroup, VMobject

ASSETS = Path(__file__).resolve().parent / "assets"
K_TERMS = 400  # frequencies -K..K
N_VIS = 70  # how many of the chain's circles are drawn
TRAIL = 0.16  # fraction of the path drawn bright behind the pen
TRAIL_PIECES = 7


def load(name):
    d = np.load(ASSETS / "portraits.npz")
    xy = d[f"{name}_xy"]
    return xy[:, 0] + 1j * xy[:, 1], d[f"{name}_flag"].astype(bool)


def freq_order(K):
    out = [0]
    for k in range(1, K + 1):
        out += [k, -k]
    return np.array(out)


def coeffs(z, K):
    M = len(z)
    c = np.fft.fft(z) / M
    n = freq_order(K)
    return n, c[n % M]


def polyline_points(polys):
    """Bezier control points for a set of polylines (one VMobject, many subpaths)."""
    chunks = []
    for P in polys:
        P = np.asarray(P, dtype=float)
        if len(P) < 2:
            continue
        a, b = P[:-1], P[1:]
        d = b - a
        seg = np.stack([a, a + d / 3, a + 2 * d / 3, b], axis=1).reshape(-1, 3)
        chunks.append(seg)
    if not chunks:
        return np.zeros((0, 3))
    return np.vstack(chunks)


def to3(z):
    z = np.atleast_1d(z)
    return np.column_stack([z.real, z.imag, np.zeros(len(z))])


def runs(flag):
    """Index ranges [i0, i1) of consecutive equal flags."""
    out = []
    i0 = 0
    for i in range(1, len(flag) + 1):
        if i == len(flag) or flag[i] != flag[i0]:
            out.append((i0, i, bool(flag[i0])))
            i0 = i
    return out


class Machine:
    """Base: holds the path, maps unit coordinates to the scene, draws the trace."""

    def __init__(self, name, center, height, ink, gear, kind_label=""):
        self.name = name
        z, self.flag = load(name)
        self.z_raw = z
        self.M = len(z)
        self.center = np.asarray(center, dtype=float)
        self.H = height
        self.ink = ink
        self.gear = gear
        self.t_grid = 2 * np.pi * np.arange(self.M) / self.M
        self.setup()
        self.trace = self.pen(self.t_grid)  # the curve the machine actually draws (scene coords)

    # unit -> scene
    def S(self, z):
        return self.center[0] + 1j * self.center[1] + self.H * z

    # subclasses: setup(), pen(t) -> complex scene coords, gears(t) -> VMobject points
    def setup(self):
        raise NotImplementedError

    def pen(self, t):
        raise NotImplementedError

    def gear_points(self, t):
        raise NotImplementedError

    # ---------------------------------------------------------------- drawing
    def curve_mobs(self, upto=None, ink_op=0.8, jump_op=0.13, width=2.2):
        """Full (or partial) trace as two VMobjects: strokes and faint jumps."""
        full = upto is None
        n = self.M if full else int(np.clip(upto, 0, self.M))
        P = to3(self.trace)
        if full:  # close the loop: the last run continues into the first point
            P = np.vstack([P, P[:1]])
        strokes, jumps = [], []
        for i0, i1, f in runs(self.flag[:n]):
            seg = P[i0:min(i1 + 1, len(P) if full else n)]
            (strokes if f else jumps).append(seg)
        a = VMobject(stroke_color=self.ink, stroke_width=width, stroke_opacity=ink_op)
        a.set_points(polyline_points(strokes))
        b = VMobject(stroke_color=self.ink, stroke_width=width * 0.7, stroke_opacity=jump_op)
        b.set_points(polyline_points(jumps))
        return VGroup(b, a)

    def trail_mobs(self, t, grow=False):
        """Bright tail behind the pen, fading towards its end.

        With grow=True (the first pass) the tail never reaches back past the
        start of the path, which has not been drawn yet.
        """
        j = int(round(t / (2 * np.pi) * self.M))
        L = int(TRAIL * self.M)
        raw = j - L + np.arange(L + 1)
        if grow:
            raw = raw[raw >= 0]
            if len(raw) < 2:
                return VGroup()
            L = len(raw) - 1
        idx = raw % self.M
        P = to3(self.trace[idx])
        F = self.flag[idx]
        g = VGroup()
        edges = np.linspace(0, L, TRAIL_PIECES + 1).astype(int)
        for k in range(TRAIL_PIECES):
            a0, a1 = edges[k], edges[k + 1]
            op = 0.25 + 0.75 * (k + 1) / TRAIL_PIECES
            strokes, jumps = [], []
            for i0, i1, f in runs(F[a0:a1 + 1]):
                seg = P[a0 + i0:a0 + i1 + (1 if a0 + i1 < len(P) else 0)]
                (strokes if f else jumps).append(seg)
            s = VMobject(stroke_color=self.ink, stroke_width=3.6, stroke_opacity=op)
            s.set_points(polyline_points(strokes))
            jm = VMobject(stroke_color=self.ink, stroke_width=2.0, stroke_opacity=op * 0.3)
            jm.set_points(polyline_points(jumps))
            g.add(jm, s)
        return g

    def dynamic(self, t, grow=False, gear_op=1.0):
        """Gears (faded by gear_op), pen and trail at time t."""
        gear = VMobject(stroke_color=self.gear, stroke_width=1.1, stroke_opacity=0.42 * gear_op)
        if gear_op > 0.004:
            gear.set_points(self.gear_points(t))
        p = self.pen(np.array([t]))[0]
        pen = Dot([p.real, p.imag, 0], radius=0.035, color=self.ink)
        return VGroup(gear, self.trail_mobs(t, grow), pen)


# ---------------------------------------------------------------------------
def seg_count(r):
    """Segments for a loop of radius r (scene units): tiny loops need very few."""
    return int(np.clip(6 + 60 * r, 6, 48))


_UNIT = {}


def unit_loop(n):
    if n not in _UNIT:
        _UNIT[n] = np.exp(1j * np.linspace(0, 2 * np.pi, n + 1))
    return _UNIT[n]


def _circle_polys(centers, radii):
    return [to3(c + r * unit_loop(seg_count(r))) for c, r in zip(centers, radii)]


class FourierMachine(Machine):
    """3B1B's machine: a chain of circles, sum c_n e^{int}."""

    def setup(self):
        self.n, c = coeffs(self.z_raw, K_TERMS)
        self.c = self.H * c
        self.c[0] += self.center[0] + 1j * self.center[1]

    def pen(self, t):
        return np.exp(1j * np.outer(t, self.n)) @ self.c

    def gear_points(self, t):
        v = self.c * np.exp(1j * self.n * t)
        joints = np.cumsum(v)
        k = np.arange(1, N_VIS)
        return polyline_points(_circle_polys(joints[k - 1], np.abs(v[k])))


class LaplaceMachine(Machine):
    """e^{st} with Re s != 0: each vector breathes as it turns, tracing a spiral."""

    A = 0.42

    def phi(self, t):
        return self.A * np.sin(t)

    def setup(self):
        zs = self.S(self.z_raw)
        self.base = zs.mean()
        g = (zs - self.base) * np.exp(-self.phi(self.t_grid))
        self.n, self.d = coeffs(g, K_TERMS)

    def pen(self, t):
        return self.base + np.exp(self.phi(t)) * (np.exp(1j * np.outer(t, self.n)) @ self.d)

    def gear_points(self, t):
        v = self.d * np.exp(1j * self.n * t) * np.exp(self.phi(t))
        joints = self.base + np.cumsum(v)
        polys = []
        for k in range(1, N_VIS):
            n = self.n[k]
            if abs(v[k]) < 1e-3:
                continue
            # the orbit this vector traced during its last full turn: a spiral
            tt = np.linspace(t - 2 * np.pi / abs(n), t, seg_count(abs(v[k])) + 1)
            arm = self.d[k] * np.exp(1j * n * tt) * np.exp(self.phi(tt))
            polys.append(to3(joints[k - 1] + arm))
        return polyline_points(polys)


class MellinMachine(Machine):
    """Mellin = Fourier in ln r: the circles live in log space around a point z0."""

    def setup(self):
        zs = self.S(self.z_raw)
        self.z0 = self.center[0] + 1j * (self.center[1] - 0.62 * self.H)
        w = np.log(np.abs(zs - self.z0)) + 1j * np.unwrap(np.angle(zs - self.z0))
        self.n, self.c = coeffs(w, K_TERMS)

    def pen(self, t):
        return self.z0 + np.exp(np.exp(1j * np.outer(t, self.n)) @ self.c)

    def gear_points(self, t):
        v = self.c * np.exp(1j * self.n * t)
        joints = np.cumsum(v)
        polys = []
        for k in range(1, N_VIS):
            size = abs(v[k]) * np.exp(joints[k - 1].real)  # |dz| = |z - z0| |dw|
            loop = self.z0 + np.exp(joints[k - 1] + abs(v[k]) * unit_loop(seg_count(size)))
            if np.max(np.abs(loop - self.z0)) > 3.5 * self.H:
                continue
            polys.append(to3(loop))
        return polyline_points(polys)


class ToroidalMachine(Machine):
    """Circles in toroidal (bipolar) coordinates w = log((z - p)/(z - q))."""

    def setup(self):
        zs = self.S(self.z_raw)
        c0 = self.center[0] + 1j * self.center[1]
        self.p = c0 + self.H * (-0.42 - 0.6j)
        self.q = c0 + self.H * (0.42 - 0.6j)
        r = (zs - self.p) / (zs - self.q)
        w = np.log(np.abs(r)) + 1j * np.unwrap(np.angle(r))
        self.n, self.c = coeffs(w, K_TERMS)

    def from_w(self, w):
        e = np.exp(w)
        return (self.p - self.q * e) / (1 - e)

    def pen(self, t):
        return self.from_w(np.exp(1j * np.outer(t, self.n)) @ self.c)

    def gear_points(self, t):
        v = self.c * np.exp(1j * self.n * t)
        joints = np.cumsum(v)
        c0 = self.center[0] + 1j * self.center[1]
        polys = []
        for k in range(1, N_VIS):
            zc = self.from_w(joints[k - 1])
            size = abs(v[k]) * abs((zc - self.p) * (zc - self.q) / (self.p - self.q))  # |dz/dw| |dw|
            loop = self.from_w(joints[k - 1] + abs(v[k]) * unit_loop(seg_count(size)))
            if np.max(np.abs(loop - c0)) > 2.2 * self.H:
                continue
            polys.append(to3(loop))
        return polyline_points(polys)


class XYMachine(Machine):
    """The drawing machine: one chain of circles for x(t), another for y(t)."""

    def __init__(self, *args, x_base=None, y_base=None, **kw):
        self.x_base = x_base
        self.y_base = y_base
        super().__init__(*args, **kw)

    def setup(self):
        zs = self.S(self.z_raw)
        self.nx, self.cx = coeffs(zs.real - self.x_base.real, K_TERMS)
        self.ny, self.cy = coeffs(zs.imag - self.y_base.imag, K_TERMS)

    def xy_at(self, t):
        x = (np.exp(1j * np.outer(t, self.nx)) @ self.cx).real + self.x_base.real
        y = (np.exp(1j * np.outer(t, self.ny)) @ self.cy).real + self.y_base.imag
        return x, y

    def pen(self, t):
        x, y = self.xy_at(t)
        return x + 1j * y

    def chains(self, t):
        vx = self.cx * np.exp(1j * self.nx * t)
        vy = 1j * self.cy * np.exp(1j * self.ny * t)  # turned a quarter: its tip moves vertically
        jx = self.x_base + np.cumsum(vx)
        jy = self.y_base + np.cumsum(vy)
        return vx, vy, jx, jy

    def gear_points(self, t):
        vx, vy, jx, jy = self.chains(t)
        k = np.arange(1, N_VIS)
        polys = _circle_polys(jx[k - 1], np.abs(vx[k])) + _circle_polys(jy[k - 1], np.abs(vy[k]))
        return polyline_points(polys)

    def dynamic(self, t, grow=False, gear_op=1.0):
        g = super().dynamic(t, grow, gear_op)
        if gear_op <= 0.004:
            return g
        vx, vy, jx, jy = self.chains(t)
        p = self.pen(np.array([t]))[0]
        tipx = self.x_base.real + jx[-1].real - self.x_base.real
        tipy = jy[-1].imag
        guides = VMobject(stroke_color=self.gear, stroke_width=1.4, stroke_opacity=0.6 * gear_op)
        guides.set_points(polyline_points([to3(np.array([tipx + 1j * jx[-1].imag, p])),
                                           to3(np.array([jy[-1].real + 1j * tipy, p]))]))
        g.add(guides)
        return g
