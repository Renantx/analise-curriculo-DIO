"""Modelos de currículo."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from src.domain.enums import Density, EducationStatus, Locale, PaperSize, SkillCategory


@dataclass
class ContactInfo:
    full_name: str = ""
    professional_title: str = ""
    email: str = ""
    phone: str = ""
    city: str = ""
    state: str = ""
    country: str = ""
    linkedin: str = ""
    github: str = ""
    portfolio: str = ""
    website: str = ""


@dataclass
class Skill:
    name: str
    category: SkillCategory = SkillCategory.TECHNICAL
    keywords: list[str] = field(default_factory=list)


@dataclass
class ProfessionalExperience:
    company: str = ""
    role: str = ""
    location: str = ""
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool = False
    summary: str = ""
    achievements: list[str] = field(default_factory=list)


@dataclass
class Education:
    institution: str = ""
    course: str = ""
    degree: str = ""
    start_date: date | None = None
    end_date: date | None = None
    status: EducationStatus = EducationStatus.COMPLETED
    description: str = ""


@dataclass
class Project:
    name: str = ""
    description: str = ""
    technologies: list[str] = field(default_factory=list)
    url: str = ""


@dataclass
class Certification:
    name: str = ""
    issuer: str = ""
    date: date | None = None
    url: str = ""


@dataclass
class CourseItem:
    name: str = ""
    provider: str = ""
    year: str = ""


@dataclass
class LanguageItem:
    name: str = ""
    level: str = ""


@dataclass
class Publication:
    title: str = ""
    venue: str = ""
    year: str = ""
    url: str = ""


@dataclass
class VolunteerWork:
    organization: str = ""
    role: str = ""
    description: str = ""


@dataclass
class Award:
    title: str = ""
    issuer: str = ""
    year: str = ""


@dataclass
class ResumeSettings:
    locale: Locale = Locale.PT_BR
    density: Density = Density.NORMAL
    font_size: int = 11
    paper: PaperSize = PaperSize.A4
    margin_cm: float = 1.5
    show_section_titles: bool = True
    section_order: list[str] = field(
        default_factory=lambda: [
            "summary",
            "skills",
            "experience",
            "education",
            "projects",
            "certifications",
            "courses",
            "languages",
            "publications",
            "volunteer",
            "awards",
            "additional",
        ]
    )
    hidden_sections: list[str] = field(default_factory=list)


@dataclass
class Resume:
    contact: ContactInfo = field(default_factory=ContactInfo)
    summary: str = ""
    skills: list[Skill] = field(default_factory=list)
    experiences: list[ProfessionalExperience] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    projects: list[Project] = field(default_factory=list)
    certifications: list[Certification] = field(default_factory=list)
    courses: list[CourseItem] = field(default_factory=list)
    languages: list[LanguageItem] = field(default_factory=list)
    publications: list[Publication] = field(default_factory=list)
    volunteer: list[VolunteerWork] = field(default_factory=list)
    awards: list[Award] = field(default_factory=list)
    additional_info: str = ""
    settings: ResumeSettings = field(default_factory=ResumeSettings)
