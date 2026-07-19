"""Serviço de relatório técnico."""

from __future__ import annotations

from src.application.import_export_service import export_envelope
from src.domain.enums import DocumentType, ValidationLevel
from src.domain.exceptions import InvalidDocumentDataError
from src.domain.models.technical_report import TechnicalReport
from src.domain.validators import has_blocking_errors, validate_technical_report
from src.generators.docx.report_docx import generate_report_docx
from src.generators.pdf.report_pdf import generate_report_pdf
from src.utils.text import build_export_filename


def build_report_exports(report: TechnicalReport) -> dict[str, tuple[str, bytes, str]]:
    issues = validate_technical_report(report)
    if has_blocking_errors(issues):
        msgs = [i.message for i in issues if i.level == ValidationLevel.ERROR]
        raise InvalidDocumentDataError("; ".join(msgs))
    name = report.title or "relatorio"
    locale = report.locale.value
    return {
        "pdf": (
            build_export_filename("technical_report", name, locale, "pdf"),
            generate_report_pdf(report),
            "application/pdf",
        ),
        "docx": (
            build_export_filename("technical_report", name, locale, "docx"),
            generate_report_docx(report),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        "json": (
            build_export_filename("technical_report", name, locale, "json"),
            export_envelope(DocumentType.TECHNICAL_REPORT, locale, report),
            "application/json",
        ),
    }
