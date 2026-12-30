---
name: novidades
description: Dona da nota de novidades do vault. Guarda o que a triagem moveu do Inbox para o destino final recentemente, agrupado por assunto/pasta, para o usuário revisar o conteúdo sem abrir nota por nota. Responde "o que é novidade?", "o que foi triado recentemente?" e tira o item quando o usuário disser que já viu. A triagem acrescenta sozinha; o usuário também pode pedir ("adiciona na lista de novidades", "joga no novidades o que triamos hoje") e tirar ("já vi", "já vi tudo", "remove da lista de novidades").
---

# Novidades do vault

A nota é a de `novidades` em `## Caminhos` de `Sistema/Regras do Butler.md`, de formato rígido. A `butler:triagem` acrescenta a cada nota movida; esta skill responde, acrescenta por pedido explícito do usuário e remove pelo aviso dele.<!-- so-plugin --> `B` é o comando do `butler:gerente`.<!-- /so-plugin -->

## Formato

Seção `## Itens`, com um subtítulo por nota de destino (`### [[Nota de destino]]`) e, dentro dele, uma linha por nota triada que foi para ali:

```
- (nome original, se diferente do destino) — resumo de 1 frase do que entrou (desde AAAA-MM-DD)
```

- O subtítulo é o link para onde o conteúdo foi: a nota nova, ou a lista/nota que recebeu a linha ou a seção. Mais de uma nota triada para o mesmo destino vira mais de uma linha, sob o mesmo subtítulo — nunca repita o subtítulo.
- O nome original entre parênteses só aparece quando é diferente do título do destino; sem ele, a linha vai direto `- resumo de 1 frase (desde AAAA-MM-DD)`, sem o travessão solto.
- O resumo é a mesma frase curta que a triagem já escreveu ao mover a nota — sem reler nada de novo só para preencher esta nota.
- Subtítulo sem nenhum item (porque todos saíram) é removido.

## Entrar

- **Pela triagem,** logo depois de mover uma nota<!-- so-plugin --> (ver o passo dela no `skills/triagem/SKILL.md`)<!-- /so-plugin -->. A escrita entra no mesmo pedido<!-- so-plugin --> e no mesmo `B ponto` daquela nota<!-- /so-plugin -->. O que ela fichou pelo MCP não entra: aparece no site.
- **Por pedido explícito do usuário,** para o que já está numa nota do vault: <!-- acesso: preambulo_frase -->preâmbulo do gerente<!-- /acesso -->, uma linha sob o subtítulo da nota (`### [[Nota]]`, ou `### [[Nota#Seção]]` quando ele nomear um trecho), com um resumo de 1 frase tirado da nota, <!-- acesso: gravar_frase -->`B fim --arquivos <nota>`<!-- /acesso -->.<!-- so-plugin --> "O que triamos hoje" sai de `B pedidos --desde hoje`.<!-- /so-plugin --> É acréscimo: segue direto.
- O que não é uma nota do vault (uma coisa a fazer, uma ideia solta) não entra aqui: ofereça, em uma linha, guardar como pendência (`butler:pendencias`).
- Outra skill nunca acrescenta por conta própria.

## Consultar

"O que é novidade?", "o que foi triado recentemente?", "o que mudou essa semana?" é leitura<!-- so-plugin -->: sem preâmbulo<!-- /so-plugin -->. Leia a nota e responda agrupada por nota de destino — o nome da nota, e os itens dela como subtópico — para ficar fácil de ver o que falta ler. Nota vazia: diga que não há novidades.

## Sair

- O usuário diz que já viu um item, um assunto (a seção inteira) "já vi tudo" ou "pode limpar tudo": a(s) linha(s) saem sem deixar marca.<!-- so-plugin --> O histórico guarda o que saiu.<!-- /so-plugin -->
- **Nunca tire um item por achar que o usuário já deve ter visto:** pergunte ou espere o aviso dele.
- Tirar a(s) linha(s): <!-- acesso: preambulo_frase -->preâmbulo do gerente<!-- /acesso -->, <!-- acesso: gravar_frase -->edição<!-- /acesso --><!-- so-plugin -->, `B fim --arquivos <nota>`<!-- /so-plugin -->.
