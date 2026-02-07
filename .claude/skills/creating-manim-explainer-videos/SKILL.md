---
name: creating-manim-explainer-videos
description: Use when creating narrated animated explainer videos with Manim and TTS, when asked to produce educational math/ML/concept animations with voiceover, or when iterating on Manim video quality via render-review cycles
---

# Creating Narrated Explainer Videos — Orchestration Skill

## Overview

Full pipeline for producing narrated animated explainer videos using **Manim Community** for animation and **Kokoro TTS** for narration. This skill orchestrates the entire flow from topic input to shipped video.

**Core insight:** Audio drives timing — generate speech first, then fill the known duration with animations.

## When to Use

- User wants to create a narrated explainer video
- User drops source materials and asks "make a video about this"
- Iterating on Manim video quality (overlaps, timing, style)
- User asks for "3Blue1Brown-style" videos with voiceover

## Tech Stack

| Component | Package | Notes |
|-----------|---------|-------|
| Animation | `manim` (Community v0.19+) | Not ManimGL — different API |
| Voiceover | `manim-voiceover` | Syncs TTS audio to scene timeline |
| TTS | `kokoro` + `misaki[en]` | Local, fast, good quality. Requires Python <3.13 |
| Audio | `soundfile`, `numpy` | For WAV handling |
| Rendering | `ffmpeg`, `cairo`, `pkg-config` | System deps via brew |

---

## The Six Phases

```
Input → Plan → Build → Render & Review → Iterate → Ship
                         ↑                    |
                         └────────────────────┘
```

---

## Phase 1: Input Analysis

Read everything in `projects/<name>/input/` and understand the request.

**Steps:**
1. Read all files in the project's `input/` folder (brief.md, notes, papers, links)
2. Identify: topic, audience, scope, duration, tone
3. Ask clarifying questions if anything is ambiguous:
   - What's the target audience's existing knowledge?
   - How long should the video be?
   - Any visual style preferences?
   - What should be emphasized vs. skimmed?

**Output:** Clear understanding of what to build. Proceed to Phase 2.

---

## Phase 2: Plan the Video

Generate `projects/<name>/PLAN.md` using `templates/PLAN_TEMPLATE.md`.

**Steps:**
1. Copy the plan template: `cp templates/PLAN_TEMPLATE.md projects/<name>/PLAN.md`
2. Fill in every section:
   - **Topic & Audience** — from input analysis
   - **Scene Outline** — 3–6 scenes, each 30–90 seconds
   - **For each scene:** full narration script, visual description, key animations
   - **Visual Design** — color palette, recurring elements
   - **Technical Notes** — LaTeX symbols, risky animations, overlap risks
3. Follow these planning rules:
   - Max 2 sentences per voiceover block
   - Spell out acronyms for TTS ("L D A" not "LDA")
   - Assign one color per concept, never change it
   - Plan `clear_scene()` transitions between scenes
4. Present the plan to the user for review
5. Iterate on the plan until approved

**Output:** Approved `PLAN.md`. Proceed to Phase 3.

---

## Phase 3: Build the Video

Generate video code from the approved plan.

**Steps:**
1. Copy the starter template: `cp templates/starter_video.py projects/<name>/<name>_video.py`
2. Implement each scene as a separate method following the audio-first pattern:

```python
with self.voiceover(text="Short sentence. Max two sentences.") as tracker:
    self.play(SomeAnimation(), run_time=1.0)
    self.safe_wait(tracker.duration - 1.0)
```

3. Follow these build rules:

**Architecture:**
- One `VoiceoverScene` subclass with `scene_N_*()` methods
- `clear_scene()` between scenes (FadeOut everything + 0.3s wait)
- `pause()` (0.6s) between voiceover blocks
- `safe_wait()` to avoid negative-time errors

**Style:**
- `FONT = "Arial"` — clean kerning at all sizes with Pango
- Fixed color per concept, defined at top of file
- `MathTex(r"\theta")` for Greek letters, never unicode
- `MathTex(r"\rightarrow")` for arrows, never text `"->"`

**Audio:**
- Max 2 sentences per `voiceover()` call (Kokoro speeds up with long text)
- `tracker.duration` gives exact audio length — use it to pace animations
- `safe_wait()` pads remaining time: `self.wait(max(0.05, t))`
- Spell out acronyms: "L D A" not "LDA"
- Switch voices mid-video: `self.set_speech_service(KokoroService(voice="dora"))` — language auto-detected from voice prefix

**KokoroService — WAV patch (already in `kokoro_service.py`):**
```python
import soundfile as sf
from manim_voiceover.services.base import SpeechService

def _wav_duration(path):
    data, sr = sf.read(path)
    return len(data) / sr

import manim_voiceover.modify_audio as _ma
import manim_voiceover.tracker as _tr
_ma.get_duration = _wav_duration
_tr.get_duration = _wav_duration
```

**sys.path setup (required at top of every video file):**
```python
import sys
from pathlib import Path
_project_root = str(Path(__file__).resolve().parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
```

**Output:** Working `<name>_video.py`. Proceed to Phase 4.

---

## Phase 4: Render & Review

Render the video, extract screenshots, and review. **This is the most important phase** — visual issues (overlaps, off-screen elements, cramped layouts) are invisible until you look at screenshots. Never skip this step.

**Steps:**

1. **Render at review quality:**
```bash
./scripts/render.sh projects/<name>/<name>_video.py ClassName qm
```

2. **Extract screenshots** (every 2 seconds for thorough review):
```bash
./scripts/extract_frames.sh media/videos/<name>_video/720p30/ClassName.mp4 screenshots 2
```

3. **Review EVERY screenshot.** This is critical — most quality issues are only visible in screenshots, not in code. Check for:
   - Text overlapping other text or graphics
   - Elements going off-screen or pushed to edges
   - Layouts that look cramped or unbalanced
   - Font kerning breaks (bump font_size to 18+ for long words)
   - Labels covering what they annotate
   - Boxes not enclosing their content
   - Greek letters rendering as ASCII instead of math symbols
   - Elements from previous animations lingering when they shouldn't

4. **Optional: run visual QA scorer:**
```bash
uv run python scripts/visual_qa.py --video media/videos/.../ClassName.mp4
```

5. **Create review file:**
```bash
cp templates/REVIEW_TEMPLATE.md projects/<name>/REVIEW.md
```
Fill in per-scene feedback with specific timestamps and screenshot paths. Or ask the user to review and fill it in.

**Output:** Populated `REVIEW.md` with specific issues. Proceed to Phase 5.

---

## Phase 5: Iterate

Read feedback, apply fixes, re-render, repeat.

**Steps:**
1. Read `projects/<name>/REVIEW.md`
2. Apply fixes — prioritize by severity:
   - **High:** Overlaps, off-screen elements, wrong content
   - **Med:** Timing, pacing, animation polish
   - **Low:** Style tweaks, nice-to-haves
3. Re-render at review quality (`qm`)
4. Re-extract screenshots
5. Update the Iteration Log in `REVIEW.md`:
   - Increment iteration number
   - Note what was changed
   - Note remaining issues
6. Review again (or ask user to review)
7. Repeat until the Decision checkbox says "Ship it"

**Output:** Video that passes review. Proceed to Phase 6.

---

## Phase 6: Ship

Final high-quality render.

**Steps:**
1. Render at final quality:
```bash
./scripts/render.sh projects/<name>/<name>_video.py ClassName qh
```
2. Output is at `media/videos/<name>_video/1080p60/ClassName.mp4`
3. Generate subtitles if not already present (from the `.srt` Manim produces)
4. Compress for sharing if needed:
```bash
ffmpeg -i input.mp4 -c:v libx264 -crf 23 -c:a aac -b:a 128k output_compressed.mp4
```

---

## Common Pitfalls

| Problem | Cause | Fix |
|---------|-------|-----|
| `HeaderNotFoundError` | WAV file read as MP3 | Monkey-patch `get_duration` (see kokoro_service.py) |
| Kokoro sounds rushed | Text chunk too long | Max 2 sentences per voiceover call |
| LaTeX error | Unicode Greek in MathTex | Use `r"\theta"` not `"θ"` |
| `TypeError: str/Path` | KokoroService cache_dir | Add `cache_dir = Path(cache_dir)` |
| Text overlap | Elements too close | Screenshot review + adjust positions |
| Word broken | Pango kerning at small font size | Increase font_size or shorten word |

## Cinematic Animations (use sparingly)

| Move | When | Code |
|------|------|------|
| `LaggedStart` | Staggered reveals | `LaggedStart(*anims, lag_ratio=0.1)` |
| `GrowFromCenter` | Key element entrance | `GrowFromCenter(node)` |
| `GrowFromEdge` | Bars, lists | `GrowFromEdge(bar, LEFT)` |
| `Circumscribe` | Emphasize term | `Circumscribe(obj, color=GOLD, buff=0.1)` |
| `Indicate` | Pulse attention | `Indicate(obj, color=COL, scale_factor=1.1)` |
| `Transform` | Morph between states | `Transform(old, new)` |
| `FadeIn(shift=)` | Directional entrance | `FadeIn(obj, shift=LEFT * 0.5)` |

## Voices & Languages

50+ voices across 9 languages. Language is auto-detected from the voice prefix — no need to set `lang_code` manually.

| Language | Voices | Extra package needed |
|----------|--------|---------------------|
| English (US) | `puck`, `heart`, `bella`, `nova`, +16 more | — |
| English (UK) | `george`, `alice`, `emma`, `lily`, +4 more | — |
| Spanish | `dora`, `alex` | — |
| French | `siwis` | — |
| Hindi | `omega`, `psi`, `hf_alpha`, `hf_beta` | — |
| Italian | `nicola`, `sara` | — |
| Japanese | `gongitsune`, `kumo`, `nezumi`, +2 more | `misaki[ja]` |
| Portuguese (BR) | `pf_dora`, `pm_alex` | — |
| Mandarin | `xiaobei`, `yunxi`, `xiaoxiao`, +5 more | `misaki[zh]` |

```python
# Single voice (language auto-detected)
self.set_speech_service(KokoroService(voice="puck"))      # American English
self.set_speech_service(KokoroService(voice="dora"))      # Spanish
self.set_speech_service(KokoroService(voice="xiaobei"))   # Mandarin Chinese
```

**Switching voices mid-video** (e.g. for multilingual demos):
```python
# In any scene method:
self.set_speech_service(KokoroService(voice="puck"))
with self.voiceover(text="English narration here.") as tracker:
    ...

self.set_speech_service(KokoroService(voice="dora"))
with self.voiceover(text="Y ahora en español.") as tracker:
    ...
```

Full list in `kokoro_service.py`. Accepts short names (`"puck"`) or full IDs (`"am_puck"`).

## Reference Example

See `projects/lda/` for a complete worked example:
- `input/brief.md` — the original topic brief
- `PLAN.md` — the video plan
- `lda_video.py` — the implementation (~55k, 5 scenes)
- `REVIEW.md` — review feedback
- `LDAExplainer.mp4` — the rendered video
- `LDAExplainer.srt` — subtitles
