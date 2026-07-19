"""Construtor de currículo."""

from __future__ import annotations

from datetime import date

import streamlit as st

from src.application.import_export_service import parse_envelope, resume_from_dict
from src.application.resume_service import build_resume_exports
from src.domain.enums import Density, EducationStatus, Locale, PaperSize, SkillCategory
from src.domain.exceptions import DomainError, ImportDataError
from src.domain.models.resume import (
    Certification,
    CourseItem,
    Education,
    LanguageItem,
    ProfessionalExperience,
    Project,
    Resume,
    Skill,
)
from src.domain.validators import validate_resume
from src.i18n import t
from src.presentation.components.download_actions import render_download_buttons
from src.presentation.components.feedback import demo_banner, show_domain_error, show_issues
from src.presentation.components.live_preview import render_resume_preview
from src.presentation.components.repeatable_fields import reorder_list
from src.presentation.session import get_locale, get_resume, set_resume
from src.utils.buffers import read_upload_bytes


def render() -> None:
    locale = get_locale()
    demo_banner(locale)
    st.header(t("nav.resume", locale))
    resume = get_resume()

    left, right = st.columns([1.15, 1], gap="large")
    with left:
        resume = _edit_resume(resume, locale)
        set_resume(resume)
        issues = validate_resume(resume)
        if issues:
            with st.expander("Validações", expanded=False):
                show_issues(issues, locale)

        st.subheader("Exportação")
        if st.button("Gerar arquivos", type="primary"):
            try:
                exports = build_resume_exports(resume)
                st.session_state["resume_exports"] = exports
                st.success(t("feedback.success_export", locale))
            except DomainError as exc:
                show_domain_error(exc, locale)
        if st.session_state.get("resume_exports"):
            render_download_buttons(st.session_state["resume_exports"], locale)

        uploaded = st.file_uploader(
            "Importar JSON de currículo", type=["json"], key="resume_json_up"
        )
        if uploaded is not None and st.button(
            t("action.import_json", locale), key="resume_json_btn"
        ):
            try:
                raw = read_upload_bytes(uploaded)
                envelope = parse_envelope(raw)
                if envelope["document_type"] != "resume":
                    raise ImportDataError("O JSON não é do tipo currículo.")
                imported = resume_from_dict(envelope["data"])
                set_resume(imported)
                st.success("Currículo importado.")
                st.rerun()
            except DomainError as exc:
                show_domain_error(exc, locale)

    with right:
        st.subheader(t("label.preview", locale))
        render_resume_preview(resume, locale)


def _edit_resume(resume: Resume, locale: str) -> Resume:
    st.subheader("Identificação")
    c = resume.contact
    c.full_name = st.text_input("Nome completo", c.full_name)
    c.professional_title = st.text_input("Título profissional", c.professional_title)
    c1, c2 = st.columns(2)
    c.email = c1.text_input("E-mail", c.email)
    c.phone = c2.text_input("Telefone", c.phone)
    c3, c4, c5 = st.columns(3)
    c.city = c3.text_input("Cidade", c.city)
    c.state = c4.text_input("Estado", c.state)
    c.country = c5.text_input("País", c.country)
    c.linkedin = st.text_input("LinkedIn", c.linkedin)
    c.github = st.text_input("GitHub", c.github)
    c.portfolio = st.text_input("Portfólio", c.portfolio)
    c.website = st.text_input("Site pessoal", c.website)

    st.subheader(t("resume.professional_summary", locale))
    resume.summary = st.text_area(
        "Resumo", resume.summary, height=120, help="Recomenda-se até ~600 caracteres."
    )
    st.caption(f"{len(resume.summary)} caracteres")
    if len(resume.summary) > 800:
        st.warning("Texto excessivamente longo para um resumo típico.")

    st.subheader("Configurações do documento")
    s = resume.settings
    s.locale = Locale(
        st.selectbox(
            "Idioma do documento",
            [Locale.PT_BR.value, Locale.EN_US.value],
            index=0 if s.locale == Locale.PT_BR else 1,
        )
    )
    s.density = Density(
        st.selectbox("Densidade", [d.value for d in Density], index=list(Density).index(s.density))
    )
    s.font_size = st.slider("Tamanho da fonte", 9, 14, int(s.font_size))
    s.paper = PaperSize(
        st.selectbox(
            "Papel",
            [PaperSize.A4.value, PaperSize.LETTER.value],
            index=0 if s.paper == PaperSize.A4 else 1,
        )
    )
    s.margin_cm = st.slider("Margens (cm)", 1.0, 3.0, float(s.margin_cm), 0.1)
    s.show_section_titles = st.checkbox("Exibir títulos de seção", value=s.show_section_titles)
    hidden = st.multiselect(
        "Ocultar seções vazias / seções",
        options=s.section_order,
        default=s.hidden_sections,
    )
    s.hidden_sections = hidden

    st.subheader(t("resume.skills", locale))
    for i, skill in enumerate(list(resume.skills)):
        cols = st.columns([3, 2, 1, 1, 1])
        skill.name = cols[0].text_input("Competência", skill.name, key=f"sk_name_{i}")
        skill.category = SkillCategory(
            cols[1].selectbox(
                "Tipo",
                [SkillCategory.TECHNICAL.value, SkillCategory.BEHAVIORAL.value],
                index=0 if skill.category == SkillCategory.TECHNICAL else 1,
                key=f"sk_cat_{i}",
            )
        )
        if cols[2].button("↑", key=f"sk_up_{i}"):
            resume.skills = reorder_list(resume.skills, i, "up")
            st.rerun()
        if cols[3].button("↓", key=f"sk_down_{i}"):
            resume.skills = reorder_list(resume.skills, i, "down")
            st.rerun()
        if cols[4].button("✕", key=f"sk_del_{i}"):
            resume.skills.pop(i)
            st.rerun()
    if st.button("Adicionar competência"):
        resume.skills.append(Skill(name=""))
        st.rerun()

    st.subheader(t("resume.experience", locale))
    for i, exp in enumerate(list(resume.experiences)):
        with st.expander(f"Experiência {i + 1}: {exp.role or 'nova'}", expanded=i == 0):
            exp.company = st.text_input("Empresa", exp.company, key=f"ex_co_{i}")
            exp.role = st.text_input("Cargo", exp.role, key=f"ex_role_{i}")
            exp.location = st.text_input("Local", exp.location, key=f"ex_loc_{i}")
            d1, d2, d3 = st.columns(3)
            start = d1.date_input(
                "Início", value=exp.start_date or date(2020, 1, 1), key=f"ex_start_{i}"
            )
            exp.start_date = start
            exp.is_current = d3.checkbox("Cargo atual", value=exp.is_current, key=f"ex_cur_{i}")
            end = d2.date_input(
                "Fim",
                value=exp.end_date or date.today(),
                key=f"ex_end_{i}",
                disabled=exp.is_current,
            )
            exp.end_date = None if exp.is_current else end
            exp.summary = st.text_area("Descrição", exp.summary, key=f"ex_sum_{i}")
            ach_text = st.text_area(
                "Resultados (um por linha)",
                "\n".join(exp.achievements),
                key=f"ex_ach_{i}",
                help="Não invente métricas — use apenas resultados reais.",
            )
            exp.achievements = [ln.strip() for ln in ach_text.splitlines() if ln.strip()]
            b1, b2, b3 = st.columns(3)
            if b1.button("Mover para cima", key=f"ex_up_{i}"):
                resume.experiences = reorder_list(resume.experiences, i, "up")
                st.rerun()
            if b2.button("Mover para baixo", key=f"ex_down_{i}"):
                resume.experiences = reorder_list(resume.experiences, i, "down")
                st.rerun()
            if b3.button("Excluir experiência", key=f"ex_del_{i}"):
                if st.session_state.get(f"confirm_ex_del_{i}"):
                    resume.experiences.pop(i)
                    st.session_state[f"confirm_ex_del_{i}"] = False
                    st.rerun()
                st.session_state[f"confirm_ex_del_{i}"] = True
                st.warning("Clique novamente em Excluir para confirmar.")
    if st.button("Adicionar experiência"):
        resume.experiences.append(ProfessionalExperience())
        st.rerun()

    st.subheader(t("resume.education", locale))
    for i, edu in enumerate(list(resume.education)):
        with st.expander(f"Formação {i + 1}", expanded=False):
            edu.institution = st.text_input("Instituição", edu.institution, key=f"ed_inst_{i}")
            edu.course = st.text_input("Curso", edu.course, key=f"ed_course_{i}")
            edu.degree = st.text_input("Grau", edu.degree, key=f"ed_deg_{i}")
            edu.status = EducationStatus(
                st.selectbox("Status", [s.value for s in EducationStatus], key=f"ed_st_{i}")
            )
            edu.description = st.text_area("Descrição", edu.description, key=f"ed_desc_{i}")
            if st.button("Excluir formação", key=f"ed_del_{i}"):
                resume.education.pop(i)
                st.rerun()
    if st.button("Adicionar formação"):
        resume.education.append(Education())
        st.rerun()

    with st.expander("Seções adicionais"):
        st.markdown("**Projetos**")
        for i, p in enumerate(list(resume.projects)):
            p.name = st.text_input("Nome do projeto", p.name, key=f"pj_n_{i}")
            p.description = st.text_area("Descrição do projeto", p.description, key=f"pj_d_{i}")
            if st.button("Excluir projeto", key=f"pj_del_{i}"):
                resume.projects.pop(i)
                st.rerun()
        if st.button("Adicionar projeto"):
            resume.projects.append(Project())
            st.rerun()

        st.markdown("**Certificações**")
        for i, cert in enumerate(list(resume.certifications)):
            cert.name = st.text_input("Certificação", cert.name, key=f"ct_n_{i}")
            cert.issuer = st.text_input("Emissor", cert.issuer, key=f"ct_i_{i}")
            if st.button("Excluir certificação", key=f"ct_del_{i}"):
                resume.certifications.pop(i)
                st.rerun()
        if st.button("Adicionar certificação"):
            resume.certifications.append(Certification())
            st.rerun()

        st.markdown("**Cursos**")
        for i, course in enumerate(list(resume.courses)):
            course.name = st.text_input("Curso", course.name, key=f"cu_n_{i}")
            course.provider = st.text_input("Provedor", course.provider, key=f"cu_p_{i}")
            course.year = st.text_input("Ano", course.year, key=f"cu_y_{i}")
            if st.button("Excluir curso", key=f"cu_del_{i}"):
                resume.courses.pop(i)
                st.rerun()
        if st.button("Adicionar curso"):
            resume.courses.append(CourseItem())
            st.rerun()

        st.markdown("**Idiomas**")
        for i, lang in enumerate(list(resume.languages)):
            lang.name = st.text_input("Idioma", lang.name, key=f"lg_n_{i}")
            lang.level = st.text_input("Nível", lang.level, key=f"lg_l_{i}")
            if st.button("Excluir idioma", key=f"lg_del_{i}"):
                resume.languages.pop(i)
                st.rerun()
        if st.button("Adicionar idioma"):
            resume.languages.append(LanguageItem())
            st.rerun()

        resume.additional_info = st.text_area("Informações adicionais", resume.additional_info)

    return resume
