"""Relatório técnico DOCX."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.technical_report import TechnicalReport
from src.i18n import t


def _add_toc(paragraph) -> None:
    """Insere campo TOC; o usuário pode precisar atualizar no Word."""
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_char_separate = OxmlElement("w:fldChar")
    fld_char_separate.set(qn("w:fldCharType"), "separate")
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr)
    run._r.append(fld_char_separate)
    run._r.append(fld_char_end)


def generate_report_docx(report: TechnicalReport) -> bytes:
    try:
        doc = Document()
        margin = max(2.0, min(4.0, report.settings.margin_cm))
        for section in doc.sections:
            section.left_margin = Cm(margin)
            section.right_margin = Cm(margin)
            section.top_margin = Cm(margin)
            section.bottom_margin = Cm(margin)
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)

        locale = report.locale.value
        p = doc.add_paragraph(report.institution)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_heading(report.title or "Relatório", level=0)
        if report.subtitle:
            doc.add_paragraph(report.subtitle)
        doc.add_paragraph(report.author)
        doc.add_paragraph(f"{report.city} — {report.year}")
        doc.add_paragraph(t("abnt.disclaimer", locale))
        doc.add_page_break()

        if report.abstract_pt:
            doc.add_heading("Resumo", level=1)
            doc.add_paragraph(report.abstract_pt)
            if report.keywords_pt:
                doc.add_paragraph("Palavras-chave: " + "; ".join(report.keywords_pt))
            doc.add_page_break()

        if report.abstract_en:
            doc.add_heading("Abstract", level=1)
            doc.add_paragraph(report.abstract_en)
            if report.keywords_en:
                doc.add_paragraph("Keywords: " + "; ".join(report.keywords_en))
            doc.add_page_break()

        doc.add_heading("Sumário", level=1)
        toc_para = doc.add_paragraph()
        _add_toc(toc_para)
        doc.add_paragraph(
            "Nota: ao abrir no Microsoft Word, atualize o campo do sumário (botão direito → Atualizar campo)."
        )
        doc.add_page_break()

        numbered = report.settings.numbered_headings
        sections = [
            ("Introdução", report.introduction),
            ("Objetivos", report.objectives),
            ("Metodologia", report.methodology),
            ("Desenvolvimento", report.development),
            ("Resultados", report.results),
            ("Discussão", report.discussion),
            ("Conclusão", report.conclusion),
            ("Recomendações", report.recommendations),
        ]
        for idx, (title, body) in enumerate(sections, start=1):
            if not body.strip():
                continue
            label = f"{idx} {title}" if numbered else title
            doc.add_heading(label, level=1)
            doc.add_paragraph(body)

        if report.references:
            doc.add_heading("Referências", level=1)
            for ref in report.references:
                doc.add_paragraph(ref)

        if report.glossary:
            doc.add_heading("Glossário", level=1)
            for g in report.glossary:
                doc.add_paragraph(g)

        if report.appendices:
            doc.add_heading("Apêndices", level=1)
            for ap in report.appendices:
                doc.add_paragraph(ap)

        if report.annexes:
            doc.add_heading("Anexos", level=1)
            for annex in report.annexes:
                if annex.data:
                    try:
                        img_buf = BytesIO(annex.data)
                        doc.add_picture(img_buf, width=Inches(5.0))
                    except Exception:
                        doc.add_paragraph(f"[Imagem: {annex.filename}]")
                doc.add_paragraph(f"Figura: {annex.caption or annex.filename}")
                if annex.source:
                    doc.add_paragraph(f"Fonte: {annex.source}")
                if annex.alt_text:
                    doc.add_paragraph(f"Descrição: {annex.alt_text}")

        buffer = BytesIO()
        doc.save(buffer)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar DOCX do relatório.") from exc
