---
title: Regras do Butler
type: referencia
tags: [butler, regras, vault]
created: AAAA-MM-DD
updated: AAAA-MM-DD
source: Preparação do vault pelo Butler
---

# Regras do Butler

O que o Butler protege neste vault e o que ele aprendeu com o uso. O Butler lê esta nota a cada pedido e nunca a altera sem o seu sim. Edite à vontade: tirar uma linha de "Notas protegidas" faz o Butler parar de perguntar sobre aquela nota.

Cada item é uma linha `` - `<caminho ou glob>` — <explicação> ``. Caminhos relativos à raiz do vault, com `/`. `*` vale dentro de uma pasta e `**` em qualquer profundidade.

## Notas protegidas

Trocar, remover ou reescrever um dado destas notas sempre mostra antes. Acrescentar segue direto. O `CLAUDE.md` e esta nota são sempre protegidos, mesmo fora da lista.

- `<pasta>/<nota>.md` — <por que é protegida>

## Formato rígido

O formato destas notas vem de uma regra (no `CLAUDE.md` ou na própria nota). O Butler segue a regra e não sugere nada. O que não está aqui é formato livre.

- `<pasta>/*.md` — <onde está a regra>

## Exceções aprendidas

O que você disse que não precisa perguntar, ou que é assim mesmo. Uma exceção vale para um tipo de mudança num tipo de nota e nunca dispensa a parada para apagar nota, para dado sensível ou para cópia de conflito. Uma linha com dois trechos em código, `` - `<glob>` `<código do achado>` — <por quê> ``, cala aquele achado da conferência naquelas notas.

## Preferências

Como você quer que o Butler conduza e mostre as coisas neste vault: o formato de um plano, o que ele não precisa perguntar de novo, o jeito de uma rotina. Uma frase por linha. O Butler propõe a linha quando você pede um jeito diferente e só grava com o seu sim. Uma preferência nunca dispensa uma parada.

## Liberações de dado sensível

Alarmes falsos e binários que você liberou para entrar no histórico: `` - `<impressão digital>` — <arquivo e motivo> ``. Para liberar todos os binários de uma pasta de anexos (imagens, PDFs), use o caminho no lugar da digital: `` - `<pasta de anexos>/**` — <motivo> ``. Isso nunca libera um dado sensível escrito numa nota.

## Caminhos

- inbox: `Inbox`
- indice: `<nota índice>.md`
- pendencias: `Sistema/Pendências.md`
- registro de links: `<nota do registro de links>.md` (tire a linha se o vault não tem registro)
- veja tambem: `Veja também`
- nuvem: `<raiz da nuvem sincronizada>` (tire a linha se o vault não está numa pasta sincronizada, ou se o usuário não quis)

## Nuvem: pastas fora da varredura

O que o Butler nunca varre na nuvem, por privacidade. Tire a seção se não há nuvem conectada ou nada foi excluído.

- `<caminho absoluto>` — <motivo>

## Listas para fichar

Onde um item entra direto, no lugar do destino normal de uma nota: o garimpo classifica o link e grava a nota no Inbox, como de costume; a triagem, ao fichar, grava o item no destino daquela classificação e apaga a nota do Inbox. Caminho sem `<destino>` é uma lista compartilhada (um item por linha); caminho com `<destino>` é uma nota por assunto (ganha uma seção inteira, não uma linha — a de cada viagem, por exemplo). Vale para qualquer classificação do garimpo, não só as do exemplo abaixo — acrescente outras linhas se fizer sentido (um jogo, uma ferramenta). Classificação sem linha aqui segue o destino normal da triagem, como qualquer nota. O destino também pode ser `mcp <servidor> › <quadro> › <seção>`: o item vai para o quadro pelo MCP, sem linha no vault; sem a seção, a triagem escolhe entre as do quadro. Tire as linhas que não quiser.

- filme: `<pasta>/<lista de filmes>.md` — um item por filme para assistir
- viagem: `<pasta>/<destino>.md` — a nota da viagem com o mesmo destino
- receita: `<pasta>/<lista de receitas>.md` — um item por receita para testar

## Notas de outro dono

As notas que outro programa gera neste vault. O Butler lê, mas nunca escreve, move, corrige nem desfaz: a mudança é feita na origem. Tire a seção se nenhuma nota deste vault é gerada por outro programa.

- `<pasta>/*.md` — <quem gera e por onde mudar>
- propriedade: `<campo do frontmatter>` — <quem gera as notas que têm esse campo>

## Estágio pelo MCP

O tipo de nota cujo estágio mora num quadro, e não no frontmatter. Tire a seção se nenhum destino é `mcp`.

- <type>: `mcp <servidor> › <quadro>` — <onde mora o estágio>

## Pessoa no MCP

O que cada valor do campo de pessoa da nota vale no servidor do MCP. Sem o par, a triagem pergunta de quem é. Tire a seção se nenhum destino é `mcp`.

- `<valor da nota>` → `<de_quem>`

## Pessoa padrão

De quem é uma nota nova quando o conteúdo não indica outra pessoa. Tire a seção se o vault não usa o campo de pessoa ou se você prefere ser perguntado.

- `<valor do campo de pessoa>` — <quem é>

## Fila

O que a `butler:fila` não pergunta de novo. Tire a seção se não há fila de links.

- tamanho do lote: `<N>`
- pular: `<nome do bloco>` — <motivo>

## Modo sem supervisão

Só para quem roda o Butler sem ninguém para responder o sim de `--forcar` (um serviço de pé). Tire a seção se alguém acompanha os pedidos, que é o caso comum: sem ela, uma trava de outra sessão só sai depois de um sim, como sempre.

- trava abandonada depois de: `<N> min` — uma trava mais velha que isso é liberada sozinha pelo próximo `inicio`

## Veja também

- [[<nota índice>]]
