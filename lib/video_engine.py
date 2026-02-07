"""Reusable JSON storyboard loader for voiceover-driven Manim videos."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import json
import re
from typing import Any


_SENTENCE_END_RE = re.compile(r"[.!?](?:\s|$)")


@dataclass(slots=True)
class StoryboardMeta:
    title: str
    version: str = "1.0"
    voice: str = "am_puck"
    fps_hint: int = 30


@dataclass(slots=True)
class StorySegment:
    id: str
    scene: str
    action: str
    voice: str
    hold: float = 0.0
    data: dict[str, Any] = field(default_factory=dict)

    def sentence_count(self) -> int:
        return len(_SENTENCE_END_RE.findall(self.voice))


@dataclass(slots=True)
class Storyboard:
    meta: StoryboardMeta
    segments: list[StorySegment]

    @classmethod
    def load(
        cls,
        path: str | Path,
        *,
        warn_long_voice: bool = True,
        max_sentences_per_segment: int = 2,
    ) -> "Storyboard":
        path = Path(path)
        payload = json.loads(path.read_text(encoding="utf-8"))

        if "segments" not in payload:
            raise ValueError(f"Storyboard {path} has no 'segments' field.")

        raw_meta = payload.get("meta", {})
        meta = StoryboardMeta(
            title=raw_meta.get("title", path.stem),
            version=raw_meta.get("version", "1.0"),
            voice=raw_meta.get("voice", "am_puck"),
            fps_hint=int(raw_meta.get("fps_hint", 30)),
        )

        segments: list[StorySegment] = []
        for i, raw in enumerate(payload["segments"]):
            for key in ("id", "scene", "action", "voice"):
                if key not in raw:
                    raise ValueError(
                        f"Storyboard {path} segment #{i} missing required key: {key}"
                    )
            seg = StorySegment(
                id=str(raw["id"]),
                scene=str(raw["scene"]),
                action=str(raw["action"]),
                voice=str(raw["voice"]).strip(),
                hold=float(raw.get("hold", 0.0)),
                data=dict(raw.get("data", {})),
            )
            if not seg.voice:
                raise ValueError(f"Storyboard {path} segment '{seg.id}' has empty voice.")
            if warn_long_voice and seg.sentence_count() > max_sentences_per_segment:
                print(
                    "[storyboard warning] "
                    f"segment '{seg.id}' has {seg.sentence_count()} sentences; "
                    f"target is <= {max_sentences_per_segment} for stable local TTS pacing."
                )
            segments.append(seg)

        if not segments:
            raise ValueError(f"Storyboard {path} has zero segments.")
        return cls(meta=meta, segments=segments)

    def scene_order(self) -> list[str]:
        order: list[str] = []
        for seg in self.segments:
            if seg.scene not in order:
                order.append(seg.scene)
        return order

    def for_scene(self, scene: str) -> list[StorySegment]:
        return [seg for seg in self.segments if seg.scene == scene]
