"""
LDA Explainer Video v4 — cinematic rewrite.

5 scenes, ~7 minutes, narrated with Kokoro am_puck voice.
Render:  uv run manim render -ql examples/lda/lda_video.py LDAExplainer
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path so kokoro_service and lib/ are importable
_project_root = str(Path(__file__).resolve().parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from manim import *
from manim_voiceover import VoiceoverScene
from kokoro_service import KokoroService
import numpy as np

# ── Colour palette ────────────────────────────────────────────────
BG       = "#F5EFE6"
BGCARD   = "#EDE8E0"
BGACCENT = "#E5DDD3"
TEXTDARK = "#2C2421"
TEXTSEC  = "#4A4340"
TEXTMUTE = "#8A7B70"
CORAL    = "#E07850"
CORALL   = "#F0A080"
CORALD   = "#C05830"
GOLD     = "#A66C00"
GREEN    = "#5A8A5A"
BLUE     = "#5B8DB8"

# Stable colour identity map — every concept keeps its colour
TOPIC_COLORS = [CORAL, GOLD, GREEN, BLUE]
TOPIC_NAMES  = ["Technology", "Economics", "Climate", "Health"]

# Font — Arial renders cleanly with Pango at all sizes
FONT = "Arial"


class LDAExplainer(VoiceoverScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_speech_service(KokoroService(voice="am_puck"))

        self.scene_1_hook()
        self.clear_scene()
        self.scene_2_generative()
        self.clear_scene()
        self.scene_3_dirichlet()
        self.clear_scene()
        self.scene_4_inference()
        self.clear_scene()
        self.scene_5_matrix_recap()

    # ── helpers ────────────────────────────────────────────────────
    def clear_scene(self):
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        self.wait(0.3)

    @staticmethod
    def heading(text):
        return Text(text, color=CORAL, font_size=42, weight=BOLD, font=FONT)

    @staticmethod
    def txt(text, **kwargs):
        kwargs.setdefault("font", FONT)
        kwargs.setdefault("color", TEXTDARK)
        return Text(text, **kwargs)

    def safe_wait(self, t):
        if t > 0.05:
            self.wait(t)

    def pause(self):
        self.wait(0.5)

    def zoom_in(self, group, scale=1.15, run_time=1.2):
        """Simulate camera zoom by scaling a group toward center."""
        self.play(
            group.animate.scale(scale).move_to(ORIGIN),
            run_time=run_time, rate_func=smooth,
        )

    def zoom_out(self, group, scale=0.85, run_time=0.8):
        """Simulate camera pull-back."""
        self.play(
            group.animate.scale(scale).move_to(ORIGIN),
            run_time=run_time, rate_func=smooth,
        )

    # ══════════════════════════════════════════════════════════════
    # SCENE 1 — Hook: The Hidden Structure  (~55 s)
    # ══════════════════════════════════════════════════════════════
    def scene_1_hook(self):
        title = self.heading("The Hidden Structure in Text")
        title.to_edge(UP, buff=0.6)
        self.play(Write(title), run_time=0.8)

        # Docs scatter in from edges — more dynamic than plain FadeIn
        docs = VGroup()
        np.random.seed(42)
        final_positions = []
        for _ in range(30):
            r = RoundedRectangle(
                width=0.55, height=0.7, corner_radius=0.05,
                fill_color=BGCARD, fill_opacity=1,
                stroke_color=TEXTMUTE, stroke_width=0.5,
            )
            target = [np.random.uniform(-5.5, 5.5),
                      np.random.uniform(-2.2, 1.8), 0]
            final_positions.append(target)
            # Start off-screen in a random direction
            angle = np.random.uniform(0, 2 * np.pi)
            start = [8 * np.cos(angle), 6 * np.sin(angle), 0]
            r.move_to(start)
            docs.add(r)

        with self.voiceover(text=(
            "Imagine you have ten thousand research abstracts "
            "sitting in a database."
        )) as tracker:
            anims = []
            for doc, pos in zip(docs, final_positions):
                anims.append(doc.animate(rate_func=smooth).move_to(pos))
            self.play(
                LaggedStart(*anims, lag_ratio=0.04),
                run_time=min(tracker.duration, 4.5),
            )

        self.pause()

        with self.voiceover(text=(
            "You need to understand what they're about: "
            "topics, trends, emerging fields."
        )) as tracker:
            self.safe_wait(tracker.duration - 0.2)

        self.pause()

        with self.voiceover(text=(
            "You could read them all, but that would take months."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Colour sweep — radial from center outward
        with self.voiceover(text=(
            "What if there were hidden themes running through the "
            "entire collection, that an algorithm could discover "
            "automatically?"
        )) as tracker:
            # Sort docs by distance from center for radial reveal
            sorted_docs = sorted(
                enumerate(docs),
                key=lambda x: np.linalg.norm(x[1].get_center()),
            )
            for i, (idx, doc) in enumerate(sorted_docs):
                doc.target = doc.copy()
                c = TOPIC_COLORS[idx % 4]
                doc.target.set_fill(c, opacity=0.55)
                doc.target.set_stroke(c, width=1.2)
            self.play(
                LaggedStart(
                    *[MoveToTarget(sorted_docs[i][1]) for i in range(len(sorted_docs))],
                    lag_ratio=0.03,
                ),
                run_time=min(tracker.duration - 0.5, 3.5),
            )
            self.safe_wait(0.3)

        self.pause()

        # Legend with staggered slide-in
        legend = VGroup()
        for name, col in zip(TOPIC_NAMES, TOPIC_COLORS):
            dot = Dot(color=col, radius=0.1)
            lbl = self.txt(name, font_size=24, color=TEXTSEC)
            legend.add(VGroup(dot, lbl).arrange(RIGHT, buff=0.15))
        legend.arrange(RIGHT, buff=0.6).next_to(title, DOWN, buff=0.5)

        with self.voiceover(text=(
            "That's exactly what topic models do. "
            "They reveal latent themes in text from "
            "patterns of word co-occurrence in a bag-of-words "
            "representation, ignoring word order."
        )) as tracker:
            self.play(
                LaggedStart(
                    *[FadeIn(l, shift=LEFT * 0.5) for l in legend],
                    lag_ratio=0.2,
                ),
                run_time=1.0,
            )
            self.safe_wait(tracker.duration - 1.2)

        self.pause()

        # Shrink docs + legend to make room for LDA label
        scene1_top = VGroup(docs, legend)
        self.play(
            scene1_top.animate.scale(0.65).shift(UP * 0.5),
            run_time=0.8, rate_func=smooth,
        )

        lda_label = self.txt(
            "LDA  -  Latent Dirichlet Allocation (Blei, Ng, Jordan 2003)",
            font_size=30, color=GOLD,
        ).move_to(DOWN * 2.5)

        with self.voiceover(text=(
            "One of the most influential and widely used topic models "
            "is L D A: Latent Dirichlet Allocation, introduced by "
            "Blei, Ng, and Jordan in two thousand three."
        )) as tracker:
            self.play(GrowFromCenter(lda_label), run_time=0.8)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        with self.voiceover(text=(
            "It's one of the most cited papers in probabilistic NLP, "
            "with over sixty thousand citations. Let's see how it works."
        )) as tracker:
            self.play(
                Circumscribe(lda_label, color=GOLD, run_time=1.5, buff=0.1),
            )
            self.safe_wait(tracker.duration - 1.5)

    # ══════════════════════════════════════════════════════════════
    # SCENE 2 — The Generative Story  (~140 s)
    # ══════════════════════════════════════════════════════════════
    def scene_2_generative(self):
        title = self.heading("How LDA Thinks Documents Are Born")
        title.to_edge(UP, buff=0.5)
        self.play(Write(title), run_time=0.7)

        # ── Step 1: Topic mixture ─────────────────────────────
        step_lbl = self.txt(
            "Step 1: Draw a Topic Mixture", color=GOLD, font_size=30,
        ).next_to(title, DOWN, buff=0.4)
        self.play(FadeIn(step_lbl, shift=LEFT * 0.5), run_time=0.4)

        # Document icon on the left — represents "one document"
        doc_icon = VGroup(
            RoundedRectangle(
                width=1.8, height=2.2, corner_radius=0.1,
                fill_color=BGCARD, fill_opacity=1,
                stroke_color=TEXTMUTE, stroke_width=1.5,
            ),
            *[Line(
                LEFT * 0.6, RIGHT * 0.6,
                stroke_color=TEXTMUTE, stroke_width=0.8,
            ).shift(UP * (0.6 - i * 0.35)) for i in range(4)],
        )
        doc_icon.move_to(LEFT * 4.5 + DOWN * 0.5)
        doc_icon_lbl = self.txt(
            "one document", color=TEXTSEC, font_size=18,
        ).next_to(doc_icon, DOWN, buff=0.2)

        with self.voiceover(text=(
            "L D A is a generative model. "
            "It tells a story about how every document could have "
            "been created by a specific random process."
        )) as tracker:
            self.play(
                FadeIn(doc_icon, shift=UP * 0.3),
                FadeIn(doc_icon_lbl),
                run_time=0.6,
            )
            self.safe_wait(tracker.duration - 0.8)

        self.pause()

        with self.voiceover(text=(
            "First, before writing a single word, "
            "the author picks a recipe for the document: "
            "a mixture of topics."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Bar chart for ONE document — shrink doc icon to make room
        doc_label = self.txt(
            "One Document's Topic Mixture", font_size=26, color=TEXTSEC,
        ).move_to(UP * 1.0)
        proportions = [0.45, 0.25, 0.20, 0.10]
        bars = VGroup()
        bar_labels = VGroup()
        x_start = -4.0
        bar_h = 0.7
        total_w = 9.0
        for i, (p, name, col) in enumerate(
            zip(proportions, TOPIC_NAMES, TOPIC_COLORS)
        ):
            w = p * total_w
            bar = Rectangle(
                width=w, height=bar_h,
                fill_color=col, fill_opacity=0.8, stroke_width=0,
            )
            if i == 0:
                bar.move_to([x_start + w / 2, 0, 0])
            else:
                bar.next_to(bars[-1], RIGHT, buff=0)
            pct = self.txt(
                f"{name}\n{int(p*100)}%", font_size=20, color=TEXTDARK,
            ).move_to(bar)
            bars.add(bar)
            bar_labels.add(pct)
        bar_group = VGroup(bars, bar_labels).move_to(ORIGIN + DOWN * 0.3)

        with self.voiceover(text=(
            "This particular document might be forty-five percent "
            "technology, twenty-five percent economics, "
            "twenty percent climate, and ten percent health."
        )) as tracker:
            # Shrink doc icon to corner as bars take focus
            self.play(
                FadeIn(doc_label),
                VGroup(doc_icon, doc_icon_lbl).animate.scale(0.5).move_to(
                    LEFT * 6.0 + UP * 2.0
                ),
                run_time=0.6,
            )
            self.play(
                LaggedStart(
                    *[GrowFromEdge(b, LEFT) for b in bars],
                    lag_ratio=0.15,
                ),
                run_time=2.0,
            )
            self.play(
                LaggedStart(
                    *[FadeIn(l, scale=0.7) for l in bar_labels],
                    lag_ratio=0.1,
                ),
                run_time=0.8,
            )
            self.safe_wait(tracker.duration - 3.5)

        self.pause()

        # Theta — with Circumscribe emphasis
        theta_eq = MathTex(
            r"\theta_d", color=TEXTDARK, font_size=40,
        ).next_to(bar_group, DOWN, buff=0.5)
        theta_explain = self.txt(
            "= topic mixture for this document",
            font_size=24, color=TEXTSEC,
        ).next_to(theta_eq, RIGHT, buff=0.2)

        with self.voiceover(text=(
            "We call this mixture vector theta. "
            "Theta is simply a list of percentages showing "
            "how much each topic contributes to one document."
        )) as tracker:
            self.play(Write(theta_eq), FadeIn(theta_explain), run_time=0.8)
            self.play(
                Circumscribe(theta_eq, color=GOLD, buff=0.1, run_time=1.0),
            )
            self.safe_wait(tracker.duration - 2.0)

        self.pause()

        # Dirichlet equation — Transform from theta to full equation
        dir_eq = MathTex(
            r"\theta_d \sim \text{Dir}(\alpha)",
            color=TEXTDARK, font_size=36,
        ).next_to(theta_eq, DOWN, buff=0.4)

        with self.voiceover(text=(
            "Where does theta come from? "
            "It's drawn from a Dirichlet distribution, "
            "controlled by a parameter called alpha."
        )) as tracker:
            self.play(
                FadeOut(theta_explain),
                theta_eq.animate.shift(LEFT * 0.5),
                run_time=0.3,
            )
            self.play(Write(dir_eq), run_time=0.8)
            self.safe_wait(tracker.duration - 1.3)

        self.pause()

        with self.voiceover(text=(
            "Think of alpha as a dial that controls "
            "how focused or spread out the mixture will be. "
            "We'll build intuition for this shortly."
        )) as tracker:
            self.safe_wait(tracker.duration)

        # Clear step 1
        self.play(
            FadeOut(doc_label), FadeOut(bar_group),
            FadeOut(theta_eq), FadeOut(dir_eq),
            run_time=0.5,
        )

        # ── Step 2: Word-by-word generation ───────────────────
        step_lbl2 = self.txt(
            "Step 2: Generate Words One by One",
            color=GOLD, font_size=30,
        ).next_to(title, DOWN, buff=0.4)
        self.play(
            ReplacementTransform(step_lbl, step_lbl2),
            run_time=0.4,
        )

        topic_indicator = self.txt(
            "Topic: ?", color=TEXTMUTE, font_size=30,
        ).move_to(UP * 0.8)
        word_indicator = self.txt(
            "Word: ?", color=TEXTMUTE, font_size=30,
        ).next_to(topic_indicator, DOWN, buff=0.4)
        self.play(
            FadeIn(topic_indicator), FadeIn(word_indicator),
            run_time=0.3,
        )

        with self.voiceover(text=(
            "Now comes word-by-word generation. "
            "For each position, the author uses theta to randomly "
            "pick a topic, then picks a word from that topic's "
            "vocabulary."
        )) as tracker:
            word_samples = [
                (0, "startup"), (3, "vaccine"),
                (0, "platform"), (2, "carbon"),
            ]
            generated_words = VGroup()
            anim_budget = max(1.0, tracker.duration - 1.0)
            dur_per = anim_budget / len(word_samples)
            for topic_idx, word in word_samples:
                col = TOPIC_COLORS[topic_idx]
                name = TOPIC_NAMES[topic_idx]
                new_ti = self.txt(
                    f"Topic: {name}", color=col, font_size=30,
                ).move_to(topic_indicator)
                new_wi = self.txt(
                    f"Word: {word}", color=col, font_size=30,
                ).move_to(word_indicator)
                self.play(
                    Transform(topic_indicator, new_ti),
                    Transform(word_indicator, new_wi),
                    run_time=0.3,
                )
                w_mob = self.txt(word, color=col, font_size=24)
                generated_words.add(w_mob)
                generated_words.arrange(RIGHT, buff=0.25).move_to(DOWN * 1.2)
                self.play(FadeIn(w_mob, shift=UP * 0.3), run_time=0.2)
                self.safe_wait(dur_per - 0.6)

        self.pause()

        with self.voiceover(text=(
            "Each topic has its own characteristic words, "
            "stored in a distribution called phi."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "The technology topic might favour words like algorithm "
            "or platform, while health favours vaccine or clinical."
        )) as tracker:
            more = [(1, "trade"), (3, "clinical"), (0, "compute")]
            for topic_idx, word in more:
                col = TOPIC_COLORS[topic_idx]
                name = TOPIC_NAMES[topic_idx]
                new_ti = self.txt(
                    f"Topic: {name}", color=col, font_size=30,
                ).move_to(topic_indicator)
                new_wi = self.txt(
                    f"Word: {word}", color=col, font_size=30,
                ).move_to(word_indicator)
                self.play(
                    Transform(topic_indicator, new_ti),
                    Transform(word_indicator, new_wi),
                    run_time=0.3,
                )
                w_mob = self.txt(word, color=col, font_size=24)
                generated_words.add(w_mob)
                generated_words.arrange(RIGHT, buff=0.25).move_to(DOWN * 1.2)
                self.play(FadeIn(w_mob, shift=UP * 0.3), run_time=0.2)
                self.safe_wait(0.4)

        self.play(
            FadeOut(topic_indicator), FadeOut(word_indicator),
            FadeOut(generated_words), FadeOut(step_lbl2),
            run_time=0.4,
        )

        # ── Key insight ───────────────────────────────────────
        with self.voiceover(text=(
            "And that's the entire generative story. "
            "Repeat this for every word in every document."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        insight = self.txt(
            "Key: Each document = mixture of topics",
            color=GOLD, font_size=28,
        ).next_to(title, DOWN, buff=0.4)

        with self.voiceover(text=(
            "Here's the key insight: each document is a mixture "
            "of topics, not just a single label."
        )) as tracker:
            self.play(GrowFromCenter(insight), run_time=0.6)
            self.safe_wait(tracker.duration - 0.8)

        self.pause()

        with self.voiceover(text=(
            "This is what makes L D A more flexible than "
            "simple classification."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()
        self.play(FadeOut(insight), run_time=0.3)

        # ── Step 3: Plate diagram — built step by step ────────
        with self.voiceover(text=(
            "Now let me build the standard diagram "
            "that summarizes the whole process, one piece at a time."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        dc = DOWN * 0.3
        diagram = VGroup()  # everything in the diagram for zoom later

        def make_node(pos, tex, col, fill_col=BGCARD, fill_op=1.0, sw=2):
            c = Circle(
                radius=0.4, color=col, stroke_width=sw,
                fill_color=fill_col, fill_opacity=fill_op,
            ).move_to(pos)
            l = MathTex(tex, color=col, font_size=34).move_to(pos)
            return VGroup(c, l)

        # Alpha
        with self.voiceover(text=(
            "On the left we have alpha, a hyperparameter "
            "often fixed or learned from data. "
            "It controls how topic mixtures are generated."
        )) as tracker:
            a_pos = np.array([-4.5, 0, 0]) + dc
            node_a = make_node(a_pos, r"\alpha", GOLD)
            sub_a = self.txt(
                "hyperparameter", color=TEXTMUTE, font_size=18,
            ).next_to(node_a, DOWN, buff=0.2)
            self.play(GrowFromCenter(node_a), FadeIn(sub_a), run_time=0.8)
            diagram.add(node_a, sub_a)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        # Theta
        with self.voiceover(text=(
            "Next, theta. For each document, theta is drawn "
            "from a Dirichlet governed by alpha. "
            "It represents that document's unique blend of topics."
        )) as tracker:
            t_pos = np.array([-2.0, 0, 0]) + dc
            node_t = make_node(t_pos, r"\theta", GOLD)
            sub_t = self.txt(
                "topic mix", color=TEXTMUTE, font_size=16,
            ).next_to(node_t, DOWN, buff=0.2)
            arr_at = Arrow(
                node_a[0].get_right(), node_t[0].get_left(),
                color=GOLD, buff=0.1, stroke_width=3,
            )
            self.play(
                GrowFromCenter(node_t), FadeIn(sub_t),
                GrowArrow(arr_at), run_time=0.8,
            )
            diagram.add(node_t, sub_t, arr_at)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        # z
        with self.voiceover(text=(
            "Then z, the hidden topic assignment for each word, "
            "chosen according to theta."
        )) as tracker:
            z_pos = np.array([0.5, 0, 0]) + dc
            node_z = make_node(z_pos, "z", CORAL)
            sub_z = self.txt(
                "topic", color=TEXTMUTE, font_size=16,
            ).next_to(node_z, DOWN, buff=0.2)
            arr_tz = Arrow(
                node_t[0].get_right(), node_z[0].get_left(),
                color=GOLD, buff=0.1, stroke_width=3,
            )
            self.play(
                GrowFromCenter(node_z), FadeIn(sub_z),
                GrowArrow(arr_tz), run_time=0.8,
            )
            diagram.add(node_z, sub_z, arr_tz)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        # w (observed — filled)
        with self.voiceover(text=(
            "And w, the actual observed word. "
            "Given topic z, we draw a word from "
            "that topic's vocabulary distribution."
        )) as tracker:
            w_pos = np.array([3.0, 0, 0]) + dc
            node_w = make_node(
                w_pos, "w", CORAL,
                fill_col=CORALL, fill_op=0.5, sw=3,
            )
            sub_w = self.txt(
                "word (observed)", color=CORAL, font_size=16,
            ).next_to(node_w, DOWN, buff=0.2)
            arr_zw = Arrow(
                node_z[0].get_right(), node_w[0].get_left(),
                color=CORAL, buff=0.1, stroke_width=3,
            )
            self.play(
                GrowFromCenter(node_w), FadeIn(sub_w),
                GrowArrow(arr_zw), run_time=0.8,
            )
            diagram.add(node_w, sub_w, arr_zw)
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        # phi + beta — staggered entrance
        with self.voiceover(text=(
            "Each topic also has its own word distribution phi, "
            "which comes from a Dirichlet prior controlled by beta."
        )) as tracker:
            phi_pos = np.array([0.5, 1.8, 0]) + dc
            node_phi = make_node(phi_pos, r"\phi", GREEN)
            sub_phi = self.txt(
                "word dist.", color=TEXTMUTE, font_size=16,
            ).next_to(node_phi, UP, buff=0.15)

            beta_pos = np.array([3.0, 1.8, 0]) + dc
            node_beta = make_node(beta_pos, r"\beta", GREEN)
            sub_beta = self.txt(
                "hyperparameter", color=TEXTMUTE, font_size=18,
            ).next_to(node_beta, UP, buff=0.15)

            arr_bp = Arrow(
                node_beta[0].get_left(), node_phi[0].get_right(),
                color=GREEN, buff=0.1, stroke_width=3,
            )
            arr_pw = Arrow(
                node_phi[0].get_bottom(), node_w[0].get_top(),
                color=GREEN, buff=0.1, stroke_width=3,
            )
            self.play(
                Succession(
                    AnimationGroup(
                        GrowFromCenter(node_beta), FadeIn(sub_beta),
                    ),
                    GrowArrow(arr_bp),
                    AnimationGroup(
                        GrowFromCenter(node_phi), FadeIn(sub_phi),
                    ),
                    GrowArrow(arr_pw),
                ),
                run_time=2.0,
            )
            diagram.add(
                node_phi, sub_phi, node_beta, sub_beta,
                arr_pw, arr_bp,
            )
            self.safe_wait(tracker.duration - 2.2)

        self.pause()

        with self.voiceover(text=(
            "Together this diagram captures the full generative process."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Plate rectangles
        with self.voiceover(text=(
            "The outer plate repeats over D documents. "
            "The inner plate repeats over N words in each document."
        )) as tracker:
            # Outer plate: covers θ(-2.0), z(0.5), w(3.0) + labels
            d_plate = RoundedRectangle(
                width=7.5, height=2.6, corner_radius=0.15,
                stroke_color=TEXTMUTE, stroke_width=1.5,
                fill_opacity=0,
            ).move_to(np.array([0.5, 0, 0]) + dc)
            d_lbl = self.txt(
                "D docs", color=TEXTMUTE, font_size=15,
            ).next_to(d_plate, DOWN, buff=0.05, aligned_edge=RIGHT)

            # Inner plate: covers z(0.5), w(3.0)
            n_plate = RoundedRectangle(
                width=4.2, height=1.8, corner_radius=0.12,
                stroke_color=TEXTMUTE, stroke_width=1.2,
                fill_opacity=0,
            ).move_to(np.array([1.75, 0, 0]) + dc)
            n_lbl = self.txt(
                "N words", color=TEXTMUTE, font_size=15,
            ).next_to(n_plate, DOWN, buff=0.05, aligned_edge=RIGHT)

            self.play(
                Create(d_plate), FadeIn(d_lbl),
                Create(n_plate), FadeIn(n_lbl),
                run_time=1.0,
            )
            diagram.add(d_plate, d_lbl, n_plate, n_lbl)

            # Cinematic: zoom into the complete diagram
            self.safe_wait(0.3)
            self.play(
                diagram.animate.scale(1.12).move_to(DOWN * 0.2),
                run_time=1.2, rate_func=smooth,
            )
            self.safe_wait(tracker.duration - 2.8)

    # ══════════════════════════════════════════════════════════════
    # SCENE 3 — Dirichlet Intuition  (~80 s)
    # ══════════════════════════════════════════════════════════════
    def scene_3_dirichlet(self):
        title = self.heading("The Dirichlet Distribution: Intuition")
        title.to_edge(UP, buff=0.5)
        self.play(Write(title), run_time=0.7)

        subtitle = self.txt(
            "A machine that generates random mixtures summing to 100%",
            color=TEXTSEC, font_size=24,
        ).next_to(title, DOWN, buff=0.3)

        with self.voiceover(text=(
            "Now let's build intuition for the Dirichlet distribution. "
            "The idea is beautifully simple."
        )) as tracker:
            self.play(FadeIn(subtitle), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "The Dirichlet is just a machine that generates "
            "random mixtures where all the proportions add up to one."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "In the symmetric setting, a single parameter alpha controls the shape."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # ── Cinematic: build sparse bars centered, then MORPH to diffuse ──

        # Phase 1: sparse bars centered
        alpha_lbl = MathTex(
            r"\alpha = 0.1", color=GOLD, font_size=36,
        ).move_to(UP * 1.0)
        sparse_tag = self.txt(
            "(sparse)", color=TEXTSEC, font_size=22,
        ).next_to(alpha_lbl, RIGHT, buff=0.2)

        sparse_props = [0.85, 0.05, 0.05, 0.05]
        sparse_bars, sparse_pcts, sparse_names = self._make_proportion_bars(
            sparse_props, center=np.array([0, -1.2, 0]),
            total_w=8.0, bar_h=0.6,
        )

        with self.voiceover(text=(
            "When alpha is very small, like zero point one, "
            "the Dirichlet produces sparse mixtures."
        )) as tracker:
            self.play(FadeIn(alpha_lbl), FadeIn(sparse_tag), run_time=0.4)
            self.play(
                LaggedStart(
                    *[GrowFromEdge(b, DOWN) for b in sparse_bars],
                    lag_ratio=0.1,
                ),
                run_time=1.2,
            )
            self.play(FadeIn(sparse_pcts), FadeIn(sparse_names), run_time=0.4)
            self.safe_wait(tracker.duration - 2.2)

        self.pause()

        with self.voiceover(text=(
            "Almost all the weight goes to one or two topics. "
            "In practice, this means most documents would be "
            "strongly about one main theme."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Phase 2: MORPH sparse → diffuse
        diffuse_props = [0.27, 0.25, 0.24, 0.24]
        diff_bars, diff_pcts, diff_names = self._make_proportion_bars(
            diffuse_props, center=np.array([0, -1.2, 0]),
            total_w=8.0, bar_h=0.6,
        )

        alpha_lbl_new = MathTex(
            r"\alpha = 10", color=GOLD, font_size=36,
        ).move_to(UP * 1.0)
        diffuse_tag = self.txt(
            "(diffuse)", color=TEXTSEC, font_size=22,
        ).next_to(alpha_lbl_new, RIGHT, buff=0.2)

        with self.voiceover(text=(
            "Now watch what happens when we increase alpha to ten. "
            "The mixture becomes much more uniform."
        )) as tracker:
            # The cinematic morph: bars transform, labels transform
            self.play(
                Transform(alpha_lbl, alpha_lbl_new),
                Transform(sparse_tag, diffuse_tag),
                *[Transform(sb, db) for sb, db in zip(sparse_bars, diff_bars)],
                *[Transform(sp, dp) for sp, dp in zip(sparse_pcts, diff_pcts)],
                run_time=2.0, rate_func=smooth,
            )
            self.safe_wait(tracker.duration - 2.2)

        self.pause()

        with self.voiceover(text=(
            "Every topic gets roughly equal weight. "
            "The document is broadly about everything "
            "with no strong focus."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "As the researcher, you choose alpha when setting up "
            "the model."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "A small alpha gives focused, interpretable "
            "topic profiles. A large alpha gives muddled mixtures."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # ── Clear, show beta ──
        self.play(
            FadeOut(alpha_lbl), FadeOut(sparse_tag),
            *[FadeOut(b) for b in sparse_bars],
            FadeOut(sparse_pcts), FadeOut(sparse_names),
            run_time=0.5,
        )

        beta_title = self.txt(
            "Beta controls the word distributions",
            color=TEXTSEC, font_size=26,
        ).move_to(UP * 0.5)

        with self.voiceover(text=(
            "The same logic applies to beta, which controls "
            "the topic-word distributions."
        )) as tracker:
            self.play(FadeIn(beta_title), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        # Beta explanations in boxed layout
        beta_small_box = RoundedRectangle(
            width=10, height=0.6, corner_radius=0.1,
            fill_color=GREEN, fill_opacity=0.15,
            stroke_color=GREEN, stroke_width=1,
        ).move_to(DOWN * 0.3)
        beta_small_txt = self.txt(
            "Small beta  \u2192  sharp, distinctive words per topic",
            color=GREEN, font_size=24,
        ).move_to(beta_small_box)

        beta_large_box = RoundedRectangle(
            width=10, height=0.6, corner_radius=0.1,
            fill_color=TEXTMUTE, fill_opacity=0.1,
            stroke_color=TEXTMUTE, stroke_width=1,
        ).move_to(DOWN * 1.2)
        beta_large_txt = self.txt(
            "Large beta  \u2192  blurry, overlapping vocabularies",
            color=TEXTMUTE, font_size=24,
        ).move_to(beta_large_box)

        with self.voiceover(text=(
            "A small beta means each topic uses just a handful "
            "of distinctive words."
        )) as tracker:
            self.play(
                FadeIn(beta_small_box, shift=LEFT * 0.5),
                FadeIn(beta_small_txt, shift=LEFT * 0.5),
                run_time=0.5,
            )
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "A large beta means topics share many words and "
            "become blurry."
        )) as tracker:
            self.play(
                FadeIn(beta_large_box, shift=LEFT * 0.5),
                FadeIn(beta_large_txt, shift=LEFT * 0.5),
                run_time=0.5,
            )
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        takeaway_box = RoundedRectangle(
            width=10, height=0.7, corner_radius=0.1,
            fill_color=GOLD, fill_opacity=0.15,
            stroke_color=GOLD, stroke_width=1.5,
        ).move_to(DOWN * 2.4)
        takeaway_txt = self.txt(
            "Smaller alpha, beta = sparser, more distinctive topics",
            color=GOLD, font_size=24,
        ).move_to(takeaway_box)

        with self.voiceover(text=(
            "Smaller values of alpha and beta tend to encourage sparsity "
            "and more distinctive topics. Many implementations tune "
            "or learn these values from the data."
        )) as tracker:
            self.play(
                FadeIn(takeaway_box), FadeIn(takeaway_txt),
                run_time=0.5,
            )
            self.play(
                Circumscribe(
                    VGroup(takeaway_box, takeaway_txt),
                    color=GOLD, buff=0.05, run_time=1.2,
                ),
            )
            self.safe_wait(tracker.duration - 1.9)

    def _make_proportion_bars(self, proportions, center, total_w=5.0, bar_h=0.6):
        bars = VGroup()
        pct_labels = VGroup()
        name_labels = VGroup()
        n = len(proportions)
        gap = 0.35
        avail = total_w - gap * (n - 1)
        bar_w = avail / n
        max_h = 1.5
        max_p = max(proportions)

        for i, (p, name, col) in enumerate(
            zip(proportions, TOPIC_NAMES, TOPIC_COLORS)
        ):
            h = (p / max_p) * max_h
            h = max(h, 0.15)
            bar = Rectangle(
                width=bar_w, height=h,
                fill_color=col, fill_opacity=0.8, stroke_width=0,
            )
            x = center[0] - total_w / 2 + bar_w / 2 + i * (bar_w + gap)
            bar.move_to([x, center[1] + h / 2, 0])

            pct = self.txt(
                f"{int(p*100)}%", font_size=18, color=TEXTDARK,
            ).next_to(bar, UP, buff=0.08)

            tname = self.txt(
                name[:4], font_size=14, color=TEXTSEC,
            ).move_to([x, center[1] - 0.2, 0])

            bars.add(bar)
            pct_labels.add(pct)
            name_labels.add(tname)

        return bars, pct_labels, name_labels

    # ══════════════════════════════════════════════════════════════
    # SCENE 4 — Inference = Reversing the Process  (~65 s)
    # ══════════════════════════════════════════════════════════════
    def scene_4_inference(self):
        title = self.heading("Inference: Reversing the Process")
        title.to_edge(UP, buff=0.5)
        self.play(Write(title), run_time=0.7)

        with self.voiceover(text=(
            "Everything we've described so far is the forward "
            "direction: the generative story."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Diagram nodes — consistent colour identity
        nodes = {}
        for key, tex, pos, col in [
            ("theta", r"\theta", [-3.5, -0.3, 0], GOLD),
            ("z", "z", [0, -0.3, 0], CORAL),
            ("w", "w", [3.5, -0.3, 0], CORAL),
        ]:
            is_obs = key == "w"
            circ = Circle(
                radius=0.5,
                color=col,
                stroke_width=3 if is_obs else 1.5,
                fill_color=CORALL if is_obs else BGCARD,
                fill_opacity=0.5 if is_obs else 0.3,
            ).move_to(pos)
            lbl = MathTex(tex, color=col, font_size=40).move_to(pos)
            nodes[key] = VGroup(circ, lbl)

        fwd_arrows = VGroup(
            Arrow(nodes["theta"][0].get_right(), nodes["z"][0].get_left(),
                  color=TEXTMUTE, buff=0.12, stroke_width=2),
            Arrow(nodes["z"][0].get_right(), nodes["w"][0].get_left(),
                  color=TEXTMUTE, buff=0.12, stroke_width=2),
        )
        obs_lbl = self.txt(
            "observed", color=CORAL, font_size=22,
        ).next_to(nodes["w"], DOWN, buff=0.35)
        hidden_lbls = VGroup(
            self.txt("hidden", color=TEXTMUTE, font_size=22).next_to(
                nodes["theta"], DOWN, buff=0.35),
            self.txt("hidden", color=TEXTMUTE, font_size=22).next_to(
                nodes["z"], DOWN, buff=0.35),
        )

        with self.voiceover(text=(
            "In reality we never see the author pick topics. "
            "We only see the finished document: the words on the page."
        )) as tracker:
            # Staggered entrance: nodes first, then arrows, then labels
            self.play(
                LaggedStart(
                    *[GrowFromCenter(n) for n in nodes.values()],
                    lag_ratio=0.2,
                ),
                run_time=1.0,
            )
            self.play(
                *[GrowArrow(a) for a in fwd_arrows],
                run_time=0.5,
            )
            self.play(
                FadeIn(obs_lbl), FadeIn(hidden_lbls),
                run_time=0.4,
            )
            # Pulse the observed node
            self.play(
                Indicate(nodes["w"], color=CORAL, scale_factor=1.15),
                run_time=0.6,
            )
            self.safe_wait(tracker.duration - 2.7)

        self.pause()

        with self.voiceover(text=(
            "So the core problem is inference: "
            "working backwards from observed words to figure out "
            "the hidden topic structure."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # Reverse arrows — cinematic cross-fade
        rev_arrows = VGroup(
            Arrow(nodes["w"][0].get_left(), nodes["z"][0].get_right(),
                  color=CORAL, buff=0.12, stroke_width=3),
            Arrow(nodes["z"][0].get_left(), nodes["theta"][0].get_right(),
                  color=CORAL, buff=0.12, stroke_width=3),
        )

        with self.voiceover(text=(
            "Think of it like detective work. "
            "You see the finished document and ask: "
            "which combination of topics could have produced "
            "exactly these words?"
        )) as tracker:
            # Cross-fade: forward arrows fade while reverse grow
            self.play(
                FadeOut(fwd_arrows),
                GrowArrow(rev_arrows[0]),
                GrowArrow(rev_arrows[1]),
                run_time=1.2, rate_func=smooth,
            )
            infer_lbl = self.txt(
                "infer hidden from observed",
                color=CORAL, font_size=22,
            ).move_to(DOWN * 1.8)
            self.play(FadeIn(infer_lbl, shift=UP * 0.2), run_time=0.4)
            self.safe_wait(tracker.duration - 1.8)

        self.pause()

        # Word examples — fly in from the w node
        w_center = nodes["w"][0].get_center()
        examples = VGroup(
            self.txt('"vaccine"', color=BLUE, font_size=22),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=28),
            self.txt("Health", color=BLUE, font_size=22),
        ).arrange(RIGHT, buff=0.15).move_to(DOWN * 2.5 + LEFT * 2)
        examples2 = VGroup(
            self.txt('"algorithm"', color=CORAL, font_size=22),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=28),
            self.txt("Technology", color=CORAL, font_size=22),
        ).arrange(RIGHT, buff=0.15).move_to(DOWN * 3.0 + LEFT * 2)
        examples3 = VGroup(
            self.txt('"tariff"', color=GOLD, font_size=22),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=28),
            self.txt("Economics", color=GOLD, font_size=22),
        ).arrange(RIGHT, buff=0.15).move_to(DOWN * 3.5 + LEFT * 2)

        with self.voiceover(text=(
            "The original paper used variational inference. "
            "Collapsed Gibbs sampling is also widely used."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "Words like vaccine strongly suggest the health topic, "
            "while algorithm points to technology."
        )) as tracker:
            self.play(
                LaggedStart(
                    FadeIn(examples, shift=UP * 0.3),
                    FadeIn(examples2, shift=UP * 0.3),
                    FadeIn(examples3, shift=UP * 0.3),
                    lag_ratio=0.25,
                ),
                run_time=1.2,
            )
            self.safe_wait(tracker.duration - 1.5)

        self.pause()

        # Two outputs with LaTeX arrows
        self.play(
            FadeOut(examples), FadeOut(examples2), FadeOut(examples3),
            run_time=0.3,
        )

        out1 = VGroup(
            MathTex(r"\theta", color=GOLD, font_size=32),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=28),
            self.txt("topic profile per document", color=TEXTSEC, font_size=22),
        ).arrange(RIGHT, buff=0.15).move_to(DOWN * 2.6)
        out2 = VGroup(
            MathTex(r"\phi", color=GREEN, font_size=32),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=28),
            self.txt("word profile per topic", color=TEXTSEC, font_size=22),
        ).arrange(RIGHT, buff=0.15).move_to(DOWN * 3.2)

        with self.voiceover(text=(
            "This reverse process gives you two incredibly useful "
            "outputs: a topic profile for every document, "
            "and a word profile for every topic."
        )) as tracker:
            self.play(FadeIn(out1, shift=LEFT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration * 0.35)
            self.play(FadeIn(out2, shift=LEFT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration * 0.25)

    # ══════════════════════════════════════════════════════════════
    # SCENE 5 — Matrix View + Recap  (~70 s)
    # ══════════════════════════════════════════════════════════════
    def scene_5_matrix_recap(self):
        title = self.heading("The Matrix View & Recap")
        title.to_edge(UP, buff=0.5)
        self.play(Write(title), run_time=0.7)

        with self.voiceover(text=(
            "There's another beautiful way to see what L D A does."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "It connects to matrix factorization approaches "
            "like Latent Semantic Analysis or non-negative "
            "matrix factorization."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # ── A matrix — build large at centre, then zoom to final pos ──
        cell_rows, cell_cols = 4, 6
        cell_w, cell_h = 0.55, 0.45
        grid = VGroup()
        for r in range(cell_rows):
            for c in range(cell_cols):
                cell = Rectangle(
                    width=cell_w, height=cell_h,
                    fill_color=BGACCENT, fill_opacity=0.8,
                    stroke_color=TEXTMUTE, stroke_width=0.5,
                ).move_to([
                    -1.35 + c * cell_w, 0.6 - r * cell_h, 0
                ])
                grid.add(cell)

        a_border = SurroundingRectangle(
            grid, color=CORAL, buff=0.08, stroke_width=2,
        )
        a_lbl = MathTex("A", color=TEXTDARK, font_size=44).next_to(
            a_border, DOWN, buff=0.2,
        )
        a_dims = self.txt(
            "docs x words", color=TEXTMUTE, font_size=18,
        ).next_to(a_lbl, DOWN, buff=0.08)

        # Row/column headers — bigger and spaced out
        row_hdrs = VGroup(*[
            self.txt(f"Doc {i+1}" if i < 3 else "...", color=TEXTSEC, font_size=16)
            for i in range(cell_rows)
        ])
        for i, h in enumerate(row_hdrs):
            h.next_to(grid[i * cell_cols], LEFT, buff=0.15)
        col_hdrs = VGroup(*[
            self.txt(f"w{i+1}" if i < 5 else "...", color=TEXTSEC, font_size=16)
            for i in range(cell_cols)
        ])
        for i, h in enumerate(col_hdrs):
            h.next_to(grid[i], UP, buff=0.08)

        a_grp = VGroup(grid, a_border, a_lbl, a_dims, row_hdrs, col_hdrs)
        # Start large and centred
        a_grp.move_to(DOWN * 0.3)

        with self.voiceover(text=(
            "Your original data is a document-by-word matrix."
        )) as tracker:
            # Cinematic: cells appear in a wave
            self.play(
                LaggedStart(
                    *[FadeIn(cell, scale=0.5) for cell in grid],
                    lag_ratio=0.02,
                ),
                run_time=1.0,
            )
            self.play(
                Create(a_border),
                FadeIn(a_lbl), FadeIn(a_dims),
                FadeIn(row_hdrs), FadeIn(col_hdrs),
                run_time=0.6,
            )
            self.safe_wait(tracker.duration - 1.8)

        self.pause()

        with self.voiceover(text=(
            "Each row is a document, each column is a word, "
            "and each cell holds a count or weight for that word."
        )) as tracker:
            # Flash rows then columns
            self.play(
                Indicate(row_hdrs, color=CORAL, scale_factor=1.1),
                run_time=0.6,
            )
            self.safe_wait(0.3)
            self.play(
                Indicate(col_hdrs, color=BLUE, scale_factor=1.1),
                run_time=0.6,
            )
            self.safe_wait(tracker.duration - 1.7)

        self.pause()

        # Zoom A down to left side to make room for W × H
        self.play(
            a_grp.animate.scale(0.65).move_to(LEFT * 4.0 + DOWN * 0.3),
            run_time=0.8, rate_func=smooth,
        )

        # ── Decomposition: A ≈ W × H ──
        approx = MathTex(
            r"\approx", color=TEXTDARK, font_size=44,
        ).move_to(LEFT * 1.6 + DOWN * 0.3)

        w_rect = Rectangle(
            width=1.4, height=1.8,
            fill_color=CORAL, fill_opacity=0.3,
            stroke_color=CORAL, stroke_width=2,
        )
        w_lbl = MathTex("W", color=CORAL, font_size=38).move_to(w_rect)
        w_sub = self.txt(
            "docs x topics", color=TEXTMUTE, font_size=13,
        ).next_to(w_rect, DOWN, buff=0.1)
        w_note = MathTex(
            r"= \theta", color=CORAL, font_size=24,
        ).next_to(w_sub, DOWN, buff=0.05)
        w_grp = VGroup(w_rect, w_lbl, w_sub, w_note).move_to(
            LEFT * 0.0 + DOWN * 0.3
        )

        with self.voiceover(text=(
            "L D A decomposes this into two smaller matrices."
        )) as tracker:
            self.play(
                Write(approx),
                FadeIn(w_grp, shift=RIGHT * 0.5),
                run_time=1.0,
            )
            self.safe_wait(tracker.duration - 1.2)

        self.pause()

        with self.voiceover(text=(
            "W plays a role analogous to theta: "
            "how much of each topic is in each document."
        )) as tracker:
            self.play(
                Indicate(w_rect, color=CORAL, scale_factor=1.05),
                run_time=0.8,
            )
            self.safe_wait(tracker.duration - 1.0)

        self.pause()

        # ── H matrix ──
        times = MathTex(
            r"\times", color=TEXTDARK, font_size=36,
        ).move_to(RIGHT * 1.6 + DOWN * 0.3)

        h_rect = Rectangle(
            width=2.8, height=1.0,
            fill_color=GOLD, fill_opacity=0.3,
            stroke_color=GOLD, stroke_width=2,
        )
        h_lbl = MathTex("H", color=GOLD, font_size=38).move_to(h_rect)
        h_sub = self.txt(
            "topics x words", color=TEXTMUTE, font_size=13,
        ).next_to(h_rect, DOWN, buff=0.1)
        h_note = MathTex(
            r"= \phi", color=GOLD, font_size=24,
        ).next_to(h_sub, DOWN, buff=0.05)
        h_grp = VGroup(h_rect, h_lbl, h_sub, h_note).move_to(
            RIGHT * 3.5 + DOWN * 0.3
        )

        with self.voiceover(text=(
            "And H is analogous to phi: "
            "which words define each topic."
        )) as tracker:
            self.play(
                Write(times),
                FadeIn(h_grp, shift=RIGHT * 0.5),
                run_time=1.0,
            )
            self.safe_wait(tracker.duration - 1.2)

        self.pause()

        with self.voiceover(text=(
            "Their product approximately reconstructs the "
            "original matrix."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        with self.voiceover(text=(
            "You can view it as a constrained, probabilistic factorization "
            "where theta and phi play roles analogous to factor matrices."
        )) as tracker:
            self.safe_wait(tracker.duration)

        # ── Recap ──
        matrix_all = VGroup(a_grp, approx, w_grp, times, h_grp)
        self.play(FadeOut(matrix_all), run_time=0.5)
        self.pause()

        takeaways = VGroup(
            self.txt("1. Documents = mixtures of topics",
                     color=TEXTDARK, font_size=28),
            self.txt("2. Topics = distributions over words",
                     color=TEXTDARK, font_size=28),
            self.txt("3. We observe words, infer topics",
                     color=TEXTDARK, font_size=28),
        )
        # Item 4 with proper LaTeX arrows
        tk4_parts = VGroup(
            self.txt("4. Outputs: ", color=TEXTDARK, font_size=28),
            MathTex(r"\theta", color=GOLD, font_size=32),
            self.txt(" (doc", color=TEXTDARK, font_size=24),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=24),
            self.txt("topics)  and  ", color=TEXTDARK, font_size=24),
            MathTex(r"\phi", color=GREEN, font_size=32),
            self.txt(" (topic", color=TEXTDARK, font_size=24),
            MathTex(r"\rightarrow", color=TEXTMUTE, font_size=24),
            self.txt("words)", color=TEXTDARK, font_size=24),
        ).arrange(RIGHT, buff=0.08)
        takeaways.add(tk4_parts)
        takeaways.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(DOWN * 0.2)

        with self.voiceover(text=(
            "Let's recap. L D A assumes every document is a "
            "mixture of latent topics."
        )) as tracker:
            self.play(FadeIn(takeaways[0], shift=RIGHT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "Each topic is defined "
            "by its own distribution over words."
        )) as tracker:
            self.play(FadeIn(takeaways[1], shift=RIGHT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "We observe only the words and infer everything else."
        )) as tracker:
            self.play(FadeIn(takeaways[2], shift=RIGHT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "The outputs, theta and phi, give you a topic profile "
            "for every document and a word profile for every topic."
        )) as tracker:
            self.play(FadeIn(takeaways[3], shift=RIGHT * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "These are the outputs you use in research: "
            "clustering documents, tracking topic prevalence over time "
            "using time slices or dynamic topic models, "
            "or comparing text collections."
        )) as tracker:
            self.safe_wait(tracker.duration)

        self.pause()

        # ── BERTopic closing ──
        end_text = self.txt(
            "Up next: BERTopic  -  modern neural topic modeling",
            color=GOLD, font_size=26,
        ).to_edge(DOWN, buff=0.8)

        with self.voiceover(text=(
            "This is the classic approach. "
            "A more modern method is Bird Topic, "
            "spelled B E R T topic, which uses embedding-based clustering "
            "and then derives topic representations, often via c-TF-IDF. "
            "It is increasingly used in current research."
        )) as tracker:
            self.play(FadeIn(end_text, shift=UP * 0.3), run_time=0.5)
            self.safe_wait(tracker.duration - 0.7)

        self.pause()

        with self.voiceover(text=(
            "But the core intuition, documents as topic mixtures, "
            "starts right here with L D A."
        )) as tracker:
            self.safe_wait(tracker.duration)
            self.wait(1.0)
