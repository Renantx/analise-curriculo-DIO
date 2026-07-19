"""Testes de geração PDF/DOCX."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from pypdf import PdfReader
from src.domain.models.resume import ContactInfo, Resume
from src.generators.docx.cover_letter_docx import generate_cover_letter_docx
from src.generators.docx.proposal_docx import generate_proposal_docx
from src.generators.docx.report_docx import generate_report_docx
from src.generators.docx.resume_docx import generate_resume_docx
from src.generators.pdf.cover_letter_pdf import generate_cover_letter_pdf
from src.generators.pdf.proposal_pdf import generate_proposal_pdf
from src.generators.pdf.report_pdf import generate_report_pdf
from src.generators.pdf.resume_pdf import generate_resume_pdf


def test_resume_pdf_pt(resume_pt):
    data = generate_resume_pdf(resume_pt)
    assert data.startswith(b"%PDF")
    assert len(data) > 500
    reader = PdfReader(BytesIO(data))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "Marina" in text
    assert "Python" in text or "Experi" in text


def test_resume_pdf_en(resume_en):
    data = generate_resume_pdf(resume_en)
    reader = PdfReader(BytesIO(data))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "Marina" in text
    assert "Software" in text or "Experience" in text or "Skills" in text


def test_resume_docx_roundtrip(resume_pt):
    data = generate_resume_docx(resume_pt)
    assert len(data) > 500
    doc = Document(BytesIO(data))
    joined = "\n".join(p.text for p in doc.paragraphs)
    assert "Marina Exemplo" in joined


def test_minimal_resume_pdf():
    resume = Resume(
        contact=ContactInfo(full_name="Teste Minimo", email="t@example.com"),
        summary="Resumo curto suficiente.",
    )
    data = generate_resume_pdf(resume)
    assert data.startswith(b"%PDF")


def test_long_resume_pdf(resume_pt):
    resume_pt.summary = ("Texto longo. " * 200).strip()
    for _ in range(8):
        resume_pt.experiences.append(resume_pt.experiences[0])
    data = generate_resume_pdf(resume_pt)
    reader = PdfReader(BytesIO(data))
    assert len(reader.pages) >= 1


def test_cover_letter_exports(cover_letter_pt):
    pdf = generate_cover_letter_pdf(cover_letter_pt)
    docx = generate_cover_letter_docx(cover_letter_pt)
    assert pdf.startswith(b"%PDF")
    assert len(docx) > 400


def test_proposal_exports(proposal_pt):
    pdf = generate_proposal_pdf(proposal_pt)
    docx = generate_proposal_docx(proposal_pt)
    assert pdf.startswith(b"%PDF")
    reader = PdfReader(BytesIO(pdf))
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    assert "Proposta" in text or "Modernização" in text
    assert len(docx) > 500


def test_report_exports(report_pt):
    pdf = generate_report_pdf(report_pt)
    docx = generate_report_docx(report_pt)
    assert pdf.startswith(b"%PDF")
    assert len(docx) > 500
    doc = Document(BytesIO(docx))
    assert any("Relatório" in p.text or "Sumário" in p.text for p in doc.paragraphs)


def test_accents_and_symbols(resume_pt):
    resume_pt.summary = "Atenção: experiência com C++ / .NET — 100% foco."
    data = generate_resume_pdf(resume_pt)
    text = "\n".join(p.extract_text() or "" for p in PdfReader(BytesIO(data)).pages)
    assert "Aten" in text or "experi" in text.lower()
