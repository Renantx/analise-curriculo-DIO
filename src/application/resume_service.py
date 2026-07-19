"""Serviço de currículo."""

from __future__ import annotations

from src.application.import_export_service import export_envelope
from src.domain.enums import DocumentType, ValidationLevel
from src.domain.exceptions import InvalidDocumentDataError
from src.domain.models.resume import Resume
from src.domain.validators import has_blocking_errors, validate_resume
from src.generators.docx.resume_docx import generate_resume_docx
from src.generators.pdf.resume_pdf import generate_resume_pdf, resume_plain_text
from src.utils.text import build_export_filename, normalize_spaces


def normalize_resume(resume: Resume) -> Resume:
    resume.contact.full_name = normalize_spaces(resume.contact.full_name)
    resume.contact.email = normalize_spaces(resume.contact.email)
    resume.summary = resume.summary.strip()
    # dedupe skills exatas
    seen: set[str] = set()
    unique = []
    for skill in resume.skills:
        key = normalize_spaces(skill.name).lower()
        if not key or key in seen:
            continue
        seen.add(key)
        skill.name = normalize_spaces(skill.name)
        unique.append(skill)
    resume.skills = unique
    return resume


def build_resume_exports(resume: Resume) -> dict[str, tuple[str, bytes, str]]:
    """Retorna mapa format -> (filename, bytes, mime)."""
    resume = normalize_resume(resume)
    issues = validate_resume(resume)
    if has_blocking_errors(issues):
        msgs = [i.message for i in issues if i.level == ValidationLevel.ERROR]
        raise InvalidDocumentDataError("; ".join(msgs))
    name = resume.contact.full_name or "candidato"
    locale = resume.settings.locale.value
    pdf = generate_resume_pdf(resume)
    docx = generate_resume_docx(resume)
    js = export_envelope(DocumentType.RESUME, locale, resume)
    return {
        "pdf": (build_export_filename("resume", name, locale, "pdf"), pdf, "application/pdf"),
        "docx": (
            build_export_filename("resume", name, locale, "docx"),
            docx,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        "json": (build_export_filename("resume", name, locale, "json"), js, "application/json"),
    }


def resume_text_for_ats(resume: Resume) -> str:
    return resume_plain_text(normalize_resume(resume))
