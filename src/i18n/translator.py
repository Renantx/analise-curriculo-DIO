"""Tradutor centralizado com fallback seguro."""

from __future__ import annotations

import logging

from src.i18n import en_US, pt_BR

_logger = logging.getLogger(__name__)

_CATALOGS = {
    "pt_BR": pt_BR.STRINGS,
    "en_US": en_US.STRINGS,
}


def translate(key: str, locale: str = "pt_BR", **kwargs: object) -> str:
    """Retorna tradução; fallback para pt_BR e depois a própria chave."""
    catalog = _CATALOGS.get(locale) or _CATALOGS["pt_BR"]
    text = catalog.get(key)
    if text is None:
        text = _CATALOGS["pt_BR"].get(key)
    if text is None:
        _logger.debug("Missing translation key=%s locale=%s", key, locale)
        text = key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text


def t(key: str, locale: str = "pt_BR", **kwargs: object) -> str:
    return translate(key, locale=locale, **kwargs)
