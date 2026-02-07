# Manim Explainer

A pipeline for producing narrated animated explainer videos using [Manim Community](https://www.manim.community/) for animation and [Kokoro TTS](https://github.com/hexgrad/kokoro) for local text-to-speech.

## Example Output

https://github.com/user-attachments/assets/placeholder

> *LDA (Latent Dirichlet Allocation) explainer — 5 scenes, ~6 minutes, rendered at 720p30.
> Source: [`examples/lda/lda_video.py`](examples/lda/lda_video.py)*

## Prerequisites

```bash
# System dependencies
brew install cairo pkg-config ffmpeg

# Python 3.12 (Kokoro requires <3.13)
# uv will handle the virtual environment
```

## Quick Start

```bash
# Clone and install
git clone <repo-url> && cd manim-explainer
uv sync

# Render the example at low quality (fast)
./scripts/render.sh examples/lda/lda_video.py LDAExplainer ql

# Render at review quality (720p30)
./scripts/render.sh examples/lda/lda_video.py LDAExplainer qm
```

Output lands in `media/videos/`.

## Creating Your Own Video

1. Copy the starter template:
   ```bash
   mkdir -p examples/my_topic
   cp templates/starter_video.py examples/my_topic/my_video.py
   ```

2. Edit the scenes — follow the audio-first pattern (see [docs/WORKFLOW.md](docs/WORKFLOW.md))

3. Render, review screenshots, iterate:
   ```bash
   ./scripts/render.sh examples/my_topic/my_video.py MyExplainer qm
   ./scripts/extract_frames.sh media/videos/my_video/720p30/MyExplainer.mp4 screenshots 2
   ```

4. See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the full step-by-step process.

## Voice Options

Pass a voice name to `KokoroService`:

```python
self.set_speech_service(KokoroService(voice="puck"))    # American male (default)
self.set_speech_service(KokoroService(voice="heart"))   # American female
self.set_speech_service(KokoroService(voice="george"))  # British male
self.set_speech_service(KokoroService(voice="bella"))   # American female
```

Full list in [`kokoro_service.py`](kokoro_service.py). Accepts short names (`"puck"`) or full IDs (`"am_puck"`).

## Using with Claude Code

If you use [Claude Code](https://claude.ai/claude-code), the repo includes a bundled skill at `.claude/skills/` that auto-loads when you work in this directory. It teaches Claude the audio-first pattern, render commands, review process, and common pitfalls.

## Project Structure

```
├── README.md                     # This file
├── pyproject.toml                # Python deps (uv sync)
├── kokoro_service.py             # Multi-voice TTS service
├── examples/
│   └── lda/
│       ├── lda_video.py          # Working 5-scene example
│       ├── LDAExplainer.mp4      # Pre-rendered example (compressed)
│       └── LDAExplainer.srt      # Subtitles
├── scripts/
│   ├── render.sh                 # Render wrapper (ql/qm/qh)
│   ├── extract_frames.sh         # Screenshot extraction
│   └── visual_qa.py              # Frame-based clutter scoring
├── lib/
│   ├── video_engine.py           # JSON storyboard loader
│   └── layout_guard.py           # Overlap/off-screen detection
├── templates/
│   ├── starter_video.py          # Minimal 3-scene skeleton
│   └── REVIEW_TEMPLATE.md        # Per-scene feedback template
├── docs/
│   └── WORKFLOW.md               # Step-by-step creation process
└── .claude/
    └── skills/                   # Claude Code skill (auto-loads)
```
