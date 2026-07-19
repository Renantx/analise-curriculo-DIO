"""Resultado da análise ATS."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CriterionScore:
    id: str
    label: str
    max_points: int
    earned: float
    rationale: str


@dataclass
class AtsResult:
    score: float
    classification: str
    criteria: list[CriterionScore] = field(default_factory=list)
    sections_found: list[str] = field(default_factory=list)
    sections_missing: list[str] = field(default_factory=list)
    extraction_integrity: str = ""
    keywords_matched: list[str] = field(default_factory=list)
    keywords_missing: list[str] = field(default_factory=list)
    critical_alerts: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    raw_text: str = ""
    warnings: list[str] = field(default_factory=list)
    probable_scanned: bool = False
