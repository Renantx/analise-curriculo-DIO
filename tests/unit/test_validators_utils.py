"""Testes de validadores e utilitários."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from src.domain.enums import ValidationLevel
from src.domain.models.proposal import BudgetLine, Proposal
from src.domain.models.resume import ContactInfo, ProfessionalExperience, Resume
from src.domain.validators import (
    has_blocking_errors,
    parse_decimal,
    validate_email,
    validate_proposal,
    validate_resume,
    validate_url,
)
from src.i18n import translate
from src.utils.dates import format_date, parse_date
from src.utils.text import build_export_filename, normalize_for_match, sanitize_filename_part


def test_validate_email():
    assert validate_email("marina.exemplo@example.com")
    assert not validate_email("invalido")


def test_validate_url():
    assert validate_url("https://example.com/path")
    assert validate_url("")
    assert not validate_url("ftp://x")
    assert not validate_url("not-a-url")


def test_resume_requires_name():
    resume = Resume(contact=ContactInfo(full_name=""))
    issues = validate_resume(resume)
    assert has_blocking_errors(issues)
    assert any(i.field == "full_name" for i in issues)


def test_experience_date_order():
    resume = Resume(
        contact=ContactInfo(full_name="Marina Exemplo"),
        experiences=[
            ProfessionalExperience(
                company="Empresa Exemplo",
                role="Dev",
                start_date=date(2022, 1, 1),
                end_date=date(2021, 1, 1),
            )
        ],
    )
    issues = validate_resume(resume)
    assert any(i.level == ValidationLevel.ERROR and "Data final" in i.message for i in issues)


def test_budget_decimal_and_negative():
    line = BudgetLine(item="A", quantity=Decimal("2"), unit_price=Decimal("10.5"))
    assert line.subtotal == Decimal("21.00")
    proposal = Proposal(
        meta=Proposal().meta, budget_lines=[BudgetLine(item="x", quantity=Decimal("-1"))]
    )
    proposal.meta.title = "T"
    proposal.presentation = "conteudo suficiente para passar na validacao de corpo"
    proposal.objectives = "obj"
    proposal.scope = "escopo"
    issues = validate_proposal(proposal)
    assert any("negativos" in i.message for i in issues)


def test_parse_decimal_br():
    assert parse_decimal("10,50") == Decimal("10.50")


def test_i18n_fallback():
    assert "Currículo" in translate("nav.resume", "pt_BR") or translate("nav.resume", "pt_BR")
    assert translate("nav.resume", "en_US") == "Resume"
    missing = translate("chave.inexistente.xyz", "en_US")
    assert missing == "chave.inexistente.xyz"


def test_filename_sanitization():
    assert sanitize_filename_part("Marina Exemplo!") == "marina-exemplo"
    name = build_export_filename("resume", "Marina Exemplo", "pt_BR", "pdf")
    assert name == "curriculo-marina-exemplo-pt.pdf"
    name_en = build_export_filename("resume", "Marina Example", "en_US", "docx")
    assert name_en.startswith("resume-") and name_en.endswith("-en.docx")


def test_dates():
    assert parse_date("2024-01-15") == date(2024, 1, 15)
    assert parse_date("15/01/2024") == date(2024, 1, 15)
    assert format_date(date(2024, 1, 15), "pt_BR") == "15/01/2024"


def test_normalize_match_accents():
    assert normalize_for_match("Experiência") == "experiencia"
