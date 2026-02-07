# Manim Voice Kit

An agentic template for producing narrated animated videos. Clone it, describe your topic, and let your AI coding agent (Claude Code, Codex, etc.) handle the rest — from planning scenes to rendering the final cut.

Everything runs locally: [Manim Community](https://www.manim.community/) for animation, [Kokoro TTS](https://github.com/hexgrad/kokoro) for text-to-speech. No cloud APIs, no keys, no subscriptions.

## How It Works

This isn't a library you import — it's a **workspace you clone and co-create in** with your AI coding agent. The repo includes structured templates, a bundled skill file, and a worked example so your agent knows exactly how to drive the process.

```
You describe a topic → Agent plans the video → Agent writes the code →
You review screenshots → Agent fixes issues → Repeat until done
```

## Example Output

https://github.com/user-attachments/assets/placeholder

> *LDA (Latent Dirichlet Allocation) explainer — 5 scenes, ~6 minutes, rendered at 720p30.
> Source: [`projects/lda/`](projects/lda/)*

## Prerequisites

```bash
# System dependencies
brew install cairo pkg-config ffmpeg
```

## Quick Start

```bash
# Clone and install — creates a .venv with Python 3.12 automatically
git clone <repo-url> && cd manim-voice-kit
uv sync   # installs all deps into .venv (Python 3.12, Kokoro requires <3.13)

# Create a project and describe your topic
mkdir -p projects/my_topic/input
cat > projects/my_topic/input/brief.md << 'EOF'
# My Topic — Brief
## What to explain
...
## Target audience
...
## Duration
~5 minutes
EOF

# Open in your agentic coding tool and ask it to make the video
# Claude Code: it auto-loads the skill from .claude/skills/
# Codex / others: point them at docs/WORKFLOW.md for the full process
```

Or render the included example directly:

```bash
./scripts/render.sh projects/lda/lda_video.py LDAExplainer qm
```

## Workflow

1. **Describe your topic** — drop source materials into `projects/<name>/input/`
2. **Plan the video** — agent generates a scene-by-scene plan in `PLAN.md`
3. **Build** — agent writes scene code following the audio-first pattern
4. **Render & review** — render at 720p30, extract screenshots every 2s, **review every frame** for overlaps/clutter
5. **Iterate** — agent fixes issues, re-renders, you review screenshots again
6. **Ship** — final render at 1080p60

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for the full step-by-step process.

## Agent Integration

**Claude Code** — the repo includes a bundled skill at `.claude/skills/` that auto-loads when you work in this directory. It teaches Claude the full 6-phase workflow: input analysis, planning, building, rendering, reviewing, and iterating. Just open the repo and start talking.

**Other agents** (Codex, Cursor, Windsurf, etc.) — point them at [docs/WORKFLOW.md](docs/WORKFLOW.md) and the templates in `templates/`. The structured input/plan/review files give any agent enough context to drive the process.

## Voices & Languages

50+ voices across 9 languages, all running locally via [Kokoro TTS](https://github.com/hexgrad/kokoro):

| Language | Example voices | `lang_code` |
|----------|---------------|-------------|
| English (US) | `puck`, `heart`, `bella`, `nova` | `a` (auto) |
| English (UK) | `george`, `alice`, `emma` | `b` (auto) |
| Spanish | `dora`, `alex` | `e` (auto) |
| French | `siwis` | `f` (auto) |
| Hindi | `omega`, `hf_alpha` | `h` (auto) |
| Italian | `nicola`, `sara` | `i` (auto) |
| Japanese | `gongitsune`, `kumo` | `j` (auto) |
| Portuguese (BR) | `pf_dora`, `pm_alex` | `p` (auto) |
| Mandarin | `xiaobei`, `yunxi` | `z` (auto) |

Language is auto-detected from the voice name — no need to set `lang_code` manually.

```python
KokoroService(voice="puck")      # American English male (default)
KokoroService(voice="dora")      # Spanish female
KokoroService(voice="nicola")    # Italian male
KokoroService(voice="xiaobei")   # Mandarin Chinese female
```

Japanese and Mandarin require extra packages: `uv add "misaki[ja]" "misaki[zh]"`.

Full list in [`kokoro_service.py`](kokoro_service.py).

## Project Structure

```
├── projects/                     # Where all video work happens
│   └── lda/                      # Complete worked example
│       ├── input/brief.md        # Topic brief (what to explain)
│       ├── PLAN.md               # Scene-by-scene video plan
│       ├── REVIEW.md             # Feedback & iteration log
│       ├── lda_video.py          # Video implementation
│       ├── LDAExplainer.mp4      # Rendered video
│       └── LDAExplainer.srt      # Subtitles
├── templates/                    # Starting points for new projects
│   ├── starter_video.py          # Minimal 3-scene skeleton
│   ├── PLAN_TEMPLATE.md          # Video plan template
│   └── REVIEW_TEMPLATE.md        # Review & iteration template
├── scripts/                      # Render, extract, QA
├── lib/                          # Video engine & layout guard
├── docs/WORKFLOW.md              # Full creation workflow
├── kokoro_service.py             # Multi-voice local TTS
└── .claude/skills/               # Claude Code skill (auto-loads)
```
