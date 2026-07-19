"""Utilitários de texto."""

from __future__ import annotations

import re
import unicodedata


def normalize_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in normalized if not unicodedata.combining(c))


def normalize_for_match(text: str) -> str:
    return strip_accents(normalize_spaces(text)).lower()


def sanitize_filename_part(text: str) -> str:
    cleaned = normalize_for_match(text)
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned).strip("-")
    return cleaned or "documento"


def build_export_filename(
    doc_kind: str,
    name: str,
    locale: str,
    extension: str,
) -> str:
    """Gera nome sanitizado, ex.: curriculo-marina-exemplo-pt.pdf."""
    loc = "pt" if locale.startswith("pt") else "en"
    kind_map = {
        "resume": "curriculo" if loc == "pt" else "resume",
        "cover_letter": "carta" if loc == "pt" else "cover-letter",
        "proposal": "proposta" if loc == "pt" else "proposal",
        "technical_report": "relatorio" if loc == "pt" else "report",
    }
    prefix = kind_map.get(doc_kind, doc_kind)
    return f"{prefix}-{sanitize_filename_part(name)}-{loc}.{extension.lstrip('.')}"
