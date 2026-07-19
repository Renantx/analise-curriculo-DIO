"""Proposta comercial PDF."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.proposal import Proposal
from src.generators.common.formatting import format_money, pdf_escape
from src.generators.common.typography import build_styles
from src.i18n import t
from src.utils.dates import format_date


def generate_proposal_pdf(proposal: Proposal) -> bytes:
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )
        styles = build_styles(11)
        locale = proposal.locale.value
        story: list = []
        m = proposal.meta
        story.append(Paragraph(pdf_escape(m.title or "Proposta"), styles["title"]))
        if m.subtitle:
            story.append(Paragraph(pdf_escape(m.subtitle), styles["subtitle"]))
        meta_line = " | ".join(
            x for x in [m.author, m.client, m.institution, m.city, m.year, f"v{m.version}"] if x
        )
        story.append(Paragraph(pdf_escape(meta_line), styles["small"]))
        story.append(Paragraph(pdf_escape(t("pmi.disclaimer", locale)), styles["small"]))
        story.append(Spacer(1, 8))

        sections = [
            ("Apresentação", proposal.presentation),
            ("Contexto", proposal.context),
            ("Problema", proposal.problem),
            ("Objetivos", proposal.objectives),
            ("Escopo", proposal.scope),
            ("Fora do escopo", proposal.out_of_scope),
            ("Entregáveis", proposal.deliverables),
            ("Abordagem", proposal.approach),
            ("Metodologia", proposal.methodology),
            ("Premissas", proposal.assumptions),
            ("Restrições", proposal.constraints),
            ("Responsabilidades", proposal.responsibilities),
            ("Forma de pagamento", proposal.payment_terms),
            ("Riscos", proposal.risks),
            ("Critérios de aceite", proposal.acceptance_criteria),
            ("Validade", proposal.validity),
            ("Termos", proposal.terms),
        ]
        for title, body in sections:
            if body.strip():
                story.append(Paragraph(pdf_escape(title), styles["heading"]))
                story.append(Paragraph(pdf_escape(body), styles["body"]))

        if proposal.schedule:
            story.append(Paragraph(pdf_escape("Cronograma"), styles["heading"]))
            data = [["Etapa", "Responsável", "Início", "Fim", "Status"]]
            for item in proposal.schedule:
                data.append(
                    [
                        item.name,
                        item.responsible,
                        format_date(item.start_date, locale),
                        format_date(item.end_date, locale),
                        item.status.value,
                    ]
                )
            table = Table(data, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F4C5C")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ]
                )
            )
            story.append(table)

        if proposal.budget_lines:
            story.append(Paragraph(pdf_escape("Orçamento"), styles["heading"]))
            cur = proposal.currency.value
            data = [["Item", "Qtd", "Unitário", "Subtotal"]]
            for line in proposal.budget_lines:
                data.append(
                    [
                        line.item,
                        str(line.quantity),
                        format_money(line.unit_price, cur, locale),
                        format_money(line.subtotal, cur, locale),
                    ]
                )
            data.append(["", "", "Total", format_money(proposal.budget_total(), cur, locale)])
            table = Table(data, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F4C5C")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ]
                )
            )
            story.append(table)

        if proposal.signatures.strip():
            story.append(Paragraph(pdf_escape("Assinaturas"), styles["heading"]))
            story.append(Paragraph(pdf_escape(proposal.signatures), styles["body"]))

        doc.build(story)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar PDF da proposta.") from exc
