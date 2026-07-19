"""Modelo de proposta comercial."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from src.domain.enums import Currency, Locale, ScheduleStatus


@dataclass
class ScheduleItem:
    name: str = ""
    description: str = ""
    responsible: str = ""
    start_date: date | None = None
    end_date: date | None = None
    duration: str = ""
    dependencies: str = ""
    status: ScheduleStatus = ScheduleStatus.PLANNED


@dataclass
class BudgetLine:
    item: str = ""
    description: str = ""
    quantity: Decimal = Decimal("1")
    unit_price: Decimal = Decimal("0")

    @property
    def subtotal(self) -> Decimal:
        return (self.quantity * self.unit_price).quantize(Decimal("0.01"))


@dataclass
class ProposalMeta:
    author: str = ""
    client: str = ""
    institution: str = ""
    title: str = ""
    subtitle: str = ""
    city: str = ""
    year: str = ""
    version: str = "1.0"
    responsible: str = ""
    contact: str = ""


@dataclass
class Proposal:
    meta: ProposalMeta = field(default_factory=ProposalMeta)
    presentation: str = ""
    context: str = ""
    problem: str = ""
    objectives: str = ""
    scope: str = ""
    out_of_scope: str = ""
    deliverables: str = ""
    approach: str = ""
    methodology: str = ""
    assumptions: str = ""
    constraints: str = ""
    responsibilities: str = ""
    schedule: list[ScheduleItem] = field(default_factory=list)
    budget_lines: list[BudgetLine] = field(default_factory=list)
    currency: Currency = Currency.BRL
    tax_percent: Decimal = Decimal("0")
    discount: Decimal = Decimal("0")
    payment_terms: str = ""
    risks: str = ""
    acceptance_criteria: str = ""
    validity: str = ""
    terms: str = ""
    signatures: str = ""
    locale: Locale = Locale.PT_BR

    def budget_subtotal(self) -> Decimal:
        total = sum((line.subtotal for line in self.budget_lines), Decimal("0"))
        return total.quantize(Decimal("0.01"))

    def budget_total(self) -> Decimal:
        sub = self.budget_subtotal()
        tax = (sub * self.tax_percent / Decimal("100")).quantize(Decimal("0.01"))
        total = sub + tax - self.discount
        return max(total, Decimal("0")).quantize(Decimal("0.01"))
