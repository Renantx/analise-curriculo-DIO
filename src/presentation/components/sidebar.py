"""Barra lateral de navegação e configurações."""

from __future__ import annotations

import streamlit as st

from src.domain.enums import Locale
from src.i18n import t
from src.presentation.session import clear_session_data, get_locale, load_demo, set_locale

PAGES = [
    ("home", "nav.home"),
    ("resume", "nav.resume"),
    ("cover_letter", "nav.cover_letter"),
    ("ats", "nav.ats"),
    ("proposal", "nav.proposal"),
    ("report", "nav.report"),
    ("privacy", "nav.privacy"),
]


def render_sidebar() -> str:
    locale = get_locale()
    st.sidebar.markdown(f"### {t('app.title', locale)}")
    st.sidebar.caption(t("app.tagline", locale))

    locale_label = st.sidebar.selectbox(
        t("label.locale", locale),
        options=[Locale.PT_BR.value, Locale.EN_US.value],
        index=0 if locale == Locale.PT_BR.value else 1,
        format_func=lambda x: "Português (Brasil)" if x == "pt_BR" else "English (US)",
    )
    if locale_label != locale:
        set_locale(locale_label)
        locale = locale_label
        st.rerun()

    labels = [t(key, locale) for _, key in PAGES]
    current = st.session_state.get("page", "home")
    try:
        idx = [p[0] for p in PAGES].index(current)
    except ValueError:
        idx = 0
    choice = st.sidebar.radio("Navegação", options=labels, index=idx, label_visibility="collapsed")
    page_id = PAGES[labels.index(choice)][0]
    st.session_state["page"] = page_id

    st.sidebar.divider()
    if st.sidebar.button(t("action.load_demo_pt", locale), use_container_width=True):
        load_demo(Locale.PT_BR)
        st.rerun()
    if st.sidebar.button(t("action.load_demo_en", locale), use_container_width=True):
        load_demo(Locale.EN_US)
        st.rerun()

    if st.sidebar.button(t("action.clear_demo", locale), use_container_width=True):
        st.session_state["confirm_clear"] = True
    if st.session_state.get("confirm_clear"):
        st.sidebar.warning("Confirma limpar todos os dados da sessão?")
        c1, c2 = st.sidebar.columns(2)
        if c1.button("Confirmar", key="confirm_clear_yes"):
            clear_session_data()
            st.session_state["confirm_clear"] = False
            st.rerun()
        if c2.button("Cancelar", key="confirm_clear_no"):
            st.session_state["confirm_clear"] = False
            st.rerun()

    return page_id
