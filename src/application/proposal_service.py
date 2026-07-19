"""Serviço de proposta comercial."""

from __future__ import annotations

from src.application.import_export_service import export_envelope
from src.domain.enums import DocumentType, ValidationLevel
from src.domain.exceptions import InvalidDocumentDataError
from src.domain.models.proposal import Proposal
from src.domain.validators import has_blocking_errors, validate_proposal
from src.generators.docx.proposal_docx import generate_proposal_docx
from src.generators.pdf.proposal_pdf import generate_proposal_pdf
from src.utils.text import build_export_filename


def build_proposal_exports(proposal: Proposal) -> dict[str, tuple[str, bytes, str]]:
    issues = validate_proposal(proposal)
    if has_blocking_errors(issues):
        msgs = [i.message for i in issues if i.level == ValidationLevel.ERROR]
        raise InvalidDocumentDataError("; ".join(msgs))
    name = proposal.meta.title or "proposta"
    locale = proposal.locale.value
    return {
        "pdf": (
            build_export_filename("proposal", name, locale, "pdf"),
            generate_proposal_pdf(proposal),
            "application/pdf",
        ),
        "docx": (
            build_export_filename("proposal", name, locale, "docx"),
            generate_proposal_docx(proposal),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        "json": (
            build_export_filename("proposal", name, locale, "json"),
            export_envelope(DocumentType.PROPOSAL, locale, proposal),
            "application/json",
        ),
    }
