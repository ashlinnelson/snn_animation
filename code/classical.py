from manim import *

class ClassicalSTDP(Scene):
    def construct(self):

        # Create Neurons (Pre and Post)
        neuron_pre = Circle(radius=0.6, color=BLUE, fill_opacity=0.2).shift(LEFT * 3)
        neuron_post = Circle(radius=0.6, color=RED, fill_opacity=0.2).shift(RIGHT * 3)
        
        label_pre = Text("Pre", font_size=36).next_to(neuron_pre, UP)
        label_post = Text("Post", font_size=36).next_to(neuron_post, UP)
        
        # Create the synapse connection
        synapse = Line(neuron_pre.get_right(), neuron_post.get_left(), color=WHITE, stroke_width=4)
        
        # Create the weight label
        weight_label = MathTex("w").next_to(synapse, UP)
        
        # Group setup elements and animate them onto the screen
        self.play(Create(neuron_pre), Create(neuron_post))
        self.play(FadeIn(label_pre, label_post))
        self.play(Create(synapse))
        self.play(Write(weight_label))
        self.wait(1)

        # ---------------------------------------------------------
        # Pre fires before Post
        # ---------------------------------------------------------
        
        ltp_text = Tex("Pre fires before Post ($\\Delta t > 0$) $\\rightarrow$ ", "LTP").to_edge(DOWN)
        ltp_text[1].set_color(GREEN)
        self.play(Write(ltp_text, run_time=0.5))
        self.wait(2)
        
        # 1. Pre fires (Spike travels)
        spike_ltp = Dot(color=YELLOW, radius=0.1)
        spike_ltp.move_to(neuron_pre.get_right())
        
        self.play(Flash(neuron_pre, color=BLUE, line_length=0.5, flash_radius=0.7))
        self.play(FadeIn(spike_ltp, run_time=0.2))
        self.play(MoveAlongPath(spike_ltp, synapse, run_time=1.0, rate_func=linear))
        self.play(FadeOut(spike_ltp, run_time=0.2))
        
        # 2. Post fires immediately after
        self.play(Flash(neuron_post, color=RED, line_length=0.5, flash_radius=0.7))
        self.play(neuron_post.animate.set_fill(opacity=0.6), run_time=0.2)
        self.play(neuron_post.animate.set_fill(opacity=0.2), run_time=0.2)
        
        # 3. Synapse gets stronger
        weight_label_ltp = MathTex("w \\uparrow").next_to(synapse, UP).set_color(GREEN)
        self.play(
            synapse.animate.set_stroke(width=10, color=GREEN),
            Transform(weight_label, weight_label_ltp)
        )
        self.wait(5)
        
        # Reset
        self.play(
            FadeOut(ltp_text),
            synapse.animate.set_stroke(width=4, color=WHITE),
            Transform(weight_label, MathTex("w").next_to(synapse, UP).set_color(WHITE))
        )
        self.wait(2)

        # ---------------------------------------------------------
        # Post fires before Pre
        # ---------------------------------------------------------
        
        ltd_text = Tex("Post fires before Pre ($\\Delta t < 0$) $\\rightarrow$ ", "LTD").to_edge(DOWN)
        ltd_text[1].set_color(RED)
        self.play(Write(ltd_text, run_time=0.5))
        self.wait(2)
        
        # 1. Post fires FIRST
        self.play(Flash(neuron_post, color=RED, line_length=0.5, flash_radius=0.7))
        self.play(neuron_post.animate.set_fill(opacity=0.6), run_time=0.2)
        self.play(neuron_post.animate.set_fill(opacity=0.2), run_time=0.2)
        
        self.wait(1) # Short delay
        
        # 2. Pre fires LATE (Spike travels)
        spike_ltd = Dot(color=YELLOW, radius=0.1)
        spike_ltd.move_to(neuron_pre.get_right())
        
        self.play(Flash(neuron_pre, color=BLUE, line_length=0.5, flash_radius=0.7))
        self.play(FadeIn(spike_ltd, run_time=0.2))
        self.play(MoveAlongPath(spike_ltd, synapse, run_time=1.0, rate_func=linear))
        self.play(FadeOut(spike_ltd, run_time=0.2))
        
        # 3. Synapse gets weaker
        weight_label_ltd = MathTex("w \\downarrow").next_to(synapse, UP).set_color(RED)
        
        weak_synapse = DashedLine(neuron_pre.get_right(), neuron_post.get_left(), color=RED, stroke_width=2)
        
        self.play(
            Transform(synapse, weak_synapse),
            Transform(weight_label, weight_label_ltd)
        )
        self.wait(3)