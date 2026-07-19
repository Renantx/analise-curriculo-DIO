# Modelos de Dados

Modelos tipados com `@dataclass`. Independentes do Streamlit.  
Serialização JSON: envelope versionado.

```json
{
  "schema_version": "1.0",
  "document_type": "resume|cover_letter|proposal|technical_report",
  "locale": "pt_BR|en_US",
  "data": {}
}
```

## Resume

- `ContactInfo`: full_name, professional_title, email, phone, city, state, country, linkedin, github, portfolio, website
- `ProfessionalExperience`: company, role, location, start_date, end_date, is_current, summary, achievements[]
- `Education`: institution, course, degree, start_date, end_date, status, description
- `Skill`: name, category (`technical`|`behavioral`), keywords[]
- `Project`, `Certification`, `Course`, `Language`, `Publication`, `VolunteerWork`, `Award`
- `ResumeSettings`: locale, density, font_size, paper (`A4`|`Letter`), margins, show_section_titles, section_order, hidden_sections
- `Resume`: contact, summary, skills[], experiences[], education[], projects[], …, settings, additional_info

## CoverLetter

sender, recipient, company, role, city, date, salutation, opening, experience, motivation, job_connection, closing, signature, locale

## Proposal

meta (author, client, institution, title, subtitle, city, year, version, responsible, contact),  
sections de conteúdo (presentation, context, problem, objectives, scope, out_of_scope, deliverables, approach, methodology, assumptions, constraints, responsibilities, payment_terms, risks, acceptance_criteria, validity, terms),  
`ScheduleItem[]`, `BudgetLine[]` (Decimal), currency (`BRL`|`USD`), tax/discount opcionais, signatures

## TechnicalReport

pre-textual: cover, title_page, abstract_pt, keywords_pt, abstract_en, keywords_en  
textual: introduction, objectives, methodology, development, results, discussion, conclusion, recommendations  
post-textual: references[], glossary[], appendices[], annexes[] (`AnnexImage`: bytes em sessão, caption, source, alt_text)  
settings: margins, spacing, numbered_headings

## AtsResult

score (0–100), classification, criteria[] (`CriterionScore`: id, label, max, earned, rationale),  
sections_found[], sections_missing[], extraction_integrity, keywords_matched[], keywords_missing[],  
critical_alerts[], recommendations[], raw_text, warnings[]

## Validação

Ver `domain/validators.py`: erros bloqueantes, avisos, recomendações.
