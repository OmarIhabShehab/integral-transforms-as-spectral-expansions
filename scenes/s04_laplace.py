"""Scene 4: the Laplace transform: poles, branch cuts and the Bromwich contour.

Storyboard (each bullet is one click):
  0. Title card.
  1. Time has a start and solutions may grow; damp with e^{-sigma t}.
  2. Laplace pair + Bromwich inversion; d/dt -> s.
  3. The s-plane and the Bromwich line (looping flow).
  4. Finite rod: U is meromorphic. Domain colouring + poles.
  5. Close the contour to the left: each pole swept up = one eigenmode.
  6. L grows: the poles crowd together...
  7. ... and merge into a branch cut (semi-infinite rod).
  8. The Bromwich line deforms into a keyhole (looping flow).
  9. Small circle + two lips = erfc, the same answer as section 3.
 10. Contrast: poles <-> series, cut <-> integral.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    RES,
    live_in,
    live,
    BG,
    CPLX,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    POLE,
    T_COL,
    X_COL,
    M,
    backdrop,
    caption,
    clear,
    domain_rgba,
    flow_tips,
    pole_mark,
    result_box,
    section_tag,
    title_card,
    zigzag,
)

C = {
    "s": K_COL,
    "t": T_COL,
    "x": X_COL,
    r"\sigma": K_COL,
    r"\omega": K_COL,
    r"\gamma": CPLX,
    "F": K_COL,
    "f": X_COL,
}

# Physical parameters for the pictures (kappa = 1).
X_PT = 0.7       # the point x at which U(x, s) is coloured
GAMMA = 4.0      # Bromwich abscissa
DC_OPACITY = 0.7  # how strongly the domain colouring shows

# The s-plane fills the whole frame.
S_XMIN, S_XMAX = -52.0, 18.0
UNIT = config.frame_width / (S_XMAX - S_XMIN)
S_YMAX = config.frame_height / UNIT / 2

IMG_W, IMG_H = int(448 * RES), int(252 * RES)


def _s_grid():
    re = S_XMIN + (np.arange(IMG_W) + 0.5) / IMG_W * (S_XMAX - S_XMIN)
    im = S_YMAX - (np.arange(IMG_H) + 0.5) / IMG_H * (2 * S_YMAX)
    return re[None, :] + 1j * im[:, None]


S_GRID = _s_grid()


def U_finite(s, L, x=X_PT):
    """T0 = 1: U = sinh(q(L-x)) / (s sinh(qL)), written stably for Re q >= 0."""
    with np.errstate(all="ignore"):
        q = np.sqrt(s)
        num = np.exp(-q * x) * (1 - np.exp(-2 * q * (L - x)))
        den = 1 - np.exp(-2 * q * L)
        return num / (den * s)


def U_semi(s, x=X_PT):
    with np.errstate(all="ignore"):
        return np.exp(-x * np.sqrt(s)) / s


class LaplaceScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 4, "The Laplace transform", "poles, branch cuts and the Bromwich contour")
        self.next_slide(notes="Section 4: Laplace. Same rod, but now we transform time, and the complex plane does the work.")
        tag = section_tag(4, "Laplace")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Why not Fourier in t?
        # ------------------------------------------------------------------
        axis_style = {"color": MUTED, "stroke_width": 2, "include_ticks": False}
        t_ax = Axes(x_range=[-1.5, 7, 1], y_range=[0, 3.2, 1], x_length=6.2, y_length=3.4, tips=False,
                    x_axis_config=axis_style, y_axis_config={**axis_style, "stroke_opacity": 0.6})
        t_ax.to_edge(LEFT, buff=0.8).shift(DOWN * 0.2)
        t_lab = MathTex("t", color=T_COL).next_to(t_ax.x_axis.get_end(), RIGHT, buff=0.15)

        grow_f = lambda t: np.exp(0.17 * t) if t >= 0 else 0.0  # noqa: E731
        sigma = 0.6
        damp_f = lambda t: np.exp((0.17 - sigma) * t) if t >= 0 else 0.0  # noqa: E731
        g_curve = VGroup(
            t_ax.plot(lambda t: 0, x_range=[-1.5, 0], color=X_COL, stroke_width=4),
            t_ax.plot(grow_f, x_range=[0, 7, 0.02], color=X_COL, stroke_width=4),
        )
        g_lab = MathTex(r"f(t)", color=X_COL).scale(0.75).next_to(t_ax.c2p(7, grow_f(7)), UP, buff=0.1)
        d_curve = VGroup(
            t_ax.plot(lambda t: 0, x_range=[-1.5, 0], color=K_COL, stroke_width=4),
            t_ax.plot(damp_f, x_range=[0, 7, 0.02], color=K_COL, stroke_width=4),
        )
        d_lab = M(r"H(t)\,", "f", r"(t)\,\ee^{-", r"\sigma", r" t}", scale=0.75, cmap=C)
        d_lab.next_to(t_ax.c2p(2.2, 1.0), UR, buff=0.1)
        start_dot = Dot(t_ax.c2p(0, 0), color=T_COL, radius=0.06)
        start_lab = Tex(r"$t = 0$: switched on", color=T_COL).scale(0.55).next_to(start_dot, DOWN, buff=0.15)

        self.play(Create(t_ax), FadeIn(t_lab), run_time=0.8)
        self.play(Create(g_curve), FadeIn(g_lab), FadeIn(start_dot), FadeIn(start_lab), run_time=1.3)
        cap1 = caption(r"Time has a starting instant, and solutions may grow: $\int |f|\,\dd t = \infty$.")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="Fourier in time fails twice: t starts at 0, and f need not decay.")

        self.play(ReplacementTransform(g_curve.copy(), d_curve), g_curve.animate.set_stroke(opacity=0.25),
                  g_lab.animate.set_opacity(0.3), FadeIn(d_lab), run_time=1.5)

        four = M(r"\int_0^\infty", "f", r"(t)\,\ee^{-", r"\sigma", r" t}\,\ee^{-\ii", r"\omega", r" t}\,\dd t",
                 "=", "F", r"(", r"\sigma", r"+\ii", r"\omega", ")", scale=0.68, cmap=C)
        four[2].set_color(FG)
        sdef = M("s", "=", r"\sigma", r"+\ii", r"\omega", scale=0.75, cmap=C)
        right = VGroup(four, sdef).arrange(DOWN, buff=0.3).move_to(RIGHT * 3.5 + UP * 2.35)
        cap2 = caption(r"Damp by $\ee^{-\sigma t}$, then take the Fourier transform in $t$.")
        self.play(Write(four), FadeOut(cap1, shift=0.2 * UP), FadeIn(cap2, shift=0.2 * UP), run_time=1.5)
        self.play(FadeIn(sdef, shift=0.1 * DOWN), run_time=0.7)

        pair = VGroup(
            M("F", "(", "s", r")", "=", r"\int_0^\infty", "f", r"(t)\,\ee^{-", "s", r"t}\,\dd t", scale=0.75, cmap=C),
            M("f", r"(t)", "=", r"\frac{1}{2\pi\ii}", r"\int_{\gamma-\ii\infty}^{\gamma+\ii\infty}", "F", "(", "s",
              r")\,\ee^{", "s", r"t}\,\dd", "s", scale=0.75, cmap=C),
        ).arrange(DOWN, buff=0.45).move_to(RIGHT * 3.5 + DOWN * 0.75)
        pair[1][4].set_color(CPLX)
        pbox = result_box(pair, label="Laplace transform and Bromwich inversion")
        self.play(Write(pair), run_time=1.6)
        self.play(Create(pbox[0]), FadeIn(pbox[1]), run_time=0.8)
        self.next_slide(notes="Substituting s = sigma + i omega gives the Laplace transform and its inversion along a vertical line.")

        # ------------------------------------------------------------------
        # 2. d/dt -> s
        # ------------------------------------------------------------------
        self.play(*[FadeOut(m) for m in (t_ax, t_lab, g_curve, g_lab, d_curve, d_lab, start_dot, start_lab,
                                          four, sdef, cap2)], run_time=0.8)
        self.play(VGroup(pair, pbox).animate.move_to(UP * 1.4), run_time=0.8)
        eig = M(r"\frac{\dd}{\dd t}\,\ee^{", "s", "t", "}", "=", "s", r"\,\ee^{", "s", "t", "}", scale=0.85, cmap=C)
        rule = M(r"\mathcal{L}[f']", "=", "s", r"F(", "s", r")", "-", r"f(0)", scale=0.85, cmap=C)
        rule[-1].set_color(HOT)
        rows = VGroup(eig, rule).arrange(RIGHT, buff=1.2).move_to(DOWN * 1.6)
        arrow = Arrow(eig.get_right(), rule.get_left(), buff=0.25, color=MUTED, stroke_width=3)
        self.play(Write(eig), run_time=1.0)
        self.play(GrowArrow(arrow), Write(rule), run_time=1.2)
        cap3 = caption(r"$\partial_t$ becomes multiplication by $s$, and the initial value $f(0)$ comes in for free.")
        self.play(FadeIn(cap3, shift=0.2 * UP))
        self.next_slide(notes="The kernel e^{st} is an eigenfunction of d/dt. One integration by parts gives sF - f(0).")

        # ------------------------------------------------------------------
        # 3. The s-plane and the Bromwich line
        # ------------------------------------------------------------------
        clear(self, tag)
        plane = NumberPlane(
            x_range=[S_XMIN, S_XMAX, 10],
            y_range=[-S_YMAX, S_YMAX, 10],
            x_length=config.frame_width,
            y_length=config.frame_height,
            background_line_style={"stroke_color": DIM, "stroke_width": 1, "stroke_opacity": 0.55},
            axis_config={"stroke_color": MUTED, "stroke_width": 2, "include_ticks": False},
        )
        re_lab = MathTex(r"\mathrm{Re}\,s", color=MUTED).scale(0.6).next_to(plane.c2p(S_XMAX, 0), UL, buff=0.15)
        im_lab = MathTex(r"\mathrm{Im}\,s", color=MUTED).scale(0.6).next_to(plane.c2p(0, S_YMAX), DR, buff=0.15)
        origin = plane.c2p(0, 0)

        # Domain colouring, live in L and in a blend towards the semi-infinite rod.
        L = ValueTracker(2.0)
        dc_alpha = ValueTracker(0.0)
        blend = ValueTracker(0.0)

        semi_rgba = domain_rgba(U_semi(S_GRID)).astype(float)
        cache = {"key": None}

        def dc_pixels():
            key = (round(L.get_value(), 4), round(blend.get_value(), 3), round(dc_alpha.get_value(), 3))
            if key != cache["key"]:
                b, a = blend.get_value(), dc_alpha.get_value()
                rgba = domain_rgba(U_finite(S_GRID, L.get_value())).astype(float) if b < 1 else semi_rgba
                if 0 < b < 1:
                    rgba = (1 - b) * rgba + b * semi_rgba
                rgba = rgba.copy()
                rgba[..., 3] *= a * DC_OPACITY
                cache["key"], cache["px"] = key, rgba.astype(np.uint8)
            return cache["px"]

        dc = ImageMobject(dc_pixels())
        dc.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        dc.height = config.frame_height
        dc.move_to(ORIGIN)
        live(dc, lambda: dc_pixels())

        self.add(dc)
        self.bring_to_back(dc)
        self.play(Create(plane, lag_ratio=0.05), FadeIn(re_lab), FadeIn(im_lab), run_time=1.5)
        self.bring_to_front(tag)

        N_PATH = 240
        brom_pts = [plane.c2p(GAMMA, y) for y in np.linspace(-S_YMAX - 1, S_YMAX + 1, N_PATH)]
        brom = VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(brom_pts)
        g_lab = MathTex(r"\mathrm{Re}\,s = \gamma", color=CPLX).scale(0.6)
        g_lab.next_to(plane.c2p(GAMMA, 13), RIGHT, buff=0.12)

        phase = ValueTracker(0.0)
        N_TIPS = 6
        contour = brom  # the path the tips ride on; reassigned later
        tips = always_redraw(lambda: flow_tips(contour, phase.get_value(), n=N_TIPS))

        inv = backdrop(M("f", r"(t)", "=", r"\frac{1}{2\pi\ii}", r"\int_{\gamma-\ii\infty}^{\gamma+\ii\infty}", "F", "(",
                         "s", r")\,\ee^{", "s", r"t}\,\dd", "s", scale=0.7, cmap=C))
        inv[1][4].set_color(CPLX)
        inv.to_corner(UL, buff=0.35).shift(DOWN * 0.6)

        self.play(Create(brom), FadeIn(g_lab), FadeIn(inv), run_time=1.2)
        self.add(tips)
        cap4 = backdrop(caption(r"Integrate up a vertical line to the right of every singularity of $F$."), stroke=False)
        self.play(FadeIn(cap4, shift=0.2 * UP), run_time=0.6)
        self.next_slide(loop=True, notes="The Bromwich line. In practice we push it to the left; what it sweeps past decides f.")
        self.play(phase.animate.set_value(1 / N_TIPS), run_time=1.6, rate_func=linear)
        self.next_slide()

        # ------------------------------------------------------------------
        # 4. Finite rod: meromorphic U, poles only
        # ------------------------------------------------------------------
        u_fin = backdrop(VGroup(
            Tex("Finite rod $0<x<L$:", color=MUTED).scale(0.6),
            M("U", r"(x,", "s", r")", "=", r"\frac{T_0}{s}\,\frac{\sinh q(L-x)}{\sinh qL}", r",\quad q=\sqrt{",
              "s", r"/\kappa}", scale=0.7, cmap=C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15))
        u_fin.move_to(inv, aligned_edge=UL)

        def poles(Lv):
            ks = np.arange(1, int(np.sqrt(-S_XMIN) * Lv / np.pi) + 1)
            return -(ks * np.pi / Lv) ** 2

        def pole_marks():
            Lv = L.get_value()
            sn = poles(Lv)
            gap = np.inf if len(sn) < 2 else (sn[0] - sn[1]) * UNIT
            size = float(np.clip(0.12 * min(1.0, gap / 0.5), 0.05, 0.12))
            g = VGroup(pole_mark(origin, size=0.12))
            for s_ in sn:
                g.add(pole_mark(plane.c2p(s_, 0), size=size, stroke_width=3.0 if size > 0.08 else 2.2))
            return g

        marks = always_redraw(pole_marks)
        s_labs = VGroup(*[
            MathTex(f"s_{n}", color=POLE).scale(0.55).next_to(plane.c2p(s_, 0), DOWN, buff=0.2)
            for n, s_ in zip((1, 2, 3, 4), poles(2.0)[:4])
        ])
        s0_lab = MathTex("0", color=POLE).scale(0.55).next_to(origin, UL, buff=0.12)

        cap5 = backdrop(caption(r"$U$ is even in $q$, so it has no branch point: only poles, at "
                                r"$s_n = -\kappa (n\pi/L)^2$."), stroke=False)
        self.play(FadeOut(inv), FadeIn(u_fin), FadeOut(cap4), FadeIn(cap5), run_time=0.9)
        self.play(dc_alpha.animate.set_value(1.0), run_time=1.4)
        self.play(live_in(FadeIn, marks, lag_ratio=0.3), FadeIn(s_labs), FadeIn(s0_lab), run_time=1.2)
        self.next_slide(notes="The colours show the phase of U. Each pinwheel is a pole. The poles are minus kappa times the Dirichlet eigenvalues.")

        # ------------------------------------------------------------------
        # 5. Close the contour to the left; every pole is one eigenmode
        # ------------------------------------------------------------------
        R = ValueTracker(1.0)
        arc = always_redraw(lambda: Arc(
            radius=R.get_value() * UNIT, start_angle=PI / 2, angle=PI,
            arc_center=plane.c2p(GAMMA, 0), color=CPLX, stroke_width=4))

        series = M(r"u(x,t) =", r"T_0\Big(1-\frac{x}{L}\Big)", r"-\frac{2T_0}{\pi}\Big[",
                   r"\sin\tfrac{\pi x}{L}\,\ee^{s_1 t}", r"+\tfrac12\sin\tfrac{2\pi x}{L}\,\ee^{s_2 t}",
                   r"+\tfrac13\sin\tfrac{3\pi x}{L}\,\ee^{s_3 t}", r"+\cdots\Big]", scale=0.68)
        series_bd = backdrop(series)
        series_bd.to_edge(DOWN, buff=1.3)
        panel = series_bd[0]

        cap6 = backdrop(caption(r"Close to the left: each pole swept up adds one residue, i.e.\ one eigenmode."),
                        stroke=False)
        self.play(FadeOut(cap5), FadeIn(cap6), FadeIn(panel), Write(series[0]), run_time=0.8)
        self.add(arc)

        targets = [GAMMA + 2.0] + [GAMMA - s_ + 3.0 for s_ in poles(2.0)[:3]]
        reveals = [[1], [2, 3], [4], [5]]
        pole_pts = [origin] + [plane.c2p(s_, 0) for s_ in poles(2.0)[:3]]
        for Rt, idx, pp in zip(targets, reveals, pole_pts):
            self.play(R.animate.set_value(Rt), run_time=1.1, rate_func=smooth)
            self.play(Flash(pp, color=POLE, line_length=0.18, flash_radius=0.3),
                      *[FadeIn(series[i], shift=0.1 * UP) for i in idx], run_time=0.8)
        self.play(R.animate.set_value(70), FadeIn(series[6]), run_time=1.2)
        note = Tex(r"the arcs vanish (Jordan's lemma)", color=MUTED).scale(0.5)
        note = backdrop(note, stroke=False, buff=0.08)
        note.move_to(plane.c2p(-12, 16.5))
        self.play(FadeIn(note), run_time=0.5)
        self.next_slide(notes="Residues at the poles give exactly the separation-of-variables series. Poles are eigenvalues; residues are eigenmodes.")

        # ------------------------------------------------------------------
        # 6. Let the rod grow: poles crowd together
        # ------------------------------------------------------------------
        L_read = backdrop(VGroup(MathTex("L =", color=FG), DecimalNumber(2.0, num_decimal_places=1, color=FG))
                          .arrange(RIGHT, buff=0.15).scale(0.75), stroke=False)
        L_read.to_corner(UR, buff=0.4)
        L_read[1][1].add_updater(lambda m: m.set_value(L.get_value()))

        cap7 = backdrop(caption(r"Let $L \to \infty$: the poles crowd together, just like the $k_n$ in Section 3."),
                        stroke=False)
        self.play(FadeOut(arc), FadeOut(note), FadeOut(series_bd), FadeOut(s_labs), FadeOut(s0_lab),
                  FadeOut(cap6), FadeIn(cap7), FadeIn(L_read), run_time=0.9)
        logL = ValueTracker(np.log(2.0))
        L.add_updater(lambda m: m.set_value(np.exp(logL.get_value())))
        self.add(L)
        self.play(logL.animate.set_value(np.log(45.0)), run_time=7, rate_func=smooth)
        L.clear_updaters()
        self.next_slide(notes="Compare with the dots in the Fourier section: it is the same crowding, now in the complex plane.")

        # ------------------------------------------------------------------
        # 7. They merge into a branch cut
        # ------------------------------------------------------------------
        cut = zigzag(origin, plane.c2p(S_XMIN - 1, 0), color=HOT, stroke_width=3.5)
        bpt = Dot(origin, radius=0.07, color=HOT)
        u_semi = backdrop(VGroup(
            Tex(r"Semi-infinite rod $x>0$:", color=MUTED).scale(0.6),
            M("U", r"(x,", "s", r")", "=", r"\frac{T_0}{s}\,\ee^{-x\sqrt{", "s", r"/\kappa}}", scale=0.7, cmap=C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15))
        u_semi.move_to(u_fin, aligned_edge=UL)
        cap8 = backdrop(caption(r"They merge into a branch cut: $\ee^{-x\sqrt{s}}$ is not even in $\sqrt{s}$."), stroke=False)
        self.play(blend.animate.set_value(1.0), FadeOut(marks), Create(cut), FadeIn(bpt),
                  FadeOut(u_fin), FadeIn(u_semi), FadeOut(L_read), FadeOut(cap7), FadeIn(cap8), run_time=2.0)
        self.next_slide(notes="The colours now jump across the negative axis. That seam is the branch cut, and it sits on the continuous spectrum.")

        # ------------------------------------------------------------------
        # 8. Deform the Bromwich line into a keyhole
        # ------------------------------------------------------------------
        delta, eps = 1.1, 3.2
        n_lip, n_arc = 90, N_PATH - 180
        lam = ValueTracker(0.0)

        def keyhole_path(lv):
            """Family of contours: lv = 0 is (visually) the Bromwich line,
            lv = 1 is the keyhole. A circle of radius r centred at c, with
            lips at height +-h running off to the left."""
            u = 1 - (1 - lv) ** 2.2  # shrink fast at first: big radii all look like the line
            r = float(np.exp((1 - u) * np.log(2000.0) + u * np.log(eps)))
            c = GAMMA - r if r > GAMMA else 0.0
            w = float(np.clip((lv - 0.55) / 0.45, 0, 1))
            w = w * w * (3 - 2 * w)
            h = min(S_YMAX + 1.0, 0.98 * r) * (1 - w) + delta * w
            th = np.arcsin(min(h / r, 0.999999))
            x_l = c - np.sqrt(max(r * r - h * h, 0.0))
            far = min(S_XMIN - 1.0, x_l - 1.0)
            pts = [plane.c2p(x, -h) for x in np.linspace(far, x_l, n_lip)]
            pts += [plane.c2p(c + r * np.cos(a), r * np.sin(a))
                    for a in np.linspace(-np.pi + th, np.pi - th, n_arc)]
            pts += [plane.c2p(x, h) for x in np.linspace(x_l, far, n_lip)]
            return VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(pts)

        key = always_redraw(lambda: keyhole_path(lam.get_value()))

        cap9 = backdrop(caption(r"Cauchy: slide the line left, but it cannot cross the cut. It wraps around it."),
                        stroke=False)
        self.play(FadeOut(cap8), FadeIn(cap9), FadeOut(g_lab), run_time=0.5)
        self.remove(tips, brom)
        self.add(key)
        contour = key
        phase.set_value(0.0)
        tips = always_redraw(lambda: flow_tips(contour, phase.get_value(), n=N_TIPS))
        self.add(tips)
        self.play(lam.animate.set_value(1.0), phase.animate.set_value(2 / N_TIPS), run_time=3.2,
                  rate_func=smooth)
        key.clear_updaters()
        phase.set_value(0.0)

        up_lab = backdrop(MathTex(r"\sqrt{s} = +\ii\sqrt{r}", color=FG).scale(0.55), stroke=False, buff=0.08)
        up_lab.next_to(plane.c2p(-28, delta), UP, buff=0.15)
        lo_lab = backdrop(MathTex(r"\sqrt{s} = -\ii\sqrt{r}", color=FG).scale(0.55), stroke=False, buff=0.08)
        lo_lab.next_to(plane.c2p(-28, -delta), DOWN, buff=0.15)
        circ_lab = backdrop(Tex(r"small circle", color=CPLX).scale(0.5), stroke=False, buff=0.06)
        circ_lab.next_to(plane.c2p(0, eps), UP, buff=0.12)
        self.play(FadeIn(up_lab), FadeIn(lo_lab), FadeIn(circ_lab), run_time=0.7)
        self.next_slide(loop=True, notes="The keyhole: in along the lower lip, around the origin, out along the upper lip.")
        self.play(phase.animate.set_value(1 / N_TIPS), run_time=2.2, rate_func=linear)
        self.next_slide()

        # ------------------------------------------------------------------
        # 9. Evaluate: circle + lips = erfc
        # ------------------------------------------------------------------
        res = M(r"u(x,t) =", r"T_0", r"-\frac{T_0}{\pi}\int_0^\infty \ee^{-rt}\sin\!\big(x\sqrt{r/\kappa}\big)"
                r"\,\frac{\dd r}{r}", "=", r"T_0\operatorname{erfc}\!\Big(\frac{x}{2\sqrt{\kappa t}}\Big)", scale=0.72)
        res[1].set_color(CPLX)
        res[4].set_color(HOT)
        b1 = Brace(res[1], DOWN, buff=0.1, color=CPLX)
        b1t = Tex("circle", color=CPLX).scale(0.5).next_to(b1, DOWN, buff=0.08)
        b2 = Brace(res[2], DOWN, buff=0.1, color=FG)
        b2t = Tex("two lips", color=FG).scale(0.5).next_to(b2, DOWN, buff=0.08)
        res_grp = VGroup(res, b1, b1t, b2, b2t)
        res_bd = backdrop(res_grp, buff=0.25)
        res_bd.to_edge(DOWN, buff=0.95)

        self.play(FadeOut(cap9), FadeIn(res_bd[0]), Write(res[0]), run_time=0.6)
        self.play(Write(res[1]), GrowFromCenter(b1), FadeIn(b1t), Indicate(circ_lab, color=CPLX), run_time=1.0)
        self.play(Write(res[2]), GrowFromCenter(b2), FadeIn(b2t), Indicate(up_lab), Indicate(lo_lab), run_time=1.4)
        self.play(Write(res[3]), Write(res[4]), run_time=1.2)
        same = backdrop(Tex(r"the same erfc as in Section 3", color=HOT).scale(0.55), stroke=False, buff=0.08)
        same.next_to(res_bd, UP, buff=0.12).align_to(res_bd, RIGHT)
        self.play(FadeIn(same, shift=0.1 * UP), run_time=0.6)
        self.next_slide(notes="Circle gives T0. The two lips differ by a sign of the square root and give the integral. Substituting r = kappa k^2 gives erfc.")

        # ------------------------------------------------------------------
        # 10. Contrast
        # ------------------------------------------------------------------
        tips.clear_updaters()
        clear(self, tag)

        head = VGroup(Tex(r"\phantom{x}"), Tex(r"Finite rod $[0,L]$", color=FG), Tex(r"Semi-infinite rod", color=FG))
        rows_txt = [
            (r"Singularities of $U$", r"poles $s_n$", r"branch cut $s\le 0$"),
            (r"Spectrum of $\kappa\,\partial_{xx}$", r"discrete", r"continuous"),
            (r"Inversion gives", r"a sum of residues", r"an integral along the cut"),
            (r"Result", r"a series", r"a transform"),
        ]
        table = [head] + [VGroup(Tex(a, color=MUTED), Tex(b, color=POLE), Tex(c, color=HOT)) for a, b, c in rows_txt]
        grid = VGroup(*[m for row in table for m in row]).scale(0.7)
        col_x = [-4.3, 0.0, 4.1]
        row_y = [2.0, 1.0, 0.2, -0.6, -1.4]
        for row, y in zip(table, row_y):
            for m, x in zip(row, col_x):
                m.move_to([x, y, 0])
        rule = Line(LEFT * 6, RIGHT * 6, color=DIM, stroke_width=2).move_to([0, 1.55, 0])
        self.play(FadeIn(head), Create(rule), run_time=0.7)
        for row in table[1:]:
            self.play(LaggedStart(*[FadeIn(m, shift=0.1 * RIGHT) for m in row], lag_ratio=0.25), run_time=0.8)
        punch = Tex(r"Poles are discrete spectrum and give series.\\"
                    r"Cuts are continuous spectrum and give integrals.", color=FG).scale(0.8)
        punch.to_edge(DOWN, buff=0.8)
        pbox2 = result_box(punch, color=K_COL, buff=0.3)
        self.play(Write(punch), Create(pbox2[0]), run_time=1.6)
        self.next_slide(notes="This is the complex-analytic version of the series-to-integral limit. Next: the same story in polar coordinates.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
