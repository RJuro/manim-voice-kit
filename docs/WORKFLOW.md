# Video Creation Workflow

Step-by-step process for creating narrated Manim explainer videos.

## 1. Plan Your Scenes

Outline the narration and visuals for each scene before writing code.

- Write the narration text first (the "script")
- Sketch what should appear on screen for each line
- Keep each voiceover block to **1–2 sentences max** (Kokoro speeds up with longer text)
- Plan 3–6 scenes, each 30–90 seconds

## 2. Write Scene Code

Use the audio-first pattern — generate speech, then fill the known duration with animations.

```python
with self.voiceover(text="Short sentence. Max two sentences.") as tracker:
    self.play(SomeAnimation(), run_time=1.0)
    self.safe_wait(tracker.duration - 1.0)  # fill remaining time
```

Start from `templates/starter_video.py` or study `examples/lda/lda_video.py`.

**Key patterns:**
- `clear_scene()` between scenes — fades out everything
- `pause()` (0.6s) between voiceover blocks for breathing room
- `safe_wait()` to avoid negative-time errors
- Use `MathTex(r"\theta")` for Greek letters, not unicode

## 3. Render at Low Quality

Fast iteration — catches animation logic errors.

```bash
./scripts/render.sh examples/my_video/my_video.py MyExplainer ql
```

## 4. Render at Medium Quality for Review

720p30 — good enough to spot visual issues.

```bash
./scripts/render.sh examples/my_video/my_video.py MyExplainer qm
```

## 5. Extract Screenshots and Review

Extract frames at regular intervals:

```bash
./scripts/extract_frames.sh media/videos/my_video/720p30/MyExplainer.mp4 screenshots 2
```

Check every frame for:
- Text overlapping other text or graphics
- Elements going off-screen
- Font kerning breaks (bump font_size to 18+ for long words)
- Labels covering what they annotate
- Boxes not enclosing their content

Optional: run the visual QA scorer for automatic clutter detection:

```bash
uv run python scripts/visual_qa.py --video media/videos/.../MyExplainer.mp4
```

## 6. Fill in Review Feedback

Copy `templates/REVIEW_TEMPLATE.md` to your example directory and fill in per-scene feedback:

```bash
cp templates/REVIEW_TEMPLATE.md examples/my_video/REVIEW.md
```

## 7. Fix Issues and Re-render

Read the review, apply fixes, re-render at medium quality. Repeat steps 4–7 until satisfied.

## 8. Final Render

High quality — 1080p at 60fps:

```bash
./scripts/render.sh examples/my_video/my_video.py MyExplainer qh
```

## Tips

- **Font**: Use Arial (`FONT = "Arial"`) — clean kerning at all sizes with Pango
- **Colors**: Assign a fixed color to each concept and never change it
- **Greek letters**: Always use `MathTex(r"\alpha")`, never plain text "α"
- **Voice**: Try different voices — `"puck"` (male), `"heart"` (female), `"george"` (British). See `kokoro_service.py` for the full list.
- **Pronunciation**: Spell out acronyms for TTS ("L D A" not "LDA"), use phonetic hints ("Bird Topic" for BERTopic)
