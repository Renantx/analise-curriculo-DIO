"""Ações de download."""

from __future__ import annotations

import streamlit as st

from src.i18n import t


def render_download_buttons(exports: dict[str, tuple[str, bytes, str]], locale: str) -> None:
    cols = st.columns(3)
    labels = {
        "pdf": t("action.export_pdf", locale),
        "docx": t("action.export_docx", locale),
        "json": t("action.export_json", locale),
    }
    for col, key in zip(cols, ("pdf", "docx", "json"), strict=True):
        if key not in exports:
            continue
        filename, data, mime = exports[key]
        with col:
            st.download_button(
                label=labels[key],
                data=data,
                file_name=filename,
                mime=mime,
                use_container_width=True,
                key=f"dl_{key}_{filename}",
            )
