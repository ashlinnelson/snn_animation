"""
Clopath & Gerstner (2010) Voltage-Based STDP Model — Manim Animation
=====================================================================
Run with:
    manim -pql clopath_stdp_animation.py ClopathSTDP       # low quality preview
    manim -pqh clopath_stdp_animation.py ClopathSTDP       # high quality
    manim -pqh clopath_stdp_animation.py --save_sections \ # individual scenes
           clopath_stdp_animation.py ClopathSTDP

Requires: pip install manim
"""

import numpy as np
from manim import (
    Scene, VGroup, AnimationGroup,
    Create, Write, FadeIn, FadeOut, Transform, ReplacementTransform,
    GrowFromCenter, DrawBorderThenFill,
    Axes, NumberLine, Arrow, Line, DashedLine, Dot, Rectangle,
    Text, Tex, MathTex, Title,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, DL, UR, UL,
    WHITE, BLACK, YELLOW, GREEN, BLUE, RED, PURPLE, ORANGE, GRAY,
    BLUE_A, BLUE_D, GREEN_A, GREEN_D, RED_A, RED_D, YELLOW_A,
    ManimColor, color_gradient,
    ValueTracker, always_redraw,
    rate_functions, linear,
    SurroundingRectangle, Brace, BraceLabel,
    Arrow, CurvedArrow,
    PI, TAU,
    config,
    Polygon, Circle,
    DecimalNumber,
    BulletedList,
)
from manim import MovingCameraScene
import manim as mn

# ── colour palette ────────────────────────────────────────────────────────────
COL_PRE   = GREEN        # presynaptic spike / trace x
COL_POST  = WHITE        # raw postsynaptic voltage u
COL_UMINUS= mn.PINK      # slow-filtered voltage u⁻
COL_UPLUS = mn.LOGO_BLUE  # fast-filtered voltage u⁺
COL_LTD   = RED
COL_LTP   = BLUE
COL_THETA_MINUS = YELLOW
COL_THETA_PLUS  = ORANGE
COL_WEIGHT = mn.GOLD

# ── biophysical helpers ───────────────────────────────────────────────────────
def spike_waveform(t, t_spike, amp=1.0, width=2.0):
    """Simple spike shape: sharp rise, exponential decay."""
    dt = t - t_spike
    if dt < 0:
        return 0.0
    elif dt < 0.5:
        return amp * (dt / 0.5)
    else:
        return amp * np.exp(-(dt - 0.5) / width)

def low_pass(t_arr, spike_times, tau):
    """Causal exponential low-pass filter of spike train."""
    out = np.zeros_like(t_arr)
    for t_sp in spike_times:
        for i, t in enumerate(t_arr):
            if t >= t_sp:
                out[i] += np.exp(-(t - t_sp) / tau)
    return out

def voltage_trace(t_arr, spike_times, v_rest=-70.6, v_peak=20.0,
                  tau_fall=10.0, tau_adp=5.0, amp_bkp=1.0):
    """
    Simplified postsynaptic voltage: resting + backpropagating spikes
    with a slow after-depolarisation.
    amp_bkp < 1 simulates attenuated backpropagation in distal dendrites.
    """
    v = np.full_like(t_arr, v_rest)
    for t_sp in spike_times:
        for i, t in enumerate(t_arr):
            dt = t - t_sp
            if dt < 0:
                continue
            elif dt < 0.3:
                v[i] += (v_peak - v_rest) * amp_bkp * (dt / 0.3)
            else:
                v[i] += (v_peak - v_rest) * amp_bkp * np.exp(-(dt - 0.3) / tau_fall)
    return v


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 1 — Title & motivation
# ══════════════════════════════════════════════════════════════════════════════
class Scene01_Title(Scene):
    def construct(self):
        title = Text("Voltage & Spike Timing Interact in STDP",
                     font_size=38, color=WHITE)
        subtitle = Text("Clopath & Gerstner (2010)  ·  A Unified Phenomenological Model",
                        font_size=22, color=GRAY)
        subtitle.next_to(title, DOWN, buff=0.4)

        brain = Text("🧠", font_size=72)
        brain.next_to(title, UP, buff=0.5)

        self.play(FadeIn(brain), Write(title), run_time=2)
        self.play(FadeIn(subtitle))
        self.wait(1.5)

        # Problem statement
        problems = BulletedList(
            "Pair-based STDP ignores frequency dependence",
            "Cannot explain triplet / quadruplet protocols",
            "No role for dendritic location or voltage",
            "Cannot handle voltage-clamp plasticity",
            font_size=24,
        )
        problems.shift(DOWN * 0.8)
        prob_title = Text("Limitations of classical STDP models:",
                          font_size=26, color=YELLOW)
        prob_title.next_to(problems, UP, buff=0.3)

        self.play(FadeOut(brain), title.animate.scale(0.7).to_edge(UP))
        self.play(FadeOut(subtitle))
        self.play(Write(prob_title), run_time=1)
        self.play(FadeIn(problems), run_time=2)
        self.wait(2)

        solution = Text("Solution: correlate presynaptic spikes with postsynaptic VOLTAGE",
                        font_size=24, color=GREEN)
        solution.to_edge(DOWN, buff=0.5)
        self.play(Write(solution))
        self.wait(2)
        self.play(FadeOut(VGroup(problems, prob_title, solution, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 2 — The model variables
# ══════════════════════════════════════════════════════════════════════════════
class Scene02_Variables(Scene):
    def construct(self):
        title = Text("Model Variables", font_size=36, color=WHITE).to_edge(UP)
        self.play(Write(title))

        # ── axes ──
        ax = Axes(
            x_range=[0, 120, 20], y_range=[-75, 30, 20],
            x_length=10, y_length=4.5,
            axis_config={"color": GRAY, "include_tip": False},
            x_axis_config={"numbers_to_include": np.arange(0, 121, 20)},
            y_axis_config={"numbers_to_include": np.arange(-60, 25, 20)},
        ).shift(DOWN * 0.5)
        ax_labels = ax.get_axis_labels(
            x_label=Tex("time (ms)", font_size=22),
            y_label=Tex("voltage (mV)", font_size=22),
        )
        self.play(Create(ax), Write(ax_labels))

        # ── time array and spike times ──
        T = np.linspace(0, 120, 1200)
        post_spikes = [30.0, 70.0, 100.0]

        V   = voltage_trace(T, post_spikes, amp_bkp=1.0)
        Um  = low_pass(T, post_spikes, tau=14.0) * 30 - 70.6   # u⁻ shifted
        Up  = low_pass(T, post_spikes, tau=7.0)  * 25 - 70.6   # u⁺ shifted

        def t2x(t): return ax.c2p(t, 0)[0]
        def v2pt(t, v): return ax.c2p(t, v)

        # Presynaptic spike at t=50
        pre_t = 50.0
        pre_x_arr = low_pass(T, [pre_t], tau=13.3)

        # Plot voltage
        v_path = ax.plot(lambda t: np.interp(t, T, V), x_range=[0, 120],
                         color=COL_POST, stroke_width=2)
        self.play(Create(v_path), run_time=2)

        lbl_v = MathTex("u(t)", font_size=26, color=COL_POST)
        lbl_v.next_to(ax.c2p(105, V[-1]+5), RIGHT, buff=0.1)
        self.play(FadeIn(lbl_v))

        # Plot u⁻
        um_path = ax.plot(lambda t: np.interp(t, T, Um), x_range=[0, 120],
                          color=COL_UMINUS, stroke_width=2.5)
        self.play(Create(um_path), run_time=1.5)
        lbl_um = MathTex(r"\bar{u}_{-}(t)", font_size=26, color=COL_UMINUS)
        lbl_um.next_to(ax.c2p(105, Um[-1]+3), RIGHT, buff=0.1)
        self.play(FadeIn(lbl_um))

        # Plot u⁺
        up_path = ax.plot(lambda t: np.interp(t, T, Up), x_range=[0, 120],
                          color=COL_UPLUS, stroke_width=2.5)
        self.play(Create(up_path), run_time=1.5)
        lbl_up = MathTex(r"\bar{u}_{+}(t)", font_size=26, color=COL_UPLUS)
        lbl_up.next_to(ax.c2p(105, Up[-1]-5), RIGHT, buff=0.1)
        self.play(FadeIn(lbl_up))

        # Thresholds
        theta_minus = -70.6
        theta_plus  = -45.3
        thr_m = DashedLine(ax.c2p(0, theta_minus), ax.c2p(120, theta_minus),
                           color=COL_THETA_MINUS, stroke_width=1.5)
        thr_p = DashedLine(ax.c2p(0, theta_plus),  ax.c2p(120, theta_plus),
                           color=COL_THETA_PLUS,  stroke_width=1.5)
        lbl_tm = MathTex(r"\theta^-", font_size=22, color=COL_THETA_MINUS)
        lbl_tp = MathTex(r"\theta^+", font_size=22, color=COL_THETA_PLUS)
        lbl_tm.next_to(ax.c2p(0, theta_minus), LEFT, buff=0.1)
        lbl_tp.next_to(ax.c2p(0, theta_plus), LEFT, buff=0.1)
        self.play(Create(thr_m), Create(thr_p),
                  FadeIn(lbl_tm), FadeIn(lbl_tp))

        # Presynaptic spike indicator
        pre_line = DashedLine(ax.c2p(pre_t, -75), ax.c2p(pre_t, 28),
                              color=COL_PRE, stroke_width=2)
        lbl_pre = MathTex(r"t^{\rm pre}", font_size=22, color=COL_PRE)
        lbl_pre.next_to(ax.c2p(pre_t, 28), UP, buff=0.05)
        self.play(Create(pre_line), FadeIn(lbl_pre))

        # Legend box
        legend = VGroup(
            VGroup(Line(ORIGIN, RIGHT*0.5, color=COL_POST),
                   Text("u(t)  membrane voltage", font_size=16)).arrange(RIGHT, buff=0.2),
            VGroup(Line(ORIGIN, RIGHT*0.5, color=COL_UMINUS),
                   MathTex(r"\bar{u}_-(t)\;(\tau_-\approx14\,\text{ms})", font_size=16, color=COL_UMINUS)).arrange(RIGHT, buff=0.2),
            VGroup(Line(ORIGIN, RIGHT*0.5, color=COL_UPLUS),
                   MathTex(r"\bar{u}_+(t)\;(\tau_+\approx7\,\text{ms})", font_size=16, color=COL_UPLUS)).arrange(RIGHT, buff=0.2),
            VGroup(Line(ORIGIN, RIGHT*0.5, color=COL_PRE),
                   Text("presynaptic spike", font_size=16, color=COL_PRE)).arrange(RIGHT, buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        legend.to_corner(DR, buff=0.3)
        box = SurroundingRectangle(legend, buff=0.15, color=GRAY, stroke_width=1)
        self.play(FadeIn(VGroup(legend, box)))
        self.wait(3)
        self.play(FadeOut(VGroup(ax, ax_labels, v_path, um_path, up_path,
                                 thr_m, thr_p, lbl_tm, lbl_tp, lbl_v, lbl_um,
                                 lbl_up, pre_line, lbl_pre, legend, box, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 3 — LTD Mechanism
# ══════════════════════════════════════════════════════════════════════════════
class Scene03_LTD(Scene):
    def construct(self):
        title = Text("LTD — Long-Term Depression", font_size=34, color=COL_LTD).to_edge(UP)
        self.play(Write(title))

        # Rule equation
        eq = MathTex(
            r"\frac{dw}{dt} = -A_{\rm LTD}\;",
            r"X(t)",
            r"\;\Big[\bar{u}_-(t) - \theta^-\Big]_+",
            font_size=30,
        )
        eq[1].set_color(COL_PRE)
        eq[2].set_color(COL_UMINUS)
        eq.next_to(title, DOWN, buff=0.35)
        self.play(Write(eq))

        # Axes
        ax = Axes(
            x_range=[0, 100, 20], y_range=[-75, 30, 20],
            x_length=9, y_length=3.8,
            axis_config={"color": GRAY, "include_tip": False},
        ).shift(DOWN * 0.9)
        self.play(Create(ax))

        T = np.linspace(0, 100, 1000)
        theta_minus = -70.6

        # Scenario A: post then pre (short lag → LTD)
        post_sp_A = [25.0]
        pre_sp_A  = [40.0]   # 15 ms after post → LTD
        V_A  = voltage_trace(T, post_sp_A)
        Um_A = low_pass(T, post_sp_A, tau=14.0) * 28 - 70.6

        vpath_A  = ax.plot(lambda t: np.interp(t, T, V_A),  x_range=[0,100], color=COL_POST, stroke_width=2)
        umpath_A = ax.plot(lambda t: np.interp(t, T, Um_A), x_range=[0,100], color=COL_UMINUS, stroke_width=2.5)
        thr_m    = DashedLine(ax.c2p(0, theta_minus), ax.c2p(100, theta_minus),
                              color=COL_THETA_MINUS, stroke_width=1.5)
        lbl_tm   = MathTex(r"\theta^-", font_size=20, color=COL_THETA_MINUS)
        lbl_tm.next_to(ax.c2p(0, theta_minus), LEFT, buff=0.1)

        self.play(Create(vpath_A), Create(umpath_A), Create(thr_m), FadeIn(lbl_tm))

        # Pre spike marker
        pre_line = DashedLine(ax.c2p(pre_sp_A[0], -75), ax.c2p(pre_sp_A[0], 28),
                              color=COL_PRE, stroke_width=2)
        lbl_pre = MathTex(r"t^{\rm pre}", font_size=20, color=COL_PRE)
        lbl_pre.next_to(ax.c2p(pre_sp_A[0], 28), UP, buff=0.05)
        self.play(Create(pre_line), FadeIn(lbl_pre))

        # Highlight: u⁻ > θ⁻ at the moment of presynaptic spike
        um_at_pre = np.interp(pre_sp_A[0], T, Um_A)
        dot_um = Dot(ax.c2p(pre_sp_A[0], um_at_pre), color=COL_UMINUS, radius=0.12)
        dot_th = Dot(ax.c2p(pre_sp_A[0], theta_minus), color=COL_THETA_MINUS, radius=0.08)
        bracket = Line(ax.c2p(pre_sp_A[0]+1, theta_minus),
                       ax.c2p(pre_sp_A[0]+1, um_at_pre), color=YELLOW, stroke_width=3)
        lbl_diff = MathTex(r"[\bar{u}_- - \theta^-]_+", font_size=18, color=YELLOW)
        lbl_diff.next_to(bracket, RIGHT, buff=0.1)

        self.play(GrowFromCenter(dot_um), GrowFromCenter(dot_th))
        self.play(Create(bracket), Write(lbl_diff))

        # LTD indicator
        ltd_box = Rectangle(width=2.2, height=0.55, color=COL_LTD, fill_opacity=0.3)
        ltd_txt = Text("LTD ↓  w decreases", font_size=20, color=COL_LTD)
        ltd_txt.move_to(ltd_box)
        ltd_grp = VGroup(ltd_box, ltd_txt).to_corner(DR, buff=0.4)
        self.play(FadeIn(ltd_grp))
        self.wait(1)

        # Condition explanation
        cond = VGroup(
            Text("LTD requires:", font_size=22, color=WHITE),
            MathTex(r"1.\ X(t)>0\quad\text{(presynaptic spike arrives)}", font_size=20, color=COL_PRE),
            MathTex(r"2.\ \bar{u}_-(t)>\theta^-\quad\text{(postsynaptic was active recently)}", font_size=20, color=COL_UMINUS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        cond.to_corner(UL, buff=0.5).shift(DOWN*2)
        self.play(FadeIn(cond))
        self.wait(3)

        # Scenario B: pre LONG before post → no LTD
        self.play(FadeOut(VGroup(vpath_A, umpath_A, dot_um, dot_th,
                                 bracket, lbl_diff, pre_line, lbl_pre,
                                 ltd_grp, cond)))

        post_sp_B = [70.0]
        pre_sp_B  = [15.0]   # pre arrives BEFORE post by 55 ms → u⁻ near rest → no LTD
        V_B  = voltage_trace(T, post_sp_B)
        Um_B = low_pass(T, post_sp_B, tau=14.0) * 28 - 70.6

        vpath_B  = ax.plot(lambda t: np.interp(t, T, V_B),  x_range=[0,100], color=COL_POST, stroke_width=2)
        umpath_B = ax.plot(lambda t: np.interp(t, T, Um_B), x_range=[0,100], color=COL_UMINUS, stroke_width=2.5)
        pre_line2 = DashedLine(ax.c2p(pre_sp_B[0], -75), ax.c2p(pre_sp_B[0], 28),
                               color=COL_PRE, stroke_width=2)
        lbl_pre2 = MathTex(r"t^{\rm pre}", font_size=20, color=COL_PRE)
        lbl_pre2.next_to(ax.c2p(pre_sp_B[0], 28), UP, buff=0.05)

        self.play(Create(vpath_B), Create(umpath_B), Create(pre_line2), FadeIn(lbl_pre2))

        um_at_pre2 = np.interp(pre_sp_B[0], T, Um_B)
        dot_um2 = Dot(ax.c2p(pre_sp_B[0], um_at_pre2), color=COL_UMINUS, radius=0.12)
        no_ltd = Text("ū⁻ ≈ θ⁻  →  No LTD", font_size=22, color=GRAY)
        no_ltd.to_corner(DR, buff=0.5)
        self.play(GrowFromCenter(dot_um2), Write(no_ltd))
        self.wait(3)
        self.play(FadeOut(VGroup(ax, vpath_B, umpath_B, pre_line2, lbl_pre2,
                                 dot_um2, no_ltd, thr_m, lbl_tm, eq, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 4 — LTP Mechanism
# ══════════════════════════════════════════════════════════════════════════════
class Scene04_LTP(Scene):
    def construct(self):
        title = Text("LTP — Long-Term Potentiation", font_size=34, color=COL_LTP).to_edge(UP)
        self.play(Write(title))

        eq = MathTex(
            r"\frac{dw}{dt} = A_{\rm LTP}\;",
            r"x(t)",
            r"\;\Big[u(t)-\theta^+\Big]_+",
            r"\;\Big[\bar{u}_+(t)-\theta^-\Big]_+",
            font_size=26,
        )
        eq[1].set_color(COL_PRE)
        eq[2].set_color(COL_POST)
        eq[3].set_color(COL_UPLUS)
        eq.next_to(title, DOWN, buff=0.35)
        self.play(Write(eq))

        # Three-condition diagram
        conds = VGroup(
            self._make_cond_box("① Presynaptic trace\n  x(t) > 0",
                                "(EPSP reached synapse)", COL_PRE),
            self._make_cond_box("② Instantaneous voltage\n  u(t) > θ⁺",
                                "(postsynaptic spike NOW)", COL_POST),
            self._make_cond_box("③ Filtered voltage\n  ū₊(t) > θ⁻",
                                "(was depolarised before)", COL_UPLUS),
        ).arrange(RIGHT, buff=0.5)
        conds.shift(DOWN * 0.5)
        and_txt1 = Text("AND", font_size=20, color=GRAY)
        and_txt2 = Text("AND", font_size=20, color=GRAY)
        and_txt1.move_to(conds[0].get_right() + RIGHT*0.25)
        and_txt2.move_to(conds[1].get_right() + RIGHT*0.25)

        for c in conds:
            self.play(FadeIn(c), run_time=0.8)
            self.play(FadeIn(and_txt1 if c is conds[0] else and_txt2)
                      if c is not conds[2] else mn.Wait(0))

        self.wait(1)

        # ──  post-pre-post triplet illustration ──────────────────────────────
        note = Text("All three met simultaneously in a  post–pre–post  triplet:",
                    font_size=21, color=YELLOW)
        note.next_to(conds, DOWN, buff=0.45)
        self.play(Write(note))
        self.wait(1)

        ax = Axes(
            x_range=[0, 80, 20], y_range=[-75, 30, 20],
            x_length=9, y_length=2.8,
            axis_config={"color": GRAY, "include_tip": False},
        ).to_edge(DOWN, buff=0.3)
        self.play(Create(ax))

        T = np.linspace(0, 80, 800)
        post_spikes = [15.0, 55.0]   # post · pre · post
        pre_sp      = 35.0

        V   = voltage_trace(T, post_spikes)
        Um  = low_pass(T, post_spikes, tau=14.0)*28 - 70.6
        Up  = low_pass(T, post_spikes, tau=7.0 )*24 - 70.6
        x_tr= low_pass(T, [pre_sp],   tau=13.3)

        theta_minus = -70.6
        theta_plus  = -45.3

        vpath  = ax.plot(lambda t: np.interp(t, T, V),   x_range=[0,80], color=COL_POST,   stroke_width=2)
        umpath = ax.plot(lambda t: np.interp(t, T, Um),  x_range=[0,80], color=COL_UMINUS, stroke_width=2)
        uppath = ax.plot(lambda t: np.interp(t, T, Up),  x_range=[0,80], color=COL_UPLUS,  stroke_width=2)
        thr_m  = DashedLine(ax.c2p(0, theta_minus), ax.c2p(80, theta_minus), color=COL_THETA_MINUS, stroke_width=1.5)
        thr_p  = DashedLine(ax.c2p(0, theta_plus),  ax.c2p(80, theta_plus),  color=COL_THETA_PLUS,  stroke_width=1.5)
        pre_l  = DashedLine(ax.c2p(pre_sp, -75), ax.c2p(pre_sp, 28), color=COL_PRE, stroke_width=2)

        lbl_tm = MathTex(r"\theta^-", font_size=16, color=COL_THETA_MINUS).next_to(ax.c2p(0,theta_minus), LEFT, buff=0.05)
        lbl_tp = MathTex(r"\theta^+", font_size=16, color=COL_THETA_PLUS).next_to(ax.c2p(0,theta_plus), LEFT, buff=0.05)
        lbl_pre = MathTex(r"t^{\rm pre}", font_size=16, color=COL_PRE).next_to(ax.c2p(pre_sp, 28), UP, buff=0.02)

        self.play(Create(vpath), Create(umpath), Create(uppath),
                  Create(thr_m), Create(thr_p), Create(pre_l),
                  FadeIn(lbl_tm), FadeIn(lbl_tp), FadeIn(lbl_pre))

        # Highlight LTP event at second post spike (t=55)
        dot_v  = Dot(ax.c2p(55, np.interp(55, T, V)),  color=COL_POST,   radius=0.1)
        dot_up = Dot(ax.c2p(55, np.interp(55, T, Up)), color=COL_UPLUS,  radius=0.1)
        dot_x  = Dot(ax.c2p(55, np.interp(55, T, x_tr)*10-72), color=COL_PRE, radius=0.1)
        ltp_lbl = Text("LTP ↑", font_size=22, color=COL_LTP)
        ltp_lbl.next_to(ax.c2p(55, 28), UP, buff=0.05)

        self.play(GrowFromCenter(dot_v), GrowFromCenter(dot_up), GrowFromCenter(dot_x))
        self.play(Write(ltp_lbl))
        self.wait(3)
        self.play(FadeOut(VGroup(
            ax, vpath, umpath, uppath, thr_m, thr_p, pre_l,
            lbl_tm, lbl_tp, lbl_pre, dot_v, dot_up, dot_x, ltp_lbl,
            conds, and_txt1, and_txt2, note, eq, title
        )))

    def _make_cond_box(self, label, sublabel, color):
        box = Rectangle(width=3.2, height=1.6, color=color,
                        fill_color=color, fill_opacity=0.12, stroke_width=2)
        txt = Text(label, font_size=18, color=color)
        sub = Text(sublabel, font_size=14, color=GRAY)
        sub.next_to(txt, DOWN, buff=0.1)
        return VGroup(box, txt, sub).arrange_in_grid(1, 1)


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 5 — Full model equation
# ══════════════════════════════════════════════════════════════════════════════
class Scene05_FullEquation(Scene):
    def construct(self):
        title = Text("The Combined Plasticity Rule", font_size=34, color=WHITE).to_edge(UP)
        self.play(Write(title))

        # Full equation
        eq_full = MathTex(
            r"\frac{dw}{dt} =\;",
            r"-A_{\rm LTD}\,X(t)\,[\bar{u}_-(t)-\theta^-]_+",
            r"\;+\;",
            r"A_{\rm LTP}\,x(t)\,[u(t)-\theta^+]_+\,[\bar{u}_+(t)-\theta^-]_+",
            font_size=28,
        )
        eq_full[1].set_color(COL_LTD)
        eq_full[3].set_color(COL_LTP)
        eq_full.next_to(title, DOWN, buff=0.5)
        self.play(Write(eq_full))

        # Filter equations
        filters = VGroup(
            MathTex(r"\tau_-\,\dot{\bar{u}}_- = -\bar{u}_- + u(t)",
                    font_size=24, color=COL_UMINUS),
            MathTex(r"\tau_+\,\dot{\bar{u}}_+ = -\bar{u}_+ + u(t)",
                    font_size=24, color=COL_UPLUS),
            MathTex(r"\tau_x\,\dot{x} = -x + X(t)",
                    font_size=24, color=COL_PRE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        filters.next_to(eq_full, DOWN, buff=0.5)
        filter_title = Text("Auxiliary variables (causal low-pass filters):",
                            font_size=22, color=GRAY)
        filter_title.next_to(filters, UP, buff=0.25)
        self.play(Write(filter_title), FadeIn(filters))

        # Parameter table
        param_data = [
            ("Parameter", "Typical value", "Role"),
            (r"A_{\rm LTD}", r"14\text{–}48\times10^{-5}\,\text{mV}^{-1}", "LTD amplitude"),
            (r"A_{\rm LTP}", r"6\text{–}65\times10^{-6}\,\text{mV}^{-2}", "LTP amplitude"),
            (r"\tau_x",      r"9\text{–}46\,\text{ms}", "presynaptic trace"),
            (r"\tau_-",      r"10\text{–}95\,\text{ms}", r"slow voltage filter"),
            (r"\tau_+",      r"2\text{–}200\,\text{ms}", "fast voltage filter"),
            (r"\theta^-",    r"\approx V_{\rm rest}", "LTD / LTP threshold"),
            (r"\theta^+",    r"\approx V_T\,({\rm firing})", "LTP threshold"),
        ]
        tbl_grp = VGroup()
        for row in param_data:
            cells = VGroup(*[
                MathTex(c, font_size=17) if i < 2 else Text(c, font_size=16)
                for i, c in enumerate(row)
            ]).arrange(RIGHT, buff=0.6)
            tbl_grp.add(cells)
        tbl_grp.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        tbl_grp.to_edge(DOWN, buff=0.3)
        # colour header
        for cell in tbl_grp[0]:
            cell.set_color(YELLOW)
        self.play(FadeIn(tbl_grp), run_time=2)
        self.wait(4)
        self.play(FadeOut(VGroup(title, eq_full, filters, filter_title, tbl_grp)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 6 — Frequency dependence
# ══════════════════════════════════════════════════════════════════════════════
class Scene06_FrequencyDependence(Scene):
    def construct(self):
        title = Text("Frequency Dependence of STDP", font_size=34, color=WHITE).to_edge(UP)
        self.play(Write(title))

        # Schematic of the key insight
        insight = Text(
            "Key insight: LTP needs a  post–pre–post  triplet.\n"
            "At LOW frequency → triplets don't form → no LTP\n"
            "At HIGH frequency → triplets form → LTP",
            font_size=22, color=GRAY, line_spacing=1.4,
        )
        insight.next_to(title, DOWN, buff=0.35)
        self.play(Write(insight), run_time=3)
        self.wait(1)

        # Draw simplified weight-change vs frequency curve
        ax = Axes(
            x_range=[0, 50, 10], y_range=[-20, 60, 20],
            x_length=7, y_length=3.5,
            axis_config={"color": GRAY, "include_tip": False},
            x_axis_config={"numbers_to_include": [10, 20, 30, 40, 50]},
            y_axis_config={"numbers_to_include": [-20, 0, 20, 40, 60]},
        ).shift(DOWN * 1.3)
        ax_lbls = ax.get_axis_labels(
            x_label=Tex("Pairing frequency (Hz)", font_size=20),
            y_label=Tex(r"$\Delta w$ (%)", font_size=20),
        )
        self.play(Create(ax), Write(ax_lbls))

        # Model curve (approximation of Figure 2B shape)
        def model_curve(f):
            # Sigmoidal-like frequency dependence
            return 60 * (1 / (1 + np.exp(-0.18*(f - 20)))) - 10

        model_path = ax.plot(model_curve, x_range=[1, 50], color=BLUE, stroke_width=3)
        self.play(Create(model_path), run_time=2)
        lbl_model = Text("Clopath model", font_size=18, color=BLUE)
        lbl_model.next_to(ax.c2p(45, model_curve(45)), UR, buff=0.1)
        self.play(FadeIn(lbl_model))

        # Pair-based model (flat / slightly decreasing)
        def pair_curve(f):
            return 25 - 0.2*f  # standard pair-based: always some LTP

        pair_path = ax.plot(pair_curve, x_range=[1, 50],
                            color=RED, stroke_width=2, stroke_style=[7,5])
        self.play(Create(pair_path), run_time=1.5)
        lbl_pair = Text("Pair-based STDP", font_size=18, color=RED)
        lbl_pair.next_to(ax.c2p(45, pair_curve(45)), DR, buff=0.1)
        self.play(FadeIn(lbl_pair))

        # Data points (schematic, from Markram 1997 redrawn)
        data_pts = [(0.1, 0), (5, 2), (10, 5), (20, 20), (30, 40), (40, 52), (50, 55)]
        dots = VGroup(*[Dot(ax.c2p(f, w), color=GREEN, radius=0.08) for f, w in data_pts])
        self.play(FadeIn(dots))
        lbl_data = Text("Markram et al. 1997 (schematic)", font_size=16, color=GREEN)
        lbl_data.to_corner(DR, buff=0.5)
        self.play(FadeIn(lbl_data))

        # Zero line
        zero_line = DashedLine(ax.c2p(0,0), ax.c2p(50,0), color=GRAY, stroke_width=1)
        self.play(Create(zero_line))

        self.wait(4)
        self.play(FadeOut(VGroup(ax, ax_lbls, model_path, pair_path, dots,
                                 lbl_model, lbl_pair, lbl_data, zero_line,
                                 insight, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 7 — Dendritic location
# ══════════════════════════════════════════════════════════════════════════════
class Scene07_Dendrites(Scene):
    def construct(self):
        title = Text("Dendritic Location Matters", font_size=34, color=WHITE).to_edge(UP)
        self.play(Write(title))

        explanation = Text(
            "The local voltage  u(t)  at the synapse differs\n"
            "depending on how far it is from the soma.",
            font_size=22, color=GRAY, line_spacing=1.4,
        )
        explanation.next_to(title, DOWN, buff=0.35)
        self.play(Write(explanation))

        # Draw a stylised neuron
        soma   = Circle(radius=0.35, color=WHITE, fill_color=WHITE, fill_opacity=0.2)
        soma.shift(LEFT*3)
        soma_lbl = Text("Soma", font_size=16).next_to(soma, DOWN, buff=0.1)

        basal_dend = Line(soma.get_right(), soma.get_right()+RIGHT*2.5, color=mn.LIGHT_BROWN, stroke_width=4)
        apical_dend= Line(soma.get_right(), soma.get_right()+RIGHT*4.5+UP*1.5, color=mn.LIGHT_BROWN, stroke_width=2.5)

        syn_basal  = Dot(basal_dend.get_end(),  color=COL_LTP,  radius=0.15)
        syn_apical = Dot(apical_dend.get_end(), color=COL_LTD,  radius=0.15)
        lbl_basal  = Text("Basal synapse\n→ LTP", font_size=18, color=COL_LTP)
        lbl_apical = Text("Distal apical\nsynapse → LTD", font_size=18, color=COL_LTD)
        lbl_basal.next_to(syn_basal,  RIGHT, buff=0.15)
        lbl_apical.next_to(syn_apical, RIGHT, buff=0.15)

        neuron_grp = VGroup(soma, soma_lbl, basal_dend, apical_dend,
                            syn_basal, syn_apical, lbl_basal, lbl_apical)
        neuron_grp.shift(UP*0.5)
        self.play(FadeIn(soma), Write(soma_lbl))
        self.play(Create(basal_dend), Create(apical_dend))
        self.play(GrowFromCenter(syn_basal), GrowFromCenter(syn_apical))
        self.play(FadeIn(lbl_basal), FadeIn(lbl_apical))
        self.wait(1)

        # Two voltage traces: full AP vs attenuated
        ax = Axes(
            x_range=[0, 60, 20], y_range=[-75, 30, 20],
            x_length=7, y_length=2.5,
            axis_config={"color": GRAY, "include_tip": False},
        ).to_edge(DOWN, buff=0.25)
        self.play(Create(ax))

        T = np.linspace(0, 60, 600)
        post_sp = [20.0]
        pre_sp  = 10.0

        V_full  = voltage_trace(T, post_sp, amp_bkp=1.0)
        V_damp  = voltage_trace(T, post_sp, amp_bkp=0.1)   # attenuated at distal apical

        thr_p = DashedLine(ax.c2p(0,-45.3), ax.c2p(60,-45.3),
                           color=COL_THETA_PLUS, stroke_width=1.5)
        lbl_tp = MathTex(r"\theta^+", font_size=16, color=COL_THETA_PLUS)
        lbl_tp.next_to(ax.c2p(0,-45.3), LEFT, buff=0.05)

        path_full = ax.plot(lambda t: np.interp(t, T, V_full), x_range=[0,60],
                            color=COL_LTP, stroke_width=2.5)
        path_damp = ax.plot(lambda t: np.interp(t, T, V_damp), x_range=[0,60],
                            color=COL_LTD, stroke_width=2.5)
        self.play(Create(thr_p), FadeIn(lbl_tp))
        self.play(Create(path_full))
        self.play(Create(path_damp))

        ax_lbl_full = Text("Basal: spike reaches θ⁺ → LTP", font_size=16, color=COL_LTP)
        ax_lbl_damp = Text("Apical: spike attenuated, u < θ⁺ → LTD", font_size=16, color=COL_LTD)
        ax_lbl_full.next_to(ax, RIGHT, buff=0.2).shift(UP*0.5)
        ax_lbl_damp.next_to(ax, RIGHT, buff=0.2).shift(DOWN*0.5)
        self.play(FadeIn(ax_lbl_full), FadeIn(ax_lbl_damp))
        self.wait(4)
        self.play(FadeOut(VGroup(neuron_grp, ax, path_full, path_damp,
                                 thr_p, lbl_tp, ax_lbl_full, ax_lbl_damp,
                                 explanation, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 8 — STDP learning window
# ══════════════════════════════════════════════════════════════════════════════
class Scene08_LearningWindow(Scene):
    def construct(self):
        title = Text("STDP Learning Window", font_size=34, color=WHITE).to_edge(UP)
        self.play(Write(title))

        ax = Axes(
            x_range=[-80, 60, 20], y_range=[-40, 60, 20],
            x_length=9, y_length=4.5,
            axis_config={"color": GRAY, "include_tip": False},
            x_axis_config={"numbers_to_include": np.arange(-80, 61, 20)},
            y_axis_config={"numbers_to_include": np.arange(-40, 61, 20)},
        ).shift(DOWN * 0.5)
        ax_lbls = ax.get_axis_labels(
            x_label=Tex(r"$\Delta t = t^{\rm post}-t^{\rm pre}$ (ms)", font_size=22),
            y_label=Tex(r"$\Delta w$ (%)", font_size=22),
        )
        self.play(Create(ax), Write(ax_lbls))

        # Zero line
        zero = DashedLine(ax.c2p(-80,0), ax.c2p(60,0), color=GRAY, stroke_width=1)
        self.play(Create(zero))

        # Classic STDP function (phenomenological approximation)
        def ltp_part(dt):
            return 50 * np.exp(-dt / 20) if dt > 0 else 0

        def ltd_part(dt):
            return -35 * np.exp(dt / 25) if dt < 0 else 0

        def stdp_win(dt):
            if dt > 0:
                return ltp_part(dt)
            elif dt < 0:
                return ltd_part(dt)
            return 0

        ltp_path = ax.plot(lambda dt: max(stdp_win(dt), 0),
                           x_range=[0.5, 60], color=COL_LTP, stroke_width=3)
        ltd_path = ax.plot(lambda dt: min(stdp_win(dt), 0),
                           x_range=[-80, -0.5], color=COL_LTD, stroke_width=3)

        self.play(Create(ltp_path), run_time=1.5)
        self.play(Create(ltd_path), run_time=1.5)

        # Labels
        ltp_lbl = MathTex(r"\text{LTP}\;\Delta t>0", font_size=22, color=COL_LTP)
        ltd_lbl = MathTex(r"\text{LTD}\;\Delta t<0", font_size=22, color=COL_LTD)
        ltp_lbl.next_to(ax.c2p(20, 50), UP, buff=0.1)
        ltd_lbl.next_to(ax.c2p(-40, -35), DOWN, buff=0.1)
        self.play(FadeIn(ltp_lbl), FadeIn(ltd_lbl))

        # Annotation: the window emerges from the voltage model
        note = Text(
            "This classic window emerges as a SPECIAL CASE\n"
            "of the voltage-based rule for isolated spike pairs.",
            font_size=20, color=YELLOW, line_spacing=1.4,
        )
        note.to_corner(UR, buff=0.4).shift(DOWN)
        box = SurroundingRectangle(note, buff=0.15, color=YELLOW, stroke_width=1.5)
        self.play(FadeIn(note), Create(box))
        self.wait(4)
        self.play(FadeOut(VGroup(ax, ax_lbls, ltp_path, ltd_path, zero,
                                 ltp_lbl, ltd_lbl, note, box, title)))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE 9 — Summary
# ══════════════════════════════════════════════════════════════════════════════
class Scene09_Summary(Scene):
    def construct(self):
        title = Text("Summary", font_size=38, color=WHITE).to_edge(UP)
        self.play(Write(title))

        eq = MathTex(
            r"\frac{dw}{dt} =\;",
            r"\underbrace{-A_{\rm LTD}\,X(t)\,[\bar{u}_- - \theta^-]_+}_{\text{LTD: pre spike + past post activity}}",
            r"\;+\;",
            r"\underbrace{A_{\rm LTP}\,x(t)\,[u - \theta^+]_+\,[\bar{u}_+ - \theta^-]_+}_{\text{LTP: pre trace + spike + past depol.}}",
            font_size=22,
        )
        eq[1].set_color(COL_LTD)
        eq[3].set_color(COL_LTP)
        eq.next_to(title, DOWN, buff=0.4)
        self.play(Write(eq))

        features = BulletedList(
            "Reproduces classic STDP learning window",
            "Explains FREQUENCY dependence (Markram 1997)",
            "Accounts for TRIPLET & QUADRUPLET protocols",
            "Captures DENDRITIC LOCATION effects via local voltage",
            "Consistent with VOLTAGE-CLAMP experiments (ABS rule)",
            "Only 5 free parameters (ALTD, ALTP, τₓ, τ₋, τ₊)",
            font_size=22,
        )
        features.next_to(eq, DOWN, buff=0.5)
        self.play(FadeIn(features), run_time=3)
        self.wait(2)

        ref = Text(
            "Clopath C & Gerstner W (2010)\n"
            "Front. Syn. Neurosci. 2:25",
            font_size=18, color=GRAY,
        )
        ref.to_corner(DR, buff=0.4)
        self.play(FadeIn(ref))
        self.wait(4)


# ══════════════════════════════════════════════════════════════════════════════
#  COMBINED SCENE — renders everything sequentially
# ══════════════════════════════════════════════════════════════════════════════
class ClopathSTDP(Scene):
    """
    Run this class to get the full animation in one video:
        manim -pqh clopath_stdp_animation.py ClopathSTDP
    """
    def construct(self):
        for SceneCls in [
            Scene01_Title,
            Scene02_Variables,
            Scene03_LTD,
            Scene04_LTP,
            Scene05_FullEquation,
            Scene06_FrequencyDependence,
            Scene07_Dendrites,
            Scene08_LearningWindow,
            Scene09_Summary,
        ]:
            SceneCls.construct(self)
            self.wait(0.5)
