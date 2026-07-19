"""Inicialização e helpers de sessão."""

from __future__ import annotations

from dataclasses import asdict

import streamlit as st

from src.application.demo_data import demo_cover_letter, demo_proposal, demo_report, demo_resume
from src.application.import_export_service import (
    cover_letter_from_dict,
    proposal_from_dict,
    report_from_dict,
    resume_from_dict,
)
from src.domain.enums import Locale
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import Proposal
from src.domain.models.resume import Resume
from src.domain.models.technical_report import TechnicalReport


def init_session() -> None:
    defaults = {
        "locale": Locale.PT_BR.value,
        "page": "home",
        "demo_loaded": False,
        "resume": asdict(Resume()),
        "cover_letter": asdict(CoverLetter()),
        "proposal": asdict(Proposal()),
        "technical_report": asdict(TechnicalReport()),
        "ats_last_result": None,
        "confirm_clear": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_locale() -> str:
    return st.session_state.get("locale", Locale.PT_BR.value)


def set_locale(locale: str) -> None:
    st.session_state["locale"] = locale


def get_resume() -> Resume:
    return resume_from_dict(st.session_state.get("resume") or {})


def set_resume(resume: Resume) -> None:
    st.session_state["resume"] = asdict(resume)


def get_cover_letter() -> CoverLetter:
    return cover_letter_from_dict(st.session_state.get("cover_letter") or {})


def set_cover_letter(letter: CoverLetter) -> None:
    st.session_state["cover_letter"] = asdict(letter)


def get_proposal() -> Proposal:
    return proposal_from_dict(st.session_state.get("proposal") or {})


def set_proposal(proposal: Proposal) -> None:
    st.session_state["proposal"] = asdict(proposal)


def get_report() -> TechnicalReport:
    return report_from_dict(st.session_state.get("technical_report") or {})


def set_report(report: TechnicalReport) -> None:
    # Preserve annex binary data stored separately
    annex_bins = st.session_state.get("annex_binaries") or {}
    payload = asdict(report)
    for i, annex in enumerate(report.annexes):
        if annex.data:
            annex_bins[str(i)] = annex.data
            payload["annexes"][i]["data"] = None
    st.session_state["annex_binaries"] = annex_bins
    st.session_state["technical_report"] = payload
    # restore bytes on returned object for generation
    for i, annex in enumerate(report.annexes):
        if annex.data is None and str(i) in annex_bins:
            annex.data = annex_bins[str(i)]


def load_demo(locale: Locale) -> None:
    set_resume(demo_resume(locale))
    set_cover_letter(demo_cover_letter(locale))
    set_proposal(demo_proposal(locale))
    set_report(demo_report(locale))
    st.session_state["demo_loaded"] = True
    st.session_state["locale"] = locale.value


def clear_session_data() -> None:
    st.session_state["resume"] = asdict(Resume())
    st.session_state["cover_letter"] = asdict(CoverLetter())
    st.session_state["proposal"] = asdict(Proposal())
    st.session_state["technical_report"] = asdict(TechnicalReport())
    st.session_state["annex_binaries"] = {}
    st.session_state["demo_loaded"] = False
    st.session_state["ats_last_result"] = None
