"""Serviço ATS."""

from __future__ import annotations

from src.analyzers.ats_analyzer import analyze_text
from src.analyzers.docx_extractor import extract_docx_text
from src.analyzers.pdf_extractor import extract_pdf_text
from src.application.resume_service import resume_text_for_ats
from src.domain.models.ats_result import AtsResult
from src.domain.models.resume import Resume
from src.utils.file_validation import validate_document_upload


def analyze_resume_session(resume: Resume, job_description: str = "") -> AtsResult:
    text = resume_text_for_ats(resume)
    return analyze_text(text, job_description=job_description)


def analyze_upload(
    filename: str,
    data: bytes,
    content_type: str | None = None,
    job_description: str = "",
) -> AtsResult:
    ext = validate_document_upload(filename, data, content_type)
    if ext == ".pdf":
        extracted = extract_pdf_text(data)
        return analyze_text(
            extracted.text,
            job_description=job_description,
            extraction_warnings=extracted.warnings,
            probable_scanned=extracted.probable_scanned,
        )
    extracted_docx = extract_docx_text(data)
    return analyze_text(
        extracted_docx.text,
        job_description=job_description,
        extraction_warnings=extracted_docx.warnings,
        header_footer_warning=bool(extracted_docx.header_footer_text.strip()),
    )
