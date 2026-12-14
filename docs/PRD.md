# PRD — Template Receitas: escolha de templates e apoio Ko-fi

## Problema
A app gera sempre o PDF no template "Caderno A5". O autor quer oferecer vários
templates no futuro (ainda por desenhar) e receber apoio dos utilizadores.

## Utilizadores-alvo
O autor (uso local diário) e visitantes do site publico (reelsparareceita.vercel.app).

## Objetivos (mensuráveis)
- Acrescentar um template novo = 1 ficheiro HTML + 1 linha de registo, sem mexer em rotas nem formulários.
- O Caderno A5 continua o template por omissão: 0 alterações visuais no PDF atual.
- Botão "Apoia a causa" visível em todas as páginas logo que o link Ko-fi seja definido.

## Fora de âmbito
- Desenhar os templates novos (o autor define-os depois).
- Criar a conta Ko-fi; pagamentos dentro da app.
- Guardar a preferência de template entre sessões.

## Requisitos funcionais
| ID | Requisito | Prioridade |
|----|-----------|------------|
| RF-01 | Registo de templates (id, nome, ficheiro) com um template principal | Alta |
| RF-02 | Escolha do template nos formulários: extrair, lista de links e guardar | Alta |
| RF-03 | Página `/templates` com pré-visualização de cada template com uma receita de exemplo | Alta |
| RF-04 | Na página, "Usar este template" volta à página inicial com esse template escolhido | Média |
| RF-05 | Botão "Apoia a causa" (Ko-fi) no cabeçalho, escondido enquanto não houver link | Alta |

## Requisitos não funcionais
- Segurança: o template vem de um formulário — só ids registados; um id desconhecido usa o principal (nunca caminhos de ficheiro).
- O link Ko-fi abre noutro separador com `rel="noopener"`.
- Sem dependências novas.

## Critérios de aceitação
- [x] AC-01 Sem escolha, o PDF sai no Caderno A5, igual ao de hoje.
- [x] AC-02 Com um 2.º template registado, o PDF sai nesse template quando escolhido.
- [x] AC-03 Um id de template inválido ou malicioso gera o template principal.
- [x] AC-04 `/templates` lista todos os templates registados, com pré-visualização e o principal marcado.
- [x] AC-05 Com `KOFI_URL` vazio não aparece botão; preenchido, aparece em todas as páginas.
- [x] AC-06 Toda a suite de testes continua verde.

## Riscos e questões abertas
- Link Ko-fi por definir (o autor ainda não tem conta).
- Templates novos têm de aceitar o mesmo contexto do Caderno (ver ARCHITECTURE.md).

## Entrega da receita (1.3.0)
- [x] AC-07 Antes de extrair escolhe-se download ou email, e PDF ou TXT.
- [x] AC-08 O download arranca sozinho quando a receita fica pronta (na lista, um por receita).
- [x] AC-09 Email inválido ou por configurar é recusado antes de começar; se o envio falhar, descarrega-se.
