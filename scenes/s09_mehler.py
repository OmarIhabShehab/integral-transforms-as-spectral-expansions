"""Scene 9: application, the Mehler-Fock transform and the charged disk.

Storyboard (each bullet is one click):
  0. Title card.
  1. Problem E: a disk at potential V0. Mixed conditions on the plane z = 0.
  2. The strip eta > 0, -pi < theta < pi, with its four edges named.
  3. The conformal map z + i rho = i a coth(w/2) bends the strip grid into
     toroidal coordinates: the disk becomes the two edges.
  4. Laplace's equation separates: v_thth = (M - 1/4) v.
  5. The recipe, row by row, ends in the boxed Mehler-Fock pair.
  6. V_thth = tau^2 V, Result (56), then the potential and the field (loop).
  7. Zoom out: far away the disk is a point charge, so C = 8 eps0 a.
  8. Lower half = a contact spot on a conductor: R = 1/(4 sigma a).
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
    live_in,
    live,
    ACCENT,
    BG,
    CPLX,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    PANEL,
    T_COL,
    X_COL,
    M,
    backdrop,
    caption,
    clear,
    flow_tips,
    heat_rgba,
    result_box,
    section_tag,
    title_card,
)

C = {r"\tau": K_COL, r"\lambda": K_COL, r"\varphi": X_COL, r"\psi": ACCENT, "F": K_COL, "f": X_COL, "G": HOT,
     r"\eta": X_COL, r"\theta": ACCENT, "V_0": HOT}

PX_W, PX_H = int(480 * RES), int(270 * RES)


def disk_u(rho, z, a=1.0):
    """Potential of a disk of radius a at V0 = 1 (classical closed form)."""
    s = np.sqrt((rho + a) ** 2 + z**2) + np.sqrt((rho - a) ** 2 + z**2)
    return (2 / np.pi) * np.arcsin(np.clip(2 * a / np.maximum(s, 1e-12), 0, 1))


def toroidal(eta, th, a=1.0):
    D = np.cosh(eta) - np.cos(th)
    return a * np.sinh(eta) / D, a * np.sin(th) / D  # rho, z


class MehlerScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 9, "The charged disk", "the Mehler--Fock transform, and a capacitance")
        self.next_slide(notes="Section 9: one of the most practical problems in the report.")
        tag = section_tag(9, "Mehler--Fock")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Problem E
        # ------------------------------------------------------------------
        O = DOWN * 0.3
        A = 1.4  # display units per a
        plane_l = Line(O + LEFT * 7.2, O + LEFT * A, color=X_COL, stroke_width=3)
        plane_r = Line(O + RIGHT * A, O + RIGHT * 7.2, color=X_COL, stroke_width=3)
        disk = Line(O + LEFT * A, O + RIGHT * A, color=HOT, stroke_width=9)
        z_ax = DashedLine(O + DOWN * 3.3, O + UP * 3.3, color=DIM, stroke_width=2, dash_length=0.08)
        disk_l = MathTex(r"u = V_0", color=HOT).scale(0.7).next_to(disk, UP, buff=0.2)
        a_br = BraceBetweenPoints(O, O + RIGHT * A, DOWN, color=MUTED, buff=0.12)
        a_l = MathTex("a", color=MUTED).scale(0.6).next_to(a_br, DOWN, buff=0.08)
        inf_l = MathTex(r"u \to 0 \text{ far away}", color=MUTED).scale(0.6).to_corner(UR, buff=0.6).shift(DOWN * 0.5)
        lap = MathTex(r"\nabla^2 u = 0", color=FG).scale(0.8).next_to(inf_l, DOWN, buff=0.3).align_to(inf_l, RIGHT)
        self.play(Create(disk), FadeIn(disk_l), GrowFromCenter(a_br), FadeIn(a_l), Create(z_ax), run_time=1.0)
        self.play(FadeIn(lap), FadeIn(inf_l), run_time=0.6)
        cap1 = caption(r"A conducting disk at potential $V_0$. How much charge does it hold?")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="Problem E: a thin conducting disk held at V0. It gives the capacitance of a disk, and the resistance of a contact.")

        out_l = MathTex(r"\partial_z u = 0", color=X_COL).scale(0.65).next_to(plane_r, UP, buff=0.15).shift(LEFT * 1.2)
        out_l2 = out_l.copy().next_to(plane_l, UP, buff=0.15).shift(RIGHT * 1.2)
        cap2 = caption(r"Two conditions on one plane: Hankel gets coupled integral equations.")
        self.play(Create(plane_l), Create(plane_r), FadeIn(out_l), FadeIn(out_l2),
                  FadeOut(cap1, shift=0.2 * UP), FadeIn(cap2, shift=0.2 * UP), run_time=1.0)
        self.next_slide(notes="By symmetry the plane outside the disk has zero normal derivative. Mixed conditions on one line: the earlier transforms struggle. We need coordinates in which the disk is a coordinate surface.")

        # ------------------------------------------------------------------
        # 2. The strip
        # ------------------------------------------------------------------
        clear(self, tag)
        SO = LEFT * 6.3 + DOWN * 0.3  # strip origin (eta = 0, theta = 0)
        SX, SY = 1.2, 0.78             # display units per unit of eta, theta
        ETA_MAX = 4.0

        def sp(eta, th):
            return SO + RIGHT * SX * eta + UP * SY * th

        strip_bg = Polygon(sp(0, -PI), sp(ETA_MAX, -PI), sp(ETA_MAX, PI), sp(0, PI), stroke_width=0,
                           fill_color=PANEL, fill_opacity=0.9)
        top = Line(sp(0, PI), sp(ETA_MAX, PI), color=HOT, stroke_width=6)
        bot = Line(sp(0, -PI), sp(ETA_MAX, -PI), color=HOT, stroke_width=6)
        ETAS = [0.6, 0.9, 1.3, 1.9, 2.8]
        THS = [k * PI / 6 for k in range(-5, 6)]
        n_s = 160

        def eta_curve_pts(eta, phys):
            th = np.linspace(-PI, PI, n_s)
            if not phys:
                return [sp(eta, t) for t in th]
            r, z = toroidal(eta, th)
            return [PO + RIGHT * PA * ri + UP * PA * zi for ri, zi in zip(r, z)]

        def th_curve_pts(th, phys, e0=0.6):
            et = np.concatenate([np.linspace(e0, 2.0, n_s // 2), np.linspace(2.0, 9.0, n_s // 2)[1:]])
            if not phys:
                return [sp(min(e, ETA_MAX), th) for e in et]
            r, z = toroidal(et, th)
            return [PO + RIGHT * PA * ri + UP * PA * zi for ri, zi in zip(r, z)]

        PO = RIGHT * 0.2 + DOWN * 0.3  # physical-plane origin
        PA = 1.5

        def vm(pts, color, sw=2.5):
            return VMobject(stroke_color=color, stroke_width=sw).set_points_smoothly(pts)

        eta_s = VGroup(*[vm(eta_curve_pts(e, False), X_COL) for e in ETAS])
        th_s = VGroup(*[vm(th_curve_pts(t, False), ACCENT if t != 0 else X_COL,
                           sw=2.5 if t != 0 else 3.5) for t in THS])
        eta_ax = Arrow(sp(0, 0) + LEFT * 0.1, sp(ETA_MAX, 0) + RIGHT * 0.4, buff=0, color=MUTED, stroke_width=2,
                       tip_length=0.15)
        eta_axl = MathTex(r"\eta", color=X_COL).scale(0.7).next_to(eta_ax, RIGHT, buff=0.1)
        th_tl = MathTex(r"\theta = \pi", color=HOT).scale(0.55).next_to(top, UP, buff=0.12)
        th_bl = MathTex(r"\theta = -\pi", color=HOT).scale(0.55).next_to(bot, DOWN, buff=0.12)
        w_l = MathTex(r"w = \eta + \ii\theta", color=FG).scale(0.7).next_to(strip_bg, UP, buff=0.55)
        self.play(FadeIn(strip_bg), Create(top), Create(bot), GrowArrow(eta_ax), FadeIn(eta_axl), FadeIn(w_l),
                  FadeIn(th_tl), FadeIn(th_bl), run_time=1.0)
        self.play(LaggedStart(*[Create(c) for c in eta_s], lag_ratio=0.15),
                  LaggedStart(*[Create(c) for c in th_s], lag_ratio=0.08), run_time=1.6)
        map_eq = M(r"z + \ii\rho = \ii a\coth\frac{w}{2}", scale=0.8).to_corner(UR, buff=0.5).shift(DOWN * 0.4)
        map_n = Tex(r"a conformal map:\\it keeps right angles", color=MUTED).scale(0.55).next_to(map_eq, DOWN, buff=0.25)
        cap3 = caption(r"Start from a plain strip, with a grid of straight lines.")
        self.play(Write(map_eq), FadeIn(map_n), FadeIn(cap3, shift=0.2 * UP), run_time=1.0)
        self.next_slide(notes="Complex analysis provides the coordinates. A conformal map from a strip.")

        # ------------------------------------------------------------------
        # 3. Bend it
        # ------------------------------------------------------------------
        eta_p = VGroup(*[vm(eta_curve_pts(e, True), X_COL) for e in ETAS])
        th_p = VGroup(*[vm(th_curve_pts(t, True), ACCENT if t != 0 else X_COL,
                           sw=2.5 if t != 0 else 3.5) for t in THS])
        disk_p = Line(PO, PO + RIGHT * PA, color=HOT, stroke_width=8)
        rho_ax = Arrow(PO + LEFT * 0.1, PO + RIGHT * 5.6, buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        z_axp = Arrow(PO + DOWN * 3.0, PO + UP * 3.0, buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        rho_l = MathTex(r"\rho", color=FG).scale(0.65).next_to(rho_ax, DOWN, buff=0.1).align_to(rho_ax, RIGHT)
        z_l = MathTex("z", color=FG).scale(0.65).next_to(z_axp, LEFT, buff=0.1).align_to(z_axp, UP)
        self.play(FadeOut(cap3, shift=0.2 * UP), FadeOut(map_n), map_eq.animate.scale(0.8).to_corner(UR, buff=0.4),
                  Create(rho_ax), Create(z_axp), FadeIn(rho_l), FadeIn(z_l), run_time=0.8)
        self.play(TransformFromCopy(eta_s, eta_p), TransformFromCopy(th_s, th_p),
                  TransformFromCopy(top, disk_p), TransformFromCopy(bot, disk_p.copy()), run_time=3.0,
                  rate_func=smooth)
        rim = Dot(PO + RIGHT * PA, color=K_COL, radius=0.07)
        labs = VGroup(
            Tex(r"$\theta=\pm\pi$: the disk", color=HOT),
            Tex(r"$\eta\to\infty$: the rim", color=K_COL),
            Tex(r"$\theta=0$: the plane outside", color=X_COL),
            Tex(r"$\eta=$ const: circles round the rim", color=X_COL),
            Tex(r"$\theta=$ const: arcs through the rim", color=ACCENT),
        ).scale(0.6).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_edge(LEFT, buff=0.6).shift(UP * 0.3)
        cap4 = caption(r"The disk becomes the strip's two edges: a coordinate surface.")
        strip_all = VGroup(strip_bg, top, bot, eta_s, th_s, eta_ax, eta_axl, th_tl, th_bl, w_l)
        self.play(FadeIn(rim), FadeOut(strip_all, shift=0.3 * LEFT), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(l_) for l_ in labs], lag_ratio=0.25), FadeIn(cap4, shift=0.2 * UP),
                  run_time=1.4)
        self.next_slide(notes="Toroidal coordinates. Curves of constant eta are circles round the rim; constant theta are arcs through the rim. The disk is theta equals plus or minus pi.")

        # ------------------------------------------------------------------
        # 4. Laplace separates
        # ------------------------------------------------------------------
        clear(self, tag)
        sep = VGroup(
            M(r"u = \sqrt{\cosh", r"\eta", r"-\cos", r"\theta", r"}\;v:\qquad \frac{1}{\sinh", r"\eta",
              r"}\,\partial_{", r"\eta", r"}\big(\sinh", r"\eta", r"\,v_{", r"\eta", r"}\big) + v_{", r"\theta",
              r"\theta", r"} + \tfrac14 v = 0", scale=0.75, cmap=C),
            M(r"x = \cosh", r"\eta", r":\qquad v_{", r"\theta", r"\theta", r"} = \big(M - \tfrac14\big)v,\qquad",
              r"M = -\frac{\dd}{\dd x}\Big[(x^2-1)\frac{\dd}{\dd x}\Big]", scale=0.75, cmap=C),
        ).arrange(DOWN, buff=0.55).shift(UP * 0.8)
        self.play(Write(sep[0]), run_time=1.6)
        self.play(Write(sep[1]), run_time=1.6)
        same = Tex(r"Same structure as every earlier problem: one operator in one variable.", color=MUTED).scale(0.6)
        same.next_to(sep, DOWN, buff=0.6)
        self.play(FadeIn(same), run_time=0.6)
        self.next_slide(notes="Laplace's equation, with the square-root substitution, separates. M is Legendre's operator.")

        # ------------------------------------------------------------------
        # 5. The recipe, row by row
        # ------------------------------------------------------------------
        self.play(FadeOut(same), sep.animate.scale(0.72).arrange(DOWN, buff=0.3).to_edge(UP, buff=0.7), run_time=0.8)
        rows = [
            (r"1. operator", M(r"M\ \text{above}:\quad p = x^2-1,\ \ q = 0,\ \ w = 1", scale=0.65)),
            (r"2. $\varphi$, $\psi$",
             M(r"\varphi", r"=P_\nu(x),\ ", r"\psi", r"=Q_\nu(x),\quad \nu=-\tfrac12+\sqrt{\tfrac14-", r"\lambda",
               r"}", scale=0.65, cmap=C)),
            (r"3. Wronskian",
             M(r"pW=-1:\ \text{no eigenvalues, a cut along } ", r"\lambda", r"\ge \tfrac14", scale=0.65, cmap=C)),
            (r"4. the jump",
             M("G", r"(", r"\lambda", r"+\ii0)-", "G", r"(", r"\lambda", r"-\ii0)=\ii\pi\tanh(\pi", r"\tau",
               r")\,P_{-\frac12+\ii", r"\tau", r"}(x)\,P_{-\frac12+\ii", r"\tau", r"}(\xi)", scale=0.65, cmap=C)),
        ]
        tbl = VGroup()
        for name, f_ in rows:
            n_ = Tex(name, color=MUTED).scale(0.6)
            tbl.add(VGroup(n_, f_))
        for r_ in tbl:
            r_[1].next_to(r_[0], RIGHT, buff=0.5)
        tbl.arrange(DOWN, aligned_edge=LEFT, buff=0.28).next_to(sep, DOWN, buff=0.4)
        for r_ in tbl:
            self.play(FadeIn(r_[0]), Write(r_[1]), run_time=0.9)
        pair = VGroup(
            M("F", "(", r"\tau", r")=\int_1^\infty", "f", r"(x)\,P_{-\frac12+\ii", r"\tau", r"}(x)\,\dd x", scale=0.7,
              cmap=C),
            M("f", r"(x)=\int_0^\infty", "F", "(", r"\tau", r")\,", r"\tau", r"\tanh(\pi", r"\tau",
              r")\,P_{-\frac12+\ii", r"\tau", r"}(x)\,\dd", r"\tau", scale=0.7, cmap=C),
        ).arrange(RIGHT, buff=0.8).next_to(tbl, DOWN, buff=0.7)
        mbox = result_box(pair, label=r"5. Mehler--Fock transform", buff=0.25)
        mbox[1].shift(UP * 0.05)
        self.play(Write(pair), run_time=1.5)
        self.play(Create(mbox[0]), FadeIn(mbox[1]), run_time=0.7)
        self.next_slide(notes="The degree of the Legendre function is now the spectral variable, like the Bessel order for K-L. The same five steps. The weight tau tanh(pi tau) is the jump of Q across the cut.")

        # ------------------------------------------------------------------
        # 6. Solve, and show the potential
        # ------------------------------------------------------------------
        clear(self, tag)
        solve = M(r"V_{", r"\theta", r"\theta", r"} = ", r"\tau", r"^2 V \ \Rightarrow\ V \propto \cosh(", r"\tau",
                  r"\theta", r")", scale=0.75, cmap=C).to_edge(UP, buff=0.8)
        res = M(r"u = ", "V_0", r"\sqrt{2(\cosh", r"\eta", r"-\cos", r"\theta", r")}\int_0^\infty \frac{\cosh(",
                r"\tau", r"\theta", r")}{\cosh^2(\pi", r"\tau", r")}\,P_{-\frac12+\ii", r"\tau", r"}(\cosh", r"\eta",
                r")\,\dd", r"\tau", scale=0.75, cmap=C)
        res.next_to(solve, DOWN, buff=0.5)
        self.play(Write(solve), run_time=1.2)
        self.play(Write(res), run_time=1.8)
        rbox = result_box(res, color=HOT, buff=0.22)
        self.play(Create(rbox[0]), run_time=0.6)
        self.next_slide(notes="For each tau a constant-coefficient ODE. Matching on the disk gives Result 9.2.")

        S = ValueTracker(A)  # display units per a
        xs = np.linspace(-config.frame_width / 2, config.frame_width / 2, PX_W)
        ys = np.linspace(config.frame_height / 2, -config.frame_height / 2, PX_H) - O[1]
        XX, YY = np.meshgrid(xs, ys)

        def u_px():
            s = S.get_value()
            u = disk_u(np.abs(XX) / s, YY / s)
            return heat_rgba(u ** 0.8, alpha=0.85)

        img = ImageMobject(u_px())
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.height = config.frame_height
        live(img, lambda: u_px())

        U_LEVELS = [0.85, 0.7, 0.55, 0.42, 0.3, 0.2, 0.12, 0.07, 0.04, 0.022, 0.012]

        def equip():
            s = S.get_value()
            g = VGroup()
            for lv in U_LEVELS:
                ch = 1 / np.sin(PI * lv / 2)
                ax_, bz = s * ch, s * np.sqrt(ch**2 - 1)
                if bz > 6 or bz < 0.04:
                    continue
                g.add(Ellipse(width=2 * ax_, height=2 * bz, stroke_color=FG, stroke_width=1.6,
                              stroke_opacity=0.55).move_to(O))
            return g

        eq_lines = always_redraw(equip)
        NUS = [0.12, 0.32, 0.55, 0.8, 1.05, 1.3]
        mus = np.linspace(0, 3.2, 120)

        def field_lines(lower_only=False):
            g = VGroup()
            for nu in NUS:
                if lower_only and nu < 0.2:
                    continue
                for sx in (1, -1):
                    for sz in ((-1,) if lower_only else (1, -1)):
                        x = sx * np.cosh(mus) * np.cos(nu)
                        z = sz * np.sinh(mus) * np.sin(nu)
                        g.add(VMobject(stroke_color=HOT, stroke_width=2.2, stroke_opacity=0.9).set_points_smoothly(
                            [O + A * (RIGHT * xi + UP * zi) for xi, zi in zip(x, z)]))
            return g

        fl = field_lines()
        phase = ValueTracker(0.0)
        N_T = 3
        tips = always_redraw(lambda: VGroup(*[flow_tips(c, phase.get_value(), n=N_T, color=HOT, size=0.09)
                                              for c in fl]))
        disk2 = Line(O + LEFT * A, O + RIGHT * A, color=FG, stroke_width=8)
        disk2.add_updater(lambda m: m.put_start_and_end_on(O + LEFT * S.get_value(), O + RIGHT * S.get_value()))
        self.play(FadeOut(solve), Group(res, rbox).animate.scale(0.7).to_corner(UR, buff=0.3), run_time=0.8)
        res_bd = backdrop(VGroup(res, rbox), opacity=0.9, buff=0.08, stroke=False)
        self.add(img, res_bd)
        self.bring_to_back(img)
        self.play(FadeIn(img), Create(disk2), run_time=1.2)
        self.add(eq_lines)
        self.play(live_in(FadeIn, eq_lines), Create(fl, lag_ratio=0.05), run_time=1.5)
        self.add(tips)
        cap6 = backdrop(caption(r"Equipotentials (white) and field lines: strongest at the sharp rim."), opacity=0.85)
        cap6.to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap6), run_time=0.6)
        self.next_slide(loop=True, notes="Result 9.2 agrees with the classical closed form to about 1e-16.")
        self.play(phase.animate.set_value(1 / N_T), run_time=2.0, rate_func=linear)
        self.next_slide(notes="Now zoom out.")

        # ------------------------------------------------------------------
        # 7. Zoom out: a point charge
        # ------------------------------------------------------------------
        tips.clear_updaters()
        self.play(FadeOut(fl), FadeOut(tips), FadeOut(cap6), FadeOut(res_bd), run_time=0.6)
        probe_d = 3.0  # display distance of the probe
        probe = Dot(O + probe_d * np.array([np.cos(0.6), np.sin(0.6), 0]), color=K_COL, radius=0.07)
        rline = DashedLine(O, probe.get_center(), color=K_COL, stroke_width=2, dash_length=0.08)
        R_l = MathTex("R", color=K_COL).scale(0.6).next_to(rline.get_center(), UP + LEFT * 0.4, buff=0.1)

        def uR():
            s = S.get_value()
            R = probe_d / s
            return float(disk_u(R * np.cos(0.6), R * np.sin(0.6)) * R)

        read = VGroup(MathTex(r"\frac{uR}{aV_0} =", color=FG).scale(0.7),
                      DecimalNumber(uR(), num_decimal_places=4, color=K_COL).scale(0.7))
        read.arrange(RIGHT, buff=0.15)
        read[1].add_updater(lambda m: m.set_value(uR()))
        targ = MathTex(r"\to \frac{2}{\pi} = 0.6366", color=MUTED).scale(0.7).next_to(read, DOWN, buff=0.25,
                                                                                    aligned_edge=LEFT)
        rd = backdrop(VGroup(read, targ), opacity=0.9).to_corner(UR, buff=0.4)
        self.play(FadeIn(probe), Create(rline), FadeIn(R_l), FadeIn(rd), run_time=0.8)
        self.play(S.animate.set_value(0.05), run_time=5.0, rate_func=lambda t: smooth(t))
        cap7 = backdrop(caption(r"Far away the disk looks like a point charge $Q/(4\pi\varepsilon_0 R)$."), opacity=0.85)
        cap7.to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap7), run_time=0.6)
        self.next_slide(notes="u is approximately 2 a V0 over pi R. Match to a point charge.")
        cbox_c = MathTex(r"C = \frac{Q}{V_0} = 8\,\varepsilon_0\, a", color=FG).scale(0.95)
        cb = result_box(cbox_c, color=K_COL, buff=0.3)
        cbg = backdrop(VGroup(cbox_c, cb), opacity=0.92, buff=0.15, stroke=False).move_to(O + DOWN * 1.6)
        nums = Tex(r"$a = 5$ cm: $C \approx 3.5$ pF, about $2/\pi \approx 64\%$ of a sphere of the same radius",
                   color=MUTED).scale(0.55)
        nb = backdrop(nums, opacity=0.9).to_edge(DOWN, buff=0.25)
        cbg.next_to(nb, UP, buff=0.3)
        self.play(FadeIn(cbg, scale=0.9), run_time=0.8)
        self.play(FadeOut(cap7), FadeIn(nb), run_time=0.6)
        self.next_slide(notes="Q equals 8 epsilon0 a V0. For a 5 cm disk, 3.5 picofarad.")

        # ------------------------------------------------------------------
        # 8. Contact resistance
        # ------------------------------------------------------------------
        self.play(FadeOut(Group(probe, rline, R_l, rd, cbg, nb)), run_time=0.6)
        self.play(S.animate.set_value(A), run_time=2.0)
        upper = Rectangle(width=config.frame_width, height=config.frame_height / 2 - O[1], stroke_width=0,
                          fill_color=BG, fill_opacity=0.82)
        upper.move_to(O, aligned_edge=DOWN).set_x(0)
        electrode = Rectangle(width=2 * A, height=0.55, stroke_color=MUTED, stroke_width=2, fill_color=DIM,
                              fill_opacity=1).next_to(O, UP, buff=0.02)
        el_l = Tex(r"electrode at $V_0$", color=FG).scale(0.55).next_to(electrode, UP, buff=0.12)
        ins_l = Tex(r"insulating surface: $\partial_z u = 0$", color=X_COL).scale(0.55)
        ins_l.move_to(O + RIGHT * 4.3 + UP * 0.3)
        cond_l = Tex(r"conductor, conductivity $\sigma$", color=HOT).scale(0.6).move_to(O + LEFT * 4.6 + DOWN * 2.6)
        cond_l.add_background_rectangle(color=BG, opacity=0.75, buff=0.08)
        surf = Line(O + LEFT * 7.2, O + RIGHT * 7.2, color=X_COL, stroke_width=3)
        self.play(FadeIn(upper), Create(surf), FadeIn(electrode), FadeIn(el_l), run_time=1.0)
        fl2 = field_lines(lower_only=True)
        fl2.set_stroke(opacity=0.75)
        tips2 = always_redraw(lambda: VGroup(*[flow_tips(c, phase.get_value(), n=N_T, color=HOT, size=0.09)
                                               for c in fl2]))
        self.play(Create(fl2, lag_ratio=0.05), FadeIn(ins_l), FadeIn(cond_l), run_time=1.2)
        phase.set_value(0)
        self.add(tips2)
        self.bring_to_front(electrode, el_l, tag)
        cap8 = backdrop(caption(r"The lower half is a contact spot on a conductor. It carries half the current."),
                        opacity=0.85).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap8), run_time=0.6)
        rres = MathTex(r"R_{\text{spread}} = \frac{1}{4\sigma a}", color=FG).scale(0.85)
        rb = result_box(rres, color=HOT, buff=0.25)
        rbg = backdrop(VGroup(rres, rb), opacity=0.92, buff=0.12, stroke=False).to_corner(UL, buff=0.4).shift(DOWN * 0.5)
        self.play(FadeIn(rbg, scale=0.9), run_time=0.8)
        self.next_slide(loop=True, notes="Why clean metal contacts still have resistance: copper, a 20 micron spot, about 0.21 milliohm per side.")
        self.play(phase.animate.set_value(1 / N_T), run_time=2.0, rate_func=linear)
        self.next_slide(notes="Summary.")

        # ------------------------------------------------------------------
        # 9. Summary
        # ------------------------------------------------------------------
        tips2.clear_updaters()
        img.clear_updaters()
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not tag])), run_time=0.8)
        lines = VGroup(
            Tex(r"A conformal map made the disk a coordinate surface"),
            Tex(r"The recipe gave the Mehler--Fock transform, weight $\tau\tanh(\pi\tau)$ included"),
            Tex(r"$C = 8\varepsilon_0 a$ and $R = 1/(4\sigma a)$ from a one-line far-field limit"),
        ).scale(0.68).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(ORIGIN)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.15 * RIGHT), run_time=0.7)
        sbox = result_box(lines, color=K_COL, buff=0.45)
        self.play(Create(sbox[0]), run_time=0.8)
        self.next_slide(notes="Wrap up.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
