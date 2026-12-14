# Arquitetura — Template Receitas

## Stack
Python 3.12, Flask (UI local em PT), Jinja2 + WeasyPrint (PDF A5), yt-dlp, Tesseract (OCR),
faster-whisper (fala), Claude API (`claude-opus-5-5`, opcional). Corre localmente num `.venv`.
Vercel (`reelsparareceita.vercel.app`) é só demonstração: as redes sociais bloqueiam os IPs dela.

## Componentes (src/)
| Módulo | Papel |
|--------|-------|
| web.py | Rotas Flask, orquestra extração → .txt → PDF → base de dados |
| link_ingest.py | Legenda e 1.º comentário via yt-dlp (sem descarregar o vídeo) |
| frames_ocr.py | Fotogramas (ffmpeg) → OCR (Tesseract) + foto do prato |
| speech.py | Áudio → texto (faster-whisper, CPU) |
| llm_extractor.py | Claude: estrutura a receita e traduz o PDF para pt-PT |
| recipe_extractor.py | Plano B por regras quando não há Claude |
| recipe_parser.py | Schema do .txt (TITULO, INGREDIENTES, PASSOS…) → `Recipe` |
| renderer.py | `Recipe` → HTML do template → PDF; registo `TEMPLATES` |
| delivery.py | Envio por email (SMTP, `SMTP_USER`/`SMTP_PASSWORD`); o download sai por `/ficheiro/<nome>` |
| database.py / batch.py | Arquivo SQLite; fila de links em segundo plano |

## Fluxo de dados
link → fontes de texto (legenda, comentário, fala, OCR) → Claude (ou regras) → `.txt` original
→ tradução pt-PT → template escolhido → PDF em `recipes/output/`.

## Templates de PDF
- `renderer.TEMPLATES`: `id -> (nome, ficheiro)`; `DEFAULT_TEMPLATE = "caderno"`.
- Contexto que todos os templates recebem: `recipe`, `contact`, `image_src`, `courses`, `course`,
  `notes`, `ingredients_left`, `ingredients_right`, `blank_lines`, `folio`.
- Novo template: `templates/<ficheiro>.html` com `@page` próprio + uma linha em `TEMPLATES`.
- O id vem de formulários: resolve-se sempre pelo dicionário (id desconhecido → principal).

## Segurança
- `ANTHROPIC_API_KEY` só em variável de ambiente do Windows; `.env*` e `.vercel/` no `.gitignore`.
- Ko-fi: `web.KOFI_URL`, link público (não é segredo).
- Sem portas abertas para fora: a app local escuta só em 127.0.0.1:5000.

## Tagging
Não há recursos cloud com tags; o projeto Vercel chama-se `reelsparareceita`.
