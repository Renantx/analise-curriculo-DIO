"""Campos repetíveis simples (add/remove/reorder)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import streamlit as st


def reorder_list(items: list[Any], index: int, direction: str) -> list[Any]:
    if direction == "up" and index > 0:
        items[index - 1], items[index] = items[index], items[index - 1]
    elif direction == "down" and index < len(items) - 1:
        items[index + 1], items[index] = items[index], items[index + 1]
    return items


def render_list_controls(
    key_prefix: str,
    index: int,
    total: int,
    on_delete: Callable[[], None],
    on_move: Callable[[str], None],
) -> None:
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        if st.button("Mover para cima", key=f"{key_prefix}_up_{index}", disabled=index == 0):
            on_move("up")
    with c2:
        if st.button(
            "Mover para baixo", key=f"{key_prefix}_down_{index}", disabled=index >= total - 1
        ):
            on_move("down")
    with c3:
        if st.button("Excluir", key=f"{key_prefix}_del_{index}"):
            on_delete()
