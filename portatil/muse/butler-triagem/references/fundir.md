# Fundir

Quando o garimpo acha, ao escrever uma nota nova, que o mesmo assunto já tem nota em outro lugar do vault (fora do Inbox), ele não funde sozinho: cria a nota no Inbox normalmente, com `relacionada: "[[Nome da nota]]"` no frontmatter, e deixa a decisão para a triagem. É aqui que ela é tomada.

A triagem segue este roteiro nota por nota. Este roteiro roda dentro do pedido da triagem, depois do preâmbulo dela.

## Por que isso nunca é automático

O roteiro de fichar (`fichar.md`, nesta pasta) grava sem parada à parte (o plano do grupo da triagem já mostra o item e o destino, e o ok do grupo é o sim), porque o destino de cada classificação já está declarado de antemão em `## Listas para fichar` — não há julgamento a fazer, só aplicar a regra. Aqui é diferente: "mesmo assunto" é uma leitura de conteúdo, por busca de nome (regra 1 de "Onde cada nota vai" do garimpo), que pode estar errada — duas notas podem parecer do mesmo assunto e não serem, ou serem do mesmo assunto mas merecerem ficar separadas (histórico diferente, pessoa diferente, nível de detalhe diferente). Por isso a regra do gerente trata unir como "perda de sentido": **sempre para antes** — a não ser que o usuário já tenha confirmado esse exato tipo de fusão antes e isso esteja em `## Exceções aprendidas` na nota de regras do vault (ex.: sempre unir notas `relacionada: "[[X]]"` a X, sem perguntar de novo); uma exceção aprendida vale como esse "sempre" já dado.

## Quando entra

A triagem passa para cá toda nota do Inbox que tiver o campo de relacionada (o `CLAUDE.md` do vault define o nome do campo, normalmente `relacionada: "[[Nome da nota]]"`). No modo com plano, **Propor** é a linha ❓ da nota no plano do grupo, e **Aplicar** roda no pedido do próprio grupo quando o usuário citar a nota ("une a 5"). Sem resposta, a nota fica no Inbox e a dúvida é anotada na lista de perguntas do fim da resposta. Duas chamadas possíveis:

1. **Propor** (durante a passada normal da triagem, nota por nota): monte a proposta e anote a dúvida na lista de perguntas do fim da resposta, como a triagem já faz para todo destino incerto. A nota de Inbox não é tocada ainda — ela continua lá até o usuário responder.
2. **Aplicar** (num pedido novo, depois que o usuário respondeu as perguntas do fim de uma triagem): executa de fato a decisão que o usuário deu para aquela dúvida.

## Propor

1. Leia a nota apontada por `relacionada` e a nota do Inbox inteiras.
2. Monte a proposta: qual seção a nota do Inbox viraria (o título dela, sem o "Conteúdo original"/"Aprofundamento" como títulos — adapte ao estilo da nota de destino, na forma da skill `butler-redigir`, sem a trilha de garimpo) e onde ela entraria (fim da nota, ou perto de uma seção parecida, se houver).
3. Dúvida no meio do trabalho: guarde a nota, a pergunta e o que você faria, e siga com as outras; as dúvidas vão juntas numa lista no fim da resposta, porque não há onde guardá-las entre conversas.
4. Se a nota do Inbox também precisar de uma subpasta nova para ficar separada (um projeto que passa a ter duas notas, por exemplo), isso entra na mesma dúvida, como a triagem já faz.

## Aplicar, depois do sim

Só roda quando o usuário já respondeu que sim, nesta dúvida específica (nunca por conta própria):

1. **Conferir antes de tocar:** veja pela nota de regras se ela é protegida ou de formato rígido (na dúvida, trate como protegida), como todo toque do gerente. Nota protegida ou de formato rígido: siga a regra dela à risca; nota de formato livre, mantenha o estilo que ela já tem.
2. **Reler a nota relacionada logo antes de escrever.** Mudou desde que você leu: releia e funda sobre o texto novo.
3. **Escrever a seção nova**, no fim da nota ou perto de uma seção parecida, com o conteúdo inteiro da nota do Inbox (não um resumo de uma linha — isso é o que diferencia do roteiro de fichar), na forma da skill `butler-redigir`: a trilha de garimpo sai, os dados e os links ficam. Sem data no texto, se o `CLAUDE.md` pedir assim: atualize só o `updated`. Acrescente a URL de origem ao `source` da nota relacionada (vira lista), se ainda não estiver lá.
4. **Apagar a nota do Inbox.** O conteúdo dela já está, inteiro, na seção nova — não é perda de informação, é o fim esperado da fusão que o usuário acabou de confirmar.
Apagar é só mandar para a lixeira do Drive: `files update` com `{"trashed": true}`, um item por vez, conferindo que o item ficou com `trashed = true` antes de dizer que foi. Nunca use `files delete`, que é exclusão definitiva, sem lixeira e sem volta. Uma pasta só vai para a lixeira se o usuário a pediu pelo nome ou se o `CLAUDE.md` manda tirar pasta vazia, e só vazia: antes, liste os filhos dela sem filtro (anexos, arquivos que não são nota e os que começam com ponto contam); com algum, deixe a pasta e diga isso. Depois, busque no vault os `[[links]]` para a nota que saiu e tire-os no mesmo pedido, como menção; em nota protegida ou registro vale a regra da nota: a linha fica e o texto deixa de apontar.
5. **Registro de links**, se a nota do Inbox vier de um link: o destino da linha passa a ser o título da nota relacionada, status conforme a regra da nota do registro para "movida/unida".

## Com o não

A nota do Inbox segue como nota nova (tira o campo `relacionada`) e é triada pelo caminho normal — pasta pelo `CLAUDE.md`, "Veja também" com um link para a nota relacionada (as duas ficam, uma ligada à outra).

## Como desfazer

Desfazer é nota por nota: o que foi para a lixeira nesta conversa volta com `files update` e `{"trashed": false}`; de outra conversa, a nota apagada volta pela lixeira do Google Drive, e quem a restaura é o usuário: diga o nome e a pasta de onde ela saiu. Uma edição volta a uma versão anterior do histórico de versões do arquivo no Drive, e antes de voltar mostre a versão atual e a que vai voltar. O Drive só guarda as versões por cerca de 30 dias ou 100 versões: uma edição, ou uma reforma que reescreveu a nota inteira, só volta enquanto a versão anterior ainda estiver guardada. Nota movida ou renomeada volta movendo ou renomeando de novo, com os `[[links]]` corrigidos como num renomear, nota por nota e mostrado antes. "Desfaz a última triagem" é desfazer cada nota daquela triagem: se você não sabe quais notas um pedido passado tocou (foi em outra conversa), diga isso e ofereça procurá-las (na nota de novidades, pela data de modificação) antes de mexer; achadas, liste-as e mostre o que volta. Não existe desfazer de um pedido inteiro: diga quais notas voltam e como.
