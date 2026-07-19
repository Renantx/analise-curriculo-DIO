"""Preview sanitizado do documento."""

from __future__ import annotations

import streamlit as st

from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import Proposal
from src.domain.models.resume import Resume
from src.domain.models.technical_report import TechnicalReport
from src.i18n import t
from src.utils.html_sanitization import escape_html, nl2br_escaped


def render_resume_preview(resume: Resume, locale: str) -> None:
    c = resume.contact
    approx_chars = len(resume.summary) + sum(len(e.summary) for e in resume.experiences)
    page_hint = ""
    if approx_chars > 3500:
        page_hint = (
            "<p><em>O conteúdo provavelmente ultrapassa uma página.</em></p>"
            if locale.startswith("pt")
            else "<p><em>Content likely exceeds one page.</em></p>"
        )
    skills = ", ".join(escape_html(s.name) for s in resume.skills)
    exp_html = ""
    for e in resume.experiences:
        ach = "".join(f"<li>{escape_html(a)}</li>" for a in e.achievements if a.strip())
        exp_html += (
            f"<p><strong>{escape_html(e.role)}</strong> — {escape_html(e.company)}<br/>"
            f"{nl2br_escaped(e.summary)}</p><ul>{ach}</ul>"
        )
    html = f"""
    <div class="preview-panel" role="region" aria-label="{escape_html(t("label.preview", locale))}">
      <h2>{escape_html(c.full_name or "—")}</h2>
      <p>{escape_html(c.professional_title)}</p>
      <p>{escape_html(" | ".join(x for x in [c.email, c.phone, c.city] if x))}</p>
      <h3>{escape_html(t("resume.professional_summary", locale))}</h3>
      <p>{nl2br_escaped(resume.summary)}</p>
      <h3>{escape_html(t("resume.skills", locale))}</h3>
      <p>{skills}</p>
      <h3>{escape_html(t("resume.experience", locale))}</h3>
      {exp_html}
      {page_hint}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_cover_letter_preview(letter: CoverLetter, locale: str) -> None:
    html = f"""
    <div class="preview-panel" role="region" aria-label="{escape_html(t("label.preview", locale))}">
      <h2>{escape_html(letter.sender_name)}</h2>
      <p>{escape_html(letter.company)} — {escape_html(letter.role)}</p>
      <p>{escape_html(letter.salutation)}</p>
      <p>{nl2br_escaped(letter.opening)}</p>
      <p>{nl2br_escaped(letter.experience)}</p>
      <p>{nl2br_escaped(letter.motivation)}</p>
      <p>{nl2br_escaped(letter.job_connection)}</p>
      <p>{nl2br_escaped(letter.closing)}</p>
      <p>{escape_html(letter.signature)}</p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_proposal_preview(proposal: Proposal, locale: str) -> None:
    html = f"""
    <div class="preview-panel" role="region" aria-label="{escape_html(t("label.preview", locale))}">
      <h2>{escape_html(proposal.meta.title)}</h2>
      <p>{escape_html(proposal.meta.client)} · {escape_html(proposal.meta.author)}</p>
      <p>{nl2br_escaped(proposal.presentation)}</p>
      <p><strong>Objetivos</strong><br/>{nl2br_escaped(proposal.objectives)}</p>
      <p><strong>Escopo</strong><br/>{nl2br_escaped(proposal.scope)}</p>
      <p>Itens orçamento: {len(proposal.budget_lines)} · Etapas: {len(proposal.schedule)}</p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_report_preview(report: TechnicalReport, locale: str) -> None:
    html = f"""
    <div class="preview-panel" role="region" aria-label="{escape_html(t("label.preview", locale))}">
      <h2>{escape_html(report.title)}</h2>
      <p>{escape_html(report.author)} — {escape_html(report.institution)}</p>
      <p>{nl2br_escaped(report.abstract_pt or report.introduction)}</p>
      <p><em>{escape_html(t("abnt.disclaimer", locale))}</em></p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
