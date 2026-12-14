import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

pytest.importorskip("anthropic")

from src.link_ingest import TextSource
from src.llm_extractor import ORIGIN, LlmError, LlmUnavailable, structure_recipe
from src.recipe_parser import txt_to_recipe


class FakeClient:
    """Faz de cliente da API: guarda o pedido e devolve uma resposta fixa."""

    def __init__(self, payload, stop_reason="end_turn"):
        self.kwargs = None
        text = payload if isinstance(payload, str) else json.dumps(payload)
        self._response = SimpleNamespace(
            stop_reason=stop_reason,
            content=[SimpleNamespace(type="text", text=text)],
        )
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.kwargs = kwargs
        return self._response


SOURCES = [
    TextSource(origin="legenda", text="POSTRE FIT SABOR SNICKERS\nINGREDIENTES\n▪Masa filo", by_author=True),
    TextSource(origin="fala do video (transcricao)", text="Cortamos la masa filo.", by_author=True, kind="speech"),
]

RESPOSTA = {
    "title": "Postre fit sabor Snickers",
    "servings": "",
    "temperature": "180 C",
    "prep_time": "",
    "cook_time": "10 min",
    "ingredients": ["Masa filo", "  Crema de cacahuete  "],
    "steps": ["Corta la masa filo en triángulos.", "Hornea a 180 C durante 10 min."],
    "notes": "El autor usa crema de cacahuete de Prozis.",
}


def test_resposta_vira_rascunho_completo_e_valido():
    client = FakeClient(RESPOSTA)
    draft = structure_recipe(SOURCES, client=client)

    assert draft.is_complete
    assert draft.title == "Postre fit sabor Snickers"
    assert draft.ingredients == ("Masa filo", "Crema de cacahuete")
    assert draft.steps[0] == "Corta la masa filo en triángulos."
    assert draft.origins["PASSOS"] == ORIGIN
    assert "PORCOES" not in draft.origins  # campo vazio nao tem origem

    recipe = txt_to_recipe(draft.to_txt())  # o .txt passa no parser, notas incluidas
    assert recipe.notes == "El autor usa crema de cacahuete de Prozis."
    assert recipe.temperature == "180 C"


def test_pedido_leva_todas_as_fontes_com_o_tipo():
    client = FakeClient(RESPOSTA)
    structure_recipe(SOURCES, client=client)

    prompt = client.kwargs["messages"][0]["content"]
    assert "Masa filo" in prompt and "Cortamos la masa filo." in prompt
    assert "fala transcrita" in prompt
    assert client.kwargs["output_config"]["format"]["type"] == "json_schema"


def test_sem_receita_nas_fontes_fica_incompleto():
    draft = structure_recipe(SOURCES, client=FakeClient({**RESPOSTA, "steps": []}))
    assert draft.missing == ("PASSOS",)


@pytest.mark.parametrize(
    "payload, stop_reason",
    [("isto nao e json", "end_turn"), (RESPOSTA, "refusal"), (RESPOSTA, "max_tokens")],
)
def test_respostas_inutilizaveis_levantam_erro(payload, stop_reason):
    with pytest.raises(LlmError):
        structure_recipe(SOURCES, client=FakeClient(payload, stop_reason))


def test_sem_texto_nao_chama_a_api():
    client = FakeClient(RESPOSTA)
    assert not structure_recipe([TextSource(origin="legenda", text="  ")], client=client).title
    assert client.kwargs is None


def test_sem_o_pacote_anthropic_fica_indisponivel_em_vez_de_rebentar(monkeypatch):
    """Na Vercel o pacote nao esta instalado: tem de cair no plano B, nao dar 500."""
    monkeypatch.setitem(sys.modules, "anthropic", None)
    with pytest.raises(LlmUnavailable):
        structure_recipe(SOURCES)
