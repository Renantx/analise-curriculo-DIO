# Análise do Projeto de Referência

**Repositório analisado:** [Renantx/app-financas-DIO](https://github.com/Renantx/app-financas-DIO)  
**Produto de referência:** FinançaFácil (finanças pessoais por conversa)  
**Data da análise:** 2026-07-19  
**Objetivo:** extrair padrões de organização, documentação e qualidade — sem copiar domínio, código ou identidade visual.

---

## 1. Estrutura observada

```
app-financas-DIO/
├── README.md                 # Completo, com sumário, execução, limitações honestas
├── docker-compose.yml        # Infra (MySQL)
├── docs/                     # Fonte da verdade
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DATABASE.md
│   ├── SHARED_TYPES.md
│   └── VALIDATION.md
├── back/                     # API PHP Slim (Controllers → Services → Repositories)
└── front/                    # SPA React + TypeScript + Vite
```

Camadas do backend: Middleware → Controllers → Services → Repositories → PDO.  
Frontend: pages, components, contexts, api, types, utils, styles.

---

## 2. Padrões reaproveitáveis (para este projeto Python/Streamlit)

| Padrão | Como aplicar no Gerador ATS |
|--------|-----------------------------|
| `docs/` como fonte da verdade | PRD, ARCHITECTURE, DATA_MODELS, VALIDATION, etc. |
| README profissional e honesto | Instalação, testes, limitações, privacidade, placeholders de screenshots |
| Separação de responsabilidades | `domain` / `application` / `generators` / `analyzers` / `presentation` |
| Fluxo unidirecional de dependências | UI → services → domain/generators (sem ciclos) |
| Exceções de domínio + mensagens amigáveis | Sem stack trace na UI; detalhe técnico só em testes/dev |
| Dados de demonstração evidentes | Exemplos fictícios (`Marina Exemplo`, `@example.com`) |
| Registro real de validação | `docs/VALIDATION.md` com comandos e resultados executados |
| Critérios de aceite explícitos | `docs/ACCEPTANCE_CRITERIA.md` |
| Monetário com precisão | `Decimal` (não `float`) no orçamento da proposta |
| Acessibilidade | Labels, contraste, foco, `prefers-reduced-motion`, mensagens não só por cor |
| Processamento local sem APIs externas | Heurísticas ATS locais (análogo ao NLP local do referência) |
| Docker + execução local documentados | Dockerfile, compose, instruções Windows/Linux |
| CI com lint + testes | GitHub Actions (Ruff + pytest) |

---

## 3. O que NÃO será copiado

- Nome, identidade visual, emojis de marca e textos do FinançaFácil
- Domínio financeiro (transações, metas, 50-30-20, chat NLP)
- Stack PHP/Slim, React/Vite, MySQL, JWT, autenticação
- Código-fonte, seeds reais de usuários, schema de banco
- Arquitetura REST completa (este MVP é monólito Streamlit sem DB)

---

## 4. Adaptações para Streamlit

| Referência | Adaptação |
|------------|-----------|
| SPA + API + DB | App Streamlit + `session_state` + export JSON voluntário |
| Controllers HTTP | Páginas em `presentation/pages` |
| Services de negócio | `application/*_service.py` |
| Repositories | Ausentes no MVP (sem persistência automática) |
| Tipos compartilhados API | Modelos em `domain/models` + `docs/DATA_MODELS.md` |
| Vitest + PHPUnit | pytest (unit + integration) |
| ESLint | Ruff |

---

## 5. Riscos identificados

1. Escopo amplo (4 tipos de documento + ATS + i18n) — mitigar com módulos claros e testes de geração.
2. Streamlit limita layout de 3 colunas em mobile — degradar para abas/vertical.
3. Fontes PDF — usar Helvetica/Times padrão do ReportLab (licença segura).
4. Sumário DOCX — campo Word pode exigir atualização manual ao abrir.
5. ATS heurístico — comunicar claramente que não garante aprovação.
6. Versão Python — validar no ambiente real antes de declarar suporte (ver VALIDATION.md).

---

## 6. Conclusão

O projeto de referência inspira **qualidade documental**, **camadas claras**, **honestidade sobre limitações**, **dados demo seguros** e **validação registrada**. O novo produto aplica esses padrões em um micro-sistema Python/Streamlit focado em documentos ATS-friendly, sem banco e sem APIs externas.
