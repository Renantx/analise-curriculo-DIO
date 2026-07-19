"""Validadores de domínio — erros, avisos e recomendações."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from urllib.parse import urlparse

from src.domain.enums import ValidationLevel
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import Proposal
from src.domain.models.resume import ProfessionalExperience, Resume
from src.domain.models.technical_report import TechnicalReport

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[\d\s\+\-\(\)]{8,20}$")


@dataclass
class ValidationIssue:
    level: ValidationLevel
    field: str
    message: str


def validate_email(value: str) -> bool:
    return bool(value) and bool(EMAIL_RE.match(value.strip()))


def validate_phone(value: str) -> bool:
    return bool(value) and bool(PHONE_RE.match(value.strip()))


def validate_url(value: str) -> bool:
    if not value or not value.strip():
        return True
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _date_order_ok(start: date | None, end: date | None, is_current: bool = False) -> bool:
    if start and end and not is_current and end < start:
        return False
    return True


def validate_resume(resume: Resume) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    c = resume.contact
    if not c.full_name.strip():
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, "full_name", "Nome completo é obrigatório.")
        )
    if c.email and not validate_email(c.email):
        issues.append(
            ValidationIssue(ValidationLevel.WARNING, "email", "E-mail com formato inválido.")
        )
    if c.phone and not validate_phone(c.phone):
        issues.append(
            ValidationIssue(ValidationLevel.WARNING, "phone", "Telefone com formato suspeito.")
        )
    for field_name, url in (
        ("linkedin", c.linkedin),
        ("github", c.github),
        ("portfolio", c.portfolio),
        ("website", c.website),
    ):
        if url and not validate_url(url):
            issues.append(
                ValidationIssue(
                    ValidationLevel.WARNING, field_name, f"URL inválida em {field_name}."
                )
            )
    if len(resume.summary) > 800:
        issues.append(
            ValidationIssue(
                ValidationLevel.RECOMMENDATION,
                "summary",
                "Resumo muito longo; considere reduzir para melhor legibilidade.",
            )
        )
    seen_skills: set[str] = set()
    for skill in resume.skills:
        key = skill.name.strip().lower()
        if not key:
            issues.append(ValidationIssue(ValidationLevel.WARNING, "skills", "Competência vazia."))
        elif key in seen_skills:
            issues.append(
                ValidationIssue(
                    ValidationLevel.WARNING, "skills", f"Competência duplicada: {skill.name}."
                )
            )
        seen_skills.add(key)
    for idx, exp in enumerate(resume.experiences):
        issues.extend(_validate_experience(exp, idx))
    if not resume.experiences:
        issues.append(
            ValidationIssue(
                ValidationLevel.RECOMMENDATION,
                "experience",
                "Inclua ao menos uma experiência profissional quando aplicável.",
            )
        )
    return issues


def _validate_experience(exp: ProfessionalExperience, idx: int) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    prefix = f"experience[{idx}]"
    if not exp.company.strip() or not exp.role.strip():
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, prefix, "Empresa e cargo são obrigatórios.")
        )
    if exp.is_current and exp.end_date:
        issues.append(
            ValidationIssue(
                ValidationLevel.WARNING,
                prefix,
                "Cargo atual não deve ter data final preenchida.",
            )
        )
    if not _date_order_ok(exp.start_date, exp.end_date, exp.is_current):
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, prefix, "Data final anterior à data inicial.")
        )
    return issues


def validate_cover_letter(letter: CoverLetter) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not letter.sender_name.strip():
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, "sender_name", "Remetente obrigatório.")
        )
    if not letter.company.strip():
        issues.append(ValidationIssue(ValidationLevel.WARNING, "company", "Informe a empresa."))
    if not any([letter.opening, letter.experience, letter.motivation]):
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, "body", "A carta precisa de conteúdo textual.")
        )
    return issues


def validate_proposal(proposal: Proposal) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not proposal.meta.title.strip():
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, "title", "Título da proposta obrigatório.")
        )
    if not proposal.meta.client.strip():
        issues.append(ValidationIssue(ValidationLevel.WARNING, "client", "Informe o cliente."))
    for i, line in enumerate(proposal.budget_lines):
        if line.quantity < 0 or line.unit_price < 0:
            issues.append(
                ValidationIssue(
                    ValidationLevel.ERROR,
                    f"budget[{i}]",
                    "Valores monetários não podem ser negativos.",
                )
            )
    if proposal.discount < 0 or proposal.tax_percent < 0:
        issues.append(
            ValidationIssue(
                ValidationLevel.ERROR, "budget", "Imposto/desconto não podem ser negativos."
            )
        )
    for i, item in enumerate(proposal.schedule):
        if not _date_order_ok(item.start_date, item.end_date):
            issues.append(
                ValidationIssue(
                    ValidationLevel.ERROR,
                    f"schedule[{i}]",
                    "Cronograma com datas inconsistentes.",
                )
            )
    if not proposal.presentation and not proposal.objectives and not proposal.scope:
        issues.append(
            ValidationIssue(
                ValidationLevel.ERROR,
                "content",
                "Proposta sem conteúdo suficiente.",
            )
        )
    return issues


def validate_technical_report(report: TechnicalReport) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not report.title.strip():
        issues.append(ValidationIssue(ValidationLevel.ERROR, "title", "Título obrigatório."))
    if not report.author.strip():
        issues.append(ValidationIssue(ValidationLevel.WARNING, "author", "Informe o autor."))
    body = " ".join(
        [
            report.introduction,
            report.methodology,
            report.development,
            report.results,
            report.conclusion,
        ]
    )
    if len(body.strip()) < 40:
        issues.append(
            ValidationIssue(ValidationLevel.ERROR, "body", "Relatório sem conteúdo suficiente.")
        )
    return issues


def has_blocking_errors(issues: list[ValidationIssue]) -> bool:
    return any(i.level == ValidationLevel.ERROR for i in issues)


def parse_decimal(value: str | float | Decimal | int) -> Decimal:
    if isinstance(value, Decimal):
        return value
    text = str(value).strip().replace(",", ".")
    return Decimal(text or "0")
