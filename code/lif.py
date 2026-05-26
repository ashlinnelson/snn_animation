"""
LIF Neuron Animation — Manim
=============================
Run with:
    manim -pql lif_neuron.py LIFNeuronScene        # low quality preview
    manim -pqh lif_neuron.py LIFNeuronScene        # high quality render
    manim -pqm lif_neuron.py LIFNeuronScene        # medium quality
"""

import numpy as np
from manim import *

# ── Colour palette ────────────────────────────────────────────────────────────
BG      = "#0d1117"
ACCENT  = "#58a6ff"
SPIKE   = "#ff7b72"
THRESH  = "#f0883e"
REST    = "#3fb950"
FILL    = "#1f6feb"
TEXT_C  = "#e6edf3"
DIM     = "#8b949e"


# ── LIF simulator ─────────────────────────────────────────────────────────────
def simulate_lif(
    t_end=0.5, dt=0.0001,
    tau_m=0.02,          # membrane time constant  (s)
    V_rest=-70.0,        # resting potential       (mV)
    V_thresh=-55.0,      # threshold               (mV)
    V_reset=-75.0,       # reset potential         (mV)
    R=10.0,              # membrane resistance     (MΩ)
    I_ext=2.0,           # constant input current  (nA)
    t_ref=0.002,         # refractory period       (s)
):
    t_arr = np.arange(0, t_end, dt)
    V = np.full_like(t_arr, V_rest)
    spikes = []
    refractory_until = -np.inf

    for i in range(1, len(t_arr)):
        t = t_arr[i]
        if t < refractory_until:
            V[i] = V_reset
        else:
            dV = (-(V[i - 1] - V_rest) + R * I_ext) / tau_m * dt
            V[i] = V[i - 1] + dV
            if V[i] >= V_thresh:
                spikes.append(t)
                V[i] = V_reset
                refractory_until = t + t_ref

    return t_arr, V, spikes


# ── Scene ─────────────────────────────────────────────────────────────────────
class LIFNeuronScene(Scene):

    # ── helpers ───────────────────────────────────────────────────────────────
    def _make_axes(self, x_range, y_range, width=10, height=3.5):
        ax = Axes(
            x_range=x_range,
            y_range=y_range,
            x_length=width,
            y_length=height,
            axis_config={"color": DIM, "stroke_width": 1.5,
                         "include_tip": True, "tip_length": 0.15},
            x_axis_config={"numbers_to_include": np.arange(0, x_range[1] + 0.1, 0.1)},
            y_axis_config={"numbers_to_include": np.arange(int(y_range[0]), int(y_range[1]) + 1, 5)},
        )
        ax.get_axes()[0].set_color(DIM)
        ax.get_axes()[1].set_color(DIM)
        return ax

    # ── main ──────────────────────────────────────────────────────────────────
    def construct(self):
        self.camera.background_color = BG

        self.play_title_card()
        self.play_neuron_diagram()
        self.play_equation()
        self.play_voltage_trace()
        self.play_parameter_effects()
        self.play_outro()

    # ── 1. Title ──────────────────────────────────────────────────────────────
    def play_title_card(self):
        title = Text("Leaky Integrate-and-Fire Neuron",
                     font="Monospace", font_size=38, color=ACCENT)
        sub   = Text("A computational model of neuronal spiking",
                     font="Monospace", font_size=20, color=DIM)
        sub.next_to(title, DOWN, buff=0.4)

        self.play(Write(title, run_time=1.5))
        self.play(FadeIn(sub, shift=UP * 0.3))
        self.wait(1.5)
        self.play(FadeOut(VGroup(title, sub)))

    # ── 2. Neuron cartoon ─────────────────────────────────────────────────────
    def play_neuron_diagram(self):
        heading = Text("What does a LIF neuron look like?",
                       font="Monospace", font_size=26, color=TEXT_C)
        heading.to_edge(UP, buff=0.4)
        self.play(Write(heading))

        # Cell body
        soma = Circle(radius=0.9, color=ACCENT, fill_color=FILL,
                      fill_opacity=0.4, stroke_width=3)
        soma.shift(LEFT * 1.5)

        soma_lbl = Text("Soma", font="Monospace", font_size=18, color=TEXT_C)
        soma_lbl.move_to(soma)

        # Dendrites (left)
        dendrites = VGroup()
        for angle in [-60, -30, 0, 30, 60]:
            end = soma.get_left() + rotate_vector(LEFT * 1.8, angle * DEGREES)
            d = Line(soma.get_left(), end, color=DIM, stroke_width=2)
            dendrites.add(d)

        dendrite_lbl = Text("Dendrites\n(inputs)", font="Monospace",
                            font_size=14, color=DIM)
        dendrite_lbl.next_to(dendrites, LEFT, buff=0.1)

        # Axon (right)
        axon_start = soma.get_right()
        axon_end   = axon_start + RIGHT * 2.5
        axon = Line(axon_start, axon_end, color=ACCENT, stroke_width=3)

        # Axon hillock label
        hillock_dot = Dot(axon_start + RIGHT * 0.5, color=THRESH, radius=0.08)
        hillock_lbl = Text("Axon hillock\n(spike zone)", font="Monospace",
                           font_size=13, color=THRESH)
        hillock_lbl.next_to(hillock_dot, DOWN, buff=0.15)

        # Output spike arrow
        spike_arrow = Arrow(axon_end, axon_end + RIGHT * 0.6,
                            color=SPIKE, buff=0, stroke_width=4)
        spike_lbl = Text("Spike!", font="Monospace", font_size=18, color=SPIKE)
        spike_lbl.next_to(spike_arrow, RIGHT, buff=0.1)

        # Membrane label
        mem_arc = ArcBetweenPoints(soma.get_top(), soma.get_bottom(),
                                   angle=-PI * 0.8, color=REST, stroke_width=2)
        mem_arc.shift(RIGHT * 0.1)
        mem_lbl = Text("Membrane\n(capacitor + leak)", font="Monospace",
                       font_size=13, color=REST)
        mem_lbl.next_to(soma, RIGHT, buff=3.8).shift(UP * 0.5)

        group = VGroup(dendrites, soma, soma_lbl, axon, hillock_dot,
                       hillock_lbl, spike_arrow, spike_lbl, mem_arc, mem_lbl,
                       dendrite_lbl)
        group.shift(DOWN * 0.5)

        self.play(FadeIn(dendrites), GrowFromCenter(soma))
        self.play(Write(soma_lbl))
        self.play(Create(axon), FadeIn(hillock_dot), Write(hillock_lbl))
        self.play(GrowArrow(spike_arrow), Write(spike_lbl))
        self.play(Create(mem_arc), Write(mem_lbl), Write(dendrite_lbl))
        self.wait(2)
        self.play(FadeOut(VGroup(group, heading)))

    # ── 3. Equation ───────────────────────────────────────────────────────────
    def play_equation(self):
        heading = Text("The LIF Equation", font="Monospace",
                       font_size=28, color=TEXT_C).to_edge(UP, buff=0.4)
        self.play(Write(heading))

        eq = MathTex(
            r"\tau_m \frac{dV}{dt}",   # 0
            r"=",                       # 1
            r"-(V - V_{\text{rest}})",  # 2
            r"+",                       # 3
            r"R \cdot I(t)",            # 4
            font_size=46, color=TEXT_C
        )
        eq.shift(UP * 0.6)

        # colour individual terms
        eq[0].set_color(ACCENT)   # τ dV/dt
        eq[2].set_color(REST)     # leak
        eq[4].set_color(SPIKE)    # input

        self.play(Write(eq))

        # annotations
        a1 = Text("membrane\ntime constant", font="Monospace",
                  font_size=15, color=ACCENT)
        a1.next_to(eq[0], DOWN, buff=0.6)
        a1_line = DashedLine(eq[0].get_bottom(), a1.get_top(),
                             color=ACCENT, stroke_width=1)

        a2 = Text("leak term\n(passive decay)", font="Monospace",
                  font_size=15, color=REST)
        a2.next_to(eq[2], DOWN, buff=0.6)
        a2_line = DashedLine(eq[2].get_bottom(), a2.get_top(),
                             color=REST, stroke_width=1)

        a3 = Text("external\ninput current", font="Monospace",
                  font_size=15, color=SPIKE)
        a3.next_to(eq[4], DOWN, buff=0.6)
        a3_line = DashedLine(eq[4].get_bottom(), a3.get_top(),
                             color=SPIKE, stroke_width=1)

        self.play(Create(a1_line), FadeIn(a1))
        self.play(Create(a2_line), FadeIn(a2))
        self.play(Create(a3_line), FadeIn(a3))

        # Threshold rule
        reset_rule = MathTex(
            r"\text{If } V \geq V_{\text{thresh}}",
            r"\Rightarrow",
            r"\text{fire spike, reset } V \leftarrow V_{\text{reset}}",
            font_size=30, color=THRESH
        )
        reset_rule.next_to(a2, DOWN, buff=0.5)
        self.play(Write(reset_rule))
        self.wait(2.5)

        self.play(FadeOut(VGroup(heading, eq, a1, a1_line, a2, a2_line,
                                 a3, a3_line, reset_rule)))

    # ── 4. Animated voltage trace ─────────────────────────────────────────────
    def play_voltage_trace(self):
        heading = Text("Membrane Potential Over Time",
                       font="Monospace", font_size=24, color=TEXT_C)
        heading.to_edge(UP, buff=0.3)
        self.play(Write(heading))

        # Simulate
        dt = 0.0002
        t_arr, V, spikes = simulate_lif(t_end=0.45, dt=dt)

        # Axes
        ax = Axes(
            x_range=[0, 0.45, 0.1],
            y_range=[-80, -48, 5],
            x_length=10,
            y_length=4.5,
            axis_config={"color": DIM, "stroke_width": 1.5,
                         "include_tip": True, "tip_length": 0.15},
        )
        ax.shift(DOWN * 0.7)

        x_label = ax.get_x_axis_label(
            Text("Time (s)", font="Monospace", font_size=18, color=DIM),
            edge=RIGHT, direction=DOWN)
        y_label = ax.get_y_axis_label(
            Text("V (mV)", font="Monospace", font_size=18, color=DIM).rotate(PI / 2),
            edge=LEFT, direction=LEFT)

        # Threshold & rest dashed lines
        thresh_line = ax.get_horizontal_line(
            ax.c2p(0.45, -55), color=THRESH,
            line_func=DashedLine, stroke_width=1.5)
        thresh_lbl = Text("V_thresh = −55 mV", font="Monospace",
                          font_size=13, color=THRESH)
        thresh_lbl.next_to(thresh_line, RIGHT, buff=0.05)

        rest_line = ax.get_horizontal_line(
            ax.c2p(0.45, -70), color=REST,
            line_func=DashedLine, stroke_width=1.5)
        rest_lbl = Text("V_rest = −70 mV", font="Monospace",
                        font_size=13, color=REST)
        rest_lbl.next_to(rest_line, RIGHT, buff=0.05)

        self.play(Create(ax), Write(x_label), Write(y_label))
        self.play(Create(thresh_line), Write(thresh_lbl),
                  Create(rest_line),  Write(rest_lbl))

        # Build voltage path (downsample for performance)
        step = max(1, len(t_arr) // 1200)
        pts = [ax.c2p(t_arr[i], V[i]) for i in range(0, len(t_arr), step)]

        # Draw trace progressively
        trace = VMobject(color=ACCENT, stroke_width=2)
        trace.set_points_smoothly(pts)

        # Spike overlays – vertical lines from reset to top
        spike_lines = VGroup()
        for st in spikes:
            sl = Line(ax.c2p(st, -75), ax.c2p(st, -50),
                      color=SPIKE, stroke_width=2.5)
            spike_lines.add(sl)

        # Animate trace + spikes together
        self.play(Create(trace), run_time=4, rate_func=linear)
        self.play(FadeIn(spike_lines))

        # Label one spike
        if spikes:
            sp = spikes[1]
            arrow = Arrow(ax.c2p(sp + 0.03, -51), ax.c2p(sp, -52),
                          color=SPIKE, buff=0.05, stroke_width=2)
            lbl = Text("Action\nPotential!", font="Monospace",
                       font_size=14, color=SPIKE)
            lbl.next_to(arrow, RIGHT, buff=0.05)
            self.play(GrowArrow(arrow), Write(lbl))

        self.wait(2.5)
        self.play(FadeOut(VGroup(ax, x_label, y_label, thresh_line, thresh_lbl,
                                  rest_line, rest_lbl, trace, spike_lines,
                                  heading)))
        if spikes:
            self.play(FadeOut(VGroup(arrow, lbl)))

    # ── 5. Parameter effects ──────────────────────────────────────────────────
    def play_parameter_effects(self):
        heading = Text("How Parameters Affect Firing Rate",
                       font="Monospace", font_size=24, color=TEXT_C)
        heading.to_edge(UP, buff=0.3)
        self.play(Write(heading))

        configs = [
            dict(label="Low  I = 1.5 nA", I_ext=1.5, color="#3fb950"),
            dict(label="Med  I = 2.0 nA", I_ext=2.0, color=ACCENT),
            dict(label="High I = 3.0 nA", I_ext=3.0, color=SPIKE),
        ]

        ax = Axes(
            x_range=[0, 0.45, 0.1],
            y_range=[-80, -48, 5],
            x_length=10,
            y_length=3.8,
            axis_config={"color": DIM, "stroke_width": 1.2,
                         "include_tip": True, "tip_length": 0.12},
        )
        ax.shift(DOWN * 0.8)
        x_label = ax.get_x_axis_label(
            Text("Time (s)", font="Monospace", font_size=16, color=DIM),
            edge=RIGHT, direction=DOWN)

        thresh_line = ax.get_horizontal_line(
            ax.c2p(0.45, -55), color=THRESH,
            line_func=DashedLine, stroke_width=1.2)

        self.play(Create(ax), Write(x_label), Create(thresh_line))

        legend = VGroup()
        traces  = VGroup()
        for k, cfg in enumerate(configs):
            t_arr, V, _ = simulate_lif(t_end=0.45, dt=0.0002,
                                        I_ext=cfg["I_ext"])
            step = max(1, len(t_arr) // 800)
            pts  = [ax.c2p(t_arr[i], V[i]) for i in range(0, len(t_arr), step)]
            tr   = VMobject(color=cfg["color"], stroke_width=2)
            tr.set_points_smoothly(pts)
            traces.add(tr)

            dot = Dot(color=cfg["color"], radius=0.08)
            lbl = Text(cfg["label"], font="Monospace", font_size=14,
                       color=cfg["color"])
            row = VGroup(dot, lbl).arrange(RIGHT, buff=0.15)
            legend.add(row)

        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        legend.to_corner(UL, buff=0.9).shift(DOWN * 1.5)

        for tr, leg in zip(traces, legend):
            self.play(Create(tr, run_time=2, rate_func=linear), FadeIn(leg))

        note = Text("Higher current → more spikes → higher firing rate",
                    font="Monospace", font_size=16, color=DIM)
        note.to_edge(DOWN, buff=0.3)
        self.play(Write(note))
        self.wait(3)
        self.play(FadeOut(VGroup(ax, x_label, thresh_line, traces,
                                  legend, note, heading)))

    # ── 6. Outro ──────────────────────────────────────────────────────────────
    def play_outro(self):
        title = Text("LIF Neuron — Key Takeaways",
                     font="Monospace", font_size=30, color=ACCENT)
        title.to_edge(UP, buff=0.5)
        self.play(Write(title))

        points = [
            (ACCENT, "Integrate:",  "membrane potential rises with input current"),
            (REST,   "Leak:",       "voltage passively decays toward resting potential"),
            (THRESH, "Threshold:",  "spike fires when V crosses V_thresh"),
            (SPIKE,  "Reset:",      "after spike, V resets and refractory period begins"),
            (DIM,    "Rate code:",  "firing frequency encodes input strength"),
        ]

        items = VGroup()
        for color, bold, detail in points:
            b = Text(bold,   font="Monospace", font_size=20, color=color,
                     weight=BOLD)
            d = Text(detail, font="Monospace", font_size=18, color=TEXT_C)
            row = VGroup(b, d).arrange(RIGHT, buff=0.25, aligned_edge=UP)
            items.add(row)

        items.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        items.next_to(title, DOWN, buff=0.5)

        for item in items:
            self.play(FadeIn(item, shift=RIGHT * 0.3), run_time=0.5)
            self.wait(0.3)

        self.wait(3)
        self.play(FadeOut(VGroup(title, items)))

        fin = Text("The LIF model is the foundation of\nspiking neural network simulations.",
                   font="Monospace", font_size=24, color=ACCENT,
                   line_spacing=1.4)
        self.play(Write(fin))
        self.wait(2.5)
        self.play(FadeOut(fin))