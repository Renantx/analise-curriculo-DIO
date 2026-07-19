"""Cover letter PDF."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.cover_letter import CoverLetter
from src.generators.common.formatting import pdf_escape
from src.generators.common.typography import build_styles
from src.utils.dates import format_date


def generate_cover_letter_pdf(letter: CoverLetter) -> bytes:
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )
        styles = build_styles(11)
        locale = letter.locale.value
        story: list = []
        story.append(Paragraph(pdf_escape(letter.sender_name), styles["title"]))
        meta = " | ".join(
            x for x in [letter.sender_email, letter.sender_phone, letter.sender_city] if x
        )
        if meta:
            story.append(Paragraph(pdf_escape(meta), styles["small"]))
        story.append(Spacer(1, 12))
        if letter.letter_date:
            story.append(
                Paragraph(pdf_escape(format_date(letter.letter_date, locale)), styles["body"])
            )
        if letter.recipient_name or letter.company:
            story.append(
                Paragraph(
                    pdf_escape(f"{letter.recipient_name}<br/>{letter.company}"), styles["body"]
                )
            )
        if letter.role:
            story.append(Paragraph(pdf_escape(letter.role), styles["small"]))
        story.append(Spacer(1, 10))
        if letter.salutation:
            story.append(Paragraph(pdf_escape(letter.salutation), styles["body"]))
        for part in (
            letter.opening,
            letter.experience,
            letter.motivation,
            letter.job_connection,
            letter.closing,
        ):
            if part.strip():
                story.append(Paragraph(pdf_escape(part), styles["body"]))
                story.append(Spacer(1, 6))
        if letter.signature:
            story.append(Spacer(1, 12))
            story.append(Paragraph(pdf_escape(letter.signature), styles["body"]))
        doc.build(story)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar PDF da cover letter.") from exc
