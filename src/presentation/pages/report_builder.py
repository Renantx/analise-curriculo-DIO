"""Construtor de relatório técnico."""

from __future__ import annotations

import streamlit as st

from src.application.import_export_service import parse_envelope, report_from_dict
from src.application.report_service import build_report_exports
from src.domain.enums import Locale
from src.domain.exceptions import DomainError, ImportDataError
from src.domain.models.technical_report import AnnexImage
from src.domain.validators import validate_technical_report
from src.i18n import t
from src.presentation.components.download_actions import render_download_buttons
from src.presentation.components.feedback import demo_banner, show_domain_error, show_issues
from src.presentation.components.live_preview import render_report_preview
from src.presentation.session import get_locale, get_report, set_report
from src.utils.buffers import read_upload_bytes
from src.utils.file_validation import validate_image_upload


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.header(t("nav.report", locale))
    st.caption(t("abnt.disclaimer", locale))
    report = get_report()
    bins = st.session_state.get("annex_binaries") or {}
    for i, annex in enumerate(report.annexes):
        if annex.data is None and str(i) in bins:
            annex.data = bins[str(i)]

    left, right = st.columns([1.15, 1], gap="large")
    with left:
        report.title = st.text_input("Título", report.title)
        report.subtitle = st.text_input("Subtítulo", report.subtitle)
        report.author = st.text_input("Autor", report.author)
        report.institution = st.text_input("Instituição", report.institution)
        report.advisor = st.text_input("Orientação", report.advisor)
        c1, c2 = st.columns(2)
        report.city = c1.text_input("Cidade", report.city)
        report.year = c2.text_input("Ano", report.year)

        st.subheader("Elementos pré-textuais")
        report.abstract_pt = st.text_area("Resumo", report.abstract_pt)
        kw = st.text_input("Palavras-chave (separadas por ;)", "; ".join(report.keywords_pt))
        report.keywords_pt = [x.strip() for x in kw.split(";") if x.strip()]
        report.abstract_en = st.text_area("Abstract", report.abstract_en)
        kw_en = st.text_input("Keywords (;)", "; ".join(report.keywords_en))
        report.keywords_en = [x.strip() for x in kw_en.split(";") if x.strip()]

        st.subheader("Elementos textuais")
        report.introduction = st.text_area("Introdução", report.introduction)
        report.objectives = st.text_area("Objetivos", report.objectives)
        report.methodology = st.text_area("Metodologia", report.methodology)
        report.development = st.text_area("Desenvolvimento", report.development)
        report.results = st.text_area("Resultados", report.results)
        report.discussion = st.text_area("Discussão", report.discussion)
        report.conclusion = st.text_area("Conclusão", report.conclusion)
        report.recommendations = st.text_area("Recomendações", report.recommendations)

        st.subheader("Elementos pós-textuais")
        refs = st.text_area("Referências (uma por linha)", "\n".join(report.references))
        report.references = [ln.strip() for ln in refs.splitlines() if ln.strip()]
        gloss = st.text_area("Glossário (uma por linha)", "\n".join(report.glossary))
        report.glossary = [ln.strip() for ln in gloss.splitlines() if ln.strip()]
        apps = st.text_area("Apêndices (uma por linha)", "\n".join(report.appendices))
        report.appendices = [ln.strip() for ln in apps.splitlines() if ln.strip()]

        st.subheader("Anexos (imagens PNG/JPEG)")
        for i, annex in enumerate(list(report.annexes)):
            with st.expander(f"Anexo {i + 1}: {annex.filename or 'imagem'}"):
                annex.caption = st.text_input("Legenda", annex.caption, key=f"an_c_{i}")
                annex.source = st.text_input("Fonte", annex.source, key=f"an_s_{i}")
                annex.alt_text = st.text_input(
                    "Descrição alternativa", annex.alt_text, key=f"an_a_{i}"
                )
                if annex.data:
                    st.caption(f"Imagem em memória: {annex.filename} ({len(annex.data)} bytes)")
                if st.button("Excluir anexo", key=f"an_del_{i}"):
                    report.annexes.pop(i)
                    bins = st.session_state.get("annex_binaries") or {}
                    bins.pop(str(i), None)
                    st.session_state["annex_binaries"] = bins
                    st.rerun()

        up = st.file_uploader("Adicionar imagem", type=["png", "jpg", "jpeg"], key="annex_up")
        if up and st.button("Anexar imagem"):
            try:
                data = read_upload_bytes(up)
                validate_image_upload(up.name, data, getattr(up, "type", None))
                report.annexes.append(
                    AnnexImage(
                        filename=up.name,
                        caption="",
                        source="",
                        alt_text="",
                        content_type=getattr(up, "type", None) or "image/png",
                        data=data,
                    )
                )
                set_report(report)
                st.success("Imagem anexada em memória.")
                st.rerun()
            except DomainError as exc:
                show_domain_error(exc, locale)

        report.settings.margin_cm = st.slider(
            "Margens (cm)", 2.0, 4.0, float(report.settings.margin_cm), 0.1
        )
        report.settings.numbered_headings = st.checkbox(
            "Títulos numerados", value=report.settings.numbered_headings
        )
        report.locale = Locale(
            st.selectbox("Idioma", [Locale.PT_BR.value, Locale.EN_US.value], key="rep_loc")
        )

        set_report(report)
        issues = validate_technical_report(report)
        if issues:
            show_issues(issues, locale)

        if st.button("Gerar arquivos", type="primary", key="rep_gen"):
            try:
                bins = st.session_state.get("annex_binaries") or {}
                for i, annex in enumerate(report.annexes):
                    if annex.data is None and str(i) in bins:
                        annex.data = bins[str(i)]
                st.session_state["rep_exports"] = build_report_exports(report)
                st.success(t("feedback.success_export", locale))
            except DomainError as exc:
                show_domain_error(exc, locale)
        if st.session_state.get("rep_exports"):
            render_download_buttons(st.session_state["rep_exports"], locale)
            st.caption(
                "No DOCX, o sumário é um campo Word — atualize-o ao abrir o arquivo no Microsoft Word."
            )

        uploaded = st.file_uploader("Importar JSON", type=["json"], key="rep_json")
        if uploaded and st.button("Importar relatório", key="rep_imp"):
            try:
                env = parse_envelope(read_upload_bytes(uploaded))
                if env["document_type"] != "technical_report":
                    raise ImportDataError("JSON não é relatório técnico.")
                set_report(report_from_dict(env["data"]))
                st.rerun()
            except DomainError as exc:
                show_domain_error(exc, locale)

    with right:
        st.subheader(t("label.preview", locale))
        render_report_preview(report, locale)
