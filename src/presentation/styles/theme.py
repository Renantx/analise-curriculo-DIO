"""Tema visual próprio — profissional, limpo, sem copiar o projeto de referência."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
:root {
  --ink: #1A1A1A;
  --muted: #4A5560;
  --accent: #0F4C5C;
  --accent-2: #E36414;
  --surface: #F7F5F2;
  --panel: #FFFFFF;
  --line: #D9D3C9;
  --focus: #0F4C5C;
}
html, body, [class*="css"] {
  font-family: "Source Sans 3", "Segoe UI", "Helvetica Neue", sans-serif;
  color: var(--ink);
}
.block-container {
  padding-top: 1.2rem;
  max-width: 1200px;
}
h1, h2, h3 {
  font-family: "Libre Baskerville", "Georgia", serif;
  letter-spacing: -0.01em;
}
.app-hero {
  background:
    linear-gradient(135deg, rgba(15,76,92,0.08), rgba(227,100,20,0.06)),
    radial-gradient(circle at top right, rgba(15,76,92,0.12), transparent 45%);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 1.4rem 1.6rem;
  margin-bottom: 1rem;
}
.app-hero .brand {
  font-family: "Libre Baskerville", Georgia, serif;
  font-size: 1.8rem;
  color: var(--accent);
  margin: 0 0 0.35rem 0;
}
.app-kicker {
  color: var(--muted);
  font-size: 0.95rem;
}
.preview-panel {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 1rem 1.1rem;
  min-height: 280px;
}
.score-badge {
  display: inline-block;
  border: 1px solid var(--line);
  background: #fff;
  padding: 0.35rem 0.7rem;
  border-radius: 6px;
  font-weight: 600;
}
.demo-banner {
  background: #FFF4E8;
  border-left: 4px solid var(--accent-2);
  padding: 0.6rem 0.8rem;
  margin-bottom: 0.8rem;
}
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible {
  outline: 2px solid var(--focus) !important;
  outline-offset: 2px !important;
}
</style>
"""


def inject_theme() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
