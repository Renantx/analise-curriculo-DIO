"""Datas e formatação."""

from __future__ import annotations

from datetime import date, datetime


def parse_date(value: str | date | None) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%Y", "%Y-%m", "%Y"):
        try:
            parsed = datetime.strptime(text, fmt).date()
            return parsed
        except ValueError:
            continue
    return None


def format_date(value: date | None, locale: str = "pt_BR") -> str:
    if value is None:
        return ""
    if locale.startswith("pt"):
        return value.strftime("%d/%m/%Y")
    return value.strftime("%Y-%m-%d")


def format_month_year(value: date | None, locale: str = "pt_BR", current: bool = False) -> str:
    if current and value is None:
        return "Atual" if locale.startswith("pt") else "Present"
    if value is None:
        return ""
    if current:
        start = value.strftime("%m/%Y")
        label = "Atual" if locale.startswith("pt") else "Present"
        return f"{start} – {label}"
    return value.strftime("%m/%Y")
