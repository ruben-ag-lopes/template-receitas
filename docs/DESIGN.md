# Design — interface web

## Tokens (os que já existem em templates/web.html)
| Token | Valor | Uso |
|-------|-------|-----|
| fundo | #f4f2ee | página |
| painel | #fffdf9, borda #ded8cd | cartões |
| texto | #2b2926 | corpo |
| secundário | #8a8479 | etiquetas, dicas |
| títulos | Georgia, serif, maiúsculas, espaçado | h1, etiquetas |
| corpo | "Trebuchet MS", sans-serif, 15px | texto |

## Componentes novos
- **Seletor de template**: `<select name="template">` com a mesma etiqueta das outras caixas;
  o principal vem primeiro e marcado. Link "ver templates" ao lado.
- **Página /templates**: grelha de cartões (nome, "principal" se for, pré-visualização em
  `<iframe>` à escala, botão "Usar este template").
- **Botão "Apoia a causa"**: no canto do cabeçalho, cor de destaque Ko-fi (#ff5e5b) com texto branco,
  ícone ☕; abre em novo separador.

## Acessibilidade
- Todos os controlos com `<label for>`; o `<iframe>` tem `title`.
- Botão Ko-fi é um `<a>` com texto visível (não só ícone); contraste branco sobre #ff5e5b ≥ 3:1 (texto grande/negrito).
