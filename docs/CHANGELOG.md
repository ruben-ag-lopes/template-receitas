# Changelog

Formato [Keep a Changelog](https://keepachangelog.com/pt-PT/1.1.0/), versões [SemVer](https://semver.org/lang/pt-PT/).

## [1.3.0] - 2026-12-14
### Adicionado
- Escolha, antes de extrair, entre download automático no dispositivo ou envio por email, em PDF ou TXT
  (extrair, lista de links e guardar).
- Recusa de pedidos POST vindos de outros sites.

### Corrigido
- Sem o pacote `anthropic` (Vercel), gravar uma receita dava erro 500.

### Alterado
- `.vercelignore`: o deploy deixa de enviar a base de dados, as receitas e os ficheiros soltos.

## [1.2.0] - 2026-12-14
### Adicionado
- Escolha do template do PDF nos formulários (extrair, lista de links, guardar); o Caderno A5 é o principal.
- Página `/templates` com pré-visualização de cada template e "Usar este template".
- Botão "Apoia a causa" (Ko-fi) no cabeçalho; aparece quando `KOFI_URL` (src/web.py) tiver o link.
- `docs/` com PRD, arquitetura, tarefas, design, plano de testes e o resumo de OCR para outro agente.

## [1.1.0] - 2026-12-11
### Adicionado
- Transcrição da fala do vídeo (faster-whisper local).
- Receita estruturada pelo Claude a partir de legenda, fala e texto do ecrã (regras como plano B).
- PDF em português de Portugal (tradução pelo Claude); o `.txt` mantém a língua original.

## [1.0.0] - 2026-12-09
### Adicionado
- Gerador de PDF A5 a partir de links de vídeo, com OCR, base de dados e lista de links.
