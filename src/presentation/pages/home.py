"""Página inicial."""

from __future__ import annotations

import streamlit as st

from src.i18n import t
from src.presentation.components.feedback import demo_banner
from src.presentation.session import get_locale


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.markdown(
        f"""
        <div class="app-hero">
          <p class="brand">{t("app.title", locale)}</p>
          <p class="app-kicker">{t("app.tagline", locale)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write(t("home.purpose", locale))
    st.write(t("home.formats", locale))
    st.write(t("home.privacy", locale))
    st.info(t("home.ats_disclaimer", locale))
    st.success(t("home.howto", locale))
    st.markdown(
        """
        ### Como começar
        1. Use a barra lateral para escolher o idioma
        2. Carregue um exemplo fictício ou vá em **Currículo**
        3. Exporte PDF, DOCX ou JSON quando estiver pronto
        4. Use o **Simulador ATS** para uma auditoria heurística
        """
    )
