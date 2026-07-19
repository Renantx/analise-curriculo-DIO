"""Card de pontuação ATS."""

from __future__ import annotations

import streamlit as st

from src.domain.models.ats_result import AtsResult
from src.i18n import t


def render_score_card(result: AtsResult, locale: str) -> None:
    st.markdown(
        f'<div class="score-badge" aria-label="ATS score">{result.score:.1f} / 100 — '
        f"{result.classification}</div>",
        unsafe_allow_html=True,
    )
    st.caption(t("ats.disclaimer", locale))
    st.write(f"**Integridade da extração:** {result.extraction_integrity}")
    if result.critical_alerts:
        for alert in result.critical_alerts:
            st.error(alert)
    if result.warnings:
        for w in result.warnings:
            st.warning(w)

    st.subheader("Critérios")
    for c in result.criteria:
        st.write(f"- **{c.label}**: {c.earned}/{c.max_points} — {c.rationale}")

    c1, c2 = st.columns(2)
    with c1:
        st.write("**Seções encontradas**")
        st.write(", ".join(result.sections_found) or "—")
        st.write("**Keywords encontradas**")
        st.write(", ".join(result.keywords_matched[:40]) or "—")
    with c2:
        st.write("**Seções ausentes**")
        st.write(", ".join(result.sections_missing) or "—")
        st.write("**Keywords ausentes**")
        st.write(", ".join(result.keywords_missing[:40]) or "—")

    if result.recommendations:
        st.subheader("Recomendações")
        for r in result.recommendations:
            st.write(f"- {r}")

    with st.expander("Texto bruto extraído"):
        st.text(result.raw_text[:20000])
