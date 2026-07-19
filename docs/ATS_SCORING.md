# Pontuação ATS (Heurística)

> Esta pontuação é uma simulação heurística e não representa o funcionamento de todos os sistemas ATS nem garante resultados em processos seletivos.

## Distribuição (máximo 100)

| Critério | Máx. | Como pontuar |
|----------|------|--------------|
| Informações de contato | 10 | E-mail (+4), telefone (+3), localização (+2), link profissional (+1) |
| Resumo ou objetivo | 10 | Seção presente com ≥40 caracteres (+10); 20–39 (+5); <20 (+2); ausente (0) |
| Experiência profissional | 15 | Seção detectada (+8) + ≥1 cargo/empresa (+7); parcial se só um dos dois |
| Formação acadêmica | 10 | Seção detectada (+6) + instituição/curso (+4) |
| Competências | 10 | Seção detectada (+5) + ≥3 skills distintas (+5); 1–2 skills (+2) |
| Estrutura de seções | 10 | Contato+exp+skills (+6); formação (+2); resumo (+2) |
| Extração textual íntegra | 15 | Texto extraído ≥200 chars (+15); 50–199 (+8); <50 ou provável scan (0–5) |
| Compatibilidade de palavras-chave | 15 | Se houver vaga: proporção matched/total_terms * 15; sem vaga: +7,5 neutro (não penaliza) |
| Legibilidade e consistência | 5 | Sem tabelas complexas detectadas (+2); poucas linhas muito curtas (+2); seções com títulos claros (+1) |

Cada ponto concedido ou removido gera uma `rationale` rastreável em `CriterionScore`.

## Classificação

| Faixa | Rótulo |
|-------|--------|
| 90–100 | Excelente legibilidade heurística |
| 75–89 | Boa legibilidade, com ajustes recomendados |
| 60–74 | Legibilidade intermediária |
| 40–59 | Problemas relevantes |
| 0–39 | Baixa legibilidade ou extração comprometida |

## Detecção de seções

Sinônimos PT/EN (case-insensitive, sem acento): resumo/summary/objetivo/objective, experiência/experience, formação/education, competências/skills, projetos/projects, certificações/certifications, idiomas/languages, contato/contact.

## Keywords vs vaga

1. Normalizar texto, remover stopwords PT/EN.
2. Extrair termos relevantes (tokens ≥3 chars, deduplicados).
3. Match exato e aproximado (stem simples / inclusão).
4. Não recomendar keyword stuffing; orientar apenas competências verdadeiras.

## PDF escaneado

Se poucas páginas tiverem texto extraível e densidade média for baixa → alerta crítico + pontuação de extração reduzida. OCR fora do MVP.
