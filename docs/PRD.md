# Product Requirements Document (PRD)

**Produto:** Gerador de Currículos & Documentos Técnicos — ATS-Friendly  
**Versão:** 1.0 (MVP)  
**Data:** 2026-07-19  
**Status:** Fonte da verdade para o MVP

---

## 1. Problema

Candidatos e profissionais técnicos precisam gerar currículos legíveis por ATS, cartas de apresentação, propostas comerciais e relatórios estruturados. Ferramentas genéricas frequentemente produzem PDFs com layout complexo (colunas, gráficos, texto em imagens) que prejudicam a extração por ATS. Além disso, há poucos instrumentos locais, transparentes e sem envio de dados pessoais a serviços externos.

## 2. Público

- Profissionais em transição ou busca de emprego
- Freelancers e consultores que elaboram propostas
- Estudantes e técnicos que redigem relatórios estruturados
- Mentores e educadores que orientam sobre boas práticas de currículo

## 3. Objetivos

1. Permitir criação e edição de currículos ATS-friendly (coluna única) em PT-BR e EN-US.
2. Exportar PDF, DOCX e JSON editável.
3. Oferecer cover letter, proposta comercial (inspirada em PMI/ABNT) e relatório técnico (estrutura ABNT-inspirada).
4. Simular leitura ATS com pontuação heurística explicável.
5. Manter dados pessoais apenas em sessão/memória ou exportação voluntária.

## 4. Não objetivos (MVP)

- Autenticação, banco de dados, nuvem, e-mail
- OCR, IA generativa, integração LinkedIn, scraping de vagas
- Garantia de aprovação em ATS ou conformidade total ABNT
- Editor WYSIWYG tipo Word
- Assinatura eletrônica juridicamente válida

## 5. Personas

### P1 — Ana, candidata a vagas de tecnologia
Quer um currículo limpo, exportável e uma ideia de legibilidade ATS antes de enviar.

### P2 — Bruno, consultor freelancer
Precisa de propostas com escopo, cronograma e orçamento precisos.

### P3 — Carla, estudante de pós-graduação
Precisa de relatório técnico com elementos pré/textuais/pós-textuais inspirados em práticas ABNT.

## 6. Histórias de usuário

1. Como candidata, quero montar meu currículo em português e exportar PDF/DOCX/JSON.
2. Como candidata, quero uma versão em inglês do mesmo fluxo.
3. Como candidata, quero adicionar, editar, excluir e reordenar experiências e competências.
4. Como candidata, quero ver um preview coerente com o documento final.
5. Como candidata, quero analisar meu currículo no simulador ATS e entender a pontuação.
6. Como candidata, quero comparar meu currículo com a descrição de uma vaga.
7. Como candidata, quero enviar um PDF/DOCX externo para análise heurística.
8. Como profissional, quero criar uma cover letter reutilizando dados do currículo.
9. Como consultor, quero criar proposta com cronograma e orçamento em Decimal.
10. Como estudante, quero gerar relatório técnico com sumário e anexos de imagem.
11. Como usuária, quero carregar exemplos fictícios e limpar a sessão com confirmação.
12. Como usuária, quero usar a interface em PT-BR ou EN-US.

## 7. Requisitos funcionais

| ID | Requisito |
|----|-----------|
| RF01 | Navegação: Início, Currículo, Cover Letter, Simulador ATS, Proposta, Relatório, Privacidade |
| RF02 | Formulários de currículo com seções principais e adicionais |
| RF03 | Preview em tempo real sanitizado |
| RF04 | Exportação PDF (ReportLab), DOCX (python-docx), JSON versionado |
| RF05 | Cover letter com importação opcional do currículo |
| RF06 | Simulador ATS (sessão, PDF, DOCX, comparação com vaga) |
| RF07 | Proposta comercial com cronograma e orçamento |
| RF08 | Relatório técnico com estrutura pré/textual/pós e anexos |
| RF09 | i18n PT-BR / EN-US centralizado |
| RF10 | Upload validado (tipo, tamanho, conteúdo) |
| RF11 | Dados de exemplo e limpeza de sessão |

## 8. Requisitos não funcionais

| ID | Requisito |
|----|-----------|
| RNF01 | Sem APIs externas e sem banco no MVP |
| RNF02 | Processamento em memória (`BytesIO`, `session_state`) |
| RNF03 | Type hints, Ruff, pytest |
| RNF04 | Mensagens de erro amigáveis (sem stack trace na UI) |
| RNF05 | Acessibilidade básica (labels, contraste, hierarquia) |
| RNF06 | Python mínimo validado no ambiente (ver VALIDATION.md) |
| RNF07 | Docker opcional + execução local documentada |

## 9. Regras de negócio

1. Modelos ATS padrão em coluna única, sem gráficos de habilidade.
2. Validações: erros bloqueantes, avisos e recomendações (recomendações não bloqueiam edição).
3. Pontuação ATS determinística e documentada em `ATS_SCORING.md`.
4. Orçamento usa `Decimal`.
5. JSON com `schema_version`; importação segura (sem pickle/eval).
6. Nomes de arquivo sanitizados (`curriculo-nome-sobrenome-pt.pdf`).
7. Sempre exibir aviso de que ATS é heurístico.
8. Proposta/relatório: “estrutura inspirada em práticas PMI/ABNT”, sem conformidade absoluta.

## 10. Critérios de aceite

Ver `docs/ACCEPTANCE_CRITERIA.md` (lista canônica do MVP).

## 11. Limitações

- Sem OCR (PDFs escaneados terão baixa pontuação de extração).
- Sumário DOCX pode exigir atualização no Word.
- Preview HTML aproxima, mas não replica pixel a pixel o PDF.
- Heurísticas ATS não representam todos os ATS comerciais.

## 12. Riscos

| Risco | Mitigação |
|-------|-----------|
| Escopo amplo | Arquitetura modular + testes de geração |
| Falsa expectativa ATS | Avisos persistentes na UI e docs |
| Dados pessoais em logs | Política em SECURITY_AND_PRIVACY.md |
| Fontes proprietárias | Fontes padrão ReportLab |
