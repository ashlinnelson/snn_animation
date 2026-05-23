from manim import *

class LateralInhibitionHomeostasis(Scene):
    def construct(self):

        # 1. Setup Neurons and Voltage Bars
        neurons = VGroup(*[Circle(radius=0.5, color=BLUE, fill_opacity=0.2) for _ in range(3)])
        neurons.arrange(RIGHT, buff=2).shift(DOWN * 1.5)
        
        # Voltage bars (Rectangles that will grow)
        voltages = VGroup(*[Rectangle(width=0.4, height=0.1, color=YELLOW, fill_opacity=1) for _ in range(3)])
        for v, n in zip(voltages, neurons):
            v.next_to(n, UP, buff=0.5)

        # Threshold lines
        thresholds = VGroup(*[DashedLine(start=LEFT*0.4, end=RIGHT*0.4, color=RED) for _ in range(3)])
        for t, v in zip(thresholds, voltages):
            t.move_to(v.get_bottom() + UP * 2) # Threshold is 2 units high

        self.play(FadeIn(neurons), FadeIn(voltages), Create(thresholds))
        self.wait(1)

        # 2. Accumulate Voltage (Neurons integrate input)
        # Neuron 1 (Middle) gets the most input, Neuron 0 and 2 get less
        self.play(
            voltages[0].animate.stretch_to_fit_height(1.2).align_to(voltages[0], DOWN),
            voltages[1].animate.stretch_to_fit_height(2.0).align_to(voltages[1], DOWN), # Reaches threshold!
            voltages[2].animate.stretch_to_fit_height(0.8).align_to(voltages[2], DOWN),
            run_time=2,
            rate_func=linear
        )

        # 3. Firing & Lateral Inhibition
        # Neuron 1 spikes
        self.play(Flash(neurons[1], color=YELLOW, line_length=0.4, flash_radius=0.7))
        self.play(neurons[1].animate.set_fill(YELLOW, opacity=0.8), run_time=0.2)
        
        # Inhibition waves shoot out
        inhibition_left = CurvedArrow(neurons[1].get_left(), neurons[0].get_right(), color=RED, angle=TAU/4)
        inhibition_right = CurvedArrow(neurons[1].get_right(), neurons[2].get_left(), color=RED, angle=-TAU/4)
        
        self.play(Create(inhibition_left), Create(inhibition_right))
        
        title = Text("Lateral Inhibition").next_to(neurons[1], DOWN, buff=0.6)
        self.play(FadeIn(title), runtime = 0.5)
        
        # Neighbors' voltages crash
        self.play(
            voltages[0].animate.stretch_to_fit_height(0.1).align_to(voltages[0], DOWN).set_color(GRAY),
            voltages[2].animate.stretch_to_fit_height(0.1).align_to(voltages[2], DOWN).set_color(GRAY),
            run_time=0.5
        )
        self.play(FadeOut(title))

        # 4. Homeostasis (Winner's threshold increases)
        homeostasis_label = Text("Adaptive Threshold").next_to(thresholds[1], UP, buff=0.6)        
        self.play(
            voltages[1].animate.stretch_to_fit_height(0.1).align_to(voltages[1], DOWN), # Winner resets
            neurons[1].animate.set_fill(BLUE, opacity=0.2), # Neuron dims
            FadeOut(inhibition_left), FadeOut(inhibition_right),
            run_time=0.5
        )
        self.play(Flash(thresholds[1], color=RED, line_length=0.4, flash_radius=0.4))
        self.play(FadeIn(homeostasis_label), run_time=0.5)
        # Move the threshold up
        self.play(
            thresholds[1].animate.shift(UP * 0.5),
            homeostasis_label.animate.shift(UP*0.5)
        )
        self.wait(2)
