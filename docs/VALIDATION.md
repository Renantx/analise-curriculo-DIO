# Registro de Validação

Resultados reais executados neste ambiente em **2026-07-19**.

## Ambiente

| Item | Valor |
|------|-------|
| SO | Windows 11 (win32 10.0.26200) |
| Python | 3.11.0 (venv `.venv`) |
| Shell | PowerShell |
| App | Streamlit em `http://localhost:8501` |

> Há também um interpretador `py` 3.14.2 no sistema; o MVP foi **validado com Python 3.11.0**. Não declare suporte a 3.14 sem nova validação.

## 1. Instalação

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements/requirements-dev.txt
```

- **Resultado:** instalação concluída com sucesso (Streamlit 1.59.2, ReportLab 4.5.1, python-docx 1.2.0, pypdf 6.14.2, Pillow 12.3.0, pytest 9.1.1, ruff 0.15.22).

## 2. Importações

```powershell
python -c "import app; from src import __version__; print(__version__)"
```

- **Resultado:** `1.0.0` (OK). Avisos de `ScriptRunContext` ao importar `app` fora de `streamlit run` são esperados.

## 3. Lint

```powershell
ruff check .
ruff format --check .
```

- **Resultado:** `All checks passed!` / `75 files already formatted`.

## 4. Testes

```powershell
pytest
```

- **Resultado:** **40 passed** em ~1–2s.
- Cobertura: validadores, i18n, filenames, ATS/seções/keywords, JSON, uploads, geração PDF/DOCX (currículo PT/EN, mínimo, longo, cover letter, proposta, relatório), fluxos de integração e análise ATS de PDF/DOCX.

## 5. Geração de documentos (script)

Geração de PDF/DOCX/JSON para currículo, cover letter, proposta e relatório; reabertura com `pypdf` e `python-docx`; análise ATS da sessão e de PDF.

- **Resultado:** `gen_ok` — scores ATS de exemplo ≈ **95.0** (sessão) e **90.5** (PDF).

## 6. Execução da aplicação

```powershell
streamlit run app.py
```

- **Resultado:** Uvicorn/Streamlit iniciou em `http://localhost:8501` sem erro de boot.
- Health: endpoint `_stcore/health` acessível após subida.

## 7. Problemas conhecidos / limitações do ambiente

- Importar `app.py` com `python -c` dispara avisos Streamlit (sem `streamlit run`) — irrelevante para uso normal.
- Havia conflito de config `enableCORS=false` + `enableXsrfProtection=true`; corrigido removendo o override de CORS.
- Capturas de tela do README ainda são placeholders (`docs/screenshots/`).
- Sumário DOCX depende de atualização manual no Word.
- OCR não implementado (PDFs escaneados).

## Resumo

| Verificação | Resultado |
|-------------|-----------|
| pip install | OK |
| ruff check / format | OK |
| pytest | OK — 40 testes |
| Geração PDF/DOCX/JSON | OK |
| ATS heurístico | OK |
| `streamlit run app.py` | OK |
