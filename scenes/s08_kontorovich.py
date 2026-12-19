"""Scene 8: payoff, deriving the Kontorovich-Lebedev transform.

Storyboard (each bullet is one click):
  0. Title card.
  1. Problem D: switch on absorption in the wedge. A length 1/mu appears;
     Mellin and Hankel no longer fit.
  2-6. The recipe, step by step, ending in the boxed K-L pair.
  7. The order of the Bessel function has become the spectral variable:
     K_{i tau}(rho) on a log axis.
  8. Mellin's s-plane rotates into the tau-plane (s = i tau): same corner poles.
  9. Summary.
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
    live,
    ACCENT,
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
    caption,
    clear,
    heat_rgba,
    pole_mark,
    result_box,
    section_tag,
    title_card,
    zigzag,
)
from wedge_fd import sample, solve_wedge  # noqa: E402

ALPHA = PI / 3
C = {r"\tau": K_COL, r"\rho": X_COL, r"\lambda": K_COL, r"\varphi": X_COL, r"\psi": ACCENT, "F": K_COL,
     "f": X_COL, "G": HOT}

_T = np.linspace(0, 14, 7000)


def K_itau(tau, x):
    """K_{i tau}(x) = int_0^inf e^{-x cosh t} cos(tau t) dt."""
    x = np.atleast_1d(x)[:, None]
    return np.trapezoid(np.exp(-x * np.cosh(_T)) * np.cos(tau * _T), _T, axis=1)


class KontorovichScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 8, "Payoff: a transform nobody gave us", "deriving the Kontorovich--Lebedev transform")
        self.next_slide(notes="Section 8: we use the recipe on a problem none of the four transforms can solve.")
        tag = section_tag(8, "Kontorovich--Lebedev")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Problem D: the wedge with absorption
        # ------------------------------------------------------------------
        V = LEFT * 5.6 + DOWN * 2.75
        RD, A_D = 7.0, 2.4  # display length of the faces, and of r = a
        mus = np.linspace(0, 6.0, 13)
        sols = [solve_wedge(m) for m in mus]
        n = int(460 * RES)
        xs = np.linspace(0, RD, n)
        ys = np.linspace(0, RD * np.sin(ALPHA), int(n * np.sin(ALPHA)))
        X, Y = np.meshgrid(xs, ys[::-1])
        rr, th = np.hypot(X, Y) / A_D, np.arctan2(Y, X)
        inside = ((th <= ALPHA) & (rr * A_D <= RD)).astype(float)
        fields = [np.clip(sample(sl, rr.ravel(), th.ravel()).reshape(rr.shape), 0, 1) for sl in sols]
        mu_t = ValueTracker(0.0)

        def wedge_px():
            m = mu_t.get_value()
            k = np.interp(m, mus, np.arange(len(mus)))
            i0 = int(min(np.floor(k), len(mus) - 2))
            w = k - i0
            u = (1 - w) * fields[i0] + w * fields[i0 + 1]
            return heat_rgba(u, alpha=inside)

        img = ImageMobject(wedge_px())
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.width = RD
        img.move_to(V, aligned_edge=DL)
        live(img, lambda: wedge_px())
        lower = Line(V, V + RD * RIGHT, color=X_COL, stroke_width=4)
        upper = Line(V, V + RD * np.array([np.cos(ALPHA), np.sin(ALPHA), 0]), color=X_COL, stroke_width=4)
        hot = Line(V, V + A_D * RIGHT, color=HOT, stroke_width=7)

        eq = VGroup(
            Tex(r"Problem D: the same wedge, filled with an absorbing medium", color=MUTED).scale(0.55),
            MathTex(r"\nabla^2 u - \mu^2 u = 0", color=FG).scale(0.85),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).to_corner(UR, buff=0.5).shift(DOWN * 0.5)
        mu_read = VGroup(MathTex(r"\mu a =", color=FG), DecimalNumber(0, num_decimal_places=2, color=K_COL))
        mu_read.arrange(RIGHT, buff=0.15).scale(0.7).next_to(eq, DOWN, buff=0.35).align_to(eq, LEFT)
        mu_read[1].add_updater(lambda m: m.set_value(mu_t.get_value()))

        def scale_bar():
            m = mu_t.get_value()
            if m < 0.25:
                return VGroup()
            L = min(A_D / m, 4.0)
            p0 = V + RIGHT * (A_D + 0.4) + UP * 0.55
            bar = VGroup(Line(p0, p0 + L * RIGHT, color=K_COL, stroke_width=4),
                         Line(p0 + 0.12 * UP, p0 + 0.12 * DOWN, color=K_COL, stroke_width=3),
                         Line(p0 + L * RIGHT + 0.12 * UP, p0 + L * RIGHT + 0.12 * DOWN, color=K_COL, stroke_width=3))
            lab = Tex(r"$1/\mu$", color=K_COL).scale(0.6).next_to(bar, UP, buff=0.1)
            return VGroup(bar, lab).set_opacity(min(1.0, (m - 0.25) * 3))

        bar = always_redraw(scale_bar)

        self.play(FadeIn(img), Create(lower), Create(upper), Create(hot), run_time=1.2)
        self.play(FadeIn(eq), FadeIn(mu_read), run_time=0.8)
        cap1 = caption(r"At $\mu = 0$ this is Problem C (Mellin). Now switch on the absorption\dots")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="Steady diffusion with absorption, or screened potentials. Also the heat equation in a wedge after a Laplace transform in t.")
        self.add(bar)
        self.play(mu_t.animate.set_value(6.0), run_time=4.5, rate_func=smooth)
        fails = VGroup(
            Tex(r"\texttimes\; Mellin: the length $1/\mu$ breaks scale invariance", color=HOT),
            Tex(r"\texttimes\; Hankel: the data sit on rays, not on a circle", color=HOT),
        ).scale(0.55).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(mu_read, DOWN, buff=1.3).align_to(eq, LEFT)
        cap2 = caption(r"The field is confined within $\sim 1/\mu$. None of the four transforms fits.")
        self.play(FadeOut(cap1, shift=0.2 * UP), FadeIn(cap2, shift=0.2 * UP),
                  LaggedStart(*[FadeIn(f_, shift=0.1 * RIGHT) for f_ in fails], lag_ratio=0.3), run_time=1.2)
        self.next_slide(notes="So we apply the recipe from section 7 instead of looking anything up.")

        # ------------------------------------------------------------------
        # 2-6. The recipe, step by step
        # ------------------------------------------------------------------
        clear(self, tag)
        steps_txt = [
            "1. the operator", r"2. $\varphi$ and $\psi$", r"3. the Wronskian", r"4. the jump across the cut",
            r"5. insert into (42)",
        ]
        steps = VGroup(*[Tex(t_, color=MUTED).scale(0.6) for t_ in steps_txt]).arrange(DOWN, aligned_edge=LEFT,
                                                                                         buff=0.42)
        steps.to_edge(LEFT, buff=0.6).shift(DOWN * 0.2)
        rail = Line(steps.get_corner(UL) + LEFT * 0.25 + UP * 0.1, steps.get_corner(DL) + LEFT * 0.25 + DOWN * 0.1,
                    color=DIM, stroke_width=2)
        self.play(FadeIn(steps, lag_ratio=0.1), Create(rail), run_time=1.0)

        def activate(i):
            return [steps[j].animate.set_color(K_COL if j == i else (FG if j < i else MUTED)) for j in range(5)]

        RX = 2.0  # centre of the right-hand work area
        # step 1
        s1 = VGroup(
            M(r"\rho = \mu r:\quad u_{\theta\theta} = A u,\qquad A = -\Big(", r"\rho", r"\frac{\dd}{\dd", r"\rho",
              r"}\Big)^2 + ", r"\rho", "^2", scale=0.75, cmap=C),
            M(r"p = ", r"\rho", r",\quad q = ", r"\rho", r",\quad w = 1/", r"\rho", scale=0.7, cmap=C),
        ).arrange(DOWN, buff=0.3).move_to(RIGHT * RX + UP * 1.3)
        self.play(*activate(0), Write(s1), run_time=1.4)
        note1 = Tex(r"The $\rho^2$ term is the new length scale.", color=MUTED).scale(0.55).next_to(s1, DOWN, buff=0.3)
        self.play(FadeIn(note1), run_time=0.5)
        self.next_slide(notes="Multiply by r squared and rescale. The radial operator has the extra rho squared.")

        # step 2: phi and psi, with a small plot
        self.play(FadeOut(s1), FadeOut(note1), run_time=0.5)
        s2 = VGroup(
            M(r"\varphi", r"= I_\nu(", r"\rho", r")\ \ \text{(small at } ", r"\rho", r"\to0),\qquad", r"\psi",
              r"= K_\nu(", r"\rho", r")\ \ \text{(decays as } ", r"\rho", r"\to\infty)", scale=0.65, cmap=C),
            M(r"\nu = -\ii\sqrt{", r"\lambda", r"}", scale=0.65, cmap=C),
        ).arrange(DOWN, buff=0.25).move_to(RIGHT * RX + UP * 2.0)
        from scipy.special import iv, kv
        pax = Axes(x_range=[0, 3, 1], y_range=[0, 2.2, 1], x_length=5.5, y_length=2.6, tips=False,
                   x_axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False},
                   y_axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False, "stroke_opacity": 0.6})
        pax.move_to(RIGHT * RX + DOWN * 0.8)
        I_c = pax.plot(lambda x: iv(0.7, x), x_range=[0, 2.2, 0.01], color=X_COL, stroke_width=3.5)
        K_c = pax.plot(lambda x: kv(0.7, x), x_range=[0.28, 3, 0.01], color=ACCENT, stroke_width=3.5)
        I_l = MathTex(r"I_\nu", color=X_COL).scale(0.6).next_to(pax.c2p(2.2, iv(0.7, 2.2)), RIGHT, buff=0.1)
        K_l = MathTex(r"K_\nu", color=ACCENT).scale(0.6).next_to(pax.c2p(0.4, kv(0.7, 0.4)), RIGHT, buff=0.1)
        rho_l = MathTex(r"\rho", color=X_COL).scale(0.7).next_to(pax.x_axis.get_end(), RIGHT, buff=0.1)
        self.play(*activate(1), Write(s2), run_time=1.4)
        self.play(Create(pax), FadeIn(rho_l), Create(I_c), Create(K_c), FadeIn(I_l), FadeIn(K_l), run_time=1.2)
        self.next_slide(notes="The modified Bessel equation. I is the solution regular at zero, K the one that decays.")

        # step 3
        self.play(FadeOut(VGroup(s2, pax, I_c, K_c, I_l, K_l, rho_l)), run_time=0.5)
        s3 = VGroup(
            M(r"pW = ", r"\rho", r"\,(I_\nu K_\nu' - I_\nu' K_\nu) = -1", scale=0.8, cmap=C),
            Tex(r"never zero $\Rightarrow$ no eigenvalues: the spectrum is purely continuous, $\lambda \ge 0$",
                color=FG).scale(0.6),
            M("G", r"(", r"\rho", ",", r"\rho", r"';", r"\lambda", r") = I_\nu(", r"\rho", r"_<)\,K_\nu(", r"\rho",
              r"_>)", scale=0.75, cmap=C),
        ).arrange(DOWN, buff=0.4).move_to(RIGHT * RX + UP * 0.6)
        self.play(*activate(2), Write(s3[0]), run_time=1.0)
        self.play(FadeIn(s3[1]), run_time=0.6)
        self.play(Write(s3[2]), run_time=1.0)
        self.next_slide(notes="pW is minus one: no poles at all, only a cut.")

        # step 4: the cut and the jump
        self.play(FadeOut(s3), run_time=0.5)
        org = RIGHT * (RX - 2.3) + UP * 1.0
        ax_re = Arrow(org + LEFT * 1.0, org + RIGHT * 4.6, buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        ax_im = Arrow(org + DOWN * 1.4, org + UP * 1.4, buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        lam_l = MathTex(r"\lambda", color=K_COL).scale(0.6).next_to(ax_re, RIGHT, buff=0.1)
        cutz = zigzag(org, org + RIGHT * 4.3, color=HOT)
        up = Arrow(org + RIGHT * 4.2 + UP * 0.25, org + RIGHT * 0.3 + UP * 0.25, buff=0, color=CPLX,
                   stroke_width=3, tip_length=0.15)
        lo = Arrow(org + RIGHT * 0.3 + DOWN * 0.25, org + RIGHT * 4.2 + DOWN * 0.25, buff=0, color=CPLX,
                   stroke_width=3, tip_length=0.15)
        up_t = MathTex(r"\sqrt{\lambda}=\tau:\ \ \nu=-\ii\tau", color=FG).scale(0.5).next_to(up, UP, buff=0.12)
        lo_t = MathTex(r"\sqrt{\lambda}=-\tau:\ \ \nu=\ii\tau", color=FG).scale(0.5).next_to(lo, DOWN, buff=0.12)
        jump = M("G", r"(", r"\lambda", r"+\ii0)-", "G", r"(", r"\lambda", r"-\ii0) = \frac{2\ii}{\pi}\sinh(\pi",
                 r"\tau", r")\,K_{\ii", r"\tau", r"}(", r"\rho", r")\,K_{\ii", r"\tau", r"}(", r"\rho", r"')",
                 scale=0.72, cmap=C).move_to(RIGHT * RX + DOWN * 1.4)
        why = Tex(r"$K_{-\nu}=K_\nu$, so only $I_\nu$ changes: $I_{-i\tau}-I_{i\tau} = \frac{2i}{\pi}\sinh(\pi\tau)"
                  r"K_{i\tau}$", color=MUTED).scale(0.5).next_to(jump, DOWN, buff=0.25)
        self.play(*activate(3), GrowArrow(ax_re), GrowArrow(ax_im), FadeIn(lam_l), Create(cutz), run_time=1.0)
        self.play(GrowArrow(up), GrowArrow(lo), FadeIn(up_t), FadeIn(lo_t), run_time=1.0)
        self.play(Write(jump), run_time=1.4)
        self.play(FadeIn(why), run_time=0.6)
        self.next_slide(notes="On the two lips the order of I flips sign. That jump is the whole transform.")

        # step 5: insert -> the K-L pair
        self.play(FadeOut(VGroup(ax_re, ax_im, lam_l, cutz, up, lo, up_t, lo_t, jump, why)), run_time=0.5)
        pair = VGroup(
            M("F", "(", r"\tau", ")", r"=\int_0^\infty", "f", "(", r"\rho", r")\,K_{\ii", r"\tau", r"}(", r"\rho",
              r")\,\frac{\dd", r"\rho", r"}{", r"\rho", "}", scale=0.75, cmap=C),
            M("f", "(", r"\rho", r")=\frac{2}{\pi^2}\int_0^\infty", "F", "(", r"\tau", r")\,", r"\tau",
              r"\sinh(\pi", r"\tau", r")\,K_{\ii", r"\tau", r"}(", r"\rho", r")\,\dd", r"\tau", scale=0.75, cmap=C),
        ).arrange(DOWN, buff=0.45).move_to(RIGHT * RX + UP * 0.6)
        kbox = result_box(pair, label=r"Kontorovich--Lebedev transform", buff=0.3)
        self.play(*activate(4), Write(pair), run_time=1.8)
        self.play(Create(kbox[0]), FadeIn(kbox[1]), run_time=0.8)
        norm = Tex(r"The odd-looking weight $\frac{2}{\pi^2}\tau\sinh(\pi\tau)$ is just the jump of $I_\nu$ "
                   r"across the cut.", color=MUTED).scale(0.55).next_to(kbox, DOWN, buff=0.4)
        self.play(FadeIn(norm), *[steps[j].animate.set_color(FG) for j in range(5)], run_time=0.8)
        self.next_slide(notes="Not looked up: derived. And the operator becomes multiplication by tau squared, as it must.")

        # ------------------------------------------------------------------
        # 7. The order has become the spectral variable
        # ------------------------------------------------------------------
        clear(self, tag)
        lax = Axes(x_range=[-3, 1.4, 1], y_range=[-2.0, 2.0, 1], x_length=11.0, y_length=3.6, tips=False,
                   x_axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": True, "tick_size": 0.05},
                   y_axis_config={"stroke_width": 0, "include_ticks": False}).shift(DOWN * 0.3)
        lab_x = VGroup(*[MathTex(t_, color=MUTED).scale(0.5).move_to(lax.c2p(v, -2.25))
                         for v, t_ in [(-3, "0.001"), (-2, "0.01"), (-1, "0.1"), (0, "1"), (1, "10")]])
        rho_ax = MathTex(r"\rho\ \text{(log scale)}", color=X_COL).scale(0.6).next_to(lab_x, RIGHT, buff=0.4)
        tau = ValueTracker(1.0)
        lg = np.linspace(-3, 1.4, 600)

        def k_curve():
            tv = tau.get_value()
            vals = K_itau(tv, 10.0 ** lg) * np.exp(np.pi * tv / 2)
            pts = [lax.c2p(a_, b_) for a_, b_ in zip(lg, np.clip(vals, -2.2, 2.2))]
            return VMobject(stroke_color=K_COL, stroke_width=4).set_points_smoothly(pts)

        kc = always_redraw(k_curve)
        t_read = VGroup(MathTex(r"\tau =", color=FG), DecimalNumber(1.0, num_decimal_places=2, color=K_COL))
        t_read.arrange(RIGHT, buff=0.15).scale(0.75).to_corner(UR, buff=0.5).shift(DOWN * 0.4)
        t_read[1].add_updater(lambda m: m.set_value(tau.get_value()))
        head = MathTex(r"e^{\pi\tau/2}\,K_{i\tau}(\rho)", color=K_COL).scale(0.8).to_edge(UP, buff=0.85)
        near = Tex(r"near $0$: like $\cos(\tau\ln\rho)$,\\the Mellin wave $\rho^{\pm i\tau}$", color=MUTED).scale(0.55)
        near.move_to(lax.c2p(-2.0, 1.75))
        far = Tex(r"beyond $\rho \approx \tau$: dies like $e^{-\rho}$,\\the absorption", color=MUTED).scale(0.55)
        far.move_to(lax.c2p(0.95, 1.75))
        self.play(Create(lax), FadeIn(lab_x), FadeIn(rho_ax), FadeIn(head), FadeIn(t_read), run_time=1.0)
        self.add(kc)
        cap3 = caption(r"The \emph{order} of the Bessel function is now the spectral variable.")
        self.play(FadeIn(cap3, shift=0.2 * UP), run_time=0.6)
        self.play(tau.animate.set_value(5.0), run_time=4.0, rate_func=smooth)
        self.play(FadeIn(near), FadeIn(far), run_time=0.8)
        self.next_slide(notes="Near zero the absorption is negligible and the kernel is Mellin's. Far away it dies like e to the minus rho.")

        # ------------------------------------------------------------------
        # 8. Mellin's s-plane rotates into the tau-plane
        # ------------------------------------------------------------------
        clear(self, tag)
        U_ = 0.3
        o = DOWN * 0.3
        axes2 = VGroup(
            Line(o + LEFT * 6.5, o + RIGHT * 6.5, color=MUTED, stroke_width=2),
            Line(o + DOWN * 2.8, o + UP * 2.8, color=MUTED, stroke_width=2),
        )
        poles = VGroup(*[pole_mark(o + RIGHT * 3 * m * U_, size=0.11) for m in (-3, -2, -1, 1, 2, 3)])
        poles.add(pole_mark(o, size=0.11, color=MUTED))
        inv = Arrow(o + RIGHT * 1.5 * U_ + DOWN * 2.7, o + RIGHT * 1.5 * U_ + UP * 2.7, buff=0, color=CPLX,
                    stroke_width=4, tip_length=0.2)
        mell = VGroup(axes2, poles, inv)
        lab_s = MathTex(r"s\text{-plane (Mellin): }\ \frac{\sin s(\alpha-\theta)}{\sin s\alpha}", color=FG)
        lab_s.scale(0.6).to_corner(UR, buff=0.5).shift(DOWN * 0.4)
        self.play(Create(axes2), FadeIn(poles), GrowArrow(inv), FadeIn(lab_s), run_time=1.2)
        cap4 = caption(r"Section 6: poles $m\pi/\alpha$ on the real axis, inversion up a vertical line.")
        self.play(FadeIn(cap4, shift=0.2 * UP))
        self.next_slide(notes="Recall the Mellin picture.")
        lab_t = MathTex(r"\tau\text{-plane (K--L): }\ \frac{\sinh \tau(\alpha-\theta)}{\sinh \tau\alpha}", color=FG)
        lab_t.scale(0.6).move_to(lab_s, aligned_edge=RIGHT)
        cap5 = caption(r"Put $s = i\tau$: the same picture, turned a quarter. Same corner exponents.")
        self.play(Rotate(VGroup(poles, inv), angle=-PI / 2, about_point=o), ReplacementTransform(lab_s, lab_t),
                  FadeOut(cap4, shift=0.2 * UP), FadeIn(cap5, shift=0.2 * UP), run_time=2.2)
        inv2 = Arrow(o, o + RIGHT * 6.0, buff=0, color=CPLX, stroke_width=4, tip_length=0.2)
        self.play(ReplacementTransform(inv, inv2), run_time=0.8)
        same = Tex(r"near the vertex, where $\mu r \ll 1$,\\absorption stops mattering", color=MUTED).scale(0.55)
        same.next_to(lab_t, DOWN, buff=0.4).align_to(lab_t, RIGHT)
        self.play(FadeIn(same), run_time=0.6)
        self.next_slide(notes="The angular factor becomes hyperbolic, the inversion runs along the real tau axis, and the poles sit at i m pi over alpha.")

        # ------------------------------------------------------------------
        # 9. Summary
        # ------------------------------------------------------------------
        clear(self, tag)
        lines = VGroup(
            Tex(r"Not looked up: built from formula (42) for the operator this geometry creates"),
            Tex(r"No eigenvalues ($pW=-1$): a pure cut, and its jump \emph{is} the transform"),
            Tex(r"The same recipe works for any operator in Sturm--Liouville form"),
        ).scale(0.72).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.15 * RIGHT), run_time=0.7)
        sbox = result_box(lines, color=K_COL, buff=0.4)
        self.play(Create(sbox[0]), run_time=0.8)
        teaser = Tex(r"Last: a practical problem. The capacitance of a charged disk.", color=MUTED).scale(0.6)
        teaser.next_to(sbox, DOWN, buff=0.5)
        self.play(FadeIn(teaser, shift=0.1 * UP))
        self.next_slide(notes="Next: Mehler-Fock and the charged disk.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
