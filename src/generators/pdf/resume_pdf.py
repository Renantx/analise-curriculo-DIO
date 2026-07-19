"""Geração de currículo em PDF (ReportLab) — coluna única ATS-friendly."""

from __future__ import annotations

from io import BytesIO

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from src.domain.enums import Locale
from src.domain.exceptions import DocumentGenerationError
from src.domain.models.resume import Resume
from src.generators.common.formatting import pdf_escape
from src.generators.common.typography import build_styles
from src.i18n import t
from src.utils.dates import format_month_year


def generate_resume_pdf(resume: Resume) -> bytes:
    try:
        buffer = BytesIO()
        pagesize = A4 if resume.settings.paper.value == "A4" else letter
        margin = max(1.0, min(3.0, resume.settings.margin_cm)) * cm
        doc = SimpleDocTemplate(
            buffer,
            pagesize=pagesize,
            leftMargin=margin,
            rightMargin=margin,
            topMargin=margin,
            bottomMargin=margin,
        )
        styles = build_styles(resume.settings.font_size, resume.settings.density)
        locale = resume.settings.locale.value
        story: list = []

        c = resume.contact
        story.append(Paragraph(pdf_escape(c.full_name or "—"), styles["title"]))
        if c.professional_title:
            story.append(Paragraph(pdf_escape(c.professional_title), styles["subtitle"]))
        contact_parts = [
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
        ]
        if contact_parts:
            story.append(Paragraph(pdf_escape(" | ".join(contact_parts)), styles["small"]))
        story.append(Spacer(1, 8))

        section_map = _section_builders(resume, styles, locale)
        for key in resume.settings.section_order:
            if key in resume.settings.hidden_sections:
                continue
            builder = section_map.get(key)
            if builder:
                builder(story)

        doc.build(story)
        return buffer.getvalue()
    except Exception as exc:
        raise DocumentGenerationError("Falha ao gerar PDF do currículo.") from exc


def _heading(story: list, key: str, styles: dict, locale: str, show: bool) -> None:
    if show:
        story.append(Paragraph(pdf_escape(t(f"resume.{key}", locale)), styles["heading"]))


def _section_builders(resume: Resume, styles: dict, locale: str) -> dict:
    show = resume.settings.show_section_titles

    def summary(story: list) -> None:
        if not resume.summary.strip():
            return
        _heading(story, "professional_summary", styles, locale, show)
        story.append(Paragraph(pdf_escape(resume.summary), styles["body"]))

    def skills(story: list) -> None:
        if not resume.skills:
            return
        _heading(story, "skills", styles, locale, show)
        names = [s.name for s in resume.skills if s.name.strip()]
        story.append(Paragraph(pdf_escape(", ".join(names)), styles["body"]))

    def experience(story: list) -> None:
        if not resume.experiences:
            return
        _heading(story, "experience", styles, locale, show)
        for exp in resume.experiences:
            header = f"{exp.role} — {exp.company}"
            story.append(Paragraph(pdf_escape(header), styles["body"]))
            dates = []
            if exp.start_date:
                dates.append(format_month_year(exp.start_date, locale))
            if exp.is_current:
                dates.append("Atual" if locale.startswith("pt") else "Present")
            elif exp.end_date:
                dates.append(format_month_year(exp.end_date, locale))
            meta = " | ".join(x for x in [" – ".join(dates), exp.location] if x)
            if meta:
                story.append(Paragraph(pdf_escape(meta), styles["small"]))
            if exp.summary:
                story.append(Paragraph(pdf_escape(exp.summary), styles["body"]))
            for ach in exp.achievements:
                if ach.strip():
                    story.append(Paragraph(f"• {pdf_escape(ach)}", styles["bullet"]))

    def education(story: list) -> None:
        if not resume.education:
            return
        _heading(story, "education", styles, locale, show)
        for edu in resume.education:
            line = f"{edu.course} — {edu.institution}"
            if edu.degree:
                line = f"{edu.degree}: {line}"
            story.append(Paragraph(pdf_escape(line), styles["body"]))
            if edu.description:
                story.append(Paragraph(pdf_escape(edu.description), styles["small"]))

    def projects(story: list) -> None:
        if not resume.projects:
            return
        _heading(story, "projects", styles, locale, show)
        for p in resume.projects:
            story.append(Paragraph(pdf_escape(p.name), styles["body"]))
            if p.description:
                story.append(Paragraph(pdf_escape(p.description), styles["small"]))

    def certifications(story: list) -> None:
        if not resume.certifications:
            return
        _heading(story, "certifications", styles, locale, show)
        for cert in resume.certifications:
            story.append(Paragraph(pdf_escape(f"{cert.name} — {cert.issuer}"), styles["body"]))

    def courses(story: list) -> None:
        if not resume.courses:
            return
        _heading(story, "courses", styles, locale, show)
        for course in resume.courses:
            story.append(
                Paragraph(
                    pdf_escape(f"{course.name} — {course.provider} ({course.year})"), styles["body"]
                )
            )

    def languages(story: list) -> None:
        if not resume.languages:
            return
        _heading(story, "languages", styles, locale, show)
        story.append(
            Paragraph(
                pdf_escape(", ".join(f"{x.name} ({x.level})" for x in resume.languages if x.name)),
                styles["body"],
            )
        )

    def publications(story: list) -> None:
        if not resume.publications:
            return
        _heading(story, "publications", styles, locale, show)
        for pub in resume.publications:
            story.append(
                Paragraph(pdf_escape(f"{pub.title} — {pub.venue} ({pub.year})"), styles["body"])
            )

    def volunteer(story: list) -> None:
        if not resume.volunteer:
            return
        _heading(story, "volunteer", styles, locale, show)
        for v in resume.volunteer:
            story.append(Paragraph(pdf_escape(f"{v.role} — {v.organization}"), styles["body"]))
            if v.description:
                story.append(Paragraph(pdf_escape(v.description), styles["small"]))

    def awards(story: list) -> None:
        if not resume.awards:
            return
        _heading(story, "awards", styles, locale, show)
        for a in resume.awards:
            story.append(
                Paragraph(pdf_escape(f"{a.title} — {a.issuer} ({a.year})"), styles["body"])
            )

    def additional(story: list) -> None:
        if not resume.additional_info.strip():
            return
        _heading(story, "additional", styles, locale, show)
        story.append(Paragraph(pdf_escape(resume.additional_info), styles["body"]))

    return {
        "summary": summary,
        "professional_summary": summary,
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "certifications": certifications,
        "courses": courses,
        "languages": languages,
        "publications": publications,
        "volunteer": volunteer,
        "awards": awards,
        "additional": additional,
    }


def resume_plain_text(resume: Resume) -> str:
    """Texto plano para análise ATS do currículo da sessão."""
    locale = (
        resume.settings.locale.value
        if isinstance(resume.settings.locale, Locale)
        else str(resume.settings.locale)
    )
    lines: list[str] = []
    c = resume.contact
    lines.append(c.full_name)
    lines.append(c.professional_title)
    lines.extend([c.email, c.phone, c.city, c.state, c.country, c.linkedin, c.github])
    lines.append(t("resume.professional_summary", locale))
    lines.append(resume.summary)
    lines.append(t("resume.skills", locale))
    lines.extend(s.name for s in resume.skills)
    lines.append(t("resume.experience", locale))
    for exp in resume.experiences:
        lines.extend([exp.role, exp.company, exp.summary, *exp.achievements])
    lines.append(t("resume.education", locale))
    for edu in resume.education:
        lines.extend([edu.institution, edu.course, edu.degree])
    lines.append(t("resume.projects", locale))
    for p in resume.projects:
        lines.extend([p.name, p.description])
    lines.append(t("resume.certifications", locale))
    lines.extend(f"{x.name} {x.issuer}" for x in resume.certifications)
    lines.append(t("resume.languages", locale))
    lines.extend(f"{x.name} {x.level}" for x in resume.languages)
    lines.append(resume.additional_info)
    return "\n".join(x for x in lines if x)
