"""Testes de import/export JSON e uploads."""

from __future__ import annotations

import pytest
from src.application.demo_data import demo_resume
from src.application.import_export_service import (
    export_envelope,
    parse_envelope,
    resume_from_dict,
)
from src.domain.enums import DocumentType, Locale
from src.domain.exceptions import ImportDataError, UnsafeUploadError, UnsupportedFileTypeError
from src.utils.file_validation import validate_document_upload, validate_image_upload


def test_json_roundtrip_resume():
    resume = demo_resume(Locale.PT_BR)
    raw = export_envelope(DocumentType.RESUME, "pt_BR", resume)
    env = parse_envelope(raw)
    assert env["schema_version"] == "1.0"
    assert env["document_type"] == "resume"
    restored = resume_from_dict(env["data"])
    assert restored.contact.full_name == resume.contact.full_name
    assert restored.skills[0].name == resume.skills[0].name


def test_json_unknown_version():
    with pytest.raises(ImportDataError):
        parse_envelope(b'{"schema_version":"9.9","document_type":"resume","data":{}}')


def test_json_invalid():
    with pytest.raises(ImportDataError):
        parse_envelope(b"not-json")


def test_upload_rejects_bad_ext():
    with pytest.raises(UnsupportedFileTypeError):
        validate_document_upload("virus.exe", b"MZ")


def test_upload_rejects_empty():
    with pytest.raises(UnsafeUploadError):
        validate_document_upload("a.pdf", b"")


def test_upload_pdf_header():
    with pytest.raises(UnsafeUploadError):
        validate_document_upload("a.pdf", b"notpdf")
    validate_document_upload("a.pdf", b"%PDF-1.4 minimal")


def test_image_invalid():
    with pytest.raises(UnsafeUploadError):
        validate_image_upload("x.png", b"not-an-image")
