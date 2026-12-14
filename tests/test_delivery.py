"""Entrega da receita: download automatico ou email, em PDF ou TXT."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import delivery, web

TXT = "TITULO: Bolo de cenoura\nINGREDIENTES:\n- 3 cenouras\nPASSOS:\n- Bata tudo\n"


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(web, "RAW_DIR", tmp_path)
    monkeypatch.setattr(web, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(web.database, "save", lambda *a, **k: None)
    monkeypatch.setattr(web.database, "list_all", lambda *a, **k: [])
    monkeypatch.setattr(web, "translate_recipe", lambda recipe: recipe)
    monkeypatch.setattr(web, "recipe_to_pdf", lambda r, path, **k: path.write_bytes(b"%PDF"))
    monkeypatch.delenv("SMTP_USER", raising=False)
    monkeypatch.delenv("SMTP_PASSWORD", raising=False)
    return web.app.test_client()


class FakeSMTP:
    sent: list = []

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def login(self, user, password):
        pass

    def send_message(self, message):
        FakeSMTP.sent.append(message)


@pytest.fixture
def smtp(monkeypatch):
    monkeypatch.setenv("SMTP_USER", "app@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "x")
    monkeypatch.setattr(delivery.smtplib, "SMTP_SSL", FakeSMTP)
    FakeSMTP.sent = []
    return FakeSMTP


@pytest.mark.parametrize("fmt", ["pdf", "txt"])
def test_download_no_formato_escolhido(client, fmt):
    page = client.post("/guardar", data={"txt": TXT, "format": fmt}).get_data(as_text=True)
    assert f'data-auto href="/ficheiro/bolo-de-cenoura.{fmt}"' in page
    response = client.get(f"/ficheiro/bolo-de-cenoura.{fmt}")
    assert response.status_code == 200
    assert "attachment" in response.headers["Content-Disposition"]


def test_nao_serve_ficheiros_fora_da_pasta(client):
    assert client.get("/ficheiro/..%2Fweb.py").status_code == 404


def test_email_envia_o_anexo_e_nao_descarrega(client, smtp):
    data = {"txt": TXT, "deliver": "email", "format": "txt", "email": "ana@example.com"}
    page = client.post("/guardar", data=data).get_data(as_text=True)
    assert "Enviada para ana@example.com" in page
    assert "<a data-auto" not in page
    (message,) = smtp.sent
    assert message["To"] == "ana@example.com"
    assert [a.get_filename() for a in message.iter_attachments()] == ["bolo-de-cenoura.txt"]


@pytest.mark.parametrize("address", ["", "ana", "a@b.pt, c@d.pt", "a@b.pt\nBcc: c@d.pt"])
def test_endereco_invalido_para_antes_de_extrair(client, smtp, monkeypatch, address):
    monkeypatch.setattr(web, "analyse", lambda url: pytest.fail("nao devia extrair"))
    page = client.post("/extrair", data={"url": "https://x.pt", "deliver": "email", "email": address})
    assert "email valido" in page.get_data(as_text=True)


def test_email_por_configurar_para_antes_de_extrair(client, monkeypatch):
    monkeypatch.setattr(web, "analyse", lambda url: pytest.fail("nao devia extrair"))
    data = {"url": "https://x.pt", "deliver": "email", "email": "ana@example.com"}
    assert "nao esta configurado" in client.post("/extrair", data=data).get_data(as_text=True)


def test_email_falhado_descarrega_em_alternativa(client, smtp, monkeypatch):
    def broken(self, message):
        raise OSError("sem rede")

    monkeypatch.setattr(smtp, "send_message", broken)
    data = {"txt": TXT, "deliver": "email", "email": "ana@example.com"}
    page = client.post("/guardar", data=data).get_data(as_text=True)
    assert "sem rede" in page and "<a data-auto" in page


def test_pedido_de_outro_site_e_recusado(client):
    response = client.post("/guardar", data={"txt": TXT}, headers={"Origin": "https://mau.example"})
    assert response.status_code == 403
