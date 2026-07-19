"""Relatório técnico PDF com sumário paginado."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)
from reportlab.platypus.tableofcontents import TableOfContents

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.technical_report import TechnicalReport
from src.generators.common.formatting import pdf_escape
from src.generators.common.typography import build_styles
from src.i18n import t


class _ReportDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable: object) -> None:  # noqa: N802
        if isinstance(flowable, Paragraph) and getattr(flowable, "_toc_level", None) is not None:
            text = flowable.getPlainText()
            level = flowable._toc_level  # type: ignore[attr-defined]
            self.notify("TOCEntry", (level, text, self.page))


def generate_report_pdf(report: TechnicalReport) -> bytes:
    try:
        buffer = BytesIO()
        margin = max(2.0, min(4.0, report.settings.margin_cm)) * cm
        doc = _ReportDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=margin,
            rightMargin=margin,
            topMargin=margin,
            bottomMargin=margin,
        )
        styles = build_styles(11)
        locale = report.locale.value
        story: list = []

        # Capa
        story.append(Spacer(1, 4 * cm))
        story.append(Paragraph(pdf_escape(report.institution), styles["small"]))
        story.append(Spacer(1, 2 * cm))
        story.append(Paragraph(pdf_escape(report.title), styles["title"]))
        if report.subtitle:
            story.append(Paragraph(pdf_escape(report.subtitle), styles["subtitle"]))
        story.append(Spacer(1, 3 * cm))
        story.append(Paragraph(pdf_escape(report.author), styles["body"]))
        story.append(Paragraph(pdf_escape(f"{report.city} — {report.year}"), styles["small"]))
        story.append(PageBreak())

        # Folha de rosto
        story.append(Paragraph(pdf_escape(report.title), styles["heading"]))
        story.append(Paragraph(pdf_escape(report.author), styles["body"]))
        if report.advisor:
            story.append(Paragraph(pdf_escape(f"Orientação: {report.advisor}"), styles["small"]))
        story.append(Paragraph(pdf_escape(t("abnt.disclaimer", locale)), styles["small"]))
        story.append(PageBreak())

        if report.abstract_pt:
            h = Paragraph(pdf_escape("Resumo"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            story.append(Paragraph(pdf_escape(report.abstract_pt), styles["body"]))
            if report.keywords_pt:
                story.append(
                    Paragraph(
                        pdf_escape("Palavras-chave: " + "; ".join(report.keywords_pt)),
                        styles["small"],
                    )
                )
            story.append(PageBreak())

        if report.abstract_en:
            h = Paragraph(pdf_escape("Abstract"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            story.append(Paragraph(pdf_escape(report.abstract_en), styles["body"]))
            if report.keywords_en:
                story.append(
                    Paragraph(
                        pdf_escape("Keywords: " + "; ".join(report.keywords_en)),
                        styles["small"],
                    )
                )
            story.append(PageBreak())

        toc = TableOfContents()
        toc.levelStyles = [styles["body"], styles["small"]]
        story.append(Paragraph(pdf_escape("Sumário"), styles["heading"]))
        story.append(toc)
        story.append(PageBreak())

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
            h = Paragraph(pdf_escape(label), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            story.append(Paragraph(pdf_escape(body), styles["body"]))

        if report.references:
            h = Paragraph(pdf_escape("Referências"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            for ref in report.references:
                story.append(Paragraph(pdf_escape(ref), styles["body"]))

        if report.glossary:
            h = Paragraph(pdf_escape("Glossário"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            for g in report.glossary:
                story.append(Paragraph(pdf_escape(g), styles["body"]))

        if report.appendices:
            h = Paragraph(pdf_escape("Apêndices"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            for ap in report.appendices:
                story.append(Paragraph(pdf_escape(ap), styles["body"]))

        if report.annexes:
            h = Paragraph(pdf_escape("Anexos"), styles["heading"])
            h._toc_level = 0  # type: ignore[attr-defined]
            story.append(h)
            for annex in report.annexes:
                if annex.data:
                    img_buf = BytesIO(annex.data)
                    try:
                        img = Image(img_buf, width=12 * cm, height=8 * cm, kind="proportional")
                        story.append(img)
                    except Exception:
                        story.append(
                            Paragraph(pdf_escape(f"[Imagem: {annex.filename}]"), styles["small"])
                        )
                caption = annex.caption or annex.filename
                story.append(Paragraph(pdf_escape(f"Figura: {caption}"), styles["small"]))
                if annex.source:
                    story.append(Paragraph(pdf_escape(f"Fonte: {annex.source}"), styles["small"]))
                if annex.alt_text:
                    story.append(
                        Paragraph(pdf_escape(f"Descrição: {annex.alt_text}"), styles["small"])
                    )

        doc.multiBuild(story)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar PDF do relatório.") from exc
