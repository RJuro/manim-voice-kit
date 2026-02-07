---
name: creating-manim-explainer-videos
description: Use when creating narrated animated explainer videos with Manim and TTS, when asked to produce educational math/ML/concept animations with voiceover, or when iterating on Manim video quality via render-review cycles
---

# Creating Narrated Explainer Videos with Manim + Kokoro TTS

## Overview

Full pipeline for producing narrated animated explainer videos using **Manim Community** for animation and **Kokoro TTS** (via `manim-voiceover`) for narration. The core insight: audio drives timing — generate speech first, then fill the known duration with animations.

## When to Use

- Building narrated educational/explainer animations
- User asks for "3Blue1Brown-style" videos with voiceover
- Iterating on Manim video quality (overlaps, timing, style)
- Combining Manim with any local TTS service

## Tech Stack

| Component | Package | Notes |
|-----------|---------|-------|
| Animation | `manim` (Community v0.19+) | Not ManimGL — different API |
| Voiceover | `manim-voiceover` | Syncs TTS audio to scene timeline |
| TTS | `kokoro` + `misaki[en]` | Local, fast, good quality. Requires Python <3.13 |
| Audio | `soundfile`, `numpy` | For WAV handling |
| Rendering | `ffmpeg`, `cairo`, `pkg-config` | System deps via brew |

**Setup:**
```bash
brew install cairo pkg-config ffmpeg
uv init && uv add manim manim-voiceover "kokoro>=0.9" "misaki[en]" soundfile numpy
```

Pin Python `>=3.12, <3.13` in `pyproject.toml` (Kokoro incompatible with 3.13).

## The Core Loop

```
Plan scenes → Write code → Render → Screenshot review → Fix → Re-render
                                          ↑                       |
                                          └───────────────────────┘
```

Each iteration: render at 720p30 (`-qm --fps 30`), extract screenshots at 30s intervals, visually inspect every frame for overlaps/kerning/positioning, fix, re-render.

## Audio-First Timing Pattern

This is the key architectural pattern. Every voiceover block follows:

```python
with self.voiceover(text="Short sentence. Max two sentences.") as tracker:
    # tracker.duration is KNOWN — audio already generated
    self.play(SomeAnimation(), run_time=1.0)
    self.play(AnotherAnimation(), run_time=0.8)
    self.safe_wait(tracker.duration - 2.0)  # fill remaining time
```

**Rules:**
1. Kokoro speeds up with long text — send **max 2 sentences** per voiceover call
2. `tracker.duration` gives exact audio length — use it to pace animations
3. `safe_wait()` pads remaining time: `self.wait(max(0.05, t))`
4. Add `pause()` (0.6s silence) between voiceover blocks for breathing room

## KokoroService — Required WAV Patch

`manim-voiceover` expects MP3 but Kokoro outputs WAV. Monkey-patch `get_duration` in **both** modules:

```python
# kokoro_service.py — key fix
import soundfile as sf
from manim_voiceover.services.base import SpeechService

def _wav_duration(path):
    data, sr = sf.read(path)
    return len(data) / sr

# Patch BOTH modules that call get_duration
import manim_voiceover.modify_audio as _ma
import manim_voiceover.tracker as _tr
_ma.get_duration = _wav_duration
_tr.get_duration = _wav_duration
```

Without this: `HeaderNotFoundError` when manim-voiceover tries to read WAV as MP3.

## Scene Architecture

```python
class MyExplainer(VoiceoverScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_speech_service(KokoroService(voice="am_puck"))
        self.scene_1_intro()
        self.clear_scene()      # FadeOut everything + short wait
        self.scene_2_main()
        self.clear_scene()
        # ...

    def clear_scene(self):
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
        self.wait(0.3)
```

Keep each scene as a separate method. Use `clear_scene()` between them.

## Style Patterns

### Color Identity Map
Assign a fixed color to each recurring concept. Never change it.
```python
TOPIC_COLORS = [CORAL, GOLD, GREEN, BLUE]
# alpha/theta always GOLD, z/w always CORAL, phi/beta always GREEN
```

### Cinematic Moves (use sparingly, not all at once)

| Move | When | Code |
|------|------|------|
| `LaggedStart` | Staggered reveals | `LaggedStart(*anims, lag_ratio=0.1)` |
| `GrowFromCenter` | Key element entrance | `GrowFromCenter(node)` |
| `GrowFromEdge` | Bars, lists | `GrowFromEdge(bar, LEFT)` |
| `Circumscribe` | Emphasize important term | `Circumscribe(obj, color=GOLD, buff=0.1)` |
| `Indicate` | Pulse attention | `Indicate(obj, color=COL, scale_factor=1.1)` |
| `Transform` | Morph between states | `Transform(sparse_bars, diffuse_bars)` |
| `Succession` | Sequential entrance | `Succession(anim1, anim2, anim3)` |
| `FadeIn(shift=)` | Directional entrance | `FadeIn(obj, shift=LEFT * 0.5)` |
| Scale + move | Zoom to make room | `grp.animate.scale(0.65).move_to(...)` |

### Proper LaTeX
Use `MathTex(r"\rightarrow")` for arrows, not text `"->"`. Use `MathTex(r"\theta")` not unicode `"θ"`.

## Screenshot Review Process

After every render:

```bash
# Render
uv run manim render -qm --fps 30 video.py ClassName

# Extract frames every 30 seconds
ffmpeg -y -i output.mp4 -vf \
  "select='isnan(prev_selected_t)+gte(t-prev_selected_t\,30)',setpts=N/FRAME_RATE/TB" \
  -vsync vfr screenshots/frame_%03d.png

# For targeted checks at specific timestamps
ffmpeg -y -ss 150 -i output.mp4 -frames:v 1 screenshots/check.png
```

**Check every frame for:**
- Text overlapping other text or graphics
- Elements going off-screen
- Font kerning breaks (Pango splits long words at small font sizes)
- Labels covering content they're supposed to annotate
- Plate/box rectangles not enclosing what they should

## Font Handling

**Use Arial** with Pango renderer. It has clean kerning at all sizes.

```python
FONT = "Arial"
Text("label", font=FONT, font_size=22)
```

**Kerning breaks** happen at font_size <= 16 with long words like "hyperparameter". Fix: bump to font_size=18+, or use a shorter word.

Run a font test scene if unsure which fonts render cleanly on your system.

## Common Pitfalls

| Problem | Cause | Fix |
|---------|-------|-----|
| `HeaderNotFoundError` | WAV file read as MP3 | Monkey-patch `get_duration` in both modules |
| Kokoro sounds rushed | Text chunk too long | Max 2 sentences per voiceover call |
| LaTeX error | Unicode Greek in MathTex | Use `r"\theta"` not `"θ"` |
| `TypeError: str/Path` | KokoroService cache_dir | Add `cache_dir = Path(cache_dir)` |
| Text overlap | Elements positioned too close | Screenshot review + adjust positions |
| Word broken ("hyperparam eter") | Pango kerning at small font size | Increase font_size or shorten word |
| Bars overlap with labels | `max_h` too large for available space | Reduce max bar height |
| Old cached frames in screenshots | ffmpeg finding old partial files | Use timestamp-based extraction from final mp4 |

## Narration Best Practices

1. **Short chunks**: Max 2 sentences per `voiceover()` call
2. **Breathing room**: Add `pause()` (0.6s) between blocks
3. **Technical accuracy**: Hedge appropriately ("one of the most", "tends to", "often")
4. **Spell out acronyms**: "L D A" not "LDA" for TTS pronunciation
5. **Pronounce as words where needed**: "Bird Topic" for BERTopic
6. **Match visual and audio**: If narration says "on the left", the element should be on the left
7. **Build step by step**: Don't show the full diagram then explain — show each piece as you explain it

## Render Commands

```bash
# Development (low quality, fast)
uv run manim render -ql video.py ClassName

# Review quality (720p30, good balance)
uv run manim render -qm --fps 30 video.py ClassName

# Final (1080p60)
uv run manim render -qh --fps 60 video.py ClassName
```

## Feedback Cycle

Create a `REVIEW.md` with sections per scene (timestamp ranges, description, empty feedback fields). User fills in feedback, you read it back and apply changes. This keeps feedback structured and traceable across iterations.
