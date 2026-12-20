"""Data models for repository health scoring results."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class SignalResult:
    name: str
    passed: bool
    points: float
    max_points: float
    reason: str


@dataclass(frozen=True)
class DimensionScore:
    key: str
    label: str
    weight: float
    score: float  # 0..100
    signals: list[SignalResult] = field(default_factory=list)


@dataclass(frozen=True)
class HealthReport:
    repository: str
    total_score: float  # 0..100
    grade: str
    dimensions: list[DimensionScore]
    recommendations: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_markdown(self) -> str:
        lines = [
            f"# Health Score Report: `{self.repository}`",
            "",
            f"- **Overall Score:** **{self.total_score:.1f} / 100**",
            f"- **Grade:** **{self.grade}**",
            "",
            "| Dimension | Weight | Score | Weighted |",
            "| --- | ---: | ---: | ---: |",
        ]
        for dim in self.dimensions:
            weighted = dim.score * dim.weight
            lines.append(
                f"| {dim.label} | {int(dim.weight * 100)}% | {dim.score:.1f} | {weighted:.1f} |"
            )
        if self.recommendations:
            lines.extend(["", "## Top Recommendations"])
            for rec in self.recommendations:
                lines.append(f"- {rec}")
        return "
".join(lines) + "
"

    def to_text(self) -> str:
        lines = [
            f"Repository: {self.repository}",
            f"Score:      {self.total_score:.1f}/100 (Grade {self.grade})",
            "",
        ]
        for dim in self.dimensions:
            lines.append(f"- {dim.label:<30} {dim.score:5.1f}/100 (weight {int(dim.weight * 100)}%)")
        if self.recommendations:
            lines.append("
Recommendations:")
            for rec in self.recommendations:
                lines.append(f"  * {rec}")
        return "
".join(lines) + "
"
