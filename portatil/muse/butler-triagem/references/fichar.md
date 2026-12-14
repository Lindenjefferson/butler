# Fichar

O roteiro de destino declarado da triagem: quando a classificação de uma nota já tem destino declarado no `CLAUDE.md` do vault, ela não passa pela decisão normal (pasta própria, "Veja também", nota índice) — vai direto para onde já está combinado. Dois formatos, pelo tipo do destino declarado:

- **Lista compartilhada** (destino sem `<destino>` no caminho, como `Lazer/Filmes para Assistir.md`): a nota vira **uma linha**, como fichar um item num catálogo — é o caso de filme e receita hoje.
- **Nota por assunto** (destino com `<destino>` no caminho, como `Viagens/<destino>.md`): a nota vira uma **seção inteira** numa nota dedicada àquele destino (a cidade, o país, a viagem) — é o caso de viagem hoje. O mecanismo de escrever a seção é o mesmo do roteiro de fundir (`fundir.md`, nesta pasta); a diferença é que aqui o destino já está declarado, então não há dúvida a tirar e grava sem parada à parte (o plano do grupo da triagem já mostra o item e o destino, e o ok do grupo é o sim).

A triagem segue este roteiro nota por nota, depois de ler a nota do Inbox inteira. Este roteiro roda dentro do pedido da triagem, depois do preâmbulo dela.

## Quando entra

A triagem passa para cá uma nota do Inbox quando a `classificacao` do frontmatter dela é uma das que a nota de regras declara em `## Listas para fichar` (ou, em vaults mais antigos, `## Listas da colheita` — as duas seções valem). Qualquer classificação pode ter destino declarado, não só `filme`, `viagem` e `receita`: é o `CLAUDE.md` do vault que decide quais fazem sentido. Nota sem `classificacao` ali declarada (ou sem o campo, de antes do garimpo gravá-lo, ou vinda de outro lugar que não o garimpo) segue o destino normal da triagem, como qualquer nota comum.

**O caminho declarado decide o formato:**
- **Sem `<destino>`** (ex.: `Lazer/Filmes para Assistir.md`): é uma lista compartilhada entre vários itens — siga "Lista compartilhada" abaixo.
- **Com `<destino>`** (ex.: `Viagens/<destino>.md`): é uma nota por assunto — siga "Nota por assunto" abaixo.

Em qualquer um dos dois, **lista ou pasta que não existe:** não é caso para decidir sozinho. A nota de Inbox fica como está (sem fichar, sem apagar) e segue o destino normal da triagem para ela; anote a dúvida na lista de perguntas do fim da resposta, como a triagem já faz para destino incerto — "fichar em `<destino>`" vira a proposta, com a pasta nova (se precisar) na mesma dúvida.

**Linha fora do padrão** em `## Listas para fichar` (uma classificação sem destino claro, ou um caminho com `<` que não seja `<destino>`, como o molde não preenchido): nada vai bater com ela. Diga isso no resumo da triagem e siga sem ela.

## Lista compartilhada

Um filme, uma receita (ou outra classificação do mesmo tipo) vira **uma linha**, no fim da lista ou da seção dela que já tem os itens daquele tipo.

1. **Item repetido:** leia a lista antes de escrever. Se o mesmo item já está nela (o mesmo filme, mesmo com outro link; a mesma receita; ou o equivalente): não grave de novo. A nota do Inbox é apagada do mesmo jeito, e o registro de links (se houver) recebe destino "já estava em `<lista>`".
2. **Conferir antes de tocar:** veja pela nota de regras se ela é protegida ou de formato rígido (na dúvida, trate como protegida), como todo toque do gerente (seção 5 dele). Achado estranho: não grave aquele item, deixe a nota do Inbox como está, siga com as outras e pergunte no fim.
3. **Reler a lista logo antes de escrever.** Se ela mudou desde que você a leu (o usuário pode estar com ela aberta no Obsidian), não sobrescreva: releia, confira o item repetido de novo e escreva sobre o texto novo. Nunca grave por cima de uma versão antiga.
4. **Escrever o item**, só acrescentando:
   - Siga a forma que a lista já tem (linha, tabela, seção por tipo). Lista vazia ou nova: uma linha `- **<nome>**: <uma frase>. [<site ou autor>](<url_canonica>)`. A URL fica sempre na linha: é por ela que um fichamento futuro reconhece o item repetido.
   - A frase diz só o que a nota do Inbox já tinha: no filme, o ano e por que foi indicado; na receita, os ingredientes principais e o tempo; em outra classificação, o que fizer sentido para aquela lista. Não pesquise de novo nem invente dados além do que a nota já trouxe.
   - Sem data no texto, se o `CLAUDE.md` pedir assim: a data vai no `updated` da lista. Atualize o `updated`.
   - Nota protegida: acrescentar um item segue direto. Formato rígido: siga a regra da nota à risca.
5. **Apagar a nota do Inbox.** O conteúdo dela já está, condensado, na linha que acabou de ser gravada. Não é uma parada de "perda de informação": é o fim esperado deste modo.

## Nota por assunto

Uma viagem (ou outra classificação com `<destino>` no caminho) vira uma **seção inteira**, não uma linha — o conteúdo inteiro da nota do Inbox, igual ao que o roteiro de fundir faz ao unir duas notas, só que grava sem parada à parte (o plano do grupo da triagem já mostra o item e o destino, e o ok do grupo é o sim), porque o destino já está declarado.

1. **Achar a nota do destino:** o destino é a cidade, o país ou a viagem que a nota do Inbox cita; procure, na pasta declarada, a nota cujo título bate. Uma só bate: é ela.
2. **Destino ambíguo** (duas notas podem bater) ou **o conteúdo não diz onde é:** vira a dúvida descrita em "Quando entra" — não adivinhe.
3. **A nota do destino já existe:** veja pela nota de regras se ela é protegida ou de formato rígido (na dúvida, trate como protegida), releia por último (mesma regra de não sobrescrever versão antiga) e acrescente uma seção nova, no fim ou perto de uma seção parecida, com o conteúdo inteiro da nota do Inbox (não resuma), na forma da skill `butler-redigir`: a trilha de garimpo sai, os dados e os links ficam. Acrescente a URL de origem ao `source` da nota de destino (vira lista), se ainda não estiver lá.
4. **A nota do destino ainda não existe:** crie-a nesse caminho, pelas regras de nota do `CLAUDE.md` (frontmatter, "Veja também", registro na nota índice), com o conteúdo da nota do Inbox como base — é a mesma operação de mover uma nota comum do Inbox para um destino já claro, que a triagem já faz sem parar.
5. **Apagar a nota do Inbox.** O conteúdo inteiro dela já está na seção nova (ou ela virou a nota nova, movida) — não é perda de informação.

## O que a triagem faz depois

Para cada nota fichada (ou "já estava"):

- atualiza o status da linha do registro de links (se houver) para `colhido`, com o título do destino em texto, sem link, no campo de destino; num "já estava" (só na lista compartilhada), o destino diz "já estava em `<lista>`";
- a nota do Inbox vai para a lixeira do Drive, um item por vez, por `files update` com `{"trashed": true}`, nunca por `files delete`;
- no resumo final da triagem, junta os fichados numa linha só: "Fichados: 2 filmes em `<lista>`, 1 seção em `<nota de viagem>`; 1 já estava".

Desfazer é nota por nota: o que foi para a lixeira nesta conversa volta com `files update` e `{"trashed": false}`; de outra conversa, a nota apagada volta pela lixeira do Google Drive, e quem a restaura é o usuário: diga o nome e a pasta de onde ela saiu. Uma edição volta a uma versão anterior do histórico de versões do arquivo no Drive, e antes de voltar mostre a versão atual e a que vai voltar. O Drive só guarda as versões por cerca de 30 dias ou 100 versões: uma edição, ou uma reforma que reescreveu a nota inteira, só volta enquanto a versão anterior ainda estiver guardada. Nota movida ou renomeada volta movendo ou renomeando de novo, com os `[[links]]` corrigidos como num renomear, nota por nota e mostrado antes. "Desfaz a última triagem" é desfazer cada nota daquela triagem: se você não sabe quais notas um pedido passado tocou (foi em outra conversa), diga isso e ofereça procurá-las (na nota de novidades, pela data de modificação) antes de mexer; achadas, liste-as e mostre o que volta. Não existe desfazer de um pedido inteiro: diga quais notas voltam e como.
