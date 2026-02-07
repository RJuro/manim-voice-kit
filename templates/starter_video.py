"""
Starter video — minimal 3-scene skeleton with voiceover.

Copy this file and edit to create your own explainer video.
Render:  uv run manim render -ql projects/my_topic/my_video.py MyExplainer
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path so kokoro_service is importable
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from manim import *
from manim_voiceover import VoiceoverScene
from kokoro_service import KokoroService

# ── Colour palette ────────────────────────────────────────────────
BG       = "#F5EFE6"     # warm cream background
TEXT     = "#2C2421"      # dark brown text
ACCENT   = "#E07850"      # coral accent

FONT = "Arial"


class MyExplainer(VoiceoverScene):
    def construct(self):
        self.camera.background_color = BG
        # Pick any voice: "puck", "heart", "bella", "george", etc.
        self.set_speech_service(KokoroService(voice="puck"))

        self.scene_1_intro()
        self.clear_scene()
        self.scene_2_main()
        self.clear_scene()
        self.scene_3_recap()

    # ── Helpers ───────────────────────────────────────────────────

    def clear_scene(self):
        """Fade out everything between scenes."""
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        self.wait(0.3)

    def pause(self, duration=0.6):
        """Short breathing room between voiceover blocks."""
        self.wait(duration)

    def safe_wait(self, t):
        """Wait at least a tiny amount (avoids negative wait errors)."""
        self.wait(max(0.05, t))

    def heading(self, text, **kwargs):
        """Create a styled heading."""
        return Text(text, font=FONT, font_size=36, color=TEXT, weight=BOLD, **kwargs)

    # ── Scenes ────────────────────────────────────────────────────

    def scene_1_intro(self):
        title = self.heading("Your Title Here").move_to(ORIGIN)

        with self.voiceover(text="Welcome. This is your first scene.") as tracker:
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.0)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

    def scene_2_main(self):
        label = Text("Main content goes here", font=FONT, font_size=28, color=TEXT)

        with self.voiceover(text="Now let's look at the main idea.") as tracker:
            self.play(Write(label), run_time=1.2)
            self.safe_wait(tracker.duration - 1.2)

        self.pause()

        with self.voiceover(text="Each voiceover block should be one or two sentences max.") as tracker:
            self.play(Indicate(label, color=ACCENT, scale_factor=1.05), run_time=0.8)
            self.safe_wait(tracker.duration - 0.8)

    def scene_3_recap(self):
        bullets = VGroup(
            Text("1. Plan your scenes", font=FONT, font_size=24, color=TEXT),
            Text("2. Write audio-first code", font=FONT, font_size=24, color=TEXT),
            Text("3. Render, review, iterate", font=FONT, font_size=24, color=TEXT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(ORIGIN)

        with self.voiceover(text="To recap: plan your scenes, write the code audio-first, then render and review.") as tracker:
            self.play(
                LaggedStart(*[FadeIn(b, shift=RIGHT * 0.3) for b in bullets], lag_ratio=0.3),
                run_time=2.0,
            )
            self.safe_wait(tracker.duration - 2.0)

        self.pause()

        with self.voiceover(text="That's it! Copy this template and start building.") as tracker:
            self.safe_wait(tracker.duration)
