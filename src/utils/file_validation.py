"""Validação segura de uploads."""

from __future__ import annotations

from src.domain.exceptions import UnsafeUploadError, UnsupportedFileTypeError

MAX_DOC_BYTES = 5 * 1024 * 1024
MAX_IMAGE_BYTES = 2 * 1024 * 1024

ALLOWED_DOC_EXT = {".pdf", ".docx"}
ALLOWED_IMAGE_EXT = {".png", ".jpg", ".jpeg"}

DOC_MIME = {
    ".pdf": {"application/pdf", "application/x-pdf"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip",
        "application/octet-stream",
    },
}
IMAGE_MIME = {
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
}


def _extension(filename: str) -> str:
    name = (filename or "").lower().strip()
    if "." not in name:
        return ""
    return "." + name.rsplit(".", 1)[-1]


def validate_document_upload(
    filename: str,
    data: bytes,
    content_type: str | None = None,
) -> str:
    """Valida upload de PDF/DOCX. Retorna a extensão normalizada."""
    ext = _extension(filename)
    if ext not in ALLOWED_DOC_EXT:
        raise UnsupportedFileTypeError("Formato não suportado. Use PDF ou DOCX.")
    if not data:
        raise UnsafeUploadError("Arquivo vazio.")
    if len(data) > MAX_DOC_BYTES:
        raise UnsafeUploadError("Arquivo excede o limite de 5 MB.")
    if content_type:
        allowed = DOC_MIME.get(ext, set())
        ct = content_type.split(";")[0].strip().lower()
        if ct and ct not in allowed and ct != "application/octet-stream":
            raise UnsafeUploadError("Tipo MIME incompatível com a extensão.")
    if ext == ".pdf" and not data.startswith(b"%PDF"):
        raise UnsafeUploadError("Arquivo PDF inválido ou corrompido.")
    if ext == ".docx" and not data.startswith(b"PK"):
        raise UnsafeUploadError("Arquivo DOCX inválido ou corrompido.")
    return ext


def validate_image_upload(
    filename: str,
    data: bytes,
    content_type: str | None = None,
) -> str:
    ext = _extension(filename)
    if ext not in ALLOWED_IMAGE_EXT:
        raise UnsupportedFileTypeError("Formato de imagem não suportado. Use PNG ou JPEG.")
    if not data:
        raise UnsafeUploadError("Imagem vazia.")
    if len(data) > MAX_IMAGE_BYTES:
        raise UnsafeUploadError("Imagem excede o limite de 2 MB.")
    if content_type:
        ct = content_type.split(";")[0].strip().lower()
        allowed = IMAGE_MIME.get(ext, set())
        if ct and ct not in allowed and ct != "application/octet-stream":
            raise UnsafeUploadError("Tipo MIME de imagem incompatível.")
    try:
        from io import BytesIO

        from PIL import Image

        with Image.open(BytesIO(data)) as img:
            img.verify()
    except Exception as exc:
        raise UnsafeUploadError("Imagem corrompida ou inválida.") from exc
    return ext
