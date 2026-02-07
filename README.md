# Manim Explainer

A pipeline for producing narrated animated explainer videos using [Manim Community](https://www.manim.community/) for animation and [Kokoro TTS](https://github.com/hexgrad/kokoro) for local text-to-speech.

## Example Output

https://github.com/user-attachments/assets/placeholder

> *LDA (Latent Dirichlet Allocation) explainer — 5 scenes, ~6 minutes, rendered at 720p30.
> Source: [`projects/lda/`](projects/lda/)*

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

# Create a new project
mkdir -p projects/my_topic/input

# Add your topic brief
cat > projects/my_topic/input/brief.md << 'EOF'
# My Topic — Brief
## What to explain
...
## Target audience
...
## Duration
~5 minutes
EOF

# Ask Claude Code to take it from here
# (it reads input/, generates a plan, builds the video, and iterates with you)
```

Or render the included example directly:

```bash
./scripts/render.sh projects/lda/lda_video.py LDAExplainer qm
```

Output lands in `media/videos/`.

## Workflow

1. **Describe your topic** — drop source materials into `projects/<name>/input/`
2. **Plan the video** — generate a scene-by-scene plan in `PLAN.md`
3. **Build** — write scene code following the audio-first pattern
4. **Render & review** — render at 720p30, extract screenshots, spot issues
5. **Iterate** — fix issues, re-render, update `REVIEW.md`, repeat
6. **Ship** — final render at 1080p60

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the full step-by-step process.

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

If you use [Claude Code](https://claude.ai/claude-code), the repo includes a bundled skill at `.claude/skills/` that auto-loads when you work in this directory. It orchestrates the full workflow — from reading your input materials to planning scenes, generating code, reviewing screenshots, and iterating on feedback.

## Project Structure

```
├── README.md                     # This file
├── pyproject.toml                # Python deps (uv sync)
├── kokoro_service.py             # Multi-voice TTS service
├── projects/                     # Where all video work happens
│   └── lda/                      # Complete worked example
│       ├── input/
│       │   └── brief.md          # Topic brief (what to explain)
│       ├── PLAN.md               # Scene-by-scene video plan
│       ├── REVIEW.md             # Feedback & iteration log
│       ├── lda_video.py          # Video implementation
│       ├── LDAExplainer.mp4      # Rendered video
│       └── LDAExplainer.srt      # Subtitles
├── templates/
│   ├── starter_video.py          # Minimal 3-scene skeleton
│   ├── PLAN_TEMPLATE.md          # Video plan template
│   └── REVIEW_TEMPLATE.md        # Review & iteration template
├── scripts/
│   ├── render.sh                 # Render wrapper (ql/qm/qh)
│   ├── extract_frames.sh         # Screenshot extraction
│   └── visual_qa.py              # Frame-based clutter scoring
├── lib/
│   ├── video_engine.py           # JSON storyboard loader
│   └── layout_guard.py           # Overlap/off-screen detection
├── docs/
│   └── WORKFLOW.md               # Full creation workflow
└── .claude/
    └── skills/                   # Claude Code skill (auto-loads)
```
