# Trava ocupada e vault sem histórico

O que o preâmbulo do gerente (seção 3) faz nos casos raros.

## Trava ocupada (saída 3)

**Saída 3, trava ocupada:** outro pedido está em andamento no vault. Diga qual (`rotulo`, `minutos_parada`) e pergunte se espera ou para. Nunca force. Se parecer uma sessão que caiu (horas parada, sessão que não existe mais, ou `corrompida: true`), rode `B situacao`, diga onde o pedido parou (`pontos_do_pedido_em_andamento`: as notas já concluídas) e só rode `B liberar-trava --forcar` depois de um sim. Depois, continuar o que faltou é um pedido novo. Se a resposta trouxer `trava_abandonada_por_prazo` preenchido, o `inicio` já liberou essa trava sozinho (o `## Modo sem supervisão` do vault declara isso) — não é uma parada, mas diga em uma linha qual pedido foi abandonado e há quanto tempo, para constar.

## Trabalho sem ponto numa retomada (`--continuando`)

Se você escreveu uma nota e ainda não rodou o `B ponto` dela quando precisar chamar `inicio` de novo (ex.: a escrita e o ponto ficaram em mensagens diferentes e algo interrompeu entre as duas), passe `--continuando "<nota>"` nesse `inicio`: sem isso, o git não distingue o seu próprio trabalho ainda sem ponto de uma mudança de fora, e a nota vira um ponto de "mudança de fora" em vez de ficar esperando o seu `B ponto`.

## Vault sem histórico (`historico_ok: false`)

**`historico_ok: false`:** diga em uma linha, com o `motivo`, que o vault está sem histórico. Até isso mudar, mostre antes de mover ou alterar várias notas, como a regra de hoje manda. As paradas da seção 4 continuam valendo. Não grave pontos (o `ponto` sai com código 4) e não ofereça desfazer no resumo. A exceção é o `butler:preparar`, que cria a nota de regras e então grava com o mesmo token. Ofereça rodar o `butler:preparar` para qualquer motivo, menos dentro do próprio `preparar`. Se o motivo for a nota de regras que sumiu, não a recrie você mesmo: o `preparar` a restaura do histórico.
