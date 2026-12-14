# Fichar

O <!-- acesso: fichar_nome_frase -->modo direto<!-- /acesso --> da triagem: quando a classificação de uma nota já tem destino declarado no `CLAUDE.md` do vault, ela não passa pela decisão normal (pasta própria, "Veja também", nota índice) — vai direto para onde já está combinado. Dois formatos, pelo tipo do destino declarado:

- **Lista compartilhada** (destino sem `<destino>` no caminho, como `Lazer/Filmes para Assistir.md`): a nota vira **uma linha**, como fichar um item num catálogo — é o caso de filme e receita hoje.
- **Nota por assunto** (destino com `<destino>` no caminho, como `Viagens/<destino>.md`): a nota vira uma **seção inteira** numa nota dedicada àquele destino (a cidade, o país, a viagem) — é o caso de viagem hoje. O mecanismo de escrever a seção é o mesmo do roteiro de fundir (`fundir.md`, nesta pasta); a diferença é que aqui o destino já está declarado, então não há dúvida a tirar e <!-- acesso: plano_do_grupo_frase -->nunca para para perguntar<!-- /acesso -->.

<!-- so-plugin -->`B` é o comando da skill `butler:gerente` (`sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/gerente/butler.py"`). <!-- /so-plugin -->A triagem segue este roteiro nota por nota, depois de ler a nota do Inbox inteira. Este roteiro roda dentro do pedido da triagem, depois do preâmbulo dela<!-- so-plugin -->: mesmo token, sem `B inicio` nem `B fim` próprios<!-- /so-plugin -->.

<!-- so-plugin -->
**Nome interno:** por compatibilidade com quem já lê `B situacao` e o `estado.json`, a chave continua `colheita` nesses dois lugares, e o status da linha no registro de links continua `colhido`. Só o nome do roteiro e da seção da nota de regras mudaram, de `colheita` para `fichar`.
<!-- /so-plugin -->

## Quando entra

A triagem passa para cá uma nota do Inbox quando a `classificacao` do frontmatter dela é uma das que a nota de regras declara em `## Listas para fichar` (ou, em vaults mais antigos, `## Listas da colheita` — as duas seções valem<!-- so-plugin -->; `regras.colheita` no `B situacao` traz o resultado das duas juntas, nome mantido por compatibilidade<!-- /so-plugin -->). Qualquer classificação pode ter destino declarado, não só `filme`, `viagem` e `receita`: é o `CLAUDE.md` do vault que decide quais fazem sentido. Nota sem `classificacao` ali declarada (ou sem o campo, de antes do garimpo gravá-lo, ou vinda de outro lugar que não o garimpo) segue o destino normal da triagem, como qualquer nota comum.

**O caminho declarado decide o formato:**
- **Sem `<destino>`** (ex.: `Lazer/Filmes para Assistir.md`): é uma lista compartilhada entre vários itens — siga "Lista compartilhada" abaixo.
- **Com `<destino>`** (ex.: `Viagens/<destino>.md`): é uma nota por assunto — siga "Nota por assunto" abaixo.

Em qualquer um dos dois, **lista ou pasta que não existe:** não é caso para decidir sozinho. A nota de Inbox fica como está (sem fichar, sem apagar) e segue o destino normal da triagem para ela; anote a dúvida <!-- acesso: duvida_frase -->com `B duvida`<!-- /acesso -->, como a triagem já faz para destino incerto — "fichar em `<destino>`" vira a proposta, com a pasta nova (se precisar) na mesma dúvida.

**Linha fora do padrão** em `## Listas para fichar` (uma classificação sem destino claro, ou um caminho com `<` que não seja `<destino>`, como o molde não preenchido): nada vai bater com ela. Diga isso no resumo da triagem e siga sem ela.

## Lista compartilhada

Um filme, uma receita (ou outra classificação do mesmo tipo) vira **uma linha**, no fim da lista ou da seção dela que já tem os itens daquele tipo.

1. **Item repetido:** leia a lista antes de escrever. Se o mesmo item já está nela (o mesmo filme, mesmo com outro link; a mesma receita; ou o equivalente): não grave de novo. A nota do Inbox é apagada do mesmo jeito, e o registro de links (se houver) recebe destino "já estava em `<lista>`".
2. **Conferir antes de tocar:** <!-- acesso: conferir_frase -->`B conferir "<lista>"`<!-- /acesso -->, como todo toque do gerente (seção 5 dele). Achado estranho: não grave aquele item, deixe a nota do Inbox como está, siga com as outras e pergunte no fim.
3. **Reler a lista logo antes de escrever.** Se ela mudou desde que você a leu (o usuário pode estar com ela aberta no Obsidian), não sobrescreva: releia, confira o item repetido de novo e escreva sobre o texto novo. Nunca grave por cima de uma versão antiga.
4. **Escrever o item**, só acrescentando:
   - Siga a forma que a lista já tem (linha, tabela, seção por tipo). Lista vazia ou nova: uma linha `- **<nome>**: <uma frase>. [<site ou autor>](<url_canonica>)`. A URL fica sempre na linha: é por ela que um fichamento futuro reconhece o item repetido.
   - A frase diz só o que a nota do Inbox já tinha: no filme, o ano e por que foi indicado; na receita, os ingredientes principais e o tempo; em outra classificação, o que fizer sentido para aquela lista. Não pesquise de novo nem invente dados além do que a nota já trouxe.
   - Sem data no texto, se o `CLAUDE.md` pedir assim: a data vai no `updated` da lista. Atualize o `updated`.
   - Nota protegida: acrescentar um item segue direto. Formato rígido: siga a regra da nota à risca.
5. **Apagar a nota do Inbox.** O conteúdo dela já está, condensado, na linha que acabou de ser gravada. Não é uma parada de "perda de informação": é o fim esperado deste <!-- acesso: fichar_nome_frase -->modo<!-- /acesso -->.

## Nota por assunto

Uma viagem (ou outra classificação com `<destino>` no caminho) vira uma **seção inteira**, não uma linha — o conteúdo inteiro da nota do Inbox, igual ao que o roteiro de fundir faz ao unir duas notas, só que <!-- acesso: plano_do_grupo_frase -->sem pedir confirmação<!-- /acesso -->, porque o destino já está declarado.

1. **Achar a nota do destino:** o destino é a cidade, o país ou a viagem que a nota do Inbox cita; procure, na pasta declarada, a nota cujo título bate. Uma só bate: é ela.
2. **Destino ambíguo** (duas notas podem bater) ou **o conteúdo não diz onde é:** vira a dúvida descrita em "Quando entra" — não adivinhe.
3. **A nota do destino já existe:** <!-- acesso: conferir_frase -->`B conferir` nela<!-- /acesso -->, releia por último (mesma regra de não sobrescrever versão antiga) e acrescente uma seção nova, no fim ou perto de uma seção parecida, com o conteúdo inteiro da nota do Inbox (não resuma), na forma da skill `butler:redigir`: a trilha de garimpo sai, os dados e os links ficam. Acrescente a URL de origem ao `source` da nota de destino (vira lista), se ainda não estiver lá.
4. **A nota do destino ainda não existe:** crie-a nesse caminho, pelas regras de nota do `CLAUDE.md` (frontmatter, "Veja também", registro na nota índice), com o conteúdo da nota do Inbox como base — é a mesma operação de mover uma nota comum do Inbox para um destino já claro, que a triagem já faz sem parar.
5. **Apagar a nota do Inbox.** O conteúdo inteiro dela já está na seção nova (ou ela virou a nota nova, movida) — não é perda de informação.

## O que a triagem faz depois

Para cada nota fichada (ou "já estava"):

- atualiza o status da linha do registro de links (se houver) para `colhido`, com o título do destino em texto, sem link, no campo de destino; num "já estava" (só na lista compartilhada), o destino diz "já estava em `<lista>`";
- <!-- so-plugin -->inclui no `B ponto` daquela nota o destino (criado ou alterado) e a nota índice, se mudou (<!-- /so-plugin -->a nota do Inbox <!-- acesso: apagar_frase -->já saiu pelo `B apagar` do gerente, com o ponto dela<!-- /acesso --><!-- so-plugin -->)<!-- /so-plugin -->;
<!-- so-plugin -->
- no JSON do `B fim` da triagem: o destino em `notas` (`"acao": "alterada"`, ou `"criada"` para destino novo) e a nota do Inbox apagada (`"acao": "apagada", "de": "Inbox/<título>.md"`);
<!-- /so-plugin -->
- no resumo final da triagem, junta os fichados numa linha só: "Fichados: 2 filmes em `<lista>`, 1 seção em `<nota de viagem>`; 1 já estava".

<!-- acesso: desfazer_triagem -->
"Desfaz a última triagem" desfaz o fichamento junto: o item sai da lista ou a seção some da nota, a nota criada do zero some (ou volta a existir só com o que tinha antes), a nota do Inbox volta, e uma edição que o usuário fez depois em outro trecho do destino fica.
<!-- /acesso -->

<!-- so-plugin -->
## Sem histórico

Gravar fora do Inbox é alterar (ou criar) uma nota fora dele. Sem o histórico funcionando (`historico_ok: false` no preâmbulo da triagem), mostre o item e o destino antes de gravar e espere o sim, como manda o modo sem histórico do gerente.
<!-- /so-plugin -->
