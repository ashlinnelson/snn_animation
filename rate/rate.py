from manim import *
import random

class ScrollingSpikeTrain(Scene):
    def construct(self):
        title = Text("Rate Coding: Spikes Moving Left to Right").to_edge(UP)
        self.play(Write(title))

        # 1. Visual Elements Setup
        # The Input Pixel
        pixel_box = Square(side_length=2, fill_opacity=1, fill_color=BLACK, stroke_color=WHITE)
        pixel_box.shift(LEFT * 4)
        pixel_label = Text("Pixel").next_to(pixel_box, UP)
        
        # Intensity Tracker
        intensity = ValueTracker(0)
        intensity_text = always_redraw(lambda: Text(f"Intensity: {int(intensity.get_value())}").next_to(pixel_box, DOWN))

        # The Timeline Window (where spikes will scroll)
        timeline = NumberLine(x_range=[0, 10, 1], length=7, include_numbers=False)
        timeline.shift(RIGHT * 2.5)
        timeline_label = Text("Time (Spike Train)").next_to(timeline, UP)
        
        # Generator Line (the point on the left where spikes are born)
        gen_line = DashedLine(
            start=timeline.get_left() + UP * 0.6,
            end=timeline.get_left() + DOWN * 0.6,
            color=RED
        )
        gen_label = Text("Spike Generator", font_size=14, color=RED).next_to(gen_line, DOWN)

        self.play(FadeIn(pixel_box), FadeIn(pixel_label), FadeIn(intensity_text))
        self.play(Create(timeline), FadeIn(timeline_label), Create(gen_line), FadeIn(gen_label))
        self.wait(0.5)

        # 2. Scrolling & Dynamic Generation Logic
        moving_spikes = VGroup()
        self.add(moving_spikes)

        # We track time manually inside the updater to handle generation intervals
        self.last_spike_time = 0 
        
        def scroll_and_generate(mob, dt):
            # Speed of the scrolling spikes (units per second)
            scroll_speed = 1.0 
            
            # Step A: Move all existing spikes to the right
            for spike in mob:
                spike.shift(RIGHT * scroll_speed * dt)
                
            # Step B: Remove spikes that scroll past the end of the timeline window
            for spike in mob:
                if spike.get_center()[0] > timeline.get_right()[0]:
                    mob.remove(spike)
            
            # Step C: Determine firing probability based on current pixel intensity
            # Higher intensity = lower required interval between spikes
            current_intensity = intensity.get_value()
            if current_intensity == 0:
                return # No spikes generated when dark
                
            # Map intensity (0-255) to a minimum waiting interval between spikes (seconds)
            # Max intensity fires frequently; low intensity fires sparsely
            min_interval = interpolate(0.6, 0.08, current_intensity / 255.0)
            
            # Accumulate time elapsed since last spike creation
            self.last_spike_time += dt
            
            # If enough time has passed, generate a new spike at the red generator line
            if self.last_spike_time >= min_interval:
                # Add a tiny bit of biological noise/jitter so it doesn't look purely mechanical
                jitter = random.uniform(-0.02, 0.02)
                if self.last_spike_time >= min_interval + jitter:
                    new_spike = Line(
                        start=timeline.get_left() + UP * 0.4,
                        end=timeline.get_left() + DOWN * 0.4,
                        color=YELLOW,
                        stroke_width=4
                    )
                    mob.add(new_spike)
                    self.last_spike_time = 0 # Reset interval clock

        # Attach the live frame-by-frame scrolling updater
        moving_spikes.add_updater(scroll_and_generate)

        # Phase 1: Keep it dark (0 intensity) - No spikes should appear
        self.wait(2)

        # Phase 2: Transition to Low Intensity (75) - Sparse spikes start scrolling
        self.play(
            pixel_box.animate.set_fill(color=GRAY, opacity=0.3),
            intensity.animate.set_value(75),
            run_time=1.5
        )
        self.wait(4) # Let them scroll across the screen

        # Phase 3: Transition to High Intensity (255) - Burst of dense spikes enters
        self.play(
            pixel_box.animate.set_fill(color=WHITE, opacity=1),
            intensity.animate.set_value(255),
            run_time=1.5
        )
        self.wait(5) # Watch the dense spike train scroll through

        # Clean up updater at the end of the scene
        moving_spikes.remove_updater(scroll_and_generate)
        self.wait(1)