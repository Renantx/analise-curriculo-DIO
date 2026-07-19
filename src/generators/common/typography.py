"""Tipografia e espaçamento para PDF."""

from __future__ import annotations

from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm

from src.domain.enums import Density

DENSITY_LEADING = {
    Density.COMFORTABLE: 1.35,
    Density.NORMAL: 1.2,
    Density.COMPACT: 1.1,
    Density.SUPERCOMPACT: 1.0,
}


def density_spacing(density: Density) -> float:
    return DENSITY_LEADING.get(density, 1.2)


def build_styles(
    font_size: int = 11, density: Density = Density.NORMAL
) -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    leading = font_size * density_spacing(density)
    styles = {
        "title": ParagraphStyle(
            "DocTitle",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=font_size + 5,
            leading=(font_size + 5) * 1.2,
            spaceAfter=6,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=font_size + 1,
            leading=(font_size + 1) * 1.2,
            spaceAfter=8,
            textColor="#333333",
        ),
        "heading": ParagraphStyle(
            "DocHeading",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=font_size + 1,
            leading=(font_size + 1) * 1.15,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "DocBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=font_size,
            leading=leading,
            spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "DocSmall",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=max(8, font_size - 1),
            leading=max(10, font_size),
            textColor="#444444",
        ),
        "bullet": ParagraphStyle(
            "DocBullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=font_size,
            leading=leading,
            leftIndent=12,
            bulletIndent=0,
            spaceAfter=2,
        ),
    }
    return styles


__all__ = ["build_styles", "cm", "density_spacing", "mm"]
