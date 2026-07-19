"""Currículo DOCX."""

from __future__ import annotations

from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from src.domain.exceptions import DocumentGenerationError
from src.domain.models.resume import Resume
from src.i18n import t
from src.utils.dates import format_month_year


def generate_resume_docx(resume: Resume) -> bytes:
    try:
        doc = Document()
        section = doc.sections[0]
        margin = max(1.0, min(3.0, resume.settings.margin_cm))
        section.left_margin = Cm(margin)
        section.right_margin = Cm(margin)
        section.top_margin = Cm(margin)
        section.bottom_margin = Cm(margin)
        if resume.settings.paper.value == "A4":
            section.page_width = Cm(21.0)
            section.page_height = Cm(29.7)

        locale = resume.settings.locale.value
        c = resume.contact
        title = doc.add_heading(c.full_name or "—", level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if c.professional_title:
            p = doc.add_paragraph(c.professional_title)
            for run in p.runs:
                run.font.size = Pt(resume.settings.font_size + 1)
        contact = " | ".join(
            x
            for x in [
                c.email,
                c.phone,
                ", ".join(p for p in [c.city, c.state, c.country] if p),
                c.linkedin,
                c.github,
                c.portfolio,
                c.website,
            ]
            if x
        )
        if contact:
            doc.add_paragraph(contact)

        builders = {
            "summary": lambda: _add_summary(doc, resume, locale),
            "professional_summary": lambda: _add_summary(doc, resume, locale),
            "skills": lambda: _add_skills(doc, resume, locale),
            "experience": lambda: _add_experience(doc, resume, locale),
            "education": lambda: _add_education(doc, resume, locale),
            "projects": lambda: _add_simple_list(
                doc, resume.projects, locale, "projects", lambda p: (p.name, p.description)
            ),
            "certifications": lambda: _add_certs(doc, resume, locale),
            "courses": lambda: _add_courses(doc, resume, locale),
            "languages": lambda: _add_languages(doc, resume, locale),
            "publications": lambda: _add_pubs(doc, resume, locale),
            "volunteer": lambda: _add_volunteer(doc, resume, locale),
            "awards": lambda: _add_awards(doc, resume, locale),
            "additional": lambda: _add_additional(doc, resume, locale),
        }
        for key in resume.settings.section_order:
            if key in resume.settings.hidden_sections:
                continue
            fn = builders.get(key)
            if fn:
                fn()

        buffer = BytesIO()
        doc.save(buffer)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar DOCX do currículo.") from exc


def _heading(doc: Document, key: str, locale: str, show: bool) -> None:
    if show:
        doc.add_heading(t(f"resume.{key}", locale), level=1)


def _add_summary(doc: Document, resume: Resume, locale: str) -> None:
    if not resume.summary.strip():
        return
    _heading(doc, "professional_summary", locale, resume.settings.show_section_titles)
    doc.add_paragraph(resume.summary)


def _add_skills(doc: Document, resume: Resume, locale: str) -> None:
    if not resume.skills:
        return
    _heading(doc, "skills", locale, resume.settings.show_section_titles)
    doc.add_paragraph(", ".join(s.name for s in resume.skills if s.name.strip()))


def _add_experience(doc: Document, resume: Resume, locale: str) -> None:
    if not resume.experiences:
        return
    _heading(doc, "experience", locale, resume.settings.show_section_titles)
    for exp in resume.experiences:
        doc.add_paragraph(f"{exp.role} — {exp.company}")
        dates = []
        if exp.start_date:
            dates.append(format_month_year(exp.start_date, locale))
        if exp.is_current:
            dates.append("Atual" if locale.startswith("pt") else "Present")
        elif exp.end_date:
            dates.append(format_month_year(exp.end_date, locale))
        if dates or exp.location:
            doc.add_paragraph(" | ".join(x for x in [" – ".join(dates), exp.location] if x))
        if exp.summary:
            doc.add_paragraph(exp.summary)
        for ach in exp.achievements:
            if ach.strip():
                doc.add_paragraph(ach, style="List Bullet")


def _add_education(doc: Document, resume: Resume, locale: str) -> None:
    if not resume.education:
        return
    _heading(doc, "education", locale, resume.settings.show_section_titles)
    for edu in resume.education:
        line = f"{edu.course} — {edu.institution}"
        if edu.degree:
            line = f"{edu.degree}: {line}"
        doc.add_paragraph(line)


def _add_simple_list(doc, items, locale, key, mapper) -> None:
    if not items:
        return
    _heading(doc, key, locale, True)
    for item in items:
        name, desc = mapper(item)
        doc.add_paragraph(name)
        if desc:
            doc.add_paragraph(desc)


def _add_certs(doc, resume, locale) -> None:
    if not resume.certifications:
        return
    _heading(doc, "certifications", locale, resume.settings.show_section_titles)
    for c in resume.certifications:
        doc.add_paragraph(f"{c.name} — {c.issuer}")


def _add_courses(doc, resume, locale) -> None:
    if not resume.courses:
        return
    _heading(doc, "courses", locale, resume.settings.show_section_titles)
    for c in resume.courses:
        doc.add_paragraph(f"{c.name} — {c.provider} ({c.year})")


def _add_languages(doc, resume, locale) -> None:
    if not resume.languages:
        return
    _heading(doc, "languages", locale, resume.settings.show_section_titles)
    doc.add_paragraph(", ".join(f"{x.name} ({x.level})" for x in resume.languages if x.name))


def _add_pubs(doc, resume, locale) -> None:
    if not resume.publications:
        return
    _heading(doc, "publications", locale, resume.settings.show_section_titles)
    for p in resume.publications:
        doc.add_paragraph(f"{p.title} — {p.venue} ({p.year})")


def _add_volunteer(doc, resume, locale) -> None:
    if not resume.volunteer:
        return
    _heading(doc, "volunteer", locale, resume.settings.show_section_titles)
    for v in resume.volunteer:
        doc.add_paragraph(f"{v.role} — {v.organization}")
        if v.description:
            doc.add_paragraph(v.description)


def _add_awards(doc, resume, locale) -> None:
    if not resume.awards:
        return
    _heading(doc, "awards", locale, resume.settings.show_section_titles)
    for a in resume.awards:
        doc.add_paragraph(f"{a.title} — {a.issuer} ({a.year})")


def _add_additional(doc, resume, locale) -> None:
    if not resume.additional_info.strip():
        return
    _heading(doc, "additional", locale, resume.settings.show_section_titles)
    doc.add_paragraph(resume.additional_info)
