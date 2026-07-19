# Segurança e Privacidade

## Princípios

1. **Dados locais:** permanecem em `session_state`, buffers de memória ou JSON exportado pelo usuário.
2. **Sem envio externo:** nenhum currículo, carta, proposta ou relatório é enviado a APIs de terceiros.
3. **Sem gravação automática:** a aplicação não persiste PII em disco por conta própria.
4. **Sem autenticação no MVP:** não há cadastro, login ou banco.

## Uploads

- Extensões permitidas: `.pdf`, `.docx`, `.png`, `.jpg`, `.jpeg` (conforme contexto).
- Limite de tamanho configurável (padrão: 5 MB documentos, 2 MB imagens).
- Validação de extensão + content-type quando disponível.
- Rejeição de arquivos vazios, corrompidos ou suspeitos.
- Processamento em memória; limpeza de referências após uso.
- Sem SVG/executáveis no MVP.

## Logs e erros

- Mensagens de UI sem stack trace.
- Logs de desenvolvimento não devem incluir nome, e-mail, telefone ou conteúdo completo do currículo.
- Exceções de domínio mapeadas para textos amigáveis.

## Importação JSON

- Apenas `json.loads` em texto UTF-8.
- Validar `schema_version`, `document_type` e tamanho.
- Ignorar campos desconhecidos com segurança.
- Proibido: `pickle`, `eval`, `exec`, desserialização insegura.

## Exemplos e testes

- Dados fictícios evidentes (`Marina Exemplo`, `@example.com`).
- Testes sem PII real.

## Disclaimer ATS

A pontuação é heurística e **não** representa o funcionamento de todos os ATS nem garante resultados em processos seletivos.
