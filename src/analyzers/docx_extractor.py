"""Extração de texto de DOCX."""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO

from docx import Document

from src.domain.exceptions import DocumentExtractionError


@dataclass
class DocxExtractionResult:
    text: str
    header_footer_text: str = ""
    warnings: list[str] = field(default_factory=list)


def extract_docx_text(data: bytes) -> DocxExtractionResult:
    try:
        doc = Document(BytesIO(data))
    except Exception as exc:
        raise DocumentExtractionError("Não foi possível ler o DOCX.") from exc

    parts: list[str] = []
    for p in doc.paragraphs:
        if p.text.strip():
            parts.append(p.text)
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    hf_parts: list[str] = []
    warnings: list[str] = []
    for section in doc.sections:
        for hf in (section.header, section.footer):
            for p in hf.paragraphs:
                if p.text.strip():
                    hf_parts.append(p.text)
    header_footer = "\n".join(hf_parts)
    if header_footer.strip():
        warnings.append(
            "Informações encontradas em cabeçalho/rodapé — alguns ATS podem ignorá-las."
        )
    return DocxExtractionResult(
        text="\n".join(parts),
        header_footer_text=header_footer,
        warnings=warnings,
    )
