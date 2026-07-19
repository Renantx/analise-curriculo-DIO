"""Serviço de cover letter."""

from __future__ import annotations

from src.application.import_export_service import export_envelope
from src.domain.enums import DocumentType, ValidationLevel
from src.domain.exceptions import InvalidDocumentDataError
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.resume import Resume
from src.domain.validators import has_blocking_errors, validate_cover_letter
from src.generators.docx.cover_letter_docx import generate_cover_letter_docx
from src.generators.pdf.cover_letter_pdf import generate_cover_letter_pdf
from src.utils.text import build_export_filename


def import_from_resume(letter: CoverLetter, resume: Resume) -> CoverLetter:
    c = resume.contact
    letter.sender_name = letter.sender_name or c.full_name
    letter.sender_email = letter.sender_email or c.email
    letter.sender_phone = letter.sender_phone or c.phone
    letter.sender_city = letter.sender_city or c.city
    letter.signature = letter.signature or c.full_name
    letter.locale = resume.settings.locale
    return letter


def build_cover_letter_exports(letter: CoverLetter) -> dict[str, tuple[str, bytes, str]]:
    issues = validate_cover_letter(letter)
    if has_blocking_errors(issues):
        msgs = [i.message for i in issues if i.level == ValidationLevel.ERROR]
        raise InvalidDocumentDataError("; ".join(msgs))
    name = letter.sender_name or "carta"
    locale = letter.locale.value
    return {
        "pdf": (
            build_export_filename("cover_letter", name, locale, "pdf"),
            generate_cover_letter_pdf(letter),
            "application/pdf",
        ),
        "docx": (
            build_export_filename("cover_letter", name, locale, "docx"),
            generate_cover_letter_docx(letter),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        "json": (
            build_export_filename("cover_letter", name, locale, "json"),
            export_envelope(DocumentType.COVER_LETTER, locale, letter),
            "application/json",
        ),
    }
