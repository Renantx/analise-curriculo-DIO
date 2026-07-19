"""Modelo de cover letter."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from src.domain.enums import Locale


@dataclass
class CoverLetter:
    sender_name: str = ""
    sender_email: str = ""
    sender_phone: str = ""
    sender_city: str = ""
    recipient_name: str = ""
    company: str = ""
    role: str = ""
    city: str = ""
    letter_date: date | None = None
    salutation: str = ""
    opening: str = ""
    experience: str = ""
    motivation: str = ""
    job_connection: str = ""
    closing: str = ""
    signature: str = ""
    locale: Locale = Locale.PT_BR
