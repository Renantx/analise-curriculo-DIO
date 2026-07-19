"""Testes do analisador ATS e seções."""

from __future__ import annotations

from src.analyzers.ats_analyzer import analyze_text, classify_score
from src.analyzers.keyword_analyzer import compare_keywords, extract_terms
from src.analyzers.section_detector import detect_sections

SAMPLE = """
Marina Exemplo
marina.exemplo@example.com
+55 11 90000-0000
São Paulo, Brasil
https://linkedin.com/in/marina-exemplo

Resumo
Profissional de software com experiência em aplicações web e documentação técnica clara.

Competências
Python, SQL, Comunicação, Streamlit, pytest

Experiência Profissional
Engenheira de Software — Empresa Exemplo Tecnologia
2021 – Atual
Desenvolvimento de APIs e ferramentas internas.

Formação Acadêmica
Universidade Exemplo — Ciência da Computação
"""


def test_section_detection_pt():
    det = detect_sections(SAMPLE)
    assert "summary" in det.found
    assert "experience" in det.found
    assert "skills" in det.found
    assert "education" in det.found


def test_section_detection_en_synonyms():
    text = "Summary\n...\nExperience\n...\nEducation\n...\nSkills\nPython"
    det = detect_sections(text)
    assert "summary" in det.found
    assert "experience" in det.found


def test_ats_score_deterministic():
    a = analyze_text(SAMPLE)
    b = analyze_text(SAMPLE)
    assert a.score == b.score
    assert 0 <= a.score <= 100
    assert len(a.criteria) == 9
    assert sum(c.max_points for c in a.criteria) == 100


def test_ats_scanned_low_extraction():
    result = analyze_text("x", probable_scanned=True)
    extract = next(c for c in result.criteria if c.id == "extraction")
    assert extract.earned <= 5
    assert result.critical_alerts


def test_keyword_comparison():
    job = "We need Python SQL Docker communication teamwork Streamlit testing"
    kw = compare_keywords(SAMPLE, job)
    assert "python" in kw.matched_exact or "python" in [t.lower() for t in kw.matched_exact]
    assert kw.ratio > 0
    # dedupe terms
    terms = extract_terms("Python python PYTHON testing testing")
    assert terms.count("python") == 1


def test_keyword_neutral_without_job():
    result = analyze_text(SAMPLE, job_description="")
    kw = next(c for c in result.criteria if c.id == "keywords")
    assert kw.earned == 7.5


def test_classify_score():
    assert "Excelente" in classify_score(95)
    assert "Baixa" in classify_score(10)
