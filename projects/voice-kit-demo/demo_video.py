"""
Manim Voice Kit — Demo Video.

A meta-demo: a narrated animated video explaining how to make narrated
animated videos with this very repo. Showcases multiple voices and languages.

Render:  uv run manim render -ql projects/voice-kit-demo/demo_video.py VoiceKitDemo
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path so kokoro_service is importable
_project_root = str(Path(__file__).resolve().parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from manim import *
from manim_voiceover import VoiceoverScene
from kokoro_service import KokoroService

# ── Colour palette ────────────────────────────────────────────────
BG       = "#F5EFE6"
TEXTDARK = "#2C2421"
TEXTSEC  = "#4A4340"
TEXTMUTE = "#8A7B70"
CORAL    = "#E07850"
GOLD     = "#A66C00"
GREEN    = "#5A8A5A"
BLUE     = "#5B8DB8"
PURPLE   = "#7B68AE"
TEAL     = "#4A9B8E"

FONT = "Arial"


class VoiceKitDemo(VoiceoverScene):
    def construct(self):
        self.camera.background_color = BG

        # Start with default English voice
        self.set_speech_service(KokoroService(voice="puck"))

        self.scene_1_hook()
        self.clear_scene()
        self.scene_2_workflow()
        self.clear_scene()
        self.scene_3_audio_first()
        self.clear_scene()
        self.scene_3b_math()
        self.clear_scene()
        self.scene_4_voices()
        self.clear_scene()
        self.scene_5_closer()

    # ── Helpers ────────────────────────────────────────────────────

    def clear_scene(self):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        self.wait(0.3)

    def pause(self, duration=0.6):
        self.wait(duration)

    def safe_wait(self, t):
        self.wait(max(0.05, t))

    def use_voice(self, voice):
        """Switch voice — language auto-detected from voice prefix."""
        self.set_speech_service(KokoroService(voice=voice))

    # ── Scene 1: Hook ─────────────────────────────────────────────

    def scene_1_hook(self):
        title = Text("Manim Voice Kit", font=FONT, font_size=52,
                      color=TEXTDARK, weight=BOLD)
        subtitle = Text("narrated animations, locally", font=FONT,
                        font_size=24, color=TEXTSEC)
        title_group = VGroup(title, subtitle).arrange(DOWN, buff=0.3)
        title_group.move_to(UP * 0.5)

        with self.voiceover(
            text="What if you could make animated explainer videos just by describing what you want?"
        ) as tracker:
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)
            self.play(FadeIn(subtitle, shift=UP * 0.2), run_time=0.6)
            self.play(Circumscribe(title[0][6:15], color=CORAL, buff=0.05,
                                    time_width=2), run_time=1.5)
            self.safe_wait(tracker.duration - 3.1)

        self.pause()

        # Three icon row: brief → agent → video
        icons = VGroup()
        labels_text = ["brief.md", "AI Agent", "video.mp4"]
        colors = [CORAL, GOLD, GREEN]
        for i, (label, col) in enumerate(zip(labels_text, colors)):
            box = RoundedRectangle(
                corner_radius=0.15, width=2.2, height=1.4,
                color=col, fill_color=col, fill_opacity=0.12, stroke_width=2
            )
            txt = Text(label, font=FONT, font_size=20, color=TEXTDARK)
            txt.move_to(box)
            icons.add(VGroup(box, txt))

        icons.arrange(RIGHT, buff=1.0).next_to(title_group, DOWN, buff=0.8)

        # Arrows between icons
        arrows = VGroup()
        for i in range(len(icons) - 1):
            arrow = Arrow(
                icons[i].get_right(), icons[i + 1].get_left(),
                buff=0.15, color=TEXTMUTE, stroke_width=2, max_tip_length_to_length_ratio=0.15
            )
            arrows.add(arrow)

        with self.voiceover(
            text="No video editors. No timeline scrubbing. Just a topic brief and an AI coding agent."
        ) as tracker:
            self.play(
                LaggedStart(*[FadeIn(ic, shift=UP * 0.2) for ic in icons],
                            lag_ratio=0.3),
                run_time=1.5
            )
            self.play(
                LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.3),
                run_time=0.8
            )
            self.safe_wait(tracker.duration - 2.3)

        self.pause()

    # ── Scene 2: The Workflow ─────────────────────────────────────

    def scene_2_workflow(self):
        self.use_voice("heart")  # American female

        heading = Text("The Workflow", font=FONT, font_size=38,
                       color=CORAL, weight=BOLD)
        heading.to_edge(UP, buff=0.6)
        self.play(FadeIn(heading, shift=DOWN * 0.2), run_time=0.5)

        # Workflow steps
        step_data = [
            ("Describe", CORAL),
            ("Plan", GOLD),
            ("Build", GREEN),
            ("Review", BLUE),
            ("Iterate", PURPLE),
            ("Ship", TEAL),
        ]

        steps = VGroup()
        for label, col in step_data:
            box = RoundedRectangle(
                corner_radius=0.12, width=1.6, height=0.9,
                color=col, fill_color=col, fill_opacity=0.15, stroke_width=2
            )
            txt = Text(label, font=FONT, font_size=18, color=TEXTDARK, weight=BOLD)
            txt.move_to(box)
            steps.add(VGroup(box, txt))

        steps.arrange(RIGHT, buff=0.4).move_to(ORIGIN)

        # Arrows between steps
        arrows = VGroup()
        for i in range(len(steps) - 1):
            arrow = Arrow(
                steps[i].get_right(), steps[i + 1].get_left(),
                buff=0.08, color=TEXTMUTE, stroke_width=1.5,
                max_tip_length_to_length_ratio=0.2
            )
            arrows.add(arrow)

        # Iterate loop arrow (curved, from Review back to Build)
        loop = CurvedArrow(
            steps[3].get_bottom() + DOWN * 0.1,
            steps[2].get_bottom() + DOWN * 0.1,
            angle=-TAU / 4, color=PURPLE, stroke_width=1.5
        )
        loop_label = Text("iterate", font=FONT, font_size=14, color=PURPLE)
        loop_label.next_to(loop, DOWN, buff=0.1)

        with self.voiceover(
            text="Here's how it works. You describe your topic in a simple brief."
        ) as tracker:
            self.play(FadeIn(steps[0], shift=UP * 0.2), run_time=0.6)
            self.play(Indicate(steps[0], color=CORAL, scale_factor=1.05), run_time=0.6)
            self.safe_wait(tracker.duration - 1.2)

        self.pause(0.3)

        with self.voiceover(
            text="Your AI agent reads it, and generates a scene-by-scene plan."
        ) as tracker:
            self.play(GrowArrow(arrows[0]), run_time=0.4)
            self.play(FadeIn(steps[1], shift=UP * 0.2), run_time=0.5)
            self.play(Indicate(steps[1], color=GOLD, scale_factor=1.05), run_time=0.6)
            self.safe_wait(tracker.duration - 1.5)

        self.pause(0.3)

        with self.voiceover(
            text="Then it writes the animation code, using an audio-first pattern where speech drives every animation's timing."
        ) as tracker:
            self.play(GrowArrow(arrows[1]), run_time=0.4)
            self.play(FadeIn(steps[2], shift=UP * 0.2), run_time=0.5)
            self.play(Indicate(steps[2], color=GREEN, scale_factor=1.05), run_time=0.6)
            self.safe_wait(tracker.duration - 1.5)

        self.pause(0.3)

        with self.voiceover(
            text="You review screenshots, give feedback, and the agent iterates. Until it's right."
        ) as tracker:
            self.play(
                GrowArrow(arrows[2]),
                FadeIn(steps[3], shift=UP * 0.2),
                run_time=0.6
            )
            self.play(
                GrowArrow(arrows[3]),
                FadeIn(steps[4], shift=UP * 0.2),
                run_time=0.6
            )
            self.play(Create(loop), FadeIn(loop_label), run_time=0.6)
            self.play(
                GrowArrow(arrows[4]),
                FadeIn(steps[5], shift=UP * 0.2),
                run_time=0.6
            )
            self.safe_wait(tracker.duration - 2.4)

        self.pause()

    # ── Scene 3: Audio-First ──────────────────────────────────────

    def scene_3_audio_first(self):
        self.use_voice("puck")  # Keep main narrator for technical explanation

        heading = Text("The Audio-First Pattern", font=FONT, font_size=38,
                       color=CORAL, weight=BOLD)
        heading.to_edge(UP, buff=0.6)
        self.play(FadeIn(heading, shift=DOWN * 0.2), run_time=0.5)

        with self.voiceover(
            text="The secret sauce is the audio-first pattern."
        ) as tracker:
            # Step 1: "Generate speech" row
            speech_icon = RoundedRectangle(
                corner_radius=0.1, width=1.2, height=0.7,
                color=BLUE, fill_color=BLUE, fill_opacity=0.12, stroke_width=2
            )
            speech_label = Text("Speech", font=FONT, font_size=18,
                                color=BLUE, weight=BOLD)
            speech_label.move_to(speech_icon)
            speech_grp = VGroup(speech_icon, speech_label)

            arrow1 = Arrow(ORIGIN, RIGHT * 1.0, buff=0, color=TEXTMUTE,
                           stroke_width=2, max_tip_length_to_length_ratio=0.15)

            duration_box = RoundedRectangle(
                corner_radius=0.1, width=2.4, height=0.7,
                color=BLUE, fill_color=BLUE, fill_opacity=0.08, stroke_width=1.5
            )
            duration_text = Text("duration = 3.2s", font="Courier New",
                                 font_size=18, color=BLUE)
            duration_text.move_to(duration_box)
            duration_grp = VGroup(duration_box, duration_text)

            row1 = VGroup(speech_grp, arrow1, duration_grp).arrange(RIGHT, buff=0.3)
            row1_label = Text("1. Generate speech first", font=FONT,
                              font_size=16, color=TEXTSEC)
            row1_label.next_to(row1, LEFT, buff=0.4)

            row1_full = VGroup(row1_label, row1)

            self.play(FadeIn(row1_full, shift=RIGHT * 0.3), run_time=1.0)
            self.safe_wait(tracker.duration - 1.0)

        self.pause(0.3)

        with self.voiceover(
            text="Speech is generated first. Its exact duration then drives perfectly timed animations."
        ) as tracker:
            # Step 2: "Fill with animations" row
            anim_icon = RoundedRectangle(
                corner_radius=0.1, width=1.2, height=0.7,
                color=GREEN, fill_color=GREEN, fill_opacity=0.12, stroke_width=2
            )
            anim_label = Text("Animate", font=FONT, font_size=18,
                              color=GREEN, weight=BOLD)
            anim_label.move_to(anim_icon)
            anim_grp = VGroup(anim_icon, anim_label)

            arrow2 = Arrow(ORIGIN, RIGHT * 1.0, buff=0, color=TEXTMUTE,
                           stroke_width=2, max_tip_length_to_length_ratio=0.15)

            timeline = Rectangle(
                width=2.4, height=0.7,
                color=GREEN, fill_color=GREEN, fill_opacity=0.2, stroke_width=2
            )
            tl_text = Text("fill 3.2s exactly", font="Courier New",
                           font_size=18, color=GREEN)
            tl_text.move_to(timeline)
            tl_grp = VGroup(timeline, tl_text)

            row2 = VGroup(anim_grp, arrow2, tl_grp).arrange(RIGHT, buff=0.3)
            row2_label = Text("2. Fill with animations", font=FONT,
                              font_size=16, color=TEXTSEC)
            row2_label.next_to(row2, LEFT, buff=0.4)

            row2_full = VGroup(row2_label, row2)
            row2_full.next_to(row1_full, DOWN, buff=0.5, aligned_edge=LEFT)

            self.play(FadeIn(row2_full, shift=RIGHT * 0.3), run_time=1.0)
            self.safe_wait(tracker.duration - 1.0)

        self.pause(0.3)

        with self.voiceover(
            text="No guessing. No manual sync. Audio and visuals always match."
        ) as tracker:
            # Result badge
            sync_badge = RoundedRectangle(
                corner_radius=0.15, width=5.5, height=0.7,
                color=CORAL, fill_color=CORAL, fill_opacity=0.12, stroke_width=2
            )
            sync_text = Text("= Perfect Sync", font=FONT, font_size=24,
                             color=CORAL, weight=BOLD)
            sync_text.move_to(sync_badge)
            sync_grp = VGroup(sync_badge, sync_text)
            sync_grp.next_to(row2_full, DOWN, buff=0.6)

            self.play(GrowFromCenter(sync_grp), run_time=0.8)
            self.safe_wait(tracker.duration - 0.8)

        self.pause()

    # ── Scene 3b: Math Visualization ──────────────────────────────

    def scene_3b_math(self):
        self.use_voice("george")  # British voice for the math bit

        heading = Text("Built for Complex Visuals", font=FONT, font_size=38,
                       color=CORAL, weight=BOLD)
        heading.to_edge(UP, buff=0.6)
        self.play(FadeIn(heading, shift=DOWN * 0.2), run_time=0.5)

        with self.voiceover(
            text="Manim was built for math. Render publication-quality equations, "
                 "Greek symbols, and step-by-step derivations."
        ) as tracker:
            # Show Bayes' theorem — split into LHS and fraction as
            # separate MathTex strings for label positioning.
            eq1 = MathTex(
                r"P(\theta | \mathbf{x})",         # [0] posterior (LHS)
                r"= \frac{ P(\mathbf{x} | \theta) \, P(\theta) }{ P(\mathbf{x}) }",  # [1] RHS
                font_size=40, color=TEXTDARK
            )
            eq1.move_to(UP * 0.5)

            # Labels
            lbl_post = Text("posterior", font=FONT, font_size=16, color=CORAL)
            lbl_like = Text("likelihood", font=FONT, font_size=16, color=BLUE)
            lbl_prior = Text("prior", font=FONT, font_size=16, color=GREEN)

            self.play(Write(eq1), run_time=2.0)

            # Position labels below the full equation with clear spacing.
            # "posterior" under the LHS, "likelihood" and "prior" spaced
            # under the fraction so they don't overlap each other.
            eq_bottom_y = eq1.get_bottom()[1] - 0.3
            lbl_post.next_to(eq1[0], DOWN, buff=0.3)
            # Place likelihood left-of-center and prior right-of-center
            # under the fraction (eq1[1])
            frac_x = eq1[1].get_center()[0]
            lbl_like.move_to([frac_x - 0.55, eq_bottom_y, 0])
            lbl_prior.move_to([frac_x + 0.65, eq_bottom_y, 0])

            self.play(
                FadeIn(lbl_post, shift=UP * 0.1),
                FadeIn(lbl_like, shift=UP * 0.1),
                FadeIn(lbl_prior, shift=UP * 0.1),
                run_time=0.8
            )
            self.safe_wait(tracker.duration - 2.8)

        self.pause(0.3)

        with self.voiceover(
            text="Animate transformations between equations. "
                 "Show each step as you explain it."
        ) as tracker:
            # Transform to a simpler form
            eq2 = MathTex(
                r"\theta^* = \arg\max_\theta \, "
                r"\log P(\mathbf{x} | \theta) + \log P(\theta)",
                font_size=36, color=TEXTDARK
            )
            eq2.move_to(UP * 0.5)

            self.play(
                FadeOut(lbl_post), FadeOut(lbl_like), FadeOut(lbl_prior),
                run_time=0.4
            )
            self.play(TransformMatchingShapes(eq1, eq2), run_time=1.5)
            self.safe_wait(tracker.duration - 1.9)

        self.pause(0.3)

        with self.voiceover(
            text="Graphs, matrices, diagrams — anything you can describe, Manim can animate."
        ) as tracker:
            # Show a small matrix decomposition
            self.play(FadeOut(eq2), run_time=0.4)

            mat_a = MathTex(r"\mathbf{A}", font_size=44, color=CORAL)
            approx = MathTex(r"\approx", font_size=44, color=TEXTDARK)
            mat_w = MathTex(r"\mathbf{W}", font_size=44, color=GREEN)
            times = MathTex(r"\times", font_size=44, color=TEXTDARK)
            mat_h = MathTex(r"\mathbf{H}", font_size=44, color=BLUE)

            decomp = VGroup(mat_a, approx, mat_w, times, mat_h)
            decomp.arrange(RIGHT, buff=0.3).move_to(ORIGIN)

            self.play(
                LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in decomp],
                            lag_ratio=0.15),
                run_time=1.2
            )
            self.safe_wait(tracker.duration - 1.6)

        self.pause()

    # ── Scene 4: Voice & Language Showcase ─────────────────────────

    def scene_4_voices(self):
        self.use_voice("puck")  # back to English

        heading = Text("9 Languages, 50+ Voices", font=FONT, font_size=38,
                       color=CORAL, weight=BOLD)
        heading.to_edge(UP, buff=0.6)
        self.play(FadeIn(heading, shift=DOWN * 0.2), run_time=0.5)

        # Language cards
        lang_data = [
            ("English",    "puck",       CORAL),
            ("Spanish",    "dora",       GOLD),
            ("French",     "siwis",      BLUE),
            ("Italian",    "nicola",     GREEN),
            ("Mandarin",   "xiaobei",    PURPLE),
            ("Hindi",      "omega",      TEAL),
            ("Portuguese", "pf_dora",    "#B8695B"),
        ]

        cards = VGroup()
        for lang_name, voice_name, col in lang_data:
            box = RoundedRectangle(
                corner_radius=0.1, width=1.8, height=1.0,
                color=col, fill_color=col, fill_opacity=0.1, stroke_width=2
            )
            lang_label = Text(lang_name, font=FONT, font_size=18,
                              color=TEXTDARK, weight=BOLD)
            voice_label = Text(voice_name, font=FONT, font_size=14,
                               color=TEXTSEC)
            content = VGroup(lang_label, voice_label).arrange(DOWN, buff=0.1)
            content.move_to(box)
            cards.add(VGroup(box, content))

        # Arrange in two rows
        row1 = VGroup(*cards[:4]).arrange(RIGHT, buff=0.3)
        row2 = VGroup(*cards[4:]).arrange(RIGHT, buff=0.3)
        grid = VGroup(row1, row2).arrange(DOWN, buff=0.3).move_to(DOWN * 0.3)

        # Show all cards
        self.play(
            LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards],
                        lag_ratio=0.08),
            run_time=1.2
        )

        with self.voiceover(
            text="Choose from over fifty voices across nine languages."
        ) as tracker:
            self.play(Indicate(cards[0], color=CORAL, scale_factor=1.05), run_time=0.6)
            self.safe_wait(tracker.duration - 0.6)

        self.pause(0.2)

        # Spanish
        self.use_voice("dora")
        with self.voiceover(text="Hola, buenas tardes.") as tracker:
            self.play(Indicate(cards[1], color=GOLD, scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.2)

        # French
        self.use_voice("siwis")
        with self.voiceover(text="Bonjour.") as tracker:
            self.play(Indicate(cards[2], color=BLUE, scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.2)

        # Italian
        self.use_voice("nicola")
        with self.voiceover(text="Buongiorno.") as tracker:
            self.play(Indicate(cards[3], color=GREEN, scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.2)

        # Mandarin
        self.use_voice("xiaobei")
        with self.voiceover(text="你好。") as tracker:
            self.play(Indicate(cards[4], color=PURPLE, scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.2)

        # Hindi
        self.use_voice("omega")
        with self.voiceover(text="नमस्ते।") as tracker:
            self.play(Indicate(cards[5], color=TEAL, scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.2)

        # Portuguese
        self.use_voice("pf_dora")
        with self.voiceover(text="Olá, boa tarde.") as tracker:
            self.play(Indicate(cards[6], color="#B8695B", scale_factor=1.05), run_time=0.5)
            self.safe_wait(tracker.duration - 0.5)
        self.pause(0.3)

        # Back to English for the kicker
        self.use_voice("puck")

        banner = VGroup()
        banner_bg = RoundedRectangle(
            corner_radius=0.15, width=10, height=0.8,
            color=CORAL, fill_color=CORAL, fill_opacity=0.15, stroke_width=2
        )
        banner_text = Text(
            "9 Languages  /  50+ Voices  /  100% Local",
            font=FONT, font_size=22, color=CORAL, weight=BOLD
        )
        banner_text.move_to(banner_bg)
        banner = VGroup(banner_bg, banner_text)
        banner.next_to(grid, DOWN, buff=0.5)

        with self.voiceover(
            text="All running locally on your machine. No cloud. No A P I keys. No subscriptions."
        ) as tracker:
            self.play(GrowFromCenter(banner), run_time=0.8)
            self.safe_wait(tracker.duration - 0.8)

        self.pause()

    # ── Scene 5: Closer ───────────────────────────────────────────

    def scene_5_closer(self):
        self.use_voice("puck")

        # Three recap steps
        steps_data = [("Clone", CORAL), ("Describe", GOLD), ("Create", GREEN)]
        steps = VGroup()
        for label, col in steps_data:
            circle = Circle(radius=0.5, color=col, fill_color=col,
                           fill_opacity=0.15, stroke_width=2)
            txt = Text(label, font=FONT, font_size=20, color=TEXTDARK, weight=BOLD)
            txt.move_to(circle)
            steps.add(VGroup(circle, txt))

        steps.arrange(RIGHT, buff=1.2).move_to(UP * 0.5)

        # Arrows
        arrows = VGroup()
        for i in range(len(steps) - 1):
            arrow = Arrow(
                steps[i].get_right(), steps[i + 1].get_left(),
                buff=0.15, color=TEXTMUTE, stroke_width=2,
                max_tip_length_to_length_ratio=0.15
            )
            arrows.add(arrow)

        with self.voiceover(
            text="Clone the repo. Describe your topic. Let your agent do the rest."
        ) as tracker:
            self.play(
                LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in steps],
                            lag_ratio=0.3),
                run_time=1.2
            )
            self.play(
                LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.3),
                run_time=0.6
            )
            self.safe_wait(tracker.duration - 1.8)

        self.pause()

        # End card
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)

        end_title = Text("Manim Voice Kit", font=FONT, font_size=48,
                         color=TEXTDARK, weight=BOLD)
        end_url = Text("github.com/RJuro/manim-voice-kit", font=FONT,
                       font_size=20, color=CORAL)
        meta = Text("yes, really", font=FONT, font_size=16,
                    color=TEXTMUTE, slant=ITALIC)

        end_group = VGroup(end_title, end_url).arrange(DOWN, buff=0.4)
        end_group.move_to(UP * 0.3)
        meta.next_to(end_group, DOWN, buff=0.6)

        with self.voiceover(
            text="This video was made with Manim Voice Kit."
        ) as tracker:
            self.play(FadeIn(end_title, shift=UP * 0.2), run_time=0.6)
            self.play(FadeIn(end_url), run_time=0.4)
            self.play(FadeIn(meta, shift=UP * 0.1), run_time=0.4)
            self.safe_wait(tracker.duration - 1.4)

        self.wait(1.0)
