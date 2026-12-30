---
name: ideia
description: Desenvolve uma nota de ideia de projeto num vault do Butler — pesquisar o que já existe, listar funcionalidades, procurar casos difíceis e furos, enxugar, gravar o estágio, transcrever o veredito que o usuário ditar e promover a projeto. Use quando o usuário pedir "pesquisa essa ideia", "isso é viável?", "lista as funcionalidades do X", "procura furos na ideia Y", "enxuga a ideia", "essa ideia virou projeto".
---

# Desenvolver uma ideia

Só notas de ideia: as que o `CLAUDE.md` do vault define como ideia de projeto (por exemplo, `type: ideia` com um campo de estágio). Nota que só acumula itens soltos para testar depois, sem ser uma ideia fechada, não passa por este fluxo.

Toda escrita segue o `butler:gerente` (preâmbulo, paradas, pontos, resumo; `B` é o comando de lá). Chamada pelo nome, `$ARGUMENTS` traz a nota e a ação (`pesquisar`, `funcionalidades`, `furos`, `enxugar`, `estagio <valor>`, `veredito`, `promover`).

## Antes de mexer

Formato livre. Leia a nota, o estágio, as outras notas da ideia (a subpasta dela, se houver), duas ou três ideias parecidas e o modelo de ideia do vault, que é roteiro, não camisa de força: cada nota usa as seções que fazem sentido para o estágio dela.

## O que o usuário pode pedir, em qualquer ordem

- **Pesquisar:** o que já existe de parecido (projetos, repositórios, produtos), o que funciona e o que não. A pesquisa vai sempre pelo agente `butler:pesquisador`, com a nota, as outras notas da ideia e o caminho do vault; o relatório se aplica como o gerente manda (seção 1).
- **Listar funcionalidades,** separando o núcleo do que pode vir depois.
- **Procurar casos difíceis e furos** no fluxo da ideia.
- **Enxugar:** apontar o que sobra ou não teria uso.
- **Promover a projeto.**

## Como as paradas se aplicam

- **Acrescentar uma seção** (funcionalidades, casos difíceis) segue direto. A de pesquisa vem do relatório do agente e mostra o texto antes (gerente, seção 1).
- **Reorganizar, enxugar ou reescrever** a nota mostra a proposta antes. A forma do texto é a da skill `butler:redigir`.
- **Tirar algo da ideia:** quando o usuário mandar remover uma funcionalidade, ela sai da nota e das menções, sem registro de que saiu (rotina de remover do gerente).
- **Pesquisa longa** vai para a nota irmã "<título> - Pesquisa", como o modelo prevê, nascida ao lado da ideia, não no Inbox. Como a ideia passa a ter mais de uma nota, o `CLAUDE.md` pede uma subpasta: criar a subpasta e mover a nota original para ela mostra antes (use `B renomear`, para os links seguirem).

## Estágio e veredito

- Os estágios "viável" e "não viável" só com o veredito do usuário. Você pode dizer o que a pesquisa indica, mas não grava esses estágios nem escreve um veredito por conta própria.
- "Arquiva a ideia" (ou o estágio `arquivada`) é a rotina de arquivar do gerente (`${CLAUDE_PLUGIN_ROOT}/skills/gerente/references/arquivar.md`), que move a nota e marca o estágio junto; nunca marque `arquivada` sem mover.
- Por pedido explícito, marque o estágio (projeto, e viável ou não viável quando o usuário der o veredito) e transcreva na seção "Veredito" o veredito que ele ditar. Transcrever é pedido explícito; inventar não.

### Quando o estágio mora num quadro

Só quando o `type` da nota está em `## Estágio pelo MCP` da nota de regras (`regras.estagio_mcp` no `B situacao`, com `servidor` e `quadro`). Sem a seção, nada muda: o estágio fica no frontmatter.

- **O frontmatter não vale:** nunca grave nem leia lá o campo de estágio. O estágio é o `status` do item no quadro, pelas ferramentas `mcp__<servidor>__<ferramenta>`.
- **Achar o item antes de mover qualquer nota** (o servidor só fica sabendo do caminho novo depois): `itens_buscar` com `quadro` e `nota_vault`. Ele casa por trecho do caminho: vale só o item com `nota_vault` igual ao caminho da nota. Numa ideia com várias notas, procure por cada uma.
  - Nenhum: diga que a ideia ainda não está no quadro e não mude estágio nenhum; o resto do pedido segue.
  - Mais de um: pergunte qual.
- **Escolher o status pelo `papel`**, com `quadro_obter`: o primeiro da lista com o papel certo.

  | Pedido | `papel` |
  |---|---|
  | voltar a ideia | `aberto` |
  | viável | `andamento` |
  | virou projeto | `feito` |
  | não viável, arquivar | `saida` |

  Nenhum status com o papel, ou mais de um `saida`: pergunte qual.
- **Mudar:** `item_mudar_status` com o `id` do item e o `slug` do status, só com o veredito do usuário, como sempre. O "Veredito" continua transcrito na nota.
- **Erro ou servidor ausente:** o que é do vault segue; diga no resumo que o estágio não mudou no quadro e por quê, e anote com `B duvida`.
- Esta skill não cria item no quadro, não edita outro campo nem muda de quem ele é. O desfazer do pedido não volta o status: diga isso no resumo do desfazer.

## Promover a projeto

Segue o `CLAUDE.md`: cria a nota do projeto na pasta de projetos, pelo modelo de projeto, move as notas da ideia para lá (com mais de uma nota, numa subpasta) e muda o estágio para projeto (no quadro, se é lá que ele mora). Move várias notas, então **mostre o plano antes**. O plano diz:

- o título com que cada nota fica;
- para qual delas os links que já existem passam a apontar. Se a nota do projeto for ter o mesmo nome da nota de ideia, diga quantas notas têm link para esse nome e qual nota elas vão abrir depois.

**Não construa o projeto.** A skill termina na nota. Construir é assunto de outra ferramenta.
