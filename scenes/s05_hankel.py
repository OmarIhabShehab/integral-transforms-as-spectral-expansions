"""Scene 5: the Hankel transform, Bessel functions on an unbounded plane.

The scene mirrors scene 3 on purpose: the same story, now in polar coordinates.

Storyboard (each bullet is one click):
  0. Title card.
  1. Problem B: a heated spot on an infinite plate spreads radially.
  2. Bessel modes J0(k_m r) on a disk of radius R <-> dots k_m = j_m / R.
  3. Bars F_R(k_m): the Fourier-Bessel series is a Riemann sum.
  4. R grows: the zeros crowd together, Delta k ~ pi / R.
  5. Bars -> area; sum -> integral; boxed Hankel pair.
  6. Key property: B_0 J_0(kr) = -k^2 J_0(kr), so each k decays on its own.
  7. Dual view: spectrum narrows while the spot spreads (peak ~ 1/t).
  8. Summary.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.special import j0, jn_zeros

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    RES,
    live,
    live_in,
    BG,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    T_COL,
    X_COL,
    M,
    caption,
    clear,
    diverging_rgba,
    heat_rgba,
    result_box,
    section_tag,
    title_card,
)

C = {
    "r": X_COL,
    "k": K_COL,
    "k_m": K_COL,
    "k^2": K_COL,
    "-k^2": K_COL,
    r"\Delta k": K_COL,
    r"\dd k": K_COL,
    "F_R": K_COL,
    "F": K_COL,
    "f": X_COL,
    "t": T_COL,
    r"\sum_{m}": K_COL,
    r"\int_0^\infty": K_COL,
    "J_0": FG,
}

ZEROS = jn_zeros(0, 400)


def f(r):
    """Initial data: a Gaussian spot, f(r) = e^{-r^2}."""
    return np.exp(-r**2)


def F(k):
    """Its Hankel transform (report, eq. 30, alpha = 1)."""
    return 0.5 * np.exp(-(k**2) / 4)


_RHO = np.linspace(0, 12, 3000)


def F_R(k, R):
    """Finite-disk coefficient function  int_0^R f J0(k rho) rho d rho."""
    rho = _RHO[_RHO <= R]
    return float(np.trapezoid(f(rho) * j0(k * rho) * rho, rho))


class PlateView:
    """A round 'window' onto the plate, seen from above, drawn as an image."""

    def __init__(self, center, radius, r_view, n=None):
        n = n or int(360 * RES)
        self.center, self.radius, self.r_view, self.n = np.array(center), radius, r_view, n
        xs = np.linspace(-r_view, r_view, n)
        X, Y = np.meshgrid(xs, -xs)
        self.r = np.hypot(X, Y)
        edge = np.clip((r_view - self.r) / (0.06 * r_view), 0, 1)
        self.window = edge * edge * (3 - 2 * edge)

    def image(self, rgba):
        img = ImageMobject(rgba)
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.width = 2 * self.radius
        return img.move_to(self.center)

    def heat(self, values):
        return self.image(self.heat_px(values))

    def heat_px(self, values):
        # gamma < 1 keeps a fading, spreading spot visible
        return heat_rgba(np.clip(values, 0, 1) ** 0.55, alpha=self.window)

    def mode(self, values, R):
        inside = np.clip((R - self.r) / 0.02, 0, 1) * self.window
        return self.image(diverging_rgba(values, alpha=inside))

    def to_point(self, r):
        """Screen point at distance r to the right of the centre."""
        return self.center + RIGHT * r / self.r_view * self.radius

    def rim(self):
        return Circle(radius=self.radius, color=DIM, stroke_width=2).move_to(self.center)


class HankelScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 5, "The Hankel transform", "Bessel functions on an unbounded plane")
        self.next_slide(notes="Section 5: the same story as Fourier, now for radial heat flow on an infinite plate.")
        tag = section_tag(5, "Hankel")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Problem B: a hot spot on an infinite plate
        # ------------------------------------------------------------------
        big = PlateView(LEFT * 3.0 + DOWN * 0.2, 2.9, 4.0)
        t = ValueTracker(0.0)

        def spot(tv):
            return 1.0 / (1 + 4 * tv) * np.exp(-big.r**2 / (1 + 4 * tv))

        spot_img = big.heat(spot(0.0))
        live(spot_img, lambda: big.heat_px(spot(t.get_value())))
        rim = big.rim()
        arrows = VGroup(*[
            Arrow(big.center + 1.15 * np.array([np.cos(a), np.sin(a), 0]),
                  big.center + 2.15 * np.array([np.cos(a), np.sin(a), 0]),
                  buff=0, color=HOT, stroke_width=3, max_tip_length_to_length_ratio=0.18)
            for a in np.linspace(0, TAU, 8, endpoint=False) + PI / 8
        ])
        prob = VGroup(
            Tex("Problem B: an infinite plate, seen from above", color=MUTED).scale(0.6),
            M(r"u_t = \kappa\Big(u_{", "r", "r}", r"+\frac{1}{", "r", r"}u_{", "r", r"}\Big)", scale=0.85, cmap=C),
            M(r"u(", "r", r",0) =", "f", r"(", "r", ")", scale=0.85, cmap=C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(RIGHT * 3.6 + UP * 0.6)
        t_read = VGroup(MathTex(r"\kappa t =", color=FG), DecimalNumber(0, num_decimal_places=2, color=T_COL))
        t_read.arrange(RIGHT, buff=0.15).scale(0.7).next_to(prob, DOWN, buff=0.6).align_to(prob, LEFT)
        t_read[1].add_updater(lambda m: m.set_value(t.get_value()))

        self.play(FadeIn(spot_img), Create(rim), run_time=1.0)
        self.play(FadeIn(prob, shift=0.1 * LEFT), FadeIn(t_read), run_time=1.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.08), run_time=0.8)
        self.play(t.animate.set_value(1.5), run_time=4, rate_func=linear)
        cap1 = caption(r"Circles are lines of equal temperature. No edge, so no discrete radial modes.")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="Radial heat flow on an infinite plate. The coefficient 1/r is singular and the domain is unbounded.")

        # ------------------------------------------------------------------
        # 2. On a disk of radius R: Bessel modes <-> dots k_m
        # ------------------------------------------------------------------
        clear(self, tag)

        R = ValueTracker(3.0)
        view = PlateView(LEFT * 4.75 + UP * 0.85, 1.95, 4.0, n=320)
        R_MAX_VIEW = 4.0
        axis_style = {"color": MUTED, "stroke_width": 2, "include_ticks": False}
        K_MAX = 7.0

        r_ax = Axes(x_range=[0, 6, 1], y_range=[-0.5, 1.05, 0.5], x_length=8.0, y_length=1.9, tips=False,
                    x_axis_config=axis_style, y_axis_config={"stroke_width": 0, "include_ticks": False})
        r_ax.move_to(RIGHT * 2.3 + UP * 2.05)
        k_ax = Axes(x_range=[0, K_MAX, 1], y_range=[0, 0.55, 0.25], x_length=8.0, y_length=1.9, tips=False,
                    x_axis_config={**axis_style, "include_ticks": True, "tick_size": 0.05},
                    y_axis_config={**axis_style, "stroke_opacity": 0.6})
        k_ax.move_to(RIGHT * 2.3 + DOWN * 0.75)
        r_lab = MathTex("r", color=X_COL).next_to(r_ax.x_axis.get_end(), RIGHT, buff=0.15)
        k_lab = MathTex("k", color=K_COL).next_to(k_ax.x_axis.get_end(), RIGHT, buff=0.15)
        r_title = Tex("radial profile", color=MUTED).scale(0.5).next_to(r_ax, UP, buff=0.08).align_to(r_ax, LEFT)
        k_title = Tex("spectrum", color=MUTED).scale(0.5).next_to(k_ax, UP, buff=0.08).align_to(k_ax, LEFT)

        f_img = view.heat(f(view.r))
        disk_rim = always_redraw(lambda: Circle(
            radius=min(R.get_value(), R_MAX_VIEW + 0.3) / view.r_view * view.radius, color=FG, stroke_width=3,
        ).move_to(view.center).set_stroke(opacity=float(np.clip((R_MAX_VIEW - R.get_value()) / 0.6, 0, 1))))
        R_lab = always_redraw(lambda: MathTex("R", color=FG).scale(0.6).next_to(
            view.to_point(min(R.get_value(), R_MAX_VIEW)), RIGHT, buff=0.08).set_opacity(
            float(np.clip((R_MAX_VIEW - R.get_value()) / 0.6, 0, 1))))
        view_rim = view.rim()

        wall = always_redraw(lambda: DashedLine(
            r_ax.c2p(min(R.get_value(), 6.2), -0.45), r_ax.c2p(min(R.get_value(), 6.2), 1.0),
            color=FG, stroke_width=2.5, dash_length=0.08).set_opacity(
            float(np.clip((6.2 - R.get_value()) / 0.6, 0, 1))))
        f_curve = always_redraw(lambda: r_ax.plot(f, x_range=[0, min(R.get_value(), 6), 0.02],
                                                  color=X_COL, stroke_width=4))
        f_lab = MathTex("f(r) = e^{-r^2}", color=X_COL).scale(0.6).move_to(r_ax.c2p(2.3, 0.75))

        self.play(FadeIn(f_img), Create(view_rim), Create(r_ax), FadeIn(r_lab), FadeIn(r_title), run_time=1.0)
        self.add(disk_rim, R_lab, wall)
        self.play(live_in(Create, f_curve), FadeIn(f_lab), run_time=1.0)
        cap2 = caption(r"On a disk $r \le R$: modes $J_0(k_m r)$ with $k_m = j_m/R$ ($j_m$: the zeros of $J_0$).")
        self.play(FadeIn(cap2, shift=0.2 * UP), Create(k_ax), FadeIn(k_lab), FadeIn(k_title), run_time=1.0)

        def k_dot(kv, rad=0.065):
            return Dot(k_ax.c2p(kv, 0), radius=rad, color=K_COL)

        prev_img, prev_curve = None, None
        intro_dots, intro_labs = [], VGroup()
        for m in range(1, 4):
            km = ZEROS[m - 1] / 3.0
            img = view.mode(j0(km * view.r), 3.0)
            crv = r_ax.plot(lambda r, km=km: j0(km * r), x_range=[0, 3.0, 0.02], color=K_COL, stroke_width=3)
            d = k_dot(km)
            lab = MathTex(f"k_{m}", color=K_COL).scale(0.55).next_to(d, DOWN, buff=0.15)
            anims = [FadeIn(img), Create(crv)] if prev_img is None else [
                FadeOut(prev_img), FadeIn(img), ReplacementTransform(prev_curve, crv)]
            self.play(*anims, run_time=0.8)
            self.play(FadeIn(d, scale=2.5), FadeIn(lab, shift=0.1 * UP), run_time=0.45)
            prev_img, prev_curve = img, crv
            intro_dots.append(d)
            intro_labs.add(lab)
        self.play(FadeOut(prev_img), FadeOut(prev_curve), run_time=0.5)

        def ks(Rv):
            z = ZEROS / Rv
            return z[z <= K_MAX]

        def live_dots():
            Rv = R.get_value()
            rad = float(np.clip(0.065 * (3.0 / Rv) ** 0.35, 0.03, 0.065))
            return VGroup(*[k_dot(kv, rad) for kv in ks(Rv)])

        dots = always_redraw(live_dots)
        self.add(dots)
        self.remove(*intro_dots)

        readout = VGroup(
            VGroup(MathTex("R ="), DecimalNumber(3.0, num_decimal_places=1)).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"\Delta k", r"\approx", r"\pi/R", "=").set_color_by_tex(r"\Delta k", K_COL),
                   DecimalNumber(np.pi / 3, num_decimal_places=3, color=K_COL)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).scale(0.65)
        readout.next_to(view_rim, DOWN, buff=0.35)
        readout[0][1].add_updater(lambda m: m.set_value(R.get_value()))
        readout[1][1].add_updater(lambda m: m.set_value(np.pi / R.get_value()))
        self.play(FadeIn(readout), run_time=0.6)
        self.next_slide(notes="Each Bessel mode is a ring pattern; its k_m comes from the zeros of J0. Same picture as the sine modes.")

        # ------------------------------------------------------------------
        # 3. Bars: the Fourier-Bessel series is a Riemann sum
        # ------------------------------------------------------------------
        grow = ValueTracker(0.0)
        fr_cache = {}

        def live_bars():
            Rv = R.get_value()
            kk = ks(Rv)
            edges = np.concatenate([[0.0], kk])
            g = grow.get_value()
            sw = float(np.clip(1.6 * (3.0 / Rv) ** 0.5, 0.4, 1.6))
            key = round(Rv, 3)
            if key not in fr_cache:
                fr_cache.clear()
                fr_cache[key] = [F_R(kv, Rv) for kv in kk]
            hs = fr_cache[key]
            bars = VGroup()
            for i, kv in enumerate(kk):
                p0, p1 = k_ax.c2p(edges[i], 0), k_ax.c2p(kv, hs[i] * g)
                rect = Rectangle(width=max(p1[0] - p0[0], 1e-3), height=max(abs(p1[1] - p0[1]), 1e-3),
                                 fill_color=K_COL, fill_opacity=0.35, stroke_color=K_COL, stroke_width=sw)
                rect.move_to(p0, aligned_edge=DL if hs[i] >= 0 else UL)
                bars.add(rect)
            return bars

        bars = always_redraw(live_bars)
        series = M("f", "(", "r", ")", "=", r"\sum_{m}", "F_R", "(", "k_m", r")\,J_0(", "k_m", "r", r")\,",
                   "k_m", r"\,\Delta k", scale=0.75, cmap=C)
        series.move_to(RIGHT * 2.3 + DOWN * 2.6)
        cap3 = caption(r"As in Section 3: heights $F_R(k_m)$ times widths $\Delta k$, with a weight $k_m$.")
        self.play(FadeOut(intro_labs), run_time=0.3)
        self.add(bars, dots)
        self.play(grow.animate.set_value(1.0), FadeOut(cap2, shift=0.2 * UP), FadeIn(cap3, shift=0.2 * UP),
                  Write(series), run_time=1.6)
        self.next_slide(notes="Using the large-x form of J0: the zeros are pi apart, so Delta k is about pi over R, and the series is a Riemann sum.")

        # ------------------------------------------------------------------
        # 4. Let the disk grow
        # ------------------------------------------------------------------
        cap4 = caption(r"Let the disk grow: $R \to \infty$. The zeros of $J_0$ are $\approx \pi$ apart, "
                       r"so $\Delta k \approx \pi/R \to 0$.")
        self.play(FadeOut(cap3, shift=0.2 * UP), FadeIn(cap4, shift=0.2 * UP), run_time=0.6)
        logR = ValueTracker(np.log(3.0))
        R.add_updater(lambda m: m.set_value(np.exp(logR.get_value())))
        self.add(R)
        self.play(logR.animate.set_value(np.log(45.0)), run_time=6.5, rate_func=smooth)
        R.clear_updaters()
        self.next_slide(notes="Exactly the crowding we saw for the rod and for the poles.")

        # ------------------------------------------------------------------
        # 5. Bars -> area; sum -> integral; the Hankel pair
        # ------------------------------------------------------------------
        F_curve = k_ax.plot(F, x_range=[0, K_MAX, 0.01], color=K_COL, stroke_width=4)
        area = k_ax.get_area(F_curve, x_range=[0, K_MAX], color=K_COL, opacity=0.35).set_stroke(width=0)
        F_lab = MathTex(r"F(k) = \tfrac12 e^{-k^2/4}", color=K_COL).scale(0.6).move_to(k_ax.c2p(3.2, 0.42))
        self.play(Create(F_curve), FadeIn(F_lab), run_time=1.2)
        frozen = live_bars()
        self.remove(bars)
        self.add(frozen)
        self.play(FadeOut(frozen), FadeIn(area), FadeOut(dots), run_time=1.0)

        integral = M("f", "(", "r", ")", "=", r"\int_0^\infty", "F", "(", "k", r")\,J_0(", "k", "r", r")\,",
                     "k", r"\,\dd k", scale=0.75, cmap=C)
        integral.move_to(series)
        self.play(ReplacementTransform(series, integral), FadeOut(cap4), FadeOut(readout), run_time=1.4)
        forward = M("F", "(", "k", ")", "=", r"\int_0^\infty", "f", "(", "r", r")\,J_0(", "k", "r", r")\,",
                    "r", r"\,\dd r", scale=0.75, cmap=C)
        pair = VGroup(forward, integral.copy()).arrange(RIGHT, buff=1.0).move_to(DOWN * 2.75)
        self.play(TransformFromCopy(integral, pair[1]), FadeOut(integral), Write(forward), run_time=1.2)
        box = result_box(pair, label=r"Hankel transform of order $0$", buff=0.25)
        self.play(Create(box[0]), FadeIn(box[1]), run_time=0.9)
        recip = Tex(r"self-reciprocal: the same kernel and weight both ways", color=MUTED).scale(0.5)
        recip.next_to(box, DOWN, buff=0.12)
        self.play(FadeIn(recip), run_time=0.5)
        self.next_slide(notes="The Hankel pair. Same kernel J0 and same kind of weight in both directions.")

        # ------------------------------------------------------------------
        # 6. Key property and the solution
        # ------------------------------------------------------------------
        clear(self, tag)
        eig = M(r"\Big(\partial_{", "r", "r}", r"+\tfrac{1}{", "r", r"}\partial_{", "r", r"}\Big)\,J_0(", "k", "r",
                ")", "=", "-k^2", r"\,J_0(", "k", "r", ")", scale=0.9, cmap=C)
        eig.to_edge(UP, buff=0.85)
        self.play(Write(eig), run_time=1.3)
        steps = VGroup(
            M("U_t", "=", r"-\kappa", "k^2", "U", r"\quad\Longrightarrow\quad", r"U(", "k", ",", "t", ")", "=",
              "F", "(", "k", r")\,\ee^{-\kappa", "k^2", "t", "}", scale=0.8, cmap=C),
            M(r"u(", "r", ",", "t", ")", "=", r"\frac{1}{1+4\kappa", "t", r"}\,\exp\!\Big(-\frac{", "r",
              r"^2}{1+4\kappa", "t", r"}\Big)", scale=0.8, cmap=C),
        ).arrange(DOWN, buff=0.45).next_to(eig, DOWN, buff=0.5)
        cap5 = caption(r"The singular $1/r$ is absorbed into the kernel: each $k$ decays on its own.")
        self.play(Write(steps[0]), FadeIn(cap5, shift=0.2 * UP), run_time=1.5)
        self.play(Write(steps[1]), run_time=1.3)
        self.next_slide(notes="Transform, solve in one line, invert using the Gaussian integral (Appendix A.6).")

        # ------------------------------------------------------------------
        # 7. Dual view: spectrum narrows while the spot spreads
        # ------------------------------------------------------------------
        self.play(VGroup(eig, steps).animate.scale(0.7).to_edge(UP, buff=0.3).shift(RIGHT * 1.2),
                  FadeOut(cap5), run_time=0.8)
        t2 = ValueTracker(0.0)
        pv = PlateView(LEFT * 3.6 + DOWN * 0.55, 2.35, 4.0)
        pimg = pv.heat(f(pv.r))
        live(pimg, lambda: pv.heat_px(
            np.exp(-pv.r**2 / (1 + 4 * t2.get_value())) / (1 + 4 * t2.get_value())))
        p_rim = pv.rim()
        p_title = Tex("physical space", color=MUTED).scale(0.5).next_to(p_rim, UP, buff=0.1)

        s_ax = Axes(x_range=[0, K_MAX, 1], y_range=[0, 0.55, 0.25], x_length=5.6, y_length=3.0, tips=False,
                    x_axis_config={**axis_style, "include_ticks": True, "tick_size": 0.05},
                    y_axis_config={**axis_style, "stroke_opacity": 0.6}).move_to(RIGHT * 3.3 + DOWN * 0.7)
        s_lab = MathTex("k", color=K_COL).next_to(s_ax.x_axis.get_end(), RIGHT, buff=0.15)
        s_title = Tex("spectrum", color=MUTED).scale(0.5).next_to(s_ax, UP, buff=0.1).align_to(s_ax, LEFT)
        ghost = s_ax.plot(F, x_range=[0, K_MAX, 0.01], color=K_COL, stroke_width=2).set_stroke(opacity=0.3)
        live_curve = always_redraw(lambda: s_ax.plot(lambda k: F(k) * np.exp(-k**2 * t2.get_value()),
                                               x_range=[0, K_MAX, 0.01], color=K_COL, stroke_width=4))
        live_area = always_redraw(lambda: s_ax.get_area(
            s_ax.plot(lambda k: F(k) * np.exp(-k**2 * t2.get_value()), x_range=[0, K_MAX, 0.01]),
            x_range=[0, K_MAX], color=K_COL, opacity=0.3).set_stroke(width=0))
        s_eq = MathTex(r"F(k)\,e^{-\kappa k^2 t}", color=K_COL).scale(0.6).move_to(s_ax.c2p(4.6, 0.45))
        tr = VGroup(MathTex(r"\kappa t =", color=FG), DecimalNumber(0, num_decimal_places=2, color=T_COL))
        tr.arrange(RIGHT, buff=0.15).scale(0.65).next_to(s_ax, DOWN, buff=0.35).align_to(s_ax, LEFT)
        tr[1].add_updater(lambda m: m.set_value(t2.get_value()))
        peak = VGroup(MathTex(r"u(0,t) =", color=FG),
                      DecimalNumber(1.0, num_decimal_places=3, color=HOT)).arrange(RIGHT, buff=0.15)
        peak.scale(0.65).next_to(tr, RIGHT, buff=0.6)
        peak[1].add_updater(lambda m: m.set_value(1 / (1 + 4 * t2.get_value())))

        self.play(FadeIn(pimg), Create(p_rim), FadeIn(p_title), Create(s_ax), FadeIn(s_lab), FadeIn(s_title),
                  run_time=1.0)
        self.add(ghost, live_area, live_curve)
        self.play(FadeIn(s_eq), FadeIn(tr), FadeIn(peak), run_time=0.6)
        cap6 = caption(r"High $k$ (fine detail) dies first, so the spot blurs. The peak falls like $1/t$ in 2D.")
        self.play(FadeIn(cap6, shift=0.2 * UP), run_time=0.5)
        self.play(t2.animate.set_value(2.0), run_time=6, rate_func=lambda a: a**1.5)
        self.next_slide(notes="Narrow spectrum means wide spot. In 1D the peak decays like 1/sqrt(t); here like 1/t, because heat spreads over an area.")

        # ------------------------------------------------------------------
        # 8. Summary
        # ------------------------------------------------------------------
        for m_ in (live_curve, live_area, pimg, tr[1], peak[1]):
            m_.clear_updaters()
        clear(self, tag)
        lines = VGroup(
            Tex(r"Disk $\to$ plane:\quad zeros $j_m/R$ crowd together,\; $\displaystyle\sum_m \cdots \Delta k"
                r"\;\longrightarrow\;\int_0^\infty \cdots \dd k$"),
            Tex(r"Kernel $J_0(kr)$ is an eigenfunction:\quad $B_0 \;\longrightarrow\; -k^2$"),
            Tex(r"In the $s$-plane: $K_0\big(r\sqrt{s/\kappa}\big)$ gives the same keyhole cut as Section 4"),
        ).scale(0.75).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.15 * RIGHT), run_time=0.7)
        sbox = result_box(lines, color=K_COL, buff=0.4)
        self.play(Create(sbox[0]), run_time=0.8)
        teaser = Tex(r"Next: a problem with no length scale at all. Neither Fourier nor Hankel fits.",
                     color=MUTED).scale(0.6).next_to(sbox, DOWN, buff=0.5)
        self.play(FadeIn(teaser, shift=0.1 * UP))
        self.next_slide(notes="Same three steps, different geometry. Next: Mellin.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
