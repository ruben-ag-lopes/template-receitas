"""Escolha de templates de PDF e botao Ko-fi (docs/PRD.md, AC-01 a AC-05)."""

import sys
from pathlib import Path

import pytest
from jinja2 import ChoiceLoader, DictLoader

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import renderer, web
from src.recipe_parser import txt_to_recipe

TXT = "TITULO: Bolo de cenoura\nINGREDIENTES:\n- 3 cenouras\nPASSOS:\n- Bata tudo\n"


@pytest.fixture
def template_teste(monkeypatch):
    """Um segundo template registado so durante o teste."""
    monkeypatch.setitem(renderer.TEMPLATES, "teste", ("Template de teste", "teste.html"))
    loader = ChoiceLoader([DictLoader({"teste.html": "TESTE: {{ recipe.title }}"}), renderer._env.loader])
    monkeypatch.setattr(renderer._env, "loader", loader)
    return "teste"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(web.database, "list_all", lambda *a, **k: [])
    return web.app.test_client()


def test_sem_escolha_usa_o_caderno():
    html = renderer.recipe_to_html(txt_to_recipe(TXT))
    assert "Ingredients" in html and "Directions" in html  # seccoes do Caderno A5


def test_template_escolhido_e_usado(template_teste):
    assert renderer.recipe_to_html(txt_to_recipe(TXT), template="teste") == "TESTE: Bolo de cenoura"


@pytest.mark.parametrize("pedido", ["", None, "nao-existe", "../web", "web.html", "recipe.html"])
def test_id_desconhecido_usa_o_principal(pedido):
    assert renderer.template_id(pedido) == renderer.DEFAULT_TEMPLATE


def test_formulario_leva_o_template_ate_ao_pdf(template_teste, client, monkeypatch, tmp_path):
    usados = []
    monkeypatch.setattr(web, "RAW_DIR", tmp_path)
    monkeypatch.setattr(web, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(web.database, "save", lambda *a, **k: None)
    monkeypatch.setattr(web, "translate_recipe", lambda recipe: recipe)
    monkeypatch.setattr(web, "recipe_to_pdf", lambda r, path, contact, template: usados.append(template))

    client.post("/guardar", data={"txt": TXT, "template": "teste"})
    client.post("/guardar", data={"txt": TXT, "template": "../web"})
    assert usados == ["teste", renderer.DEFAULT_TEMPLATE]


def test_pagina_lista_e_previsualiza(template_teste, client):
    page = client.get("/templates").get_data(as_text=True)
    assert "Caderno A5" in page and "Template de teste" in page
    assert page.count("principal</span>") == 1  # so o Caderno tem a marca
    assert 'href="/?template=teste"' in page

    assert "Sopa de Tomate" in client.get("/templates/caderno/preview").get_data(as_text=True)
    assert client.get("/templates/nao-existe/preview").status_code == 404


def test_link_da_galeria_deixa_o_template_escolhido(template_teste, client):
    page = client.get("/?template=teste").get_data(as_text=True)
    assert '<option value="teste" selected>' in page


def test_botao_kofi_escondido_sem_link(client, monkeypatch):
    monkeypatch.setattr(web, "KOFI_URL", "")
    assert "Apoia a causa" not in client.get("/").get_data(as_text=True)
    assert "Apoia a causa" not in client.get("/templates").get_data(as_text=True)


def test_botao_kofi_visivel_com_link(client, monkeypatch):
    monkeypatch.setattr(web, "KOFI_URL", "https://ko-fi.com/exemplo")
    for path in ("/", "/templates"):
        page = client.get(path).get_data(as_text=True)
        assert 'href="https://ko-fi.com/exemplo" target="_blank" rel="noopener"' in page
        assert "Apoia a causa" in page
