"""Sanitização HTML para preview."""

from __future__ import annotations

import html


def escape_html(text: str) -> str:
    return html.escape(text or "", quote=True)


def nl2br_escaped(text: str) -> str:
    return escape_html(text).replace("\n", "<br />")
