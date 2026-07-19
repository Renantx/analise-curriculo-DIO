"""Feedback visual de estados."""

from __future__ import annotations

import streamlit as st

from src.domain.enums import ValidationLevel
from src.domain.validators import ValidationIssue
from src.i18n import t


def show_issues(issues: list[ValidationIssue], locale: str = "pt_BR") -> None:
    for issue in issues:
        if issue.level == ValidationLevel.ERROR:
            st.error(f"{issue.field}: {issue.message}")
        elif issue.level == ValidationLevel.WARNING:
            st.warning(f"{issue.field}: {issue.message}")
        else:
            st.info(f"{issue.field}: {issue.message}")


def show_domain_error(exc: Exception, locale: str = "pt_BR") -> None:
    st.error(str(exc) or t("feedback.error_generic", locale))


def demo_banner(locale: str) -> None:
    if st.session_state.get("demo_loaded"):
        st.markdown(
            f'<div class="demo-banner" role="status">{t("feedback.demo_loaded", locale)}</div>',
            unsafe_allow_html=True,
        )
