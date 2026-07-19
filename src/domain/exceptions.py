"""Exceções de domínio — sem dados pessoais nas mensagens."""


class DomainError(Exception):
    """Erro base de domínio."""


class DocumentGenerationError(DomainError):
    """Falha ao gerar PDF/DOCX."""


class InvalidDocumentDataError(DomainError):
    """Dados do documento inválidos para geração."""


class DocumentExtractionError(DomainError):
    """Falha ao extrair texto de PDF/DOCX."""


class UnsupportedFileTypeError(DomainError):
    """Tipo de arquivo não suportado."""


class UnsafeUploadError(DomainError):
    """Upload rejeitado por segurança ou validação."""


class ImportDataError(DomainError):
    """Falha ao importar JSON."""
