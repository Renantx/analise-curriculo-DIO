"""Testes de integração de fluxos principais."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from pypdf import PdfReader
from src.analyzers.docx_extractor import extract_docx_text
from src.analyzers.pdf_extractor import extract_pdf_text
from src.application.ats_service import analyze_resume_session, analyze_upload
from src.application.cover_letter_service import build_cover_letter_exports
from src.application.demo_data import demo_cover_letter, demo_proposal, demo_report, demo_resume
from src.application.import_export_service import parse_envelope, resume_from_dict
from src.application.proposal_service import build_proposal_exports
from src.application.report_service import build_report_exports
from src.application.resume_service import build_resume_exports
from src.domain.enums import Locale
from src.generators.docx.resume_docx import generate_resume_docx
from src.generators.pdf.resume_pdf import generate_resume_pdf


def test_full_resume_pt_flow():
    resume = demo_resume(Locale.PT_BR)
    exports = build_resume_exports(resume)
    assert set(exports) == {"pdf", "docx", "json"}
    env = parse_envelope(exports["json"][1])
    restored = resume_from_dict(env["data"])
    assert restored.contact.email.endswith("@example.com")


def test_full_resume_en_flow():
    exports = build_resume_exports(demo_resume(Locale.EN_US))
    assert exports["pdf"][0].startswith("resume-")


def test_ats_session_and_job():
    resume = demo_resume(Locale.PT_BR)
    result = analyze_resume_session(
        resume, job_description="Python SQL Streamlit comunicação testes"
    )
    assert result.score > 40
    assert result.keywords_matched or result.keywords_missing is not None


def test_ats_pdf_upload():
    pdf = generate_resume_pdf(demo_resume(Locale.PT_BR))
    result = analyze_upload("curriculo.pdf", pdf, "application/pdf")
    assert result.score >= 0
    assert "Marina" in result.raw_text or len(result.raw_text) > 50


def test_ats_docx_upload():
    docx = generate_resume_docx(demo_resume(Locale.PT_BR))
    result = analyze_upload(
        "curriculo.docx",
        docx,
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    assert len(result.raw_text) > 20


def test_extractors():
    pdf = generate_resume_pdf(demo_resume(Locale.PT_BR))
    docx = generate_resume_docx(demo_resume(Locale.PT_BR))
    assert "Marina" in extract_pdf_text(pdf).text
    assert "Marina" in extract_docx_text(docx).text


def test_cover_proposal_report_integration():
    cl = build_cover_letter_exports(demo_cover_letter(Locale.PT_BR))
    prop = build_proposal_exports(demo_proposal(Locale.PT_BR))
    rep = build_report_exports(demo_report(Locale.PT_BR))
    for bundle in (cl, prop, rep):
        assert bundle["pdf"][1].startswith(b"%PDF")
        Document(BytesIO(bundle["docx"][1]))
        PdfReader(BytesIO(bundle["pdf"][1]))
