"""Simulador ATS."""

from __future__ import annotations

import streamlit as st

from src.application.ats_service import analyze_resume_session, analyze_upload
from src.domain.exceptions import DomainError
from src.i18n import t
from src.presentation.components.feedback import demo_banner, show_domain_error
from src.presentation.components.score_card import render_score_card
from src.presentation.session import get_locale, get_resume
from src.utils.buffers import read_upload_bytes


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.header(t("nav.ats", locale))
    st.info(t("ats.disclaimer", locale))

    mode = st.radio(
        "Modo de análise",
        options=["session", "pdf", "docx"],
        format_func=lambda x: {
            "session": "Currículo atual da sessão",
            "pdf": "Upload PDF",
            "docx": "Upload DOCX",
        }[x],
    )
    job = st.text_area(
        "Descrição da vaga (opcional)",
        height=140,
        help="Cole a descrição para comparar palavras-chave. Não invente competências.",
    )

    uploaded = None
    if mode in {"pdf", "docx"}:
        uploaded = st.file_uploader(
            "Enviar arquivo",
            type=["pdf"] if mode == "pdf" else ["docx"],
            key=f"ats_upload_{mode}",
        )

    if st.button(t("action.analyze", locale), type="primary"):
        try:
            with st.spinner("Analisando…"):
                if mode == "session":
                    result = analyze_resume_session(get_resume(), job_description=job)
                else:
                    if uploaded is None:
                        st.warning("Selecione um arquivo para analisar.")
                        return
                    data = read_upload_bytes(uploaded)
                    result = analyze_upload(
                        uploaded.name,
                        data,
                        getattr(uploaded, "type", None),
                        job_description=job,
                    )
                    # limpa referência explícita
                    del data
                st.session_state["ats_last_result"] = result
        except DomainError as exc:
            show_domain_error(exc, locale)

    result = st.session_state.get("ats_last_result")
    if result is not None:
        render_score_card(result, locale)
