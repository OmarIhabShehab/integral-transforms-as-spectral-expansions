"""Shared visual language for the talk.

Every scene imports from here so that colours, fonts and recurring
elements (title cards, section tags, result boxes) look identical across
the whole presentation, no matter who wrote the scene.

Colour semantics (keep these consistent!):
    X_COL     physical space: x, r, functions f(x), u(x, t)
    K_COL     spectral variable: k, s, tau, eigenvalues, transforms F(k)
    T_COL     time t
    HOT       heat / boundary data / "source"
    CPLX      complex-plane objects: contours, cuts
    POLE      poles / discrete spectrum in the complex plane
"""

from __future__ import annotations

import numpy as np
from manim import (
    ImageMobject,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Line,
    MathTex,
    RoundedRectangle,
    SurroundingRectangle,
    Tex,
    TexTemplate,
    VGroup,
    Write,
    config,
    interpolate_color,
    ManimColor,
)

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
BG = ManimColor("#0E1117")
FG = ManimColor("#ECECEC")
MUTED = ManimColor("#9AA0A6")
DIM = ManimColor("#3A3F47")
PANEL = ManimColor("#161B22")

X_COL = ManimColor("#58C4DD")  # 3b1b blue
K_COL = ManimColor("#F4D35E")  # warm yellow
T_COL = ManimColor("#83C167")  # green
HOT = ManimColor("#FC6255")    # red
CPLX = ManimColor("#5CD0B3")   # teal
POLE = ManimColor("#FF8C42")   # orange
ACCENT = ManimColor("#C792EA")  # soft purple, used sparingly

HEAT_STOPS = [
    ManimColor("#1A2238"),
    ManimColor("#3B2C6B"),
    ManimColor("#9B2C5A"),
    ManimColor("#E0533B"),
    ManimColor("#F9A03F"),
    ManimColor("#FFF1B5"),
]


def heat_color(v: float) -> ManimColor:
    """Map v in [0, 1] to a perceptually smooth 'cold to hot' colour."""
    v = float(np.clip(v, 0.0, 1.0)) * (len(HEAT_STOPS) - 1)
    i = min(int(v), len(HEAT_STOPS) - 2)
    return interpolate_color(HEAT_STOPS[i], HEAT_STOPS[i + 1], v - i)


# --------------------------------------------------------------------------
# Global config
# --------------------------------------------------------------------------
config.background_color = BG

TEMPLATE = TexTemplate()
TEMPLATE.add_to_preamble(r"\usepackage{amsmath,amssymb,bm}")
TEMPLATE.add_to_preamble(r"\newcommand{\dd}{\mathrm{d}}")
TEMPLATE.add_to_preamble(r"\newcommand{\ee}{\mathrm{e}}")
TEMPLATE.add_to_preamble(r"\newcommand{\ii}{\mathrm{i}}")
MathTex.set_default(tex_template=TEMPLATE, color=FG)
Tex.set_default(tex_template=TEMPLATE, color=FG)

# Colour map applied to formulas so that symbols keep their meaning.
T2C = {
    r"k": K_COL,
    r"k_n": K_COL,
    r"\Delta k": K_COL,
    r"x": X_COL,
    r"t": T_COL,
}


# --------------------------------------------------------------------------
# Recurring elements
# --------------------------------------------------------------------------
def section_tag(number: int | str, name: str) -> VGroup:
    """Small persistent label in the top-left corner: '3  Fourier'."""
    num = MathTex(str(number), color=BG).scale(0.5)
    disc = Circle(radius=0.2, fill_color=K_COL, fill_opacity=1, stroke_width=0)
    num.move_to(disc)
    label = Tex(name, color=MUTED).scale(0.55)
    label.next_to(disc, RIGHT, buff=0.15)
    tag = VGroup(VGroup(disc, num), label)
    tag.to_corner(UL, buff=0.35)
    return tag


def title_card(scene, number: int | str, title: str, subtitle: str = "") -> VGroup:
    """Animated chapter card in the style of a video chapter break.

    Plays the intro, leaves the card on screen and returns it so that the
    caller can decide how to dismiss it (usually after a next_slide()).
    """
    num = MathTex(str(number), color=BG).scale(1.1)
    disc = Circle(radius=0.45, fill_color=K_COL, fill_opacity=1, stroke_width=0)
    num.move_to(disc)
    badge = VGroup(disc, num)

    head = Tex(title).scale(1.15)
    rule = Line(LEFT, RIGHT, color=K_COL, stroke_width=3)
    rule.set_width(max(head.width, 6) + 0.6)
    parts = [badge, head, rule]
    if subtitle:
        sub = Tex(subtitle, color=MUTED).scale(0.75)
        parts.append(sub)
    card = VGroup(*parts).arrange(DOWN, buff=0.35)
    rule.shift(0.1 * UP)

    scene.play(GrowFromCenter(badge), run_time=0.6)
    scene.play(Write(head), Create(rule), run_time=1.3)
    if subtitle:
        scene.play(FadeIn(parts[3], shift=0.2 * UP), run_time=0.8)
    return card


def result_box(mob, color=K_COL, label: str | None = None, buff=0.3) -> VGroup:
    """Rounded, softly filled box around an important result."""
    box = RoundedRectangle(
        corner_radius=0.15,
        width=mob.width + 2 * buff,
        height=mob.height + 2 * buff,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=color,
        fill_opacity=0.06,
    ).move_to(mob)
    group = VGroup(box)
    if label:
        lab = Tex(label, color=color).scale(0.6)
        lab.next_to(box, UP, buff=0.12, aligned_edge=LEFT)
        group.add(lab)
    return group


def caption(text: str, scale: float = 0.7, color=FG) -> Tex:
    """Narration line pinned to the bottom of the frame."""
    return Tex(text, color=color).scale(scale).to_edge(DOWN, buff=0.4)


def clear(scene, *keep, run_time: float = 0.8):
    """Fade out everything except the mobjects in `keep`."""
    gone = [m for m in scene.mobjects if m not in keep]
    if gone:
        scene.play(*[FadeOut(m) for m in gone], run_time=run_time)


def M(*parts, scale: float = 1.0, cmap: dict | None = None) -> MathTex:
    """MathTex built from pieces; pieces equal to a key of `cmap` get that colour.

    Keep the pieces aligned between two formulas you want to morph into each
    other (same count, same order); ReplacementTransform then moves each piece
    to its counterpart.
    """
    m = MathTex(*parts).scale(scale)
    for sub in m.submobjects:
        if cmap and sub.tex_string in cmap:
            sub.set_color(cmap[sub.tex_string])
    return m


def backdrop(mob, opacity: float = 0.85, buff: float = 0.2, stroke=True):
    """Rounded dark panel behind `mob` so it reads over busy backgrounds."""
    from manim import RoundedRectangle as _RR

    panel = _RR(
        corner_radius=0.12,
        width=mob.width + 2 * buff,
        height=mob.height + 2 * buff,
        fill_color=BG,
        fill_opacity=opacity,
        stroke_color=DIM,
        stroke_width=1.5 if stroke else 0,
    ).move_to(mob)
    return VGroup(panel, mob)


def pole_mark(point, size: float = 0.11, color=POLE, stroke_width: float = 3.5) -> VGroup:
    """An 'x' marking a pole."""
    d = size * (UP + RIGHT)
    e = size * (UP + LEFT)
    return VGroup(
        Line(point - d, point + d, color=color, stroke_width=stroke_width),
        Line(point - e, point + e, color=color, stroke_width=stroke_width),
    )


def zigzag(start, end, amplitude: float = 0.07, wavelength: float = 0.14,
           color=HOT, stroke_width: float = 3.5):
    """Zig-zag line from start to end: the conventional drawing of a branch cut."""
    from manim import VMobject as _VM

    start, end = np.array(start, float), np.array(end, float)
    vec = end - start
    length = np.linalg.norm(vec)
    unit = vec / length
    normal = np.array([-unit[1], unit[0], 0.0])
    n = max(int(length / (wavelength / 2)), 2)
    pts = [start + unit * (i * length / n) + normal * (amplitude * (1 if i % 2 else -1) if 0 < i < n else 0)
           for i in range(n + 1)]
    return _VM(stroke_color=color, stroke_width=stroke_width).set_points_as_corners(pts)


def _dense_points(path, per_curve: int = 8) -> np.ndarray:
    """Points sampled along every cubic Bezier of `path` (follows arcs, not just anchors)."""
    P = np.asarray(path.get_points())
    if len(P) < 4:
        return P
    P = P[: len(P) // 4 * 4].reshape(-1, 4, 3)
    t = np.linspace(0, 1, per_curve, endpoint=False)[:, None]
    a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t**2, t**3
    out = (a[None] * P[:, None, 0] + b[None] * P[:, None, 1] + c[None] * P[:, None, 2] + d[None] * P[:, None, 3])
    out = out.reshape(-1, 3)
    out = np.vstack([out, P[-1, 3]])
    keep = np.concatenate([[True], np.linalg.norm(np.diff(out, axis=0), axis=1) > 1e-9])
    return out[keep]


def flow_tips(path, phase: float, n: int = 8, color=CPLX, size: float = 0.13) -> VGroup:
    """n arrowheads spaced evenly along `path`, offset by `phase` in [0, 1).

    Animate `phase` from 0 to 1/n with a linear rate and loop=True for a
    seamless 'current flowing along the contour' effect.
    """
    from manim import Triangle as _Tri

    pts = _dense_points(path)
    if len(pts) < 2:
        return VGroup()
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = cum[-1]
    tips = VGroup()
    for i in range(n):
        p = (phase + i / n) % 1.0
        p = min(max(p, 0.002), 0.996)
        d = p * total
        j = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(seg) - 1))
        f = (d - cum[j]) / max(seg[j], 1e-9)
        a = pts[j] + f * (pts[j + 1] - pts[j])
        v = pts[j + 1] - pts[j]
        ang = np.arctan2(v[1], v[0])
        tri = _Tri(fill_color=color, fill_opacity=1, stroke_width=0).scale(size)
        tri.rotate(ang - np.pi / 2).move_to(a)
        tips.add(tri)
    return tips


def domain_rgba(U: np.ndarray, alpha: float = 1.0, sat: float = 0.5,
                dark: float = 0.5) -> np.ndarray:
    """Domain colouring: hue = arg U, brightness rings = log2 |U|.

    Returns an (H, W, 4) uint8 array for ImageMobject. Non-finite values
    (poles) are made transparent.
    """
    with np.errstate(all="ignore"):
        h = (np.angle(U) / (2 * np.pi)) % 1.0
        ring = np.mod(np.log2(np.abs(U)), 1.0)
    v = dark * (0.62 + 0.38 * ring)
    s = np.full_like(v, sat)
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    rgb = np.stack([r, g, b], axis=-1)
    bad = ~np.isfinite(U)
    rgb[bad] = 0
    a = np.full(v.shape, alpha)
    a[bad] = 0
    return (np.concatenate([rgb, a[..., None]], axis=-1).clip(0, 1) * 255).astype(np.uint8)


def _stops_rgb(stops):
    return np.array([c.to_rgb() for c in stops])


_HEAT_RGB = None


def heat_rgba(v: np.ndarray, alpha: np.ndarray | float = 1.0) -> np.ndarray:
    """Vectorised heat_color: v in [0, 1] -> (H, W, 4) uint8."""
    global _HEAT_RGB
    if _HEAT_RGB is None:
        _HEAT_RGB = _stops_rgb(HEAT_STOPS)
    x = np.clip(v, 0, 1) * (len(HEAT_STOPS) - 1)
    grid = np.arange(len(HEAT_STOPS))
    rgb = np.stack([np.interp(x, grid, _HEAT_RGB[:, c]) for c in range(3)], axis=-1)
    a = np.broadcast_to(alpha, v.shape)
    return (np.concatenate([rgb, a[..., None]], axis=-1).clip(0, 1) * 255).astype(np.uint8)


def diverging_rgba(v: np.ndarray, alpha: np.ndarray | float = 1.0,
                   neg=X_COL, mid=ManimColor("#1B2029"), pos=HOT) -> np.ndarray:
    """v in [-1, 1]: blue (negative) through dark to red (positive)."""
    stops = _stops_rgb([neg, mid, pos])
    x = (np.clip(v, -1, 1) + 1)
    rgb = np.stack([np.interp(x, [0, 1, 2], stops[:, c]) for c in range(3)], axis=-1)
    a = np.broadcast_to(alpha, v.shape)
    return (np.concatenate([rgb, a[..., None]], axis=-1).clip(0, 1) * 255).astype(np.uint8)


class LiveImage(ImageMobject):
    """An image whose pixels are regenerated every frame by `gen()`, and which
    still fades properly.

    A plain pixel_array updater overwrites the alpha that FadeIn/FadeOut set,
    so the image pops in or out on the last frame of the fade. Here fades
    animate an opacity factor that the regeneration respects.
    """

    def refresh(self):
        arr = self.gen()
        if self.op < 0.999:
            arr = arr.copy()
            arr[..., 3] = (arr[..., 3].astype(np.float32) * max(self.op, 0.0)).astype(np.uint8)
        self.pixel_array = arr
        return self

    def set_opacity(self, alpha, family=True):
        self.op = float(alpha)
        return self.refresh()

    def fade(self, darkness=0.5, family=True):
        return self.set_opacity(self.op * (1 - darkness))

    def interpolate_color(self, mobject1, mobject2, alpha):
        self.op = (1 - alpha) * getattr(mobject1, "op", 1.0) + alpha * getattr(mobject2, "op", 1.0)
        self.refresh()


def live_in(anim_cls, live_mob, **kw):
    """Animate a frozen snapshot of an always_redraw/updater mobject, then swap in the live one.

    Animating the live mobject directly lets its updater override the
    animation, so it pops in instead of fading or drawing.
    """
    snap = live_mob.copy()
    snap.clear_updaters()
    for sm in snap.get_family():
        sm.clear_updaters()
    anim = anim_cls(snap, **kw)
    setup, cleanup = anim._setup_scene, anim.clean_up_from_scene

    def _setup(scene):
        scene.remove(live_mob)
        setup(scene)

    def _cleanup(scene):
        cleanup(scene)
        scene.remove(snap)
        scene.add(live_mob)

    anim._setup_scene = _setup
    anim.clean_up_from_scene = _cleanup
    return anim


def live(img, gen):
    """Turn an ImageMobject into a LiveImage regenerated from gen() every frame."""
    img.__class__ = LiveImage
    img.gen = gen
    img.op = 1.0
    img.add_updater(lambda m: m.refresh())
    return img


# The reversed copy of every slide video (used only to step backwards in the
# native presenter; the HTML and PPTX exports never use it) is built by
# buffering raw frames, which at 4K runs out of memory and hangs the render.
from manim_slides import Slide as _Slide  # noqa: E402

_Slide.skip_reversing = True

# Pixel grids of computed images (domain colouring, heat maps) scale with the
# output: 1 at preview and 1080p, 2 at 4K, so backgrounds stay sharp.
RES = max(1.0, config.pixel_width / 1920)


__all__ = [n for n in dir() if not n.startswith("_")]
