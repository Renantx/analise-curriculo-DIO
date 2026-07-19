"""Proposta DOCX."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from docx.shared import Cm

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.proposal import Proposal
from src.generators.common.formatting import format_money
from src.i18n import t
from src.utils.dates import format_date


def generate_proposal_docx(proposal: Proposal) -> bytes:
    try:
        doc = Document()
        for section in doc.sections:
            section.left_margin = Cm(2)
            section.right_margin = Cm(2)
        m = proposal.meta
        locale = proposal.locale.value
        doc.add_heading(m.title or "Proposta", level=0)
        if m.subtitle:
            doc.add_paragraph(m.subtitle)
        doc.add_paragraph(
            " | ".join(
                x for x in [m.author, m.client, m.institution, m.city, m.year, f"v{m.version}"] if x
            )
        )
        doc.add_paragraph(t("pmi.disclaimer", locale))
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
                doc.add_heading(title, level=1)
                doc.add_paragraph(body)

        if proposal.schedule:
            doc.add_heading("Cronograma", level=1)
            table = doc.add_table(rows=1, cols=5)
            hdr = table.rows[0].cells
            for i, label in enumerate(["Etapa", "Responsável", "Início", "Fim", "Status"]):
                hdr[i].text = label
            for item in proposal.schedule:
                row = table.add_row().cells
                row[0].text = item.name
                row[1].text = item.responsible
                row[2].text = format_date(item.start_date, locale)
                row[3].text = format_date(item.end_date, locale)
                row[4].text = item.status.value

        if proposal.budget_lines:
            doc.add_heading("Orçamento", level=1)
            cur = proposal.currency.value
            table = doc.add_table(rows=1, cols=4)
            for i, label in enumerate(["Item", "Qtd", "Unitário", "Subtotal"]):
                table.rows[0].cells[i].text = label
            for line in proposal.budget_lines:
                row = table.add_row().cells
                row[0].text = line.item
                row[1].text = str(line.quantity)
                row[2].text = format_money(line.unit_price, cur, locale)
                row[3].text = format_money(line.subtotal, cur, locale)
            total_row = table.add_row().cells
            total_row[2].text = "Total"
            total_row[3].text = format_money(proposal.budget_total(), cur, locale)

        if proposal.signatures.strip():
            doc.add_heading("Assinaturas", level=1)
            doc.add_paragraph(proposal.signatures)

        buffer = BytesIO()
        doc.save(buffer)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar DOCX da proposta.") from exc
