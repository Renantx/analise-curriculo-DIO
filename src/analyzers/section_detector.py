"""Detecção de seções em texto de currículo."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.utils.text import normalize_for_match

SECTION_SYNONYMS: dict[str, list[str]] = {
    "contact": ["contato", "contact", "dados pessoais", "personal information"],
    "summary": ["resumo", "summary", "objetivo", "objective", "perfil", "profile"],
    "experience": [
        "experiencia profissional",
        "experiência profissional",
        "experiencia",
        "experience",
        "work experience",
        "professional experience",
        "historico profissional",
    ],
    "education": [
        "formacao academica",
        "formação acadêmica",
        "formacao",
        "education",
        "academic background",
        "escolaridade",
    ],
    "skills": [
        "competencias",
        "competências",
        "skills",
        "habilidades",
        "tecnologias",
        "technical skills",
    ],
    "projects": ["projetos", "projects"],
    "certifications": ["certificacoes", "certificações", "certifications", "certificates"],
    "languages": ["idiomas", "languages"],
}


@dataclass
class SectionDetection:
    found: dict[str, str] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    ambiguous: list[str] = field(default_factory=list)


def detect_sections(text: str) -> SectionDetection:
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    found: dict[str, str] = {}
    ambiguous: list[str] = []
    for line in lines:
        norm = normalize_for_match(line)
        # títulos curtos têm mais chance de ser cabeçalhos
        if len(norm) > 60:
            continue
        matches = []
        for section, synonyms in SECTION_SYNONYMS.items():
            for syn in synonyms:
                syn_n = normalize_for_match(syn)
                if norm == syn_n or norm.startswith(syn_n + " ") or norm.endswith(syn_n):
                    matches.append(section)
                    break
        matches = list(dict.fromkeys(matches))
        if len(matches) == 1:
            found.setdefault(matches[0], line)
        elif len(matches) > 1:
            ambiguous.append(line)
            found.setdefault(matches[0], line)

    # Heurística de contato: e-mail no texto
    if "contact" not in found and "@" in text:
        found["contact"] = "inferred:email"

    expected = ["summary", "experience", "education", "skills", "contact"]
    missing = [s for s in expected if s not in found]
    return SectionDetection(found=found, missing=missing, ambiguous=ambiguous)
