from manim import *
import random


class SmoothScrollingSpikeTrain(Scene):
    def construct(self):
        title = Text("Rate Coding").to_edge(UP)
        self.play(Write(title))

        # 1. Visual Elements Setup
        pixel_box = Square(side_length=2, fill_opacity=1, fill_color=BLACK, stroke_color=BLUE)
        # pixel_box.shift(LEFT * 4)
        pixel_label = Text("Pixel", font_size=48).next_to(pixel_box, UP)
        
        # Continuous Intensity Tracker
        intensity = ValueTracker(0)
        
        # Link background color change directly to the intensity value dynamically
        pixel_box.add_updater(lambda m: m.set_fill(color=WHITE, opacity=intensity.get_value() / 255.0))
        intensity_text = always_redraw(lambda: Text(f"Intensity: {int(intensity.get_value())}", font_size=36).next_to(pixel_box, DOWN))

        # The Timeline Window
        timeline = NumberLine(x_range=[0, 10, 1], length=7, include_numbers=False, include_ticks=False)
        timeline.shift(RIGHT * 2.5)
        timeline.shift(DOWN)
        timeline_label = Text("spike train" ,font_size=30).next_to(timeline, DOWN)
        
        gen_line = DashedLine(
            start=timeline.get_left() + UP * 2,
            end=timeline.get_left(),
            color=RED
        )
        #gen_label = Text("Spike Generator", font_size=10, color=RED).next_to(gen_line, DOWN)
        mask = Rectangle(
            width=0.5,                # narrow bar
            height=gen_line.height*2, # tall enough to cover spikes
            fill_color=BLACK,
            fill_opacity=1,
            stroke_opacity=0
        )
        mask.next_to(timeline.get_right(), RIGHT, buff=-0.1)

        self.play(Create(pixel_box), FadeIn(pixel_label), FadeIn(intensity_text))
        self.play(pixel_box.animate.shift(LEFT * 4),pixel_label.animate.shift(LEFT*4))
        self.play(Create(timeline), FadeIn(timeline_label), Create(gen_line))
        self.wait(0.5)

        # 2. Scrolling & Smooth Generation Logic
        moving_spikes = VGroup()
        self.add(moving_spikes)
        self.add(mask)

        self.last_spike_time = 0 
        
        def scroll_and_generate_smooth(mob, dt):
            scroll_speed = 1
            
            # Step A: Move all existing spikes to the right smoothly
            for spike in mob:
                spike.shift(RIGHT * scroll_speed * dt)
                
            # Step B: Remove spikes that move past the timeline window
            for spike in mob:
                if spike.get_center()[0] > timeline.get_right()[0]:
                    mob.remove(spike)
            
            # Step C: Read the current interpolated intensity value
            current_intensity = intensity.get_value()
            if current_intensity < 5:  # Safe lower bound threshold for silencing
                return 
                
            # Maps intensity smoothly from 0 to 255 into a generation interval window
            min_interval = interpolate(0.8, 0.08, current_intensity / 255.0)
            
            self.last_spike_time += dt
            
            # If the smooth waiting interval criteria is met, spawn a new spike
            if self.last_spike_time >= min_interval:
                jitter = random.uniform(-0.01, 0.01) # Subtle noise for biological realism
                if self.last_spike_time >= min_interval + jitter:
                    new_spike = Line(
                        start=timeline.get_left() + UP * 1.6,
                        end=timeline.get_left(),
                        color=YELLOW,
                        stroke_width=4
                    )
                    mob.add(new_spike)
                    self.last_spike_time = 0 

        # Attach the live frame-by-frame continuous updater
        moving_spikes.add_updater(scroll_and_generate_smooth)

        # Phase 1: Hold at 0 intensity (Silent state)
        self.wait(5)

        # Phase 2: Smoothly ramp intensity from 0 up to 255 continuously over 6 seconds
        # The pixel box color and spike density update step-free during this runtime
        self.play(
            intensity.animate.set_value(127),
            run_time=10.0,
            rate_func=rush_from # Natural acceleration profile
        )

        self.wait(5)
        self.play(
            intensity.animate.set_value(255),
            run_time=6.0,
            rate_func=there_and_back_with_pause,
            pause_ratio=0.5
            )

        # Phase 3: Maintain maximum saturation to showcase maximum spike density
        self.wait(10) 

        # Clean up updater
        moving_spikes.remove_updater(scroll_and_generate_smooth)
        pixel_box.clear_updaters()
        #self.wait(1)