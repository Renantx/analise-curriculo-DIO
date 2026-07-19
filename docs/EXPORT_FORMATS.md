# Formatos de Exportação

## PDF (ReportLab)

- Buffer `BytesIO`, sem arquivo temporário desnecessário.
- Fontes padrão (Helvetica/Times).
- Currículo: coluna única ATS-friendly.
- Proposta/relatório: títulos, tabelas, paginação, sumário com páginas calculadas.
- Tratamento de textos longos, URLs e caracteres acentuados.

## DOCX (python-docx)

- Buffer `BytesIO`.
- Estilos: Title, Heading 1/2, Normal, List, Caption.
- Margens, papel A4/Letter, propriedades básicas.
- Relatório: campo de sumário compatível com Word — **o usuário pode precisar atualizar o campo ao abrir o arquivo**. Não afirmamos atualização automática não validada.

## JSON

Envelope:

```json
{
  "schema_version": "1.0",
  "document_type": "resume",
  "locale": "pt_BR",
  "data": {}
}
```

Nomes de arquivo sanitizados, exemplos:

- `curriculo-marina-exemplo-pt.pdf`
- `resume-marina-exemplo-en.docx`
- `proposta-projeto-exemplo-pt.pdf`
- `relatorio-tecnico-exemplo-pt.docx`
