# Arquitetura

**Produto:** Gerador de Currículos & Documentos Técnicos — ATS-Friendly  
**Versão:** 1.0

---

## 1. Visão geral

Aplicação monólito em **Python + Streamlit**, sem banco de dados e sem APIs externas.  
Dados residem em `st.session_state`, buffers em memória e JSON exportado voluntariamente.

```mermaid
flowchart LR
  UI[presentation/pages] --> SVC[application/services]
  SVC --> DOM[domain/models + validators]
  SVC --> GEN[generators/pdf|docx]
  SVC --> AN[analyzers/ats]
  SVC --> I18N[i18n]
  UI --> I18N
  GEN --> BUF[BytesIO buffers]
  AN --> BUF
```

## 2. Módulos

| Pacote | Responsabilidade |
|--------|------------------|
| `presentation` | UI Streamlit (páginas, componentes, tema) |
| `application` | Orquestração: normalizar → validar → gerar/analisar |
| `domain` | Modelos, enums, validators, exceptions |
| `generators` | PDF (ReportLab) e DOCX (python-docx) |
| `analyzers` | Extração, seções, keywords, pontuação ATS |
| `i18n` | Traduções centralizadas PT-BR / EN-US |
| `utils` | Buffers, validação de arquivo, sanitização, datas |

`app.py` é apenas entrypoint: configura página, tema, sidebar e roteamento.

## 3. Ciclo de geração

1. Leitura do `session_state` / formulário  
2. Normalização (espaços, datas, URLs)  
3. Validação (erros / avisos / recomendações)  
4. Construção do modelo de domínio  
5. Geração PDF/DOCX/JSON em `BytesIO`  
6. Download via Streamlit

## 4. Ciclo de análise ATS

1. Fonte: currículo da sessão **ou** upload PDF/DOCX  
2. Validação de upload (extensão, MIME, tamanho, vazio)  
3. Extração textual (`pypdf` / `python-docx`)  
4. Detecção de seções (sinônimos PT/EN)  
5. Scoring determinístico (`docs/ATS_SCORING.md`)  
6. Opcional: comparação com descrição de vaga  
7. Exibição de score, critérios, alertas e recomendações

## 5. Estado (session_state)

Chaves principais:

- `locale` — `pt_BR` | `en_US`
- `resume` — dict/modelo serializável
- `cover_letter`, `proposal`, `technical_report`
- `demo_loaded` — flag visual de dados de exemplo
- `ats_last_result` — último resultado (sem persistir em disco)

## 6. Segurança

Ver `docs/SECURITY_AND_PRIVACY.md`. Resumo: sem envio externo, uploads validados, sem stack traces na UI, sem logs com PII.

## 7. Decisões e trade-offs

| Decisão | Escolha | Motivo |
|---------|---------|--------|
| Sem DB | session + JSON | Privacidade e simplicidade do MVP |
| Streamlit multipage via sidebar | Um `app.py` + páginas em módulo | Controle de tema e i18n centralizados |
| Fontes PDF | Helvetica/Times (ReportLab) | Licença segura, sem embutir arquivos |
| Orçamento | `Decimal` | Precisão monetária |
| ATS | Heurísticas locais | Transparência, sem custo de API |
| Python | `>=3.11` (validado 3.11.0) | Ambiente real; não declarar 3.14 sem validação |

## 8. Ajustes em relação à árvore sugerida

A estrutura segue a proposta do prompt. Pequenos ajustes:

- Página adicional `privacy_help.py` para Privacidade e Ajuda.
- `session.py` em `presentation` para inicialização do estado.
- Exemplos JSON em `examples/`.

Nenhuma dependência circular: `presentation` → `application` → (`domain` | `generators` | `analyzers`).
