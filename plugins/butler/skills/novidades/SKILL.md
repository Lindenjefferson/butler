---
name: novidades
description: Dona da nota de novidades do vault. Guarda o que a triagem moveu do Inbox para o destino final recentemente, agrupado por assunto/pasta, para o usuário revisar o conteúdo sem abrir nota por nota. Responde "o que é novidade?", "o que foi triado recentemente?" e tira o item quando o usuário disser que já viu. Só a skill `butler:triagem` acrescenta itens; não use para registrar nada a pedido direto do usuário.
---

# Novidades do vault

A nota é a de `novidades` em `## Caminhos` de `Sistema/Regras do Butler.md`, de formato rígido. Só a skill `butler:triagem` acrescenta itens; esta skill só lê, responde e remove pelo aviso do usuário. `B` é o comando do `butler:gerente`.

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

Só a skill `butler:triagem` acrescenta, logo depois de mover uma nota (ver o passo dela no `skills/triagem/SKILL.md`). A escrita entra no mesmo pedido e no mesmo `B ponto` daquela nota — não abre um pedido próprio. Nunca acrescente por pedido direto do usuário ou de outra skill: isso descaracteriza a nota como "o que a triagem trouxe".

## Consultar

"O que é novidade?", "o que foi triado recentemente?", "o que mudou essa semana?" é leitura: sem preâmbulo. Leia a nota e responda agrupada por nota de destino — o nome da nota, e os itens dela como subtópico — para ficar fácil de ver o que falta ler. Nota vazia: diga que não há novidades.

## Sair

- O usuário diz que já viu um item, um assunto (a seção inteira) ou "pode limpar tudo": a(s) linha(s) saem sem deixar marca. O histórico guarda o que saiu.
- **Nunca tire um item por achar que o usuário já deve ter visto:** pergunte ou espere o aviso dele.
- Tirar a(s) linha(s): preâmbulo do gerente, edição, `B fim --arquivos <nota>`.
