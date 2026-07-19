"""Modelo de relatório técnico."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.domain.enums import Locale, PaperSize


@dataclass
class AnnexImage:
    filename: str = ""
    caption: str = ""
    source: str = ""
    alt_text: str = ""
    # Conteúdo permanece em memória (session); não serializar bytes no JSON por padrão.
    content_type: str = "image/png"
    data: bytes | None = None


@dataclass
class ReportSettings:
    paper: PaperSize = PaperSize.A4
    margin_cm: float = 3.0
    line_spacing: float = 1.5
    numbered_headings: bool = True


@dataclass
class TechnicalReport:
    author: str = ""
    institution: str = ""
    title: str = ""
    subtitle: str = ""
    city: str = ""
    year: str = ""
    advisor: str = ""
    abstract_pt: str = ""
    keywords_pt: list[str] = field(default_factory=list)
    abstract_en: str = ""
    keywords_en: list[str] = field(default_factory=list)
    introduction: str = ""
    objectives: str = ""
    methodology: str = ""
    development: str = ""
    results: str = ""
    discussion: str = ""
    conclusion: str = ""
    recommendations: str = ""
    references: list[str] = field(default_factory=list)
    glossary: list[str] = field(default_factory=list)
    appendices: list[str] = field(default_factory=list)
    annexes: list[AnnexImage] = field(default_factory=list)
    settings: ReportSettings = field(default_factory=ReportSettings)
    locale: Locale = Locale.PT_BR
