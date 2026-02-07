#!/bin/bash
set -euo pipefail

# Render a Manim video at the specified quality.
#
# Usage:
#   ./scripts/render.sh <scene_file> <ClassName> [ql|qm|qh]
#
# Examples:
#   ./scripts/render.sh projects/lda/lda_video.py LDAExplainer ql   # low quality, fast
#   ./scripts/render.sh projects/lda/lda_video.py LDAExplainer qm   # 720p30 for review
#   ./scripts/render.sh projects/lda/lda_video.py LDAExplainer qh   # 1080p60 final

SCENE="${1:?Usage: render.sh <scene_file> <ClassName> [ql|qm|qh]}"
CLASS="${2:?Usage: render.sh <scene_file> <ClassName> [ql|qm|qh]}"
QUALITY="${3:-qm}"

case "$QUALITY" in
  ql) FLAGS="-ql" ;;
  qm) FLAGS="-qm --fps 30" ;;
  qh) FLAGS="-qh --fps 60" ;;
  *)  echo "Unknown quality: $QUALITY (use ql, qm, or qh)" && exit 1 ;;
esac

echo "Rendering $CLASS from $SCENE at $QUALITY..."
# shellcheck disable=SC2086
uv run manim render $FLAGS "$SCENE" "$CLASS"
echo "Done."
