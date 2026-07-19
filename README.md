# Gerador de Currículos & Documentos Técnicos — ATS-Friendly

Micro-sistema em **Python + Streamlit** para criar, editar, analisar e exportar currículos ATS-friendly, cover letters, propostas comerciais e relatórios técnicos — com processamento **100% local**.

> **Aviso:** a pontuação ATS é uma **simulação heurística**. Ela **não** representa o funcionamento de todos os sistemas ATS e **não** garante aprovação em processos seletivos.

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-0F4C5C)
![Streamlit](https://img.shields.io/badge/streamlit-app-E36414)
![License MIT](https://img.shields.io/badge/license-MIT-informational)
![Tests](https://img.shields.io/badge/tests-pytest-success)
![Lint](https://img.shields.io/badge/lint-ruff-status)

---

## Proposta de valor

- Documentos em **coluna única**, pensados para legibilidade por ATS
- Exportação **PDF**, **DOCX** e **JSON** editável (backup/restauração)
- Simulador ATS com critérios **explicáveis** e comparação com descrição de vaga
- Proposta comercial inspirada em práticas **PMI** e relatório com estrutura inspirada em **ABNT**
- Interface em **PT-BR** e **EN-US**
- Sem banco de dados, sem APIs externas e sem gravação automática de dados pessoais

## Capturas de tela

> Placeholders — substitua pelos prints reais em `docs/screenshots/` quando disponíveis.

| Tela | Placeholder |
|------|-------------|
| Início | `docs/screenshots/home.png` |
| Currículo | `docs/screenshots/resume.png` |
| Simulador ATS | `docs/screenshots/ats.png` |
| Proposta | `docs/screenshots/proposal.png` |

## Funcionalidades

- Construtor de currículo com seções repetíveis (add/edit/delete/reorder)
- Cover letter com importação opcional dos dados do currículo
- Simulador ATS (sessão, PDF, DOCX + keywords da vaga)
- Proposta comercial com cronograma e orçamento (`Decimal`)
- Relatório técnico com sumário, anexos de imagem e disclaimer ABNT
- Exemplos fictícios e limpeza de sessão com confirmação

## Arquitetura

Camadas: `presentation` → `application` → (`domain` | `generators` | `analyzers`).  
Detalhes em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

```
app.py                 # entrypoint Streamlit
src/
  application/         # orquestração
  domain/              # modelos, validadores, exceções
  generators/          # PDF (ReportLab) e DOCX (python-docx)
  analyzers/           # extração e pontuação ATS
  presentation/        # páginas e componentes
  i18n/                # traduções centralizadas
  utils/               # buffers, uploads, texto
docs/                  # fonte da verdade
examples/              # JSON fictícios
tests/                 # unit + integration
```

## Tecnologias

- Python **3.11+** (validado com 3.11.0 neste ambiente — ver `docs/VALIDATION.md`)
- Streamlit, ReportLab, python-docx, pypdf, Pillow
- pytest, Ruff

## Requisitos

- Python 3.11 ou superior (recomendado 3.11/3.12)
- pip
- (Opcional) Docker / Docker Compose

## Instalação

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements/requirements.txt
```

Linux / macOS:

```bash
source .venv/bin/activate
pip install -r requirements/requirements.txt
```

Para desenvolvimento (lint + testes):

```bash
pip install -r requirements/requirements-dev.txt
```

## Execução

```bash
streamlit run app.py
```

A aplicação abre em `http://localhost:8501`.

## Testes e qualidade

```bash
pytest
ruff check .
ruff format --check .
```

## Docker

```bash
docker compose up --build
```

Acesse `http://localhost:8501`.

## Privacidade

- Dados permanecem em `st.session_state`, buffers em memória ou JSON exportado pelo usuário
- Uploads validados e processados em memória
- Nenhum envio a serviços externos no MVP
- Veja [`docs/SECURITY_AND_PRIVACY.md`](docs/SECURITY_AND_PRIVACY.md)

## Exemplos

Arquivos fictícios em `examples/` (`Marina Exemplo`, `@example.com`).  
Na interface: **Carregar exemplo PT/EN** na barra lateral.

## Limitações

- Sem OCR (PDFs escaneados terão baixa pontuação de extração)
- Sumário DOCX pode exigir atualização manual no Word
- Estruturas ABNT/PMI são **aproximações configuráveis**, não conformidade absoluta
- Sem autenticação, banco, nuvem ou IA generativa

## Melhorias futuras

- OCR opcional, mais templates ATS, PWA, CI com cobertura publicada
- Extensões de internacionalização e temas institucionais

## Documentação

- [`docs/PRD.md`](docs/PRD.md)
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/ATS_SCORING.md`](docs/ATS_SCORING.md)
- [`docs/ACCEPTANCE_CRITERIA.md`](docs/ACCEPTANCE_CRITERIA.md)
- [`docs/VALIDATION.md`](docs/VALIDATION.md)
- [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md)

## Licença

MIT — veja [`LICENSE`](LICENSE).
