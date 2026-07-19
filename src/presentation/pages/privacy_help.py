"""Privacidade e ajuda."""

from __future__ import annotations

import streamlit as st

from src.i18n import t
from src.presentation.session import get_locale


def render() -> None:
    locale = get_locale()
    st.header(t("nav.privacy", locale))
    st.write(t("home.privacy", locale))
    st.info(t("ats.disclaimer", locale))
    st.markdown(
        """
        ## Privacidade
        - Não há cadastro, login ou banco de dados neste MVP.
        - Os dados ficam em `session_state` enquanto a aba estiver ativa.
        - Exportações JSON/PDF/DOCX são voluntárias e baixadas no seu dispositivo.
        - Uploads são processados em memória e validados (tipo, tamanho, conteúdo).
        - Nenhum dado é enviado a APIs externas.

        ## Ajuda rápida
        1. Carregue um exemplo fictício pela barra lateral.
        2. Edite o currículo e exporte PDF/DOCX/JSON.
        3. Use o Simulador ATS para auditoria heurística.
        4. Proposta e Relatório seguem estruturas inspiradas em PMI/ABNT — sem conformidade absoluta.

        ## Limitações
        - Sem OCR para PDFs escaneados.
        - Sumário DOCX pode exigir atualização manual no Word.
        - A pontuação ATS não garante aprovação em processos seletivos.
        """
    )
