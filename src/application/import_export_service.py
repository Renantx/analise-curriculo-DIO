"""Serialização JSON versionada e importação segura."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any

from src.domain.enums import (
    Currency,
    Density,
    DocumentType,
    EducationStatus,
    Locale,
    PaperSize,
    ScheduleStatus,
    SkillCategory,
)
from src.domain.exceptions import ImportDataError
from src.domain.models.cover_letter import CoverLetter
from src.domain.models.proposal import BudgetLine, Proposal, ProposalMeta, ScheduleItem
from src.domain.models.resume import (
    Award,
    Certification,
    ContactInfo,
    CourseItem,
    Education,
    LanguageItem,
    ProfessionalExperience,
    Project,
    Publication,
    Resume,
    ResumeSettings,
    Skill,
    VolunteerWork,
)
from src.domain.models.technical_report import AnnexImage, ReportSettings, TechnicalReport
from src.utils.dates import parse_date

SCHEMA_VERSION = "1.0"
MAX_JSON_BYTES = 2 * 1024 * 1024


def _json_default(obj: Any) -> Any:
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return str(obj)
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, bytes):
        return None  # não serializa binários no JSON de backup
    if is_dataclass(obj):
        return asdict(obj)
    raise TypeError(f"Tipo não serializável: {type(obj)}")


def export_envelope(document_type: DocumentType, locale: str, data: Any) -> bytes:
    payload = {
        "schema_version": SCHEMA_VERSION,
        "document_type": document_type.value,
        "locale": locale,
        "data": asdict(data) if is_dataclass(data) else data,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default).encode("utf-8")


def parse_envelope(raw: bytes | str) -> dict[str, Any]:
    if isinstance(raw, bytes):
        if len(raw) > MAX_JSON_BYTES:
            raise ImportDataError("JSON excede o tamanho máximo permitido.")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ImportDataError("JSON deve estar em UTF-8.") from exc
    else:
        text = raw
        if len(text.encode("utf-8")) > MAX_JSON_BYTES:
            raise ImportDataError("JSON excede o tamanho máximo permitido.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ImportDataError("JSON inválido.") from exc
    if not isinstance(data, dict):
        raise ImportDataError("Envelope JSON inválido.")
    version = data.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ImportDataError(f"Versão de schema não suportada: {version!r}.")
    if "document_type" not in data or "data" not in data:
        raise ImportDataError("Envelope incompleto (document_type/data).")
    return data


def resume_from_dict(data: dict[str, Any]) -> Resume:
    c = data.get("contact") or {}
    settings_raw = data.get("settings") or {}
    skills = []
    for s in data.get("skills") or []:
        if not isinstance(s, dict):
            continue
        cat = s.get("category", "technical")
        try:
            category = SkillCategory(cat)
        except ValueError:
            category = SkillCategory.TECHNICAL
        skills.append(
            Skill(name=s.get("name", ""), category=category, keywords=list(s.get("keywords") or []))
        )

    experiences = []
    for e in data.get("experiences") or []:
        if not isinstance(e, dict):
            continue
        experiences.append(
            ProfessionalExperience(
                company=e.get("company", ""),
                role=e.get("role", ""),
                location=e.get("location", ""),
                start_date=parse_date(e.get("start_date")),
                end_date=parse_date(e.get("end_date")),
                is_current=bool(e.get("is_current")),
                summary=e.get("summary", ""),
                achievements=list(e.get("achievements") or []),
            )
        )

    education = []
    for e in data.get("education") or []:
        if not isinstance(e, dict):
            continue
        try:
            status = EducationStatus(e.get("status", "completed"))
        except ValueError:
            status = EducationStatus.COMPLETED
        education.append(
            Education(
                institution=e.get("institution", ""),
                course=e.get("course", ""),
                degree=e.get("degree", ""),
                start_date=parse_date(e.get("start_date")),
                end_date=parse_date(e.get("end_date")),
                status=status,
                description=e.get("description", ""),
            )
        )

    def _list_map(key: str, cls: type, fields: tuple[str, ...]):
        items = []
        for raw in data.get(key) or []:
            if not isinstance(raw, dict):
                continue
            kwargs = {f: raw.get(f, "") for f in fields}
            if "technologies" in fields:
                kwargs["technologies"] = list(raw.get("technologies") or [])
            if "date" in fields:
                kwargs["date"] = parse_date(raw.get("date"))
            items.append(cls(**kwargs))
        return items

    settings = ResumeSettings(
        locale=_enum(Locale, settings_raw.get("locale"), Locale.PT_BR),
        density=_enum(Density, settings_raw.get("density"), Density.NORMAL),
        font_size=int(settings_raw.get("font_size") or 11),
        paper=_enum(PaperSize, settings_raw.get("paper"), PaperSize.A4),
        margin_cm=float(settings_raw.get("margin_cm") or 1.5),
        show_section_titles=bool(settings_raw.get("show_section_titles", True)),
        section_order=list(settings_raw.get("section_order") or ResumeSettings().section_order),
        hidden_sections=list(settings_raw.get("hidden_sections") or []),
    )

    return Resume(
        contact=ContactInfo(
            full_name=c.get("full_name", ""),
            professional_title=c.get("professional_title", ""),
            email=c.get("email", ""),
            phone=c.get("phone", ""),
            city=c.get("city", ""),
            state=c.get("state", ""),
            country=c.get("country", ""),
            linkedin=c.get("linkedin", ""),
            github=c.get("github", ""),
            portfolio=c.get("portfolio", ""),
            website=c.get("website", ""),
        ),
        summary=data.get("summary", ""),
        skills=skills,
        experiences=experiences,
        education=education,
        projects=_list_map("projects", Project, ("name", "description", "technologies", "url")),
        certifications=_list_map(
            "certifications", Certification, ("name", "issuer", "date", "url")
        ),
        courses=_list_map("courses", CourseItem, ("name", "provider", "year")),
        languages=_list_map("languages", LanguageItem, ("name", "level")),
        publications=_list_map("publications", Publication, ("title", "venue", "year", "url")),
        volunteer=_list_map("volunteer", VolunteerWork, ("organization", "role", "description")),
        awards=_list_map("awards", Award, ("title", "issuer", "year")),
        additional_info=data.get("additional_info", ""),
        settings=settings,
    )


def cover_letter_from_dict(data: dict[str, Any]) -> CoverLetter:
    return CoverLetter(
        sender_name=data.get("sender_name", ""),
        sender_email=data.get("sender_email", ""),
        sender_phone=data.get("sender_phone", ""),
        sender_city=data.get("sender_city", ""),
        recipient_name=data.get("recipient_name", ""),
        company=data.get("company", ""),
        role=data.get("role", ""),
        city=data.get("city", ""),
        letter_date=parse_date(data.get("letter_date")),
        salutation=data.get("salutation", ""),
        opening=data.get("opening", ""),
        experience=data.get("experience", ""),
        motivation=data.get("motivation", ""),
        job_connection=data.get("job_connection", ""),
        closing=data.get("closing", ""),
        signature=data.get("signature", ""),
        locale=_enum(Locale, data.get("locale"), Locale.PT_BR),
    )


def proposal_from_dict(data: dict[str, Any]) -> Proposal:
    meta_raw = data.get("meta") or {}
    schedule = []
    for s in data.get("schedule") or []:
        if not isinstance(s, dict):
            continue
        schedule.append(
            ScheduleItem(
                name=s.get("name", ""),
                description=s.get("description", ""),
                responsible=s.get("responsible", ""),
                start_date=parse_date(s.get("start_date")),
                end_date=parse_date(s.get("end_date")),
                duration=s.get("duration", ""),
                dependencies=s.get("dependencies", ""),
                status=_enum(ScheduleStatus, s.get("status"), ScheduleStatus.PLANNED),
            )
        )
    budget = []
    for b in data.get("budget_lines") or []:
        if not isinstance(b, dict):
            continue
        budget.append(
            BudgetLine(
                item=b.get("item", ""),
                description=b.get("description", ""),
                quantity=Decimal(str(b.get("quantity", "1"))),
                unit_price=Decimal(str(b.get("unit_price", "0"))),
            )
        )
    return Proposal(
        meta=ProposalMeta(
            author=meta_raw.get("author", ""),
            client=meta_raw.get("client", ""),
            institution=meta_raw.get("institution", ""),
            title=meta_raw.get("title", ""),
            subtitle=meta_raw.get("subtitle", ""),
            city=meta_raw.get("city", ""),
            year=meta_raw.get("year", ""),
            version=meta_raw.get("version", "1.0"),
            responsible=meta_raw.get("responsible", ""),
            contact=meta_raw.get("contact", ""),
        ),
        presentation=data.get("presentation", ""),
        context=data.get("context", ""),
        problem=data.get("problem", ""),
        objectives=data.get("objectives", ""),
        scope=data.get("scope", ""),
        out_of_scope=data.get("out_of_scope", ""),
        deliverables=data.get("deliverables", ""),
        approach=data.get("approach", ""),
        methodology=data.get("methodology", ""),
        assumptions=data.get("assumptions", ""),
        constraints=data.get("constraints", ""),
        responsibilities=data.get("responsibilities", ""),
        schedule=schedule,
        budget_lines=budget,
        currency=_enum(Currency, data.get("currency"), Currency.BRL),
        tax_percent=Decimal(str(data.get("tax_percent", "0"))),
        discount=Decimal(str(data.get("discount", "0"))),
        payment_terms=data.get("payment_terms", ""),
        risks=data.get("risks", ""),
        acceptance_criteria=data.get("acceptance_criteria", ""),
        validity=data.get("validity", ""),
        terms=data.get("terms", ""),
        signatures=data.get("signatures", ""),
        locale=_enum(Locale, data.get("locale"), Locale.PT_BR),
    )


def report_from_dict(data: dict[str, Any]) -> TechnicalReport:
    settings_raw = data.get("settings") or {}
    annexes = []
    for a in data.get("annexes") or []:
        if not isinstance(a, dict):
            continue
        annexes.append(
            AnnexImage(
                filename=a.get("filename", ""),
                caption=a.get("caption", ""),
                source=a.get("source", ""),
                alt_text=a.get("alt_text", ""),
                content_type=a.get("content_type", "image/png"),
                data=None,
            )
        )
    return TechnicalReport(
        author=data.get("author", ""),
        institution=data.get("institution", ""),
        title=data.get("title", ""),
        subtitle=data.get("subtitle", ""),
        city=data.get("city", ""),
        year=data.get("year", ""),
        advisor=data.get("advisor", ""),
        abstract_pt=data.get("abstract_pt", ""),
        keywords_pt=list(data.get("keywords_pt") or []),
        abstract_en=data.get("abstract_en", ""),
        keywords_en=list(data.get("keywords_en") or []),
        introduction=data.get("introduction", ""),
        objectives=data.get("objectives", ""),
        methodology=data.get("methodology", ""),
        development=data.get("development", ""),
        results=data.get("results", ""),
        discussion=data.get("discussion", ""),
        conclusion=data.get("conclusion", ""),
        recommendations=data.get("recommendations", ""),
        references=list(data.get("references") or []),
        glossary=list(data.get("glossary") or []),
        appendices=list(data.get("appendices") or []),
        annexes=annexes,
        settings=ReportSettings(
            paper=_enum(PaperSize, settings_raw.get("paper"), PaperSize.A4),
            margin_cm=float(settings_raw.get("margin_cm") or 3.0),
            line_spacing=float(settings_raw.get("line_spacing") or 1.5),
            numbered_headings=bool(settings_raw.get("numbered_headings", True)),
        ),
        locale=_enum(Locale, data.get("locale"), Locale.PT_BR),
    )


def _enum(enum_cls: type[Enum], value: Any, default: Enum) -> Enum:
    if value is None:
        return default
    try:
        return enum_cls(value)
    except ValueError:
        return default
