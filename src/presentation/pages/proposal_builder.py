"""Construtor de proposta comercial."""

from __future__ import annotations

from datetime import date

import streamlit as st

from src.application.import_export_service import parse_envelope, proposal_from_dict
from src.application.proposal_service import build_proposal_exports
from src.domain.enums import Currency, Locale, ScheduleStatus
from src.domain.exceptions import DomainError, ImportDataError
from src.domain.models.proposal import BudgetLine, ScheduleItem
from src.domain.validators import parse_decimal, validate_proposal
from src.generators.common.formatting import format_money
from src.i18n import t
from src.presentation.components.download_actions import render_download_buttons
from src.presentation.components.feedback import demo_banner, show_domain_error, show_issues
from src.presentation.components.live_preview import render_proposal_preview
from src.presentation.session import get_locale, get_proposal, set_proposal
from src.utils.buffers import read_upload_bytes


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.header(t("nav.proposal", locale))
    st.caption(t("pmi.disclaimer", locale))
    proposal = get_proposal()

    left, right = st.columns([1.15, 1], gap="large")
    with left:
        m = proposal.meta
        m.title = st.text_input("Título do projeto", m.title)
        m.subtitle = st.text_input("Subtítulo", m.subtitle)
        m.author = st.text_input("Autor / empresa", m.author)
        m.client = st.text_input("Cliente", m.client)
        m.institution = st.text_input("Instituição", m.institution)
        c1, c2, c3 = st.columns(3)
        m.city = c1.text_input("Cidade", m.city)
        m.year = c2.text_input("Ano", m.year)
        m.version = c3.text_input("Versão", m.version)
        m.responsible = st.text_input("Responsável", m.responsible)
        m.contact = st.text_input("Contato", m.contact)

        proposal.presentation = st.text_area("Apresentação", proposal.presentation)
        proposal.context = st.text_area("Contexto", proposal.context)
        proposal.problem = st.text_area("Problema", proposal.problem)
        proposal.objectives = st.text_area("Objetivos", proposal.objectives)
        proposal.scope = st.text_area("Escopo", proposal.scope)
        proposal.out_of_scope = st.text_area("Fora do escopo", proposal.out_of_scope)
        proposal.deliverables = st.text_area("Entregáveis", proposal.deliverables)
        proposal.approach = st.text_area("Abordagem", proposal.approach)
        proposal.methodology = st.text_area("Metodologia", proposal.methodology)
        proposal.assumptions = st.text_area("Premissas", proposal.assumptions)
        proposal.constraints = st.text_area("Restrições", proposal.constraints)
        proposal.responsibilities = st.text_area("Responsabilidades", proposal.responsibilities)
        proposal.payment_terms = st.text_area("Forma de pagamento", proposal.payment_terms)
        proposal.risks = st.text_area("Riscos", proposal.risks)
        proposal.acceptance_criteria = st.text_area(
            "Critérios de aceite", proposal.acceptance_criteria
        )
        proposal.validity = st.text_input("Validade", proposal.validity)
        proposal.terms = st.text_area("Termos", proposal.terms)
        proposal.signatures = st.text_area("Assinaturas", proposal.signatures)
        proposal.locale = Locale(
            st.selectbox("Idioma", [Locale.PT_BR.value, Locale.EN_US.value], key="prop_loc")
        )

        st.subheader("Cronograma")
        for i, item in enumerate(list(proposal.schedule)):
            with st.expander(f"Etapa {i + 1}: {item.name or 'nova'}"):
                item.name = st.text_input("Nome", item.name, key=f"sch_n_{i}")
                item.description = st.text_area("Descrição", item.description, key=f"sch_d_{i}")
                item.responsible = st.text_input("Responsável", item.responsible, key=f"sch_r_{i}")
                item.start_date = st.date_input(
                    "Início", value=item.start_date or date.today(), key=f"sch_s_{i}"
                )
                item.end_date = st.date_input(
                    "Fim", value=item.end_date or date.today(), key=f"sch_e_{i}"
                )
                item.duration = st.text_input("Duração", item.duration, key=f"sch_du_{i}")
                item.dependencies = st.text_input(
                    "Dependências", item.dependencies, key=f"sch_dep_{i}"
                )
                item.status = ScheduleStatus(
                    st.selectbox("Status", [s.value for s in ScheduleStatus], key=f"sch_st_{i}")
                )
                if st.button("Excluir etapa", key=f"sch_del_{i}"):
                    proposal.schedule.pop(i)
                    st.rerun()
        if st.button("Adicionar etapa"):
            proposal.schedule.append(ScheduleItem())
            st.rerun()

        st.subheader("Orçamento")
        proposal.currency = Currency(
            st.selectbox("Moeda", [Currency.BRL.value, Currency.USD.value], key="prop_cur")
        )
        for i, line in enumerate(list(proposal.budget_lines)):
            with st.expander(f"Item {i + 1}: {line.item or 'novo'}"):
                line.item = st.text_input("Item", line.item, key=f"bd_i_{i}")
                line.description = st.text_input("Descrição", line.description, key=f"bd_d_{i}")
                line.quantity = parse_decimal(
                    st.text_input("Quantidade", str(line.quantity), key=f"bd_q_{i}")
                )
                line.unit_price = parse_decimal(
                    st.text_input("Valor unitário", str(line.unit_price), key=f"bd_u_{i}")
                )
                st.write(
                    f"Subtotal: {format_money(line.subtotal, proposal.currency.value, locale)}"
                )
                if st.button("Excluir item", key=f"bd_del_{i}"):
                    proposal.budget_lines.pop(i)
                    st.rerun()
        if st.button("Adicionar item de orçamento"):
            proposal.budget_lines.append(BudgetLine())
            st.rerun()
        proposal.tax_percent = parse_decimal(
            st.text_input("Impostos (%)", str(proposal.tax_percent), key="tax_pct")
        )
        proposal.discount = parse_decimal(
            st.text_input("Desconto", str(proposal.discount), key="disc")
        )
        st.write(
            f"**Total:** {format_money(proposal.budget_total(), proposal.currency.value, locale)}"
        )

        set_proposal(proposal)
        issues = validate_proposal(proposal)
        if issues:
            show_issues(issues, locale)

        if st.button("Gerar arquivos", type="primary", key="prop_gen"):
            try:
                st.session_state["prop_exports"] = build_proposal_exports(proposal)
                st.success(t("feedback.success_export", locale))
            except DomainError as exc:
                show_domain_error(exc, locale)
        if st.session_state.get("prop_exports"):
            render_download_buttons(st.session_state["prop_exports"], locale)

        uploaded = st.file_uploader("Importar JSON", type=["json"], key="prop_json")
        if uploaded and st.button("Importar proposta", key="prop_imp"):
            try:
                env = parse_envelope(read_upload_bytes(uploaded))
                if env["document_type"] != "proposal":
                    raise ImportDataError("JSON não é proposta.")
                set_proposal(proposal_from_dict(env["data"]))
                st.rerun()
            except DomainError as exc:
                show_domain_error(exc, locale)

    with right:
        st.subheader(t("label.preview", locale))
        render_proposal_preview(proposal, locale)
