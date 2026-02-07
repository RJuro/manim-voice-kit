#!/usr/bin/env bash
set -euo pipefail

# Extract evenly spaced frames for visual QA.
#
# Usage:
#   scripts/extract_frames.sh <input_mp4> [out_dir] [seconds_per_frame]
#
# Example:
#   scripts/extract_frames.sh media/videos/lda_video_v3/720p30/LDAExplainerCinematic.mp4 screenshots_v3 2

INPUT="${1:?Input video path is required}"
OUT_DIR="${2:-screenshots_v3}"
SECONDS_PER_FRAME="${3:-2}"

mkdir -p "$OUT_DIR"
ffmpeg -hide_banner -loglevel error \
  -i "$INPUT" \
  -vf "fps=1/${SECONDS_PER_FRAME}" \
  "${OUT_DIR}/frame_%03d.png"

echo "Extracted frames to ${OUT_DIR}"
