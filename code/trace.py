from manim import *
import numpy as np

class TraceSTDP(Scene):
    def construct(self):
        # ---------------------------------------------------------
        # PART 1: THE SETUP (Neurons + Graph)
        # ---------------------------------------------------------
        
        # 1. Top Half: Neurons
        neuron_group = VGroup()
        neuron_pre = Circle(radius=0.5, color=BLUE, fill_opacity=0.2).move_to(UP * 2 + LEFT * 4)
        neuron_post = Circle(radius=0.5, color=RED, fill_opacity=0.2).move_to(UP * 2 + RIGHT * 4)
        
        label_pre = Text("Pre", font_size=30).next_to(neuron_pre, UP)
        label_post = Text("Post", font_size=30).next_to(neuron_post, UP)
        
        synapse = Line(neuron_pre.get_right(), neuron_post.get_left(), color=WHITE, stroke_width=4)
        weight_label = MathTex("w").next_to(synapse, UP)
        
        neuron_group.add(neuron_pre, neuron_post, label_pre, label_post, synapse, weight_label)
        
        # 2. Bottom Half: Trace Graph
        ax = Axes(
            x_range=[0, 8, 1],
            y_range=[0, 1.2, 0.2],
            x_length=8,
            y_length=3,
            axis_config={"include_numbers": False, 'tip_shape': StealthTip},
            tips=True
        ).move_to(DOWN * 1.5)
        

        x_axis = ax.get_axis(0)
        y_axis = ax.get_axis(1)

        x_label = MathTex("Time", font_size=24)
        y_label = MathTex("x_{pre}", font_size=24)

        # Position labels manually
        x_label.next_to(x_axis, DOWN)
        y_label.next_to(y_axis, LEFT)

        # The Target Threshold (x_tar) - FIXED LINE
        x_tar_val = 0.4
        x_tar_line = DashedLine(
            start=ax.c2p(0, x_tar_val), 
            end=ax.c2p(8, x_tar_val), 
            color=GRAY
        )
        x_tar_label = MathTex("x_{tar}").next_to(x_tar_line, RIGHT).set_color(GRAY)
        
        self.play(FadeIn(neuron_group))
        self.play(Create(ax), Write(x_label), Write(y_label))
        self.play(Create(x_tar_line), Write(x_tar_label))
        self.wait(1)

        # ---------------------------------------------------------
        # PART 2: DEFINING THE CONTINUOUS TRACE SEGMENTS
        # ---------------------------------------------------------
        
        # The mathematical decay function
        decay_func = lambda x: np.exp(-(x-1))
        
        # We split the graph into pieces, but we will draw them continuously
        trace_flat   = ax.plot(lambda x: 0, x_range=[0, 1], color=YELLOW)
        trace_jump   = Line(ax.c2p(1, 0), ax.c2p(1, 1), color=YELLOW)
        trace_1_to_2 = ax.plot(decay_func, x_range=[1, 1.5], color=YELLOW)
        trace_2_to_5 = ax.plot(decay_func, x_range=[1.5, 5], color=YELLOW)
        trace_5_to_8 = ax.plot(decay_func, x_range=[5, 8], color=YELLOW)

        # ---------------------------------------------------------
        # PART 3: THE ANIMATION SEQUENCE
        # ---------------------------------------------------------

        # Pre-spike travels and trace jumps
        spike_pre = Dot(color=YELLOW, radius=0.1).move_to(neuron_pre.get_right())
        
        self.play(Flash(neuron_pre, color=BLUE, line_length=0.5, flash_radius=0.7))
        self.play(FadeIn(spike_pre, run_time=0.2))
        self.play(
            MoveAlongPath(spike_pre, synapse, run_time=0.5, rate_func=linear),
            Create(trace_flat, run_time=0.5, rate_func=linear)
        )
        self.play(
            FadeOut(spike_pre, run_time=0.1),
            Create(trace_jump, run_time=0.1)
        )
        explain_text = Tex("Pre-spike arrives $\\rightarrow$ $x_{pre}$ jumps by 1", font_size = 28).next_to(synapse, DOWN*3)
        self.play(Write(explain_text, run_time=1))
        self.play(Flash(ax.c2p(1, 1), color=YELLOW, line_length=0.2))
        self.play(FadeOut(explain_text), run_time=0.5)


        # --- EVENT 1: EARLY POST-SPIKE AT t=2 ---
        dot_early = Dot(ax.c2p(1.5, decay_func(1.5)), color=GREEN)
        weight_up = MathTex("w \\uparrow").next_to(synapse, UP).set_color(GREEN)
        
        explain_text = Tex("$x_{pre}$ slowly decays", font_size=36).next_to(ax, UP)

        # Draw from t=1 to t=2
        self.play(Write(explain_text, run_time=1))
        self.play(Create(trace_1_to_2), run_time=3, rate_func=linear)
        self.play(FadeOut(explain_text))

        explain_text = Tex("Post Neuron spikes", font_size=28).next_to(neuron_post, DOWN)

        self.play(FadeIn(dot_early, run_time=0.2),
            Write(explain_text),
            Flash(neuron_post, color=RED, line_length=0.5, flash_radius=0.7))
        self.wait(2)
        self.play(FadeOut(explain_text))

        explain_text = Tex("Post-spike while $x_{pre} > x_{tar}$ $\\rightarrow$ Weight Increases", font_size = 32).next_to(synapse, DOWN*3)
        self.play(Write(explain_text))
        
        self.play(Transform(weight_label, weight_up),
            synapse.animate.set_stroke(width=8, color=GREEN))
        self.play(FadeOut(explain_text))
        self.wait(2)



        # Notice we play the visual effects SIMULTANEOUSLY with the next drawing phase
        self.play(
            Create(trace_2_to_5),                            # The curve keeps drawing!
            run_time=8,                                      # 3 seconds to travel from 2 to 5
            rate_func=linear                                 # Maintains constant speed
        )

        # --- EVENT 2: LATE POST-SPIKE AT t=5 ---
        dot_late = Dot(ax.c2p(5, decay_func(5)), color=RED)
        weight_down = MathTex("w \\downarrow").next_to(synapse, UP).set_color(RED)
        weak_synapse = DashedLine(neuron_pre.get_right(), neuron_post.get_left(), color=RED, stroke_width=2)

        self.play(FadeIn(dot_late, run_time=0.2),
            Flash(neuron_post, color=RED, line_length=0.5, flash_radius=0.7))
        explain_text = Tex("Post-spike while $x_{pre} < x_{tar}$ $\\rightarrow$ Weight Decreases", font_size = 32).next_to(synapse, DOWN*3)
        self.play(Write(explain_text),
            Transform(synapse, weak_synapse),                # Synapse gets weaker
            Transform(weight_label, weight_down))
        self.wait(2)

        # Same trick: visuals play while the final curve segment finishes
        self.play(
            Create(trace_5_to_8),
            run_time=3,                                      # 3 seconds to travel from 5 to 8
            rate_func=linear
        )
        
        self.wait(2)