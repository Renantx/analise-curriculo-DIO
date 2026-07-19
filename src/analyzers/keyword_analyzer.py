"""Análise de palavras-chave vs descrição de vaga."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.utils.text import normalize_for_match

STOPWORDS_PT = {
    "a",
    "o",
    "os",
    "as",
    "de",
    "da",
    "do",
    "das",
    "dos",
    "e",
    "em",
    "um",
    "uma",
    "para",
    "com",
    "por",
    "no",
    "na",
    "nos",
    "nas",
    "ao",
    "aos",
    "que",
    "se",
    "ou",
    "como",
    "mais",
    "menos",
    "sobre",
    "entre",
    "seu",
    "sua",
    "seus",
    "suas",
    "ser",
    "ter",
    "esta",
    "este",
    "isso",
    "aqui",
    "ja",
    "já",
    "nao",
    "não",
    "também",
}
STOPWORDS_EN = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "of",
    "to",
    "in",
    "on",
    "for",
    "with",
    "by",
    "at",
    "from",
    "as",
    "is",
    "are",
    "be",
    "this",
    "that",
    "it",
    "you",
    "we",
    "our",
    "your",
    "their",
    "will",
    "can",
    "have",
    "has",
    "been",
    "into",
    "about",
}


@dataclass
class KeywordAnalysis:
    job_terms: list[str] = field(default_factory=list)
    matched_exact: list[str] = field(default_factory=list)
    matched_approx: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    ratio: float = 0.0


def extract_terms(text: str, limit: int = 40) -> list[str]:
    tokens = re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9\+\#\.]{2,}", text or "")
    stop = STOPWORDS_PT | STOPWORDS_EN
    seen: set[str] = set()
    result: list[str] = []
    for tok in tokens:
        norm = normalize_for_match(tok)
        if norm in stop or len(norm) < 3:
            continue
        if norm in seen:
            continue
        seen.add(norm)
        result.append(norm)
        if len(result) >= limit:
            break
    return result


def compare_keywords(resume_text: str, job_text: str) -> KeywordAnalysis:
    if not job_text.strip():
        return KeywordAnalysis(ratio=0.5)  # neutro quando não há vaga

    job_terms = extract_terms(job_text)
    resume_norm = normalize_for_match(resume_text)
    resume_terms = set(extract_terms(resume_text, limit=200))

    exact: list[str] = []
    approx: list[str] = []
    missing: list[str] = []
    for term in job_terms:
        if term in resume_terms or re.search(rf"\b{re.escape(term)}\b", resume_norm):
            exact.append(term)
        elif any(term in r or r in term for r in resume_terms if len(term) >= 4):
            approx.append(term)
        else:
            missing.append(term)

    matched = len(exact) + 0.5 * len(approx)
    ratio = (matched / len(job_terms)) if job_terms else 0.0
    return KeywordAnalysis(
        job_terms=job_terms,
        matched_exact=exact,
        matched_approx=approx,
        missing=missing,
        ratio=min(1.0, ratio),
    )
