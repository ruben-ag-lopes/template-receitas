# Lançar localmente

## 1. Instalar as dependências (só da primeira vez)

Num ambiente virtual próprio do projeto (a versão do `anthropic` que a app usa é mais
recente do que a que pode estar no Python do sistema):

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-local.txt
```

No Windows, instala também:

```bash
winget install --id tschoonj.GTKForWindows -e
winget install Gyan.FFmpeg
winget install UB-Mannheim.TesseractOCR
```

Os pacotes de idioma espanhol/português do Tesseract não vêm no instalador — ver
[TUTORIAL.md](TUTORIAL.md#1-pré-requisitos) se precisares deles (senão o OCR só lê inglês).

### Claude API (recomendado: a receita sai muito melhor)

Sem credenciais a app funciona na mesma, mas monta a receita só por regras, que falham
em vídeos onde a receita só é dita em voz alta. Com o Claude, a fala, a legenda e o texto
do ecrã são juntos numa receita limpa (cerca de 1 cêntimo por receita).

Cria uma chave em https://console.anthropic.com (Settings → API Keys) e guarda-a como
variável de ambiente do utilizador (PowerShell, uma vez; reabre o terminal a seguir):

```powershell
[Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "a-tua-chave", "User")
```

Alternativa sem chave para copiar: instalar a CLI `ant` da Anthropic e correr `ant auth login`
(inicia sessão no browser; a app apanha essa sessão sozinha).

### Envio por email (opcional)

Para a opção "Email" ficar disponível, a app envia a partir da tua conta Gmail. Cria uma
**palavra-passe de aplicação** em https://myaccount.google.com/apppasswords (exige a verificação
em dois passos) e guarda as duas variáveis (PowerShell, uma vez; reabre o terminal a seguir):

```powershell
[Environment]::SetEnvironmentVariable("SMTP_USER", "o-teu-email@gmail.com", "User")
[Environment]::SetEnvironmentVariable("SMTP_PASSWORD", "palavra-passe-de-aplicacao", "User")
```

Outro fornecedor: define também `SMTP_HOST` e `SMTP_PORT` (ligação SSL). Não configures estas
variáveis num site público: qualquer visitante poderia enviar emails a partir da tua conta.

## 2. Lançar o servidor

A partir da raiz do projeto:

```bash
.venv/Scripts/python.exe -m src.web
```

A primeira receita com vídeo demora mais: descarrega o modelo de transcrição (~460 MB).

Abre sozinho `http://127.0.0.1:5000` no browser. Para parar, `Ctrl+C` no terminal.

Se a porta 5000 já estiver ocupada, o arranque falha — fecha o que a está a usar, ou muda a
porta em `main()` no [src/web.py](src/web.py).
