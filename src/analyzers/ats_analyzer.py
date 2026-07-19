"""Simulador heurístico de leitura ATS."""

from __future__ import annotations

import re

from src.analyzers.keyword_analyzer import compare_keywords
from src.analyzers.section_detector import detect_sections
from src.domain.models.ats_result import AtsResult, CriterionScore


def classify_score(score: float) -> str:
    if score >= 90:
        return "Excelente legibilidade heurística"
    if score >= 75:
        return "Boa legibilidade, com ajustes recomendados"
    if score >= 60:
        return "Legibilidade intermediária"
    if score >= 40:
        return "Problemas relevantes"
    return "Baixa legibilidade ou extração comprometida"


def analyze_text(
    text: str,
    *,
    job_description: str = "",
    extraction_warnings: list[str] | None = None,
    probable_scanned: bool = False,
    header_footer_warning: bool = False,
) -> AtsResult:
    warnings = list(extraction_warnings or [])
    sections = detect_sections(text)
    criteria: list[CriterionScore] = []
    alerts: list[str] = []
    recommendations: list[str] = []

    # Contato (10)
    contact_pts = 0.0
    reasons = []
    if re.search(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        contact_pts += 4
        reasons.append("e-mail detectado (+4)")
    else:
        recommendations.append("Inclua um e-mail visível no corpo do documento.")
    if re.search(r"\+?\d[\d\s\-\(\)]{7,}\d", text):
        contact_pts += 3
        reasons.append("telefone detectado (+3)")
    else:
        recommendations.append("Inclua um telefone de contato.")
    if re.search(
        r"\b(brasil|brazil|são paulo|sao paulo|rio|lisboa|portugal|remote|remoto)\b", text, re.I
    ):
        contact_pts += 2
        reasons.append("localização sugerida (+2)")
    if re.search(r"(linkedin|github|portfolio|http)", text, re.I):
        contact_pts += 1
        reasons.append("link profissional (+1)")
    criteria.append(
        CriterionScore(
            "contact",
            "Informações de contato",
            10,
            contact_pts,
            "; ".join(reasons) or "nenhum sinal",
        )
    )

    # Resumo (10)
    summary_pts = 0.0
    if "summary" in sections.found:
        # pega bloco aproximado após o título
        idx = text.lower().find(sections.found["summary"].lower())
        snippet = text[idx : idx + 400] if idx >= 0 else ""
        length = len(snippet.strip())
        if length >= 40:
            summary_pts = 10
            rationale = "seção de resumo/objetivo com conteúdo (+10)"
        elif length >= 20:
            summary_pts = 5
            rationale = "resumo curto (+5)"
        else:
            summary_pts = 2
            rationale = "título de resumo sem corpo suficiente (+2)"
            recommendations.append("Expanda o resumo profissional (ideal ~40–600 caracteres).")
    else:
        rationale = "resumo/objetivo ausente (0)"
        recommendations.append("Adicione um resumo ou objetivo profissional.")
    criteria.append(CriterionScore("summary", "Resumo ou objetivo", 10, summary_pts, rationale))

    # Experiência (15)
    exp_pts = 0.0
    if "experience" in sections.found:
        exp_pts += 8
        if re.search(r"\b(19|20)\d{2}\b", text) or re.search(
            r"(desenvolv|engineer|analista|manager|coorden|consultor)", text, re.I
        ):
            exp_pts += 7
            exp_r = "seção de experiência + indícios de cargo/período (+15)"
        else:
            exp_pts += 3
            exp_r = "seção de experiência parcial (+11)"
            recommendations.append("Detalhe cargos, empresas e resultados mensuráveis verdadeiros.")
    else:
        exp_r = "experiência não detectada (0)"
        recommendations.append("Inclua uma seção clara de experiência profissional.")
    criteria.append(CriterionScore("experience", "Experiência profissional", 15, exp_pts, exp_r))

    # Formação (10)
    edu_pts = 0.0
    if "education" in sections.found:
        edu_pts += 6
        if re.search(
            r"(universidade|university|faculdade|bacharel|licenciatura|mba|curso)", text, re.I
        ):
            edu_pts += 4
            edu_r = "formação detectada com instituição/curso (+10)"
        else:
            edu_pts += 2
            edu_r = "formação parcial (+8)"
    else:
        edu_r = "formação ausente (0)"
        recommendations.append("Inclua formação acadêmica quando relevante.")
    criteria.append(CriterionScore("education", "Formação acadêmica", 10, edu_pts, edu_r))

    # Competências (10)
    skills_pts = 0.0
    if "skills" in sections.found:
        skills_pts += 5
        # conta tokens após skills
        skill_tokens = re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9\+\#\.]{1,}", text)
        distinct = len({t.lower() for t in skill_tokens})
        if distinct >= 20:
            skills_pts += 5
            sk_r = "competências com variedade (+10)"
        elif distinct >= 8:
            skills_pts += 2
            sk_r = "poucas competências listadas (+7)"
        else:
            sk_r = "seção de competências sem densidade (+5)"
    else:
        sk_r = "competências não detectadas (0)"
        recommendations.append("Liste competências técnicas e comportamentais em texto simples.")
    criteria.append(CriterionScore("skills", "Competências", 10, skills_pts, sk_r))

    # Estrutura (10)
    struct = 0.0
    if "contact" in sections.found or "@" in text:
        struct += 2
    if "experience" in sections.found:
        struct += 2
    if "skills" in sections.found:
        struct += 2
    if "education" in sections.found:
        struct += 2
    if "summary" in sections.found:
        struct += 2
    criteria.append(
        CriterionScore(
            "structure",
            "Estrutura de seções",
            10,
            struct,
            f"seções encontradas: {', '.join(sections.found.keys()) or 'nenhuma'}",
        )
    )

    # Extração (15)
    chars = len(text.strip())
    if probable_scanned or chars < 50:
        extract_pts = 2.0 if chars > 0 else 0.0
        ext_r = "extração comprometida / possível scan"
        alerts.append("Extração textual insuficiente — verifique se o PDF não é apenas imagem.")
    elif chars < 200:
        extract_pts = 8.0
        ext_r = f"texto curto ({chars} chars) (+8)"
    else:
        extract_pts = 15.0
        ext_r = f"texto íntegro ({chars} chars) (+15)"
    criteria.append(
        CriterionScore("extraction", "Extração textual íntegra", 15, extract_pts, ext_r)
    )

    # Keywords (15)
    kw = compare_keywords(text, job_description)
    if job_description.strip():
        kw_pts = round(kw.ratio * 15, 1)
        kw_r = (
            f"correspondência {kw.ratio:.0%} "
            f"(exatas={len(kw.matched_exact)}, aproximadas={len(kw.matched_approx)}, "
            f"ausentes={len(kw.missing)})"
        )
        if kw.missing:
            recommendations.append(
                "Considere incluir apenas competências verdadeiras ausentes na vaga — evite keyword stuffing."
            )
    else:
        kw_pts = 7.5
        kw_r = "sem descrição de vaga — pontuação neutra (+7,5)"
    criteria.append(
        CriterionScore("keywords", "Compatibilidade de palavras-chave", 15, kw_pts, kw_r)
    )

    # Legibilidade (5)
    read_pts = 0.0
    if not re.search(r"(\|.*\|.*\|)", text):
        read_pts += 2
    short_lines = sum(1 for ln in text.splitlines() if 0 < len(ln.strip()) < 3)
    if short_lines < 15:
        read_pts += 2
    if sections.found:
        read_pts += 1
    criteria.append(
        CriterionScore(
            "readability",
            "Legibilidade e consistência",
            5,
            read_pts,
            "heurísticas de layout textual",
        )
    )

    if header_footer_warning:
        alerts.append("Conteúdo em cabeçalho/rodapé pode ser ignorado por alguns ATS.")
    if sections.ambiguous:
        warnings.append("Alguns títulos de seção estão ambíguos; revisão manual recomendada.")

    score = round(sum(c.earned for c in criteria), 1)
    integrity = "boa" if extract_pts >= 15 else ("parcial" if extract_pts >= 8 else "comprometida")

    return AtsResult(
        score=score,
        classification=classify_score(score),
        criteria=criteria,
        sections_found=list(sections.found.keys()),
        sections_missing=sections.missing,
        extraction_integrity=integrity,
        keywords_matched=kw.matched_exact + [f"~{x}" for x in kw.matched_approx],
        keywords_missing=kw.missing[:30],
        critical_alerts=alerts,
        recommendations=recommendations,
        raw_text=text,
        warnings=warnings,
        probable_scanned=probable_scanned,
    )
