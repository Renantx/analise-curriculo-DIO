"""Entry point — Gerador de Documentos ATS."""

from __future__ import annotations

import sys
from pathlib import Path

# Garante import do pacote src ao executar via streamlit run
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from src.i18n import t
from src.presentation.components.sidebar import render_sidebar
from src.presentation.pages import (
    ats_simulator,
    cover_letter_builder,
    home,
    privacy_help,
    proposal_builder,
    report_builder,
    resume_builder,
)
from src.presentation.session import get_locale, init_session
from src.presentation.styles.theme import inject_theme

st.set_page_config(
    page_title="Gerador de Documentos ATS",
    page_icon="assets/icons/favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session()
inject_theme()
locale = get_locale()
st.markdown(f"<h1 class='sr-only'>{t('app.title', locale)}</h1>", unsafe_allow_html=True)

page = render_sidebar()
ROUTES = {
    "home": home.render,
    "resume": resume_builder.render,
    "cover_letter": cover_letter_builder.render,
    "ats": ats_simulator.render,
    "proposal": proposal_builder.render,
    "report": report_builder.render,
    "privacy": privacy_help.render,
}
ROUTES.get(page, home.render)()
