# Handoff — ferramenta "texto em imagem → texto"

Para o agente que vai criar uma ferramenta que recebe imagens (capturas, fotos, digitalizações)
e devolve o texto em formato de texto. Resume o que o projeto Template_Receitas já resolveu
em OCR, no mesmo PC (Windows 11, Python 3.12, sem GPU: i5-8350U, 16 GB). Código de referência:
`src/frames_ocr.py` (OCR de fotogramas) e `src/llm_extractor.py` (chamada à Claude API).

## Decisão principal: dois motores
| Motor | Quando | Custo | Qualidade |
|-------|--------|-------|-----------|
| Tesseract local (`pytesseract`) | texto impresso limpo, volume alto, offline | 0 € | boa em texto limpo; fraca sobre fotografia, letra manuscrita, layouts complexos |
| Claude (visão, `claude-opus-5-5`) | fotos, manuscrito, tabelas, texto sobre imagem, quando a qualidade importa | ~1 cent/imagem | muito superior; mantém layout e corrige leitura pelo contexto |

Sugestão: Tesseract por omissão, opção "alta qualidade" com Claude. A conta já tem créditos na
Console e `ANTHROPIC_API_KEY` definida como variável de ambiente do utilizador no Windows.

## Tesseract no Windows (já instalado nesta máquina)
- Motor: `winget install UB-Mannheim.TesseractOCR`; fica fora do PATH, em
  `C:\Program Files\Tesseract-OCR\tesseract.exe` → apontar `pytesseract.pytesseract.tesseract_cmd`
  (ver `locate_tesseract()` / `_configure_tesseract()` em frames_ocr.py).
- Línguas: o instalador só traz inglês. `por`/`spa` estão em
  `%LOCALAPPDATA%\Template_Receitas\tessdata` (sem precisar de admin) → `TESSDATA_PREFIX`.
  Usar `lang="por+spa+eng"` só com os pacotes que existirem (`_available_langs()`).
- `config="--psm 6"` (bloco uniforme) funcionou melhor em legendas; para páginas usar `--psm 3`.

## Lições aprendidas (aplicam-se diretamente)
1. **Pré-processamento:** ler duas variantes da mesma imagem, a original em cinzento e uma máscara
   de pixéis quase brancos (`> 210`), e juntar. A máscara apanha texto branco sobre fotografia,
   onde a leitura direta falha (`_text_variants`).
2. **Confiança por palavra:** usar `image_to_data` e não `image_to_string`. Guardar só palavras com
   confiança ≥ 75; abaixo disso é ruído da textura da foto (`_read_variant`).
3. **Ruído típico:** dígitos soltos e fragmentos como "y Ss 5". Filtrar linhas com < 4 letras ou
   < 60 % de letras (`_is_useful`). Atenção: numa ferramenta genérica, os números importam,
   por isso relaxa este filtro em vez de o copiar.
4. **Duplicados:** comparar sem acentos nem pontuação e ficar com a variante acentuada
   ("déjalos" > "dejalos") (`_dedupe`).
5. **Limite do OCR:** legendas animadas palavra a palavra dão palavras soltas. Se a fonte for
   vídeo, transcrever o áudio (faster-whisper, `src/speech.py`) dá muito melhor resultado.
6. **Consola Windows:** `print` de texto com emojis/acentos rebenta em cp1252 → `PYTHONIOENCODING=utf-8`.

## Claude com visão (padrão já usado no projeto)
- SDK `anthropic` ≥ 2 no `.venv` do projeto (o Python do sistema tem a 0.34, antiga demais).
- Imagem em base64 num bloco `{"type": "image", "source": {"type": "base64", ...}}` antes do texto.
- Para devolver texto puro basta pedir "transcreve exatamente, mantém quebras de linha, sem comentários";
  para campos estruturados usar `output_config.format` com JSON schema (ver `_ask` em llm_extractor.py).
- Tratar `stop_reason == "refusal"` e erros da API com plano B (Tesseract), como em `web.analyse`.
- Erros reais já vistos: saldo da Console a zero → 400 "credit balance is too low" (os créditos do
  claude.ai não pagam a API).

## Esqueleto mínimo sugerido
`ocr(imagem: bytes, motor="tesseract"|"claude") -> str` + CLI (`python -m ocr ficheiro.png`) +
opcional uma página Flask com upload (o mesmo estilo de `templates/web.html`). Testes com pytest:
imagem gerada com PIL (texto conhecido) para o Tesseract; cliente falso para o Claude
(`FakeClient` em `tests/test_llm_extractor.py`).

## Regras do utilizador a manter
Seguir `Ecossistema_agentico.md` (PRD/TASKS/TEST_PLAN em `docs/`, testes, Conventional Commits).
Falar em português de Portugal. Prefere soluções grátis/locais e aceita pagar pouco quando há ganho claro.
