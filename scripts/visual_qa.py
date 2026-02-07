#!/usr/bin/env python3
"""Frame-based visual QA for rendered videos.

Pipeline:
1) Extract evenly spaced frames with ffmpeg.
2) Score each frame for visual clutter via simple image heuristics.
3) Emit CSV + Markdown report and a flagged-frame contact sheet.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import math
from pathlib import Path
import subprocess
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw


@dataclass(slots=True)
class FrameMetric:
    path: Path
    index: int
    timestamp_s: float
    content_ratio: float
    edge_ratio: float
    block_std: float
    clutter_score: float


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)


def ffprobe_duration(video: Path) -> float:
    out = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(video),
        ]
    ).stdout.strip()
    return float(out)


def extract_interval_frames(video: Path, out_dir: Path, seconds_per_frame: float) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video),
            "-vf",
            f"fps=1/{seconds_per_frame}",
            str(out_dir / "frame_%05d.png"),
        ]
    )


def _frame_background_distance(rgb: np.ndarray) -> np.ndarray:
    h, w, _ = rgb.shape
    edge_h = max(1, int(0.035 * h))
    edge_w = max(1, int(0.035 * w))
    border = np.concatenate(
        [
            rgb[:edge_h, :, :].reshape(-1, 3),
            rgb[-edge_h:, :, :].reshape(-1, 3),
            rgb[:, :edge_w, :].reshape(-1, 3),
            rgb[:, -edge_w:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    bg = np.median(border, axis=0)
    dist = np.linalg.norm(rgb - bg[None, None, :], axis=2)
    return dist / (math.sqrt(3) * 255.0)


def _edge_ratio(gray: np.ndarray) -> float:
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    grad = np.sqrt(gx * gx + gy * gy)
    return float(np.mean(grad > 0.12))


def _block_std(gray: np.ndarray, block: int = 32) -> float:
    h, w = gray.shape
    vals = []
    for y in range(0, h, block):
        for x in range(0, w, block):
            patch = gray[y : y + block, x : x + block]
            if patch.size == 0:
                continue
            vals.append(float(np.std(patch)))
    if not vals:
        return 0.0
    return float(np.mean(vals))


def score_frame(path: Path, index: int, timestamp_s: float) -> FrameMetric:
    arr = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
    dist = _frame_background_distance(arr * 255.0)
    content_ratio = float(np.mean(dist > 0.075))
    gray = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    edge_ratio = _edge_ratio(gray)
    block_std = _block_std(gray)
    block_term = min(1.0, block_std / 0.18)
    clutter = 0.45 * content_ratio + 0.40 * edge_ratio + 0.15 * block_term
    return FrameMetric(
        path=path,
        index=index,
        timestamp_s=timestamp_s,
        content_ratio=content_ratio,
        edge_ratio=edge_ratio,
        block_std=block_std,
        clutter_score=clutter,
    )


def seconds_to_hhmmss(s: float) -> str:
    whole = int(round(s))
    hh = whole // 3600
    mm = (whole % 3600) // 60
    ss = whole % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def write_csv(metrics: Iterable[FrameMetric], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "frame",
                "index",
                "timestamp_s",
                "timestamp_hms",
                "content_ratio",
                "edge_ratio",
                "block_std",
                "clutter_score",
            ]
        )
        for m in metrics:
            writer.writerow(
                [
                    m.path.name,
                    m.index,
                    f"{m.timestamp_s:.2f}",
                    seconds_to_hhmmss(m.timestamp_s),
                    f"{m.content_ratio:.4f}",
                    f"{m.edge_ratio:.4f}",
                    f"{m.block_std:.4f}",
                    f"{m.clutter_score:.4f}",
                ]
            )


def make_contact_sheet(flagged: list[FrameMetric], out_path: Path) -> None:
    if not flagged:
        return
    thumbs = []
    thumb_w = 320
    for m in flagged:
        img = Image.open(m.path).convert("RGB")
        ratio = thumb_w / img.width
        img = img.resize((thumb_w, int(img.height * ratio)))
        draw = ImageDraw.Draw(img)
        label = f"{m.path.name}  t={seconds_to_hhmmss(m.timestamp_s)}  s={m.clutter_score:.3f}"
        draw.rectangle((0, 0, img.width, 28), fill=(25, 25, 25))
        draw.text((8, 7), label, fill=(245, 245, 245))
        thumbs.append(img)

    cols = 3
    rows = math.ceil(len(thumbs) / cols)
    cell_w = max(i.width for i in thumbs)
    cell_h = max(i.height for i in thumbs)
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), color=(245, 241, 232))
    for i, img in enumerate(thumbs):
        r = i // cols
        c = i % cols
        sheet.paste(img, (c * cell_w, r * cell_h))
    sheet.save(out_path)


def write_report(
    out_path: Path,
    video: Path,
    duration: float,
    interval: float,
    metrics: list[FrameMetric],
    flagged: list[FrameMetric],
) -> None:
    avg = float(np.mean([m.clutter_score for m in metrics])) if metrics else 0.0
    mx = max(metrics, key=lambda m: m.clutter_score) if metrics else None
    lines = []
    lines.append("# Visual QA Report")
    lines.append("")
    lines.append(f"- `video`: `{video}`")
    lines.append(f"- `duration`: `{duration:.2f}s` ({seconds_to_hhmmss(duration)})")
    lines.append(f"- `sample_interval`: `{interval:.2f}s`")
    lines.append(f"- `sampled_frames`: `{len(metrics)}`")
    lines.append(f"- `avg_clutter_score`: `{avg:.4f}`")
    if mx is not None:
        lines.append(
            f"- `max_clutter_score`: `{mx.clutter_score:.4f}` at `{mx.path.name}` ({seconds_to_hhmmss(mx.timestamp_s)})"
        )
    lines.append(f"- `flagged_frames`: `{len(flagged)}`")
    lines.append("")
    lines.append("## Top Flagged Frames")
    lines.append("")
    lines.append("| frame | time | clutter | content | edge |")
    lines.append("|---|---:|---:|---:|---:|")
    for m in flagged:
        lines.append(
            f"| `{m.path.name}` | `{seconds_to_hhmmss(m.timestamp_s)}` | `{m.clutter_score:.4f}` | `{m.content_ratio:.4f}` | `{m.edge_ratio:.4f}` |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run visual QA on a rendered video.")
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--interval", type=float, default=2.5, help="Seconds between sampled frames.")
    parser.add_argument("--top-k", type=int, default=18, help="Number of high-clutter frames to flag.")
    parser.add_argument(
        "--score-threshold",
        type=float,
        default=0.22,
        help="Minimum clutter score for a frame to be auto-flagged.",
    )
    args = parser.parse_args()

    video = args.video.resolve()
    if not video.exists():
        raise SystemExit(f"Video does not exist: {video}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = args.out_dir or Path("qa") / f"{video.stem}_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)

    frames_dir = out_dir / "frames"
    duration = ffprobe_duration(video)
    extract_interval_frames(video, frames_dir, args.interval)

    frame_paths = sorted(frames_dir.glob("frame_*.png"))
    metrics: list[FrameMetric] = []
    for i, frame in enumerate(frame_paths, start=1):
        t = (i - 1) * args.interval
        metrics.append(score_frame(frame, i, t))

    metrics_sorted = sorted(metrics, key=lambda m: m.clutter_score, reverse=True)
    by_threshold = [m for m in metrics_sorted if m.clutter_score >= args.score_threshold]
    flagged = by_threshold[: args.top_k]
    if len(flagged) < min(args.top_k, len(metrics_sorted)):
        # Guarantee some flagged examples even when scores are low.
        needed = args.top_k - len(flagged)
        flagged.extend([m for m in metrics_sorted if m not in flagged][:needed])

    csv_path = out_dir / "frame_metrics.csv"
    write_csv(metrics, csv_path)

    flagged_dir = out_dir / "flagged"
    flagged_dir.mkdir(exist_ok=True)
    for m in flagged:
        target = flagged_dir / m.path.name
        if not target.exists():
            target.write_bytes(m.path.read_bytes())

    sheet_path = out_dir / "flagged_contact_sheet.png"
    make_contact_sheet(flagged, sheet_path)

    report_path = out_dir / "report.md"
    write_report(report_path, video, duration, args.interval, metrics, flagged)

    print(f"Visual QA complete: {out_dir}")
    print(f"- report: {report_path}")
    print(f"- metrics: {csv_path}")
    print(f"- contact sheet: {sheet_path}")
    print(f"- flagged frames: {flagged_dir}")


if __name__ == "__main__":
    main()
