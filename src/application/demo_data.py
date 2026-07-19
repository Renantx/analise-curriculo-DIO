"""Dados de demonstração fictícios."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from src.domain.enums import (
    Currency,
    EducationStatus,
    Locale,
    ScheduleStatus,
    SkillCategory,
)
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import BudgetLine, Proposal, ProposalMeta, ScheduleItem
from src.domain.models.resume import (
    Certification,
    ContactInfo,
    Education,
    LanguageItem,
    ProfessionalExperience,
    Project,
    Resume,
    ResumeSettings,
    Skill,
)
from src.domain.models.technical_report import TechnicalReport


def demo_resume(locale: Locale = Locale.PT_BR) -> Resume:
    if locale == Locale.EN_US:
        return Resume(
            contact=ContactInfo(
                full_name="Marina Example",
                professional_title="Software Engineer",
                email="marina.exemplo@example.com",
                phone="+55 11 90000-0000",
                city="São Paulo",
                state="SP",
                country="Brazil",
                linkedin="https://linkedin.com/in/marina-exemplo",
                github="https://github.com/marina-exemplo",
                portfolio="https://example.com/marina",
            ),
            summary=(
                "Software engineer with experience delivering web applications, "
                "automated tests and clear technical documentation."
            ),
            skills=[
                Skill(name="Python", category=SkillCategory.TECHNICAL),
                Skill(name="SQL", category=SkillCategory.TECHNICAL),
                Skill(name="Communication", category=SkillCategory.BEHAVIORAL),
            ],
            experiences=[
                ProfessionalExperience(
                    company="Example Tech Company",
                    role="Software Engineer",
                    location="São Paulo, Brazil",
                    start_date=date(2021, 3, 1),
                    is_current=True,
                    summary="Built internal tools and APIs for reporting workflows.",
                    achievements=[
                        "Reduced report generation time with batch processing",
                        "Improved test coverage on critical modules",
                    ],
                )
            ],
            education=[
                Education(
                    institution="Example University",
                    course="Computer Science",
                    degree="BSc",
                    start_date=date(2016, 2, 1),
                    end_date=date(2020, 12, 1),
                    status=EducationStatus.COMPLETED,
                )
            ],
            projects=[
                Project(
                    name="Document Toolkit",
                    description="Local toolkit to generate ATS-friendly resumes.",
                    technologies=["Python", "Streamlit"],
                )
            ],
            certifications=[
                Certification(
                    name="Example Cloud Associate", issuer="Example Cloud", date=date(2023, 5, 1)
                )
            ],
            languages=[
                LanguageItem(name="Portuguese", level="Native"),
                LanguageItem(name="English", level="B2"),
            ],
            settings=ResumeSettings(locale=Locale.EN_US),
        )
    return Resume(
        contact=ContactInfo(
            full_name="Marina Exemplo",
            professional_title="Engenheira de Software",
            email="marina.exemplo@example.com",
            phone="+55 11 90000-0000",
            city="São Paulo",
            state="SP",
            country="Brasil",
            linkedin="https://linkedin.com/in/marina-exemplo",
            github="https://github.com/marina-exemplo",
            portfolio="https://example.com/marina",
        ),
        summary=(
            "Profissional de software com experiência em aplicações web, "
            "automação de testes e documentação técnica clara."
        ),
        skills=[
            Skill(name="Python", category=SkillCategory.TECHNICAL),
            Skill(name="SQL", category=SkillCategory.TECHNICAL),
            Skill(name="Comunicação", category=SkillCategory.BEHAVIORAL),
        ],
        experiences=[
            ProfessionalExperience(
                company="Empresa Exemplo Tecnologia",
                role="Engenheira de Software",
                location="São Paulo, Brasil",
                start_date=date(2021, 3, 1),
                is_current=True,
                summary="Desenvolvimento de APIs e ferramentas internas de relatórios.",
                achievements=[
                    "Reduziu o tempo de geração de relatórios com processamento em lote",
                    "Ampliou a cobertura de testes em módulos críticos",
                ],
            )
        ],
        education=[
            Education(
                institution="Universidade Exemplo",
                course="Ciência da Computação",
                degree="Bacharelado",
                start_date=date(2016, 2, 1),
                end_date=date(2020, 12, 1),
                status=EducationStatus.COMPLETED,
            )
        ],
        projects=[
            Project(
                name="Kit de Documentos",
                description="Ferramenta local para gerar currículos ATS-friendly.",
                technologies=["Python", "Streamlit"],
            )
        ],
        certifications=[
            Certification(
                name="Certificação Cloud Exemplo", issuer="Nuvem Exemplo", date=date(2023, 5, 1)
            )
        ],
        languages=[
            LanguageItem(name="Português", level="Nativo"),
            LanguageItem(name="Inglês", level="B2"),
        ],
        settings=ResumeSettings(locale=Locale.PT_BR),
    )


def demo_cover_letter(locale: Locale = Locale.PT_BR) -> CoverLetter:
    resume = demo_resume(locale)
    if locale == Locale.EN_US:
        return CoverLetter(
            sender_name=resume.contact.full_name,
            sender_email=resume.contact.email,
            sender_phone=resume.contact.phone,
            sender_city=resume.contact.city,
            recipient_name="Hiring Manager",
            company="Example Hiring Company",
            role="Software Engineer",
            city="São Paulo",
            letter_date=date(2026, 7, 1),
            salutation="Dear Hiring Manager,",
            opening="I am writing to express interest in the Software Engineer role.",
            experience="In my current role I deliver APIs and documentation used by internal teams.",
            motivation="I value clear communication and measurable delivery.",
            job_connection="Your description emphasizes Python, testing and collaboration.",
            closing="Thank you for your time and consideration.",
            signature=resume.contact.full_name,
            locale=locale,
        )
    return CoverLetter(
        sender_name=resume.contact.full_name,
        sender_email=resume.contact.email,
        sender_phone=resume.contact.phone,
        sender_city=resume.contact.city,
        recipient_name="Responsável pelo recrutamento",
        company="Empresa Contratante Exemplo",
        role="Engenheira de Software",
        city="São Paulo",
        letter_date=date(2026, 7, 1),
        salutation="Prezado(a),",
        opening="Escrevo para manifestar interesse na vaga de Engenheira de Software.",
        experience="Na função atual, entrego APIs e documentação usadas por times internos.",
        motivation="Valorizo comunicação clara e entregas mensuráveis.",
        job_connection="A descrição da vaga destaca Python, testes e colaboração.",
        closing="Agradeço a atenção e fico à disposição.",
        signature=resume.contact.full_name,
        locale=locale,
    )


def demo_proposal(locale: Locale = Locale.PT_BR) -> Proposal:
    return Proposal(
        meta=ProposalMeta(
            author="Consultoria Exemplo Ltda.",
            client="Cliente Exemplo S.A.",
            institution="Instituição Exemplo",
            title="Proposta de Modernização de Relatórios",
            subtitle="MVP de automação documental",
            city="São Paulo",
            year="2026",
            version="1.0",
            responsible="Marina Exemplo",
            contact="contato@exemplo.example.com",
        ),
        presentation="Esta proposta descreve o escopo de um MVP de geração documental.",
        context="O cliente possui processos manuais de elaboração de relatórios.",
        problem="Retrabalho e inconsistência entre versões de documentos.",
        objectives="Automatizar a geração de PDF/DOCX com dados estruturados.",
        scope="Currículos, propostas e relatórios técnicos no MVP.",
        out_of_scope="OCR, autenticação e integração com ATS comerciais.",
        deliverables="Aplicação Streamlit, documentação e exemplos.",
        approach="Entrega incremental com validação contínua.",
        methodology="Boas práticas inspiradas em PMI para escopo, riscos e aceite.",
        assumptions="Disponibilidade de stakeholders para validação semanal.",
        constraints="Prazo de 6 semanas e processamento local sem APIs externas.",
        responsibilities="Cliente valida conteúdo; fornecedor implementa a ferramenta.",
        schedule=[
            ScheduleItem(
                name="Descoberta",
                description="Levantamento de requisitos",
                responsible="Marina Exemplo",
                start_date=date(2026, 8, 1),
                end_date=date(2026, 8, 7),
                duration="1 semana",
                status=ScheduleStatus.PLANNED,
            ),
            ScheduleItem(
                name="Implementação",
                description="Desenvolvimento do MVP",
                responsible="Time Exemplo",
                start_date=date(2026, 8, 8),
                end_date=date(2026, 9, 5),
                duration="4 semanas",
                dependencies="Descoberta",
                status=ScheduleStatus.PLANNED,
            ),
        ],
        budget_lines=[
            BudgetLine(
                item="Análise",
                description="Levantamento",
                quantity=Decimal("1"),
                unit_price=Decimal("2500.00"),
            ),
            BudgetLine(
                item="Desenvolvimento",
                description="MVP Streamlit",
                quantity=Decimal("1"),
                unit_price=Decimal("12000.00"),
            ),
        ],
        currency=Currency.BRL,
        tax_percent=Decimal("0"),
        discount=Decimal("0"),
        payment_terms="50% no início e 50% na entrega.",
        risks="Mudança de escopo sem replanejamento.",
        acceptance_criteria="Documentos exportáveis e testes automatizados passando.",
        validity="30 dias",
        terms="Valores em BRL. Propriedade intelectual conforme contrato.",
        signatures="______________________\nMarina Exemplo",
        locale=locale,
    )


def demo_report(locale: Locale = Locale.PT_BR) -> TechnicalReport:
    return TechnicalReport(
        author="Marina Exemplo",
        institution="Universidade Exemplo",
        title="Relatório Técnico de Automação Documental",
        subtitle="Estudo de caso fictício",
        city="São Paulo",
        year="2026",
        advisor="Prof. Exemplo",
        abstract_pt=(
            "Este relatório descreve um protótipo local para geração de documentos "
            "com foco em legibilidade para sistemas ATS."
        ),
        keywords_pt=["currículo", "ATS", "Streamlit", "documentos"],
        abstract_en="This report describes a local prototype for ATS-friendly document generation.",
        keywords_en=["resume", "ATS", "Streamlit", "documents"],
        introduction="O problema abordado é a baixa legibilidade de currículos com layouts complexos.",
        objectives="Implementar um gerador local com exportação PDF/DOCX e análise heurística.",
        methodology="Desenvolvimento iterativo com testes automatizados e documentação como fonte da verdade.",
        development="A solução organiza domínio, geradores, analisadores e interface Streamlit.",
        results="O MVP gera documentos reabríveis e calcula pontuação ATS explicável.",
        discussion="A aproximação ABNT/PMI é estrutural e não substitui revisão institucional.",
        conclusion="O protótipo atende ao escopo local sem APIs externas.",
        recommendations="Evoluir OCR e templates avançados em versões futuras.",
        references=["ASSOCIAÇÃO EXEMPLO. Guia fictício de documentação, 2025."],
        glossary=["ATS: Applicant Tracking System"],
        appendices=["Apêndice A — Exemplos fictícios de campos."],
        locale=locale,
    )
