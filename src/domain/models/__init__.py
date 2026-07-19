"""Exports dos modelos de domínio."""

from src.domain.models.ats_result import AtsResult, CriterionScore
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import BudgetLine, Proposal, ProposalMeta, ScheduleItem
from src.domain.models.resume import Resume
from src.domain.models.technical_report import AnnexImage, TechnicalReport

__all__ = [
    "AnnexImage",
    "AtsResult",
    "BudgetLine",
    "CoverLetter",
    "CriterionScore",
    "Proposal",
    "ProposalMeta",
    "Resume",
    "ScheduleItem",
    "TechnicalReport",
]
