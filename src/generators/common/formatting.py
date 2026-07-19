"""Formatação compartilhada."""

from __future__ import annotations

import html
from decimal import Decimal


def pdf_escape(text: str) -> str:
    return html.escape(text or "").replace("\n", "<br/>")


def format_money(value: Decimal, currency: str, locale: str) -> str:
    q = value.quantize(Decimal("0.01"))
    if currency == "BRL" or locale.startswith("pt"):
        formatted = f"{q:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        symbol = "R$" if currency == "BRL" else "US$"
        return f"{symbol} {formatted}"
    symbol = "$" if currency == "USD" else currency
    return f"{symbol} {q:,.2f}"
