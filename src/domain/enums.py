"""Enums de domínio."""

from enum import StrEnum


class Locale(StrEnum):
    PT_BR = "pt_BR"
    EN_US = "en_US"


class DocumentType(StrEnum):
    RESUME = "resume"
    COVER_LETTER = "cover_letter"
    PROPOSAL = "proposal"
    TECHNICAL_REPORT = "technical_report"


class Density(StrEnum):
    COMFORTABLE = "comfortable"
    NORMAL = "normal"
    COMPACT = "compact"
    SUPERCOMPACT = "supercompact"


class PaperSize(StrEnum):
    A4 = "A4"
    LETTER = "Letter"


class SkillCategory(StrEnum):
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"


class EducationStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    INTERRUPTED = "interrupted"


class Currency(StrEnum):
    BRL = "BRL"
    USD = "USD"


class ScheduleStatus(StrEnum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"


class ValidationLevel(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    RECOMMENDATION = "recommendation"
