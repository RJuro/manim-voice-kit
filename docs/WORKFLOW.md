# Video Creation Workflow

End-to-end process for creating narrated Manim explainer videos, from topic idea to shipped video.

## 1. Describe Your Topic

Create a project folder and add your source materials:

```bash
mkdir -p projects/my_topic/input
```

Add an `input/brief.md` with:
- What to explain and target audience
- Desired duration (3–7 minutes recommended)
- Tone (educational, conversational, formal)
- Key concepts to cover (and what to skip)
- Any visual style preferences

You can also drop in reference papers, notes, or links — anything that helps describe the topic.

See `projects/lda/input/brief.md` for an example.

## 2. Plan the Video

Generate a structured plan before writing any code.

```bash
cp templates/PLAN_TEMPLATE.md projects/my_topic/PLAN.md
```

Fill in (or ask Claude Code to fill in):
- **Scene outline** — 3–6 scenes, 30–90 seconds each
- **Full narration script** — max 2 sentences per voiceover block
- **Visual description** — what appears on screen for each line
- **Color palette** — one fixed color per concept
- **Technical notes** — LaTeX symbols, risky animations

Review and approve the plan before proceeding.

See `projects/lda/PLAN.md` for a complete example.

## 3. Build the Video

Start from the template and implement each scene:

```bash
cp templates/starter_video.py projects/my_topic/my_video.py
```

Follow the **audio-first pattern** — generate speech, then fill the known duration with animations:

```python
with self.voiceover(text="Short sentence. Max two sentences.") as tracker:
    self.play(SomeAnimation(), run_time=1.0)
    self.safe_wait(tracker.duration - 1.0)  # fill remaining time
```

Key patterns:
- `clear_scene()` between scenes — fades out everything
- `pause()` (0.6s) between voiceover blocks for breathing room
- `safe_wait()` to avoid negative-time errors
- `MathTex(r"\theta")` for Greek letters, not unicode

Study `projects/lda/lda_video.py` for a full implementation.

## 4. Render at Review Quality

720p30 — fast enough to iterate, good enough to spot issues.

```bash
./scripts/render.sh projects/my_topic/my_video.py MyExplainer qm
```

## 5. Extract Screenshots and Review

**This is the most important step.** Visual issues are invisible in code — you have to look at screenshots. Extract frames every 2 seconds and check every one:

```bash
./scripts/extract_frames.sh media/videos/my_video/720p30/MyExplainer.mp4 screenshots 2
```

Open the screenshots folder and check **every frame** for:
- Text overlapping other text or graphics
- Elements going off-screen or pushed to edges
- Layouts that look cramped or unbalanced
- Font kerning breaks (bump font_size to 18+ for long words)
- Labels covering what they annotate
- Boxes not enclosing their content
- Elements lingering from previous animations

Optional — run the visual QA scorer for automated clutter detection:

```bash
uv run python scripts/visual_qa.py --video media/videos/.../MyExplainer.mp4
```

## 6. Record Feedback

```bash
cp templates/REVIEW_TEMPLATE.md projects/my_topic/REVIEW.md
```

Fill in per-scene feedback, update the iteration log, and mark the decision:
- **Iterate more** — go back to step 3 and fix issues
- **Ship it** — proceed to final render

## 7. Iterate

Read the review, apply fixes, re-render at review quality. Repeat steps 4–6 until the review says "Ship it."

## 8. Final Render

High quality — 1080p at 60fps:

```bash
./scripts/render.sh projects/my_topic/my_video.py MyExplainer qh
```

## Tips

- **Font:** Use Arial (`FONT = "Arial"`) — clean kerning at all sizes with Pango
- **Colors:** Assign a fixed color to each concept and never change it
- **Greek letters:** Always use `MathTex(r"\alpha")`, never plain text "α"
- **Voices:** 50+ voices across 9 languages — English, Spanish, French, Hindi, Italian, Japanese, Portuguese, Mandarin. Language auto-detected from voice name. See `kokoro_service.py`.
- **Multilingual:** Switch voices mid-video with `self.set_speech_service(KokoroService(voice="dora"))` for Spanish, `"nicola"` for Italian, etc. Japanese/Mandarin need `misaki[ja]`/`misaki[zh]`.
- **Pronunciation:** Spell out acronyms for TTS ("L D A" not "LDA"), use phonetic hints ("Bird Topic" for BERTopic)
- **Short chunks:** Max 2 sentences per `voiceover()` call — Kokoro speeds up with longer text
