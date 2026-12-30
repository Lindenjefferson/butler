# Arquitetura

Como as peças do plugin Butler se encaixam, em três diagramas, cada um respondendo a uma pergunta.

## Visão geral: quem fala com quem

![Visão geral do Butler](diagramas/visao-geral.svg)

O pedido entra pelo `gerente` (ou por uma rotina: `triagem`, `garimpo`, `fila`, `explorar`, `preparar`, `atualizar`, `programas`, `projeto`, `redigir`, `ideia`, `pendencias`, `novidades`), que chama o `butler.py` para a trava, os pontos e a conferência. A escrita nas notas passa pela guarda dos hooks, que só a deixa passar com o pedido desta sessão e nunca numa nota de outro dono. Quando a nota de regras declara um destino `mcp`, a `triagem` e a `ideia` também falam com o MCP desse site. O histórico git e a pasta de estado ficam fora do vault. A skill `consultar` e o agente `pesquisador` só leem e nunca passam pela trava (o agente nem tem ferramenta de escrita).

## Um pedido, do começo ao fim

![Um pedido, do começo ao fim](diagramas/um-pedido.svg)

O `inicio` pega a trava e grava num ponto próprio o que mudou por fora. Cada nota concluída vira um `ponto`, um commit no histórico, com a conferência da nota. O `fim` grava o resumo e solta a trava. O passo a passo com o que você digita e vê está em [Como é um pedido](como-e-um-pedido.md).

## Por dentro do `butler.py`

![Por dentro do butler.py](diagramas/por-dentro.svg)

Os módulos da `lib/` pelo que cada um toca: à direita, o que lê ou muda o vault; embaixo, o que fica fora dele (trava, histórico, estado, diário). Não mostra o módulo de apoio `notas.py`.

## Manter os diagramas em dia

Os dois primeiros diagramas estão no [README](../README.md), por isso os três acompanham o código: a mudança que acrescenta, tira ou renomeia uma peça que um deles mostra atualiza, no mesmo PR, a fonte (`diagramas/<nome>.diagrama.json`) e o SVG.

Para regerar, com a skill `archify`:

1. Edite a fonte e rode `finalize <tipo> docs/diagramas/<nome>.diagrama.json .archify/<nome>.html --repo-root . --quality showcase` (`architecture` ou `sequence`; a pasta `.archify/` fica fora do git). Uma tentativa nova na mesma saída leva `--out-dir .archify/<nome>-review-<n>`.
2. Confira o recibo do `finalize`: `visualReviewRecommendation` com cruzamentos pede para mexer nas posições, não para aceitar.
3. Exporte o SVG: `node docs/diagramas/exportar-svg.mjs .archify/<nome>.html docs/diagramas/<nome>.svg` clica no "SVG · Claro" do visualizador num Chrome sem janela.
4. Abra o SVG e olhe antes do commit.

Cada diagrama responde a uma pergunta. Quando uma peça nova não cabe sem cruzar linhas, ela vai para o diagrama que responde à pergunta dela, ou vira um diagrama novo, em vez de apertar um diagrama que já existe.
