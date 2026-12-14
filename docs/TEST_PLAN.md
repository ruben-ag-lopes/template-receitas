# Plano de testes — templates e Ko-fi

Estratégia: pytest, sem rede; Flask `test_client` para rotas; um template de teste registado
temporariamente (monkeypatch) para provar a escolha sem precisar de templates reais.

| AC | Caso | Teste |
|----|------|-------|
| AC-01 | sem template → Caderno | test_templates.py::test_sem_escolha_usa_o_caderno |
| AC-02 | template registado é usado | test_templates.py::test_template_escolhido_e_usado |
| AC-03 | id inválido / "../web" → principal | test_templates.py::test_id_desconhecido_usa_o_principal |
| AC-04 | /templates lista e pré-visualiza | test_templates.py::test_pagina_lista_e_previsualiza |
| AC-05 | Ko-fi escondido/visível | test_templates.py::test_botao_kofi_* |
| AC-06 | suite completa | `.venv/Scripts/python.exe -m pytest -q` |

Cobertura alvo: todas as funções novas de renderer.py e as rotas novas de web.py.
