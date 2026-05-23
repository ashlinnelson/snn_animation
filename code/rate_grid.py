from manim import *
import random

class GridScrollingSpikeTrain(Scene):
    def construct(self):
        title = Text("Rate Coding: Pixel Grid").to_edge(UP)
        self.play(Write(title))

        # --- Configuration ---
        ROWS = 3
        COLS = 3
        NUM_PIXELS = ROWS * COLS
        
        # --- 1. Visual Elements Setup ---
        
        # Create Pixel Grid
        grid = VGroup()
        pixels = []
        trackers = []
        
        for i in range(NUM_PIXELS):
            pixel = Square(side_length=0.8, fill_opacity=1, fill_color=BLACK, stroke_color=BLUE)
            tracker = ValueTracker(0)
            
            # Use default argument in lambda to bind the current tracker to the updater
            pixel.add_updater(lambda m, t=tracker: m.set_fill(color=WHITE, opacity=t.get_value() / 255.0))
            
            pixels.append(pixel)
            trackers.append(tracker)
            grid.add(pixel)
            
        grid.arrange_in_grid(rows=ROWS, cols=COLS, buff=0.1)
        grid.shift(DOWN*0.4)
        grid_label = Text("Input Image", font_size=30).next_to(grid, UP)

        # Create Timelines Column
        timelines_group = VGroup()
        timelines = []
        gen_lines = []
        masks = []
        
        for i in range(NUM_PIXELS):
            timeline = NumberLine(x_range=[0, 10, 1], length=6, include_numbers=False, include_ticks=False)
            
            # SHORTER GENERATOR LINE to fit tight spacing
            gen_line = DashedLine(
                start=timeline.get_left() + UP * 0.30,
                end=timeline.get_left(),
                color=RED
            )
            mask = Rectangle(
                width=0.5,                # narrow bar
                height=gen_line.height, # tall enough to cover spikes
                fill_color=BLACK,
                fill_opacity=1,
                stroke_opacity=0
            ).set_z_index(1)
            mask.next_to(timeline.get_right(), RIGHT + UP*0.30, buff=-0.1)

            timelines.append(timeline)
            gen_lines.append(gen_line)
            masks.append(mask)
            timelines_group.add(VGroup(timeline, gen_line, mask))
            
        # TIGHTER BUFFER to keep the column height manageable
        timelines_group.arrange(DOWN, buff=0.15)
        timelines_group.to_edge(RIGHT, buff=1.0)
        
        # Shift the whole group down slightly if it clashes with the title
        timelines_group.shift(DOWN * 0.4)
        
        timelines_label = Text("Spike Trains", font_size=30).next_to(timelines_group, UP)

        self.play(FadeIn(grid), FadeIn(grid_label))
        self.play(grid.animate.to_edge(LEFT, buff=2), grid_label.animate.to_edge(LEFT, buff=2))
        self.play(Create(timelines_group), FadeIn(timelines_label))
        # self.wait(0.5)
        
        # --- 1.5 Create Translucent Curved Connection Arrows ---
        connections = VGroup()
        
        # zip() lets us pair up each pixel with its corresponding timeline
        for pixel, timeline in zip(pixels, timelines):
            
            conn_line = CurvedArrow(
                start_point=pixel.get_center(),
                end_point=timeline.get_left() + UP * 0.15, 
                angle=-TAU/8,  
                color=BLUE,         # Use 'color' instead of 'stroke_color' to color both line and tip
                stroke_width=5,
                tip_length=0.15     # Added this back to keep the arrowhead from getting too fat!
            )
            
            # 1. Make the line itself translucent (without filling the inside area)
            conn_line.set_stroke(opacity=0.4)
            
            # 2. Target the arrowhead specifically and make it translucent
            conn_line.get_tip().set_opacity(0.4)
            
            connections.add(conn_line)
            
        # Push the arrows to the background so they don't draw over your pixels or masks
        connections.set_z_index(-1)
        
        self.play(Create(connections), run_time=1.5, lag_ratio=0.1)
        self.wait(0.5)

        # --- 2. Scrolling & Smooth Generation Logic ---
        
        def create_spike_updater(tracker, timeline):
            state = {"last_spike_time": 0} 
            
            def scroll_and_generate_smooth(mob, dt):
                scroll_speed = 1.5
                
                # Step A: Move all existing spikes to the right smoothly
                for spike in mob:
                    spike.shift(RIGHT * scroll_speed * dt)
                    
                # Step B: Remove spikes that move past the timeline window
                for spike in list(mob): 
                    if spike.get_center()[0] > timeline.get_right()[0]:
                        mob.remove(spike)
                
                # Step C: Read the current interpolated intensity value
                current_intensity = tracker.get_value()
                if current_intensity < 5:
                    return 
                    
                min_interval = interpolate(0.8, 0.08, current_intensity / 255.0)
                state["last_spike_time"] += dt
                
                if state["last_spike_time"] >= min_interval:
                    jitter = random.uniform(-0.01, 0.01) 
                    if state["last_spike_time"] >= min_interval + jitter:
                        
                        # SHORTER SPIKE LINE
                        new_spike = Line(
                            start=timeline.get_left() + UP * 0.24,
                            end=timeline.get_left(),
                            color=YELLOW,
                            stroke_width=3
                        )
                        mob.add(new_spike)
                        state["last_spike_time"] = 0 
                        
            return scroll_and_generate_smooth

        spike_groups = VGroup()
        for i in range(NUM_PIXELS):
            moving_spikes = VGroup()
            updater = create_spike_updater(trackers[i], timelines[i])
            moving_spikes.add_updater(updater)
            spike_groups.add(moving_spikes)
            
        self.add(spike_groups)

        # --- Phase 1: Hold at 0 intensity ---
        # self.wait(2)

        # --- Phase 2: Animate intensities independently ---
        animations = []
        for i, tracker in enumerate(trackers):
            target_intensity = random.randint(100, 255)
            anim = tracker.animate.set_value(target_intensity)
            animations.append(anim)

        self.play(AnimationGroup(*animations, lag_ratio=0.2, run_time=4.0))

        # --- Phase 3: Maintain ---
        self.wait(4)

        # --- Phase 4: Ramp back down to zero ---
        down_animations = [tracker.animate.set_value(0) for tracker in trackers]
        self.play(AnimationGroup(*down_animations, lag_ratio=0.1, run_time=3.0))
        
        self.wait(2)

        # Clean up updaters
        for group in spike_groups:
            group.clear_updaters()
        for pixel in pixels:
            pixel.clear_updaters()