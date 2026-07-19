"""Cover letter DOCX."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from docx.shared import Cm

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.cover_letter import CoverLetter
from src.utils.dates import format_date


def generate_cover_letter_docx(letter: CoverLetter) -> bytes:
    try:
        doc = Document()
        for section in doc.sections:
            section.left_margin = Cm(2)
            section.right_margin = Cm(2)
        doc.add_heading(letter.sender_name or "—", level=0)
        meta = " | ".join(
            x for x in [letter.sender_email, letter.sender_phone, letter.sender_city] if x
        )
        if meta:
            doc.add_paragraph(meta)
        if letter.letter_date:
            doc.add_paragraph(format_date(letter.letter_date, letter.locale.value))
        if letter.recipient_name:
            doc.add_paragraph(letter.recipient_name)
        if letter.company:
            doc.add_paragraph(letter.company)
        if letter.role:
            doc.add_paragraph(letter.role)
        if letter.salutation:
            doc.add_paragraph(letter.salutation)
        for part in (
            letter.opening,
            letter.experience,
            letter.motivation,
            letter.job_connection,
            letter.closing,
        ):
            if part.strip():
                doc.add_paragraph(part)
        if letter.signature:
            doc.add_paragraph(letter.signature)
        buffer = BytesIO()
        doc.save(buffer)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar DOCX da cover letter.") from exc
