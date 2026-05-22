from manim import *
import numpy as np

class RateCoding(Scene):
    def construct(self):
        # 1. Setup the visual elements
        title = Text("Rate Coding: Pixel Intensity to Spikes").to_edge(UP)
        self.play(Write(title))

        # The Pixel
        pixel_box = Square(side_length=2, fill_opacity=1, fill_color=BLACK, stroke_color=WHITE)
        pixel_box.shift(LEFT * 4)
        pixel_label = Text("Pixel").next_to(pixel_box, UP)
        
        # The Intensity Value (ValueTracker allows continuous updating)
        intensity = ValueTracker(0)
        intensity_text = always_redraw(lambda: Text(f"Intensity: {int(intensity.get_value())}").next_to(pixel_box, DOWN))

        # The Spike Train Timeline
        timeline = NumberLine(x_range=[0, 10, 1], length=8, include_numbers=False)
        timeline.shift(RIGHT * 2)
        timeline_label = Text("Time (Spike Train)").next_to(timeline, UP)

        self.play(FadeIn(pixel_box), FadeIn(pixel_label), FadeIn(intensity_text))
        self.play(Create(timeline), FadeIn(timeline_label))
        self.wait(1)

        # 2. Animate the Pixel Intensity rising and generating spikes
        # We will generate spikes across 10 "time steps" based on the intensity
        spikes = VGroup()
        
        def create_spike(x_pos):
            spike = Line(start=UP*0.5, end=DOWN*0.5, color=YELLOW).move_to(timeline.number_to_point(x_pos))
            return spike

        # Phase 1: Low Intensity (Dark Gray, Few Spikes)
        self.play(
            pixel_box.animate.set_fill(color=GRAY, opacity=0.3),
            intensity.animate.set_value(75),
            run_time=1
        )
        for t in [1.5, 4.2, 8.1]: # Sparse spikes
            spike = create_spike(t)
            spikes.add(spike)
            self.play(Create(spike), run_time=0.2)
        self.wait(1)

        # Phase 2: High Intensity (White, Dense Spikes)
        self.play(
            pixel_box.animate.set_fill(color=WHITE, opacity=1),
            intensity.animate.set_value(255),
            run_time=1
        )
        for t in [0.5, 1.2, 2.0, 2.8, 3.5, 4.5, 5.2, 6.0, 7.1, 7.8, 8.5, 9.5]: # Dense spikes
            if not any(abs(t - s.get_center()[0]) < 0.1 for s in spikes): # Avoid overlapping old spikes visually
                spike = create_spike(t)
                spikes.add(spike)
                self.play(Create(spike), run_time=0.1)
        
        self.wait(2)
