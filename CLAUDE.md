# Template Receitas
Tipo: app (Flask local, UI em português de Portugal)
Stack: Python 3.12, Flask, Jinja2 + WeasyPrint, yt-dlp, Tesseract, faster-whisper, Claude API
Comandos: test=`.venv/Scripts/python.exe -m pytest -q` | run=`.venv/Scripts/python.exe -m src.web`
Docs: @docs/ARCHITECTURE.md · PRD/TASKS/TEST_PLAN em docs/ · regras em Ecossistema_agentico.md
Convenções:
- Usar sempre o `.venv` (o Python do sistema tem um SDK anthropic antigo).
- Código e commits em inglês (Conventional Commits); conversa e UI em português de Portugal.
- Novo template de PDF: ficheiro em templates/ + uma linha em `renderer.TEMPLATES` (o Caderno é o principal).
- O `.txt` fica na língua original; só o PDF é traduzido para pt-PT.
- A chave ANTHROPIC_API_KEY é variável de ambiente do Windows: nunca a ler, imprimir ou gravar.
