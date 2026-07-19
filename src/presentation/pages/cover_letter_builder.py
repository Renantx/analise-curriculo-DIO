"""Construtor de cover letter."""

from __future__ import annotations

from datetime import date

import streamlit as st

from src.application.cover_letter_service import build_cover_letter_exports, import_from_resume
from src.application.import_export_service import cover_letter_from_dict, parse_envelope
from src.domain.enums import Locale
from src.domain.exceptions import DomainError, ImportDataError
from src.domain.validators import validate_cover_letter
from src.i18n import t
from src.presentation.components.download_actions import render_download_buttons
from src.presentation.components.feedback import demo_banner, show_domain_error, show_issues
from src.presentation.components.live_preview import render_cover_letter_preview
from src.presentation.session import get_cover_letter, get_locale, get_resume, set_cover_letter
from src.utils.buffers import read_upload_bytes


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.header(t("nav.cover_letter", locale))
    letter = get_cover_letter()

    if st.button(t("action.import_from_resume", locale)):
        letter = import_from_resume(letter, get_resume())
        set_cover_letter(letter)
        st.rerun()

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        letter.sender_name = st.text_input("Remetente", letter.sender_name)
        letter.sender_email = st.text_input("E-mail do remetente", letter.sender_email)
        letter.sender_phone = st.text_input("Telefone", letter.sender_phone)
        letter.sender_city = st.text_input("Cidade do remetente", letter.sender_city)
        letter.recipient_name = st.text_input("Destinatário", letter.recipient_name)
        letter.company = st.text_input("Empresa", letter.company)
        letter.role = st.text_input("Cargo", letter.role)
        letter.city = st.text_input("Cidade", letter.city)
        letter.letter_date = st.date_input("Data", value=letter.letter_date or date.today())
        letter.salutation = st.text_input("Saudação", letter.salutation)
        letter.opening = st.text_area("Abertura", letter.opening)
        letter.experience = st.text_area("Experiência relevante", letter.experience)
        letter.motivation = st.text_area("Motivação", letter.motivation)
        letter.job_connection = st.text_area("Conexão com a vaga", letter.job_connection)
        letter.closing = st.text_area("Encerramento", letter.closing)
        letter.signature = st.text_input("Assinatura", letter.signature)
        letter.locale = Locale(
            st.selectbox(
                "Idioma",
                [Locale.PT_BR.value, Locale.EN_US.value],
                index=0 if letter.locale == Locale.PT_BR else 1,
            )
        )
        set_cover_letter(letter)

        issues = validate_cover_letter(letter)
        if issues:
            show_issues(issues, locale)

        if st.button("Gerar arquivos", type="primary", key="cl_gen"):
            try:
                st.session_state["cl_exports"] = build_cover_letter_exports(letter)
                st.success(t("feedback.success_export", locale))
            except DomainError as exc:
                show_domain_error(exc, locale)
        if st.session_state.get("cl_exports"):
            render_download_buttons(st.session_state["cl_exports"], locale)

        uploaded = st.file_uploader("Importar JSON", type=["json"], key="cl_json")
        if uploaded and st.button("Importar", key="cl_imp"):
            try:
                env = parse_envelope(read_upload_bytes(uploaded))
                if env["document_type"] != "cover_letter":
                    raise ImportDataError("JSON não é cover letter.")
                set_cover_letter(cover_letter_from_dict(env["data"]))
                st.rerun()
            except DomainError as exc:
                show_domain_error(exc, locale)

    with right:
        st.subheader(t("label.preview", locale))
        render_cover_letter_preview(letter, locale)
