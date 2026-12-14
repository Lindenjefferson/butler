---
name: pendencias
description: Dona da nota de pendências do vault. Guarda o que ficou para depois ("deixa na fila", "depois a gente faz", "anota pra depois"), o que você mandar pôr como a fazer ("coloca na minha lista de tarefas") e as perguntas do Butler que ficaram sem resposta, marca o que está em andamento ("tô fazendo X"), responde o que está pendente ("ficou algo pendente?", "o que ficou pra trás?", "o que eu tô fazendo?") e tira o item quando ele foi feito ou abandonado. Use num vault do Butler; nos repositórios de código, as pendências são de outra ferramenta.
---

# Pendências do vault

A nota é a de `pendencias` em `## Caminhos` de `Sistema/Regras do Butler.md`, de formato rígido.<!-- so-plugin --> Só esta skill e o `fim` do gerente, que grava a pergunta sem resposta há mais de 7 dias, mexem nela. `B` é o comando do `butler:gerente`.<!-- /so-plugin -->

## Formato

Uma linha por item, na seção `## Itens`:

```
- [ ] [eu] texto com o contexto mínimo para retomar (desde AAAA-MM-DD)
- [ ] [claude] próximo passo do Claude (depois de: …) (desde AAAA-MM-DD)
- [ ] [eu] testar [[Nota#Seção]] (fazendo) (desde AAAA-MM-DD)
```

- `[eu]` é do usuário ou de terceiros; `[claude]` é um próximo passo do Claude.
- Marcadores no fim, entre parênteses, nesta ordem: `(depois de: …)` (dependência), `(de: <projeto>)` (recado de outro projeto), `(fazendo)` (em andamento) e, por último e sempre, `(desde AAAA-MM-DD)` (a data em que entrou). Os outros são opcionais. Um prazo vai no texto do item.
- Item sobre uma nota leva o `[[link]]` dela, com `#seção` quando for um trecho, em vez de copiar o conteúdo<!-- so-plugin -->: a conferência acusa o link quando a nota some<!-- /so-plugin -->.
- No vault não existe `[x]`: feito ou desistência tira a linha.

## Entrar na fila

O que entra: o que o usuário mandar deixar para depois e as perguntas do Butler que ficaram sem resposta porque ele seguiu para outro assunto ou disse "depois". Enquanto a conversa ainda está na pergunta, ela não entra. Entra também o que o usuário mandar pôr como a fazer, por pedido explícito. Nunca espelhe uma lista que já existe em outra nota: entra o item que o usuário nomear, com o link para a origem.<!-- so-plugin --> A pergunta do Butler sem resposta há mais de 7 dias entra sozinha, pelo `fim`, como `[eu]` com a proposta e o link da nota.<!-- /so-plugin -->

1. <!-- acesso: preambulo -->Preâmbulo do gerente.<!-- /acesso -->
2. Acrescente a linha no fim de `## Itens`. É acréscimo: segue direto.
3. <!-- acesso: gravar_passo -->`B fim --arquivos <nota>`<!-- /acesso -->, e confirme em uma linha.

## Fazendo

"Tô fazendo X", "comecei X": a linha ganha `(fazendo)`. "Parei", "deixa pra depois": o marcador sai e a linha fica. Se o item ainda não está na nota, entra já com o marcador. Não é parada (nada se perde): <!-- acesso: preambulo_frase -->preâmbulo<!-- /acesso -->, <!-- acesso: gravar_frase -->edição<!-- /acesso -->, <!-- so-plugin -->`B fim --arquivos <nota>`, <!-- /so-plugin -->e uma linha de confirmação.

## Consultar

"Ficou algo pendente?" é leitura<!-- so-plugin -->: sem preâmbulo<!-- /so-plugin -->. Leia a nota e responda primeiro o que está `(fazendo)`, depois o resto agrupado por assunto, com a dependência quando houver. "O que eu tô fazendo?" traz só as linhas com `(fazendo)`. Nota vazia: diga que não há pendências.

## Sair da fila

- Quando o usuário disser que foi feito ou que desistiu, a linha sai sem deixar marca.<!-- so-plugin --> O histórico guarda o que saiu.<!-- /so-plugin -->
- **Nunca tire um item por achar que foi resolvido:** pergunte.
- A exceção é a pergunta do próprio Butler: quando o usuário responde, a linha dela sai.
- Mudar ou tirar a linha: <!-- acesso: preambulo_frase -->preâmbulo<!-- /acesso -->, <!-- acesso: gravar_frase -->edição<!-- /acesso --><!-- so-plugin -->, `B fim --arquivos <nota>`<!-- /so-plugin -->.

<!-- so-plugin -->
## O que já estava na memória do Claude

Itens de fila guardados na memória do Claude passam para a nota na preparação do vault (skill `butler:preparar`), com o sim do usuário. A memória só é apagada com o sim.
<!-- /so-plugin -->
