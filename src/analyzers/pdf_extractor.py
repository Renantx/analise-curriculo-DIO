"""Extração de texto de PDF com pypdf."""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO

from pypdf import PdfReader

from src.domain.exceptions import DocumentExtractionError


@dataclass
class PdfExtractionResult:
    text: str
    pages: list[str] = field(default_factory=list)
    empty_pages: list[int] = field(default_factory=list)
    probable_scanned: bool = False
    warnings: list[str] = field(default_factory=list)


def extract_pdf_text(data: bytes) -> PdfExtractionResult:
    try:
        reader = PdfReader(BytesIO(data))
    except Exception as exc:
        raise DocumentExtractionError("Não foi possível ler o PDF.") from exc

    pages: list[str] = []
    empty: list[int] = []
    warnings: list[str] = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
            warnings.append(f"Falha ao extrair texto da página {i}.")
        pages.append(text)
        if not text.strip():
            empty.append(i)

    full = "\n".join(pages)
    total_chars = len(full.strip())
    page_count = max(len(pages), 1)
    avg = total_chars / page_count
    probable_scanned = bool(empty) and avg < 40
    if probable_scanned:
        warnings.append(
            "PDF com pouca densidade textual — possível documento escaneado. OCR fora do MVP."
        )
    if empty:
        warnings.append(f"Páginas sem texto extraível: {', '.join(map(str, empty))}.")
    return PdfExtractionResult(
        text=full,
        pages=pages,
        empty_pages=empty,
        probable_scanned=probable_scanned,
        warnings=warnings,
    )
