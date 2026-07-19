"""Buffers em memória."""

from __future__ import annotations

from io import BytesIO


def to_bytes_io(data: bytes) -> BytesIO:
    buf = BytesIO(data)
    buf.seek(0)
    return buf


def read_upload_bytes(file_obj: object) -> bytes:
    """Lê bytes de um UploadedFile ou file-like sem gravar em disco."""
    data = file_obj.read()  # type: ignore[attr-defined]
    if hasattr(file_obj, "seek"):
        try:
            file_obj.seek(0)  # type: ignore[attr-defined]
        except Exception:
            pass
    if not isinstance(data, (bytes, bytearray)):
        data = bytes(data)
    return bytes(data)
