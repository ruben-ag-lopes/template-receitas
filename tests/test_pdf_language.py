import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

pytest.importorskip("anthropic")

from src import web
from src.llm_extractor import LlmError, LlmUnavailable, translate_recipe
from src.recipe_parser import txt_to_recipe
from tests.test_llm_extractor import FakeClient

TXT = (
    "TITULO: Postre fit\nTEMPERATURA: 180 C\nINGREDIENTES:\n- Masa filo\n- Una oncita de chocolate\n"
    "PASSOS:\n- Hornea 10 minutos\n"
)
PT = {
    "title": "Sobremesa fit",
    "servings": "",
    "ingredients": ["Massa filo", "Um quadradinho de chocolate"],
    "steps": ["Leve ao forno 10 minutos"],
    "notes": "",
}


def test_traducao_muda_so_os_textos():
    recipe = translate_recipe(txt_to_recipe(TXT), client=FakeClient(PT))
    assert recipe.title == "Sobremesa fit"
    assert recipe.ingredients[1] == "Um quadradinho de chocolate"
    assert recipe.temperature == "180 C"  # campos fixos nao passam pela traducao


def test_traducao_que_perde_linhas_e_recusada():
    with pytest.raises(LlmError):
        translate_recipe(txt_to_recipe(TXT), client=FakeClient({**PT, "ingredients": ["Massa filo"]}))


def test_pdf_usa_a_traducao(monkeypatch):
    monkeypatch.setattr(web, "translate_recipe", lambda r: translate_recipe(r, client=FakeClient(PT)))
    printed, note = web._for_print(txt_to_recipe(TXT))
    assert printed.title == "Sobremesa fit"
    assert note == "em portugues"


def test_falha_da_traducao_imprime_o_original(monkeypatch):
    def fail(recipe):
        raise LlmUnavailable("sem credenciais")

    monkeypatch.setattr(web, "translate_recipe", fail)
    original = txt_to_recipe(TXT)
    printed, note = web._for_print(original)
    assert printed is original
    assert "sem credenciais" in note
