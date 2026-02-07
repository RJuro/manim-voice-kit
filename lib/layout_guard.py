"""Lightweight overlap/off-screen checks for Manim layouts."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable

import numpy as np
from manim import Mobject, config, logger


@dataclass(slots=True)
class LayoutIssue:
    kind: str
    a: str
    b: str | None
    detail: str


def _bbox(mob: Mobject) -> tuple[float, float, float, float]:
    return (
        mob.get_left()[0],
        mob.get_right()[0],
        mob.get_bottom()[1],
        mob.get_top()[1],
    )


def _overlap_area(a: Mobject, b: Mobject) -> float:
    l1, r1, b1, t1 = _bbox(a)
    l2, r2, b2, t2 = _bbox(b)
    x_overlap = min(r1, r2) - max(l1, l2)
    y_overlap = min(t1, t2) - max(b1, b2)
    if x_overlap <= 0 or y_overlap <= 0:
        return 0.0
    return float(x_overlap * y_overlap)


class LayoutGuard:
    """Checks and gently reflows mobjects to reduce visual collisions."""

    def __init__(
        self,
        *,
        margin: float = 0.2,
        min_overlap_area: float = 0.04,
        max_reflow_steps: int = 10,
    ) -> None:
        self.margin = margin
        self.min_overlap_area = min_overlap_area
        self.max_reflow_steps = max_reflow_steps

    def audit(
        self,
        named_mobjects: dict[str, Mobject] | Iterable[tuple[str, Mobject]],
        *,
        label: str = "",
        auto_reflow: bool = True,
        allow_overlap: set[tuple[str, str]] | None = None,
    ) -> list[LayoutIssue]:
        if not isinstance(named_mobjects, dict):
            named_mobjects = dict(named_mobjects)
        allow_overlap = allow_overlap or set()

        issues: list[LayoutIssue] = []
        if auto_reflow:
            self._fit_to_frame(named_mobjects, issues)
            self._reflow_overlaps(named_mobjects, issues, allow_overlap=allow_overlap)
        else:
            self._check_frame(named_mobjects, issues)
            self._check_overlaps(named_mobjects, issues, allow_overlap=allow_overlap)

        if issues:
            prefix = f"[layout:{label}] " if label else "[layout] "
            for issue in issues:
                peer = f", b={issue.b}" if issue.b else ""
                logger.warning(prefix + f"{issue.kind}: a={issue.a}{peer} ({issue.detail})")
        return issues

    def _frame_limits(self) -> tuple[float, float, float, float]:
        half_w = config.frame_width / 2 - self.margin
        half_h = config.frame_height / 2 - self.margin
        return (-half_w, half_w, -half_h, half_h)

    def _fit_to_frame(
        self, named_mobjects: dict[str, Mobject], issues: list[LayoutIssue]
    ) -> None:
        x_min, x_max, y_min, y_max = self._frame_limits()
        for name, mob in named_mobjects.items():
            l, r, b, t = _bbox(mob)
            dx = 0.0
            dy = 0.0
            if l < x_min:
                dx = x_min - l
            elif r > x_max:
                dx = x_max - r
            if b < y_min:
                dy = y_min - b
            elif t > y_max:
                dy = y_max - t
            if abs(dx) > 1e-6 or abs(dy) > 1e-6:
                mob.shift(np.array([dx, dy, 0.0]))
                issues.append(
                    LayoutIssue(
                        kind="offscreen",
                        a=name,
                        b=None,
                        detail=f"shifted by ({dx:.2f}, {dy:.2f}) to fit frame",
                    )
                )

    def _check_frame(
        self, named_mobjects: dict[str, Mobject], issues: list[LayoutIssue]
    ) -> None:
        x_min, x_max, y_min, y_max = self._frame_limits()
        for name, mob in named_mobjects.items():
            l, r, b, t = _bbox(mob)
            if l < x_min or r > x_max or b < y_min or t > y_max:
                issues.append(
                    LayoutIssue(
                        kind="offscreen",
                        a=name,
                        b=None,
                        detail=f"bounds=({l:.2f}, {r:.2f}, {b:.2f}, {t:.2f})",
                    )
                )

    def _pair_is_allowed(
        self, a: str, b: str, *, allow_overlap: set[tuple[str, str]]
    ) -> bool:
        return (a, b) in allow_overlap or (b, a) in allow_overlap

    def _check_overlaps(
        self,
        named_mobjects: dict[str, Mobject],
        issues: list[LayoutIssue],
        *,
        allow_overlap: set[tuple[str, str]],
    ) -> None:
        for (name_a, mob_a), (name_b, mob_b) in combinations(named_mobjects.items(), 2):
            if self._pair_is_allowed(name_a, name_b, allow_overlap=allow_overlap):
                continue
            area = _overlap_area(mob_a, mob_b)
            if area > self.min_overlap_area:
                issues.append(
                    LayoutIssue(
                        kind="overlap",
                        a=name_a,
                        b=name_b,
                        detail=f"intersection area {area:.3f}",
                    )
                )

    def _reflow_overlaps(
        self,
        named_mobjects: dict[str, Mobject],
        issues: list[LayoutIssue],
        *,
        allow_overlap: set[tuple[str, str]],
    ) -> None:
        for _ in range(self.max_reflow_steps):
            moved = False
            for (name_a, mob_a), (name_b, mob_b) in combinations(
                named_mobjects.items(), 2
            ):
                if self._pair_is_allowed(name_a, name_b, allow_overlap=allow_overlap):
                    continue
                area = _overlap_area(mob_a, mob_b)
                if area <= self.min_overlap_area:
                    continue
                delta = mob_b.get_center() - mob_a.get_center()
                if np.linalg.norm(delta) < 1e-3:
                    delta = np.array([0.4, 0.3, 0.0])
                direction = delta / np.linalg.norm(delta)
                mob_b.shift(direction * 0.12 + np.array([0.0, 0.04, 0.0]))
                moved = True
                issues.append(
                    LayoutIssue(
                        kind="overlap",
                        a=name_a,
                        b=name_b,
                        detail=f"nudged '{name_b}' away (area {area:.3f})",
                    )
                )
            if not moved:
                break
            self._fit_to_frame(named_mobjects, issues)
