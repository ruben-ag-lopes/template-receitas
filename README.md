# Template Receitas

Gerador de PDFs de receitas num template de caderno (duas folhas A5), com uma interface web
que extrai a receita diretamente de um link (reel do Instagram, TikTok, YouTube) — legenda,
comentários e vídeo — e gera o PDF automaticamente.

Ver [TUTORIAL.md](TUTORIAL.md) para o guia completo: pré-requisitos, o schema do `.txt`,
como correr a interface web e o CLI, a base de dados, os testes, e o plano de deploy.

## Arranque rápido

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-local.txt
.venv/Scripts/python.exe -m src.web
```

Com uma chave da Claude API (`ANTHROPIC_API_KEY`) a receita sai bem melhor: a fala do vídeo,
a legenda e o texto do ecrã são juntos numa receita limpa. Ver [lancar.md](lancar.md).

Abre `http://127.0.0.1:5000`, cola um link e carrega em **Extrair e gerar PDF**.
