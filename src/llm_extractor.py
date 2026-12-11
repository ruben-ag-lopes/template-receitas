"""Estruturacao da receita com o Claude, a partir de todas as fontes lidas.

As regras do recipe_extractor funcionam quando a receita vem escrita com
cabecalhos e marcadores; falham quando ela so existe na fala do video, em
legendas palavra a palavra ou espalhada entre legenda e video. O Claude le as
fontes todas juntas (legenda, comentario, fala transcrita, texto do ecra) e
devolve os campos do schema ja limpos.

Precisa de credenciais da Claude API (`ant auth login` ou ANTHROPIC_API_KEY).
Sem elas, ou se a chamada falhar, a app continua com as regras.
"""

import json

from .categories import classify
from .link_ingest import TextSource
from .recipe_extractor import RecipeDraft

MODEL = "claude-opus-5-5"
ORIGIN = "Claude (todas as fontes)"

_KIND_LABEL = {
    "text": "texto escrito pelo autor ou por outra pessoa",
    "ocr": "texto lido do ecra por OCR: fragmentado, por vezes so palavras soltas",
    "speech": "fala transcrita automaticamente: pode ter palavras mal ouvidas",
}

_SYSTEM = """\
You turn the raw text of a short cooking video (Instagram reel, TikTok, YouTube \
short) into a clean recipe card. You receive every text source that was read \
from the post: the caption, a comment, the automatic transcript of the speech, \
and words read from the screen by OCR. The recipe is often split between them: \
the ingredient list in the caption and the method only in the speech, for example.

Rules:
- Use only what the sources say. Never invent ingredients, quantities, times or \
temperatures. If a quantity is not given, write the ingredient without one. \
Leave a field empty when the sources do not give it.
- Fix obvious transcription and OCR mistakes when the context makes the right \
word clear (for example a brand or ingredient name misheard in the speech).
- Ingredients: one per item, quantity first when there is one ("100 g de \
chocolate negro"). Merge what the caption and the speech say; no duplicates. \
A brand preference or personal remark goes to notes, not into the ingredient.
- Steps: the method in order, each step a complete, concise instruction in the \
imperative, one or two actions per step. Rebuild them from the speech when the \
caption only says the steps are in the video. Leave out chatter, greetings, \
sponsorships, discount codes and calls to like, save or follow.
- Notes: short practical tips the author gives (substitutions, storage, how to \
serve), in one or two sentences. Empty if there are none.
- Write everything in the language of the recipe itself (the language the \
caption and the speech use), with normal capitalisation, not all caps.
- Title: the name of the dish, short, as the author calls it.
- Times as "25 min" or "1 h"; temperature as "180 C"; servings as a number or \
"12 unidades".
- If the sources contain no recipe at all, return empty lists."""

_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "servings": {"type": "string"},
        "temperature": {"type": "string"},
        "prep_time": {"type": "string"},
        "cook_time": {"type": "string"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
        "steps": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": [
        "title", "servings", "temperature", "prep_time", "cook_time",
        "ingredients", "steps", "notes",
    ],
    "additionalProperties": False,
}


class LlmUnavailable(RuntimeError):
    """Sem SDK ou sem credenciais: nao e erro, so fica a versao por regras."""


class LlmError(RuntimeError):
    pass


def _client():
    try:
        import anthropic
    except ImportError as exc:
        raise LlmUnavailable("Falta o pacote anthropic (python -m pip install anthropic).") from exc
    no_credentials = LlmUnavailable(
        "sem credenciais da Claude API: define ANTHROPIC_API_KEY ou corre `ant auth login`"
    )
    try:
        client = anthropic.Anthropic(timeout=120.0)
    except anthropic.AnthropicError as exc:
        raise no_credentials from exc
    # o SDK so se queixa da falta de credenciais no pedido (TypeError); aqui
    # verifica-se antes: chave, token, ou sessao de `ant auth login`
    if not (client.api_key or client.auth_token or getattr(client, "_token_cache", None)):
        raise no_credentials
    return client


def _prompt(sources: list[TextSource]) -> str:
    blocks = []
    for source in sources:
        text = source.text.strip()
        if text:
            label = _KIND_LABEL.get(source.kind, _KIND_LABEL["text"])
            blocks.append(f'<source origin="{source.origin}" kind="{label}">\n{text}\n</source>')
    return "Sources read from the post:\n\n" + "\n\n".join(blocks)


def structure_recipe(sources: list[TextSource], client=None) -> RecipeDraft:
    """A receita montada pelo Claude. Levanta LlmUnavailable ou LlmError."""
    if not any(s.text.strip() for s in sources):
        return RecipeDraft()

    import anthropic

    client = client or _client()
    try:
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=_SYSTEM,
            messages=[{"role": "user", "content": _prompt(sources)}],
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": _SCHEMA}},
            # se um classificador de seguranca recusar, o servidor repete noutro modelo
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.AuthenticationError as exc:
        raise LlmUnavailable("Credenciais da Claude API invalidas.") from exc
    except anthropic.APIConnectionError as exc:
        raise LlmError("Sem ligacao a Claude API.") from exc
    except anthropic.APIStatusError as exc:
        raise LlmError(f"A Claude API respondeu {exc.status_code}: {exc.message}") from exc

    if response.stop_reason == "refusal":
        raise LlmError("O Claude recusou estruturar este texto.")
    if response.stop_reason == "max_tokens":
        raise LlmError("A resposta do Claude ficou cortada.")
    text = next((b.text for b in response.content if b.type == "text"), "")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LlmError("O Claude devolveu uma resposta que nao e JSON.") from exc
    return _to_draft(data, sources)


def _to_draft(data: dict, sources: list[TextSource]) -> RecipeDraft:
    def text(key: str) -> str:
        value = data.get(key)
        return " ".join(value.split()) if isinstance(value, str) else ""

    def items(key: str) -> tuple[str, ...]:
        values = data.get(key)
        if not isinstance(values, list):
            return ()
        return tuple(" ".join(v.split()) for v in values if isinstance(v, str) and v.strip())

    title, ingredients, steps = text("title"), items("ingredients"), items("steps")
    extra = " ".join(s.text for s in sources if s.priority >= 2)
    filled = {
        "TITULO": title, "PORCOES": text("servings"), "TEMPERATURA": text("temperature"),
        "TEMPO": text("prep_time"), "COZEDURA": text("cook_time"), "NOTAS": text("notes"),
        "INGREDIENTES": ingredients, "PASSOS": steps,
    }
    origins = {name: ORIGIN for name, value in filled.items() if value}
    origins["TAGS"] = "categorias automaticas"
    return RecipeDraft(
        title=title,
        time=text("prep_time"),
        cook_time=text("cook_time"),
        temperature=text("temperature"),
        servings=text("servings"),
        tags=classify(title, ingredients, steps, extra=extra),
        ingredients=ingredients,
        steps=steps,
        notes=text("notes"),
        origins=origins,
    )
