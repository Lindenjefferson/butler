# Adaptador: Muse

O vault é uma pasta no Google Drive, e o Muse lê e grava os arquivos `.md` pela API do Drive. Não há script, trava
nem histórico git. Cada seção abaixo é o texto que entra na skill portátil no lugar do que o plugin faz; o texto de
cada uma fica numa linha só, para servir como parágrafo ou como item de lista. As seções que não dependem do
ambiente (`ponto`, `fim`, `conferir`, `sensivel`, `pesquisar`, `conferir_dados`, as formas `_frase` delas,
`duvida_frase`, `duvida_pergunta_frase`, `modo_direto`, `sem_historico_frase`, `lote_frase`, `mudanca_de_fora_frase`,
`conferir_depois_frase`, `so_no_pc`, `fora_do_inbox`, `pessoa_padrao_frase`, `depois_do_fim_frase`, `desfazer_frase`,
`desfazer_triagem`, `liberar_sensivel`, `plano_do_grupo_frase` e `fichar_nome_frase`) são iguais às do adaptador `claude-ai`.

## preambulo

Antes de gravar, baixe a versão atual do `CLAUDE.md` da raiz do vault e da nota `Sistema/Regras do Butler.md` e siga o que elas mandam.

## preambulo_frase

releitura do `CLAUDE.md` e da nota de regras (versão atual, baixada do Drive)

## regras_frase

na nota de regras baixada no preâmbulo

## ler

Leia a nota inteira na versão atual, baixada pelo Drive, e guarde, junto com o texto, o `md5Checksum` e a data de modificação que o Drive informa: são eles que dizem, na hora de gravar, se a nota mudou desde a leitura.

## gravar

Para gravar, edite uma cópia do texto baixado, conferindo que o trecho a trocar aparece uma única vez (se aparecer mais de uma, amplie o trecho); mantenha a quebra de linha (CRLF ou LF) e o UTF-8 do original; antes de enviar, confira que a nota não mudou desde a leitura (se mudou, não sobrescreva: releia e pergunte); grave no mesmo arquivo, com o mesmo ID, nunca como arquivo novo; depois baixe de novo e compare com o que pretendia gravar.

## gravar_frase

edição gravada no mesmo arquivo, mantendo a quebra de linha e o UTF-8 e sem sobrescrever se a nota mudou desde a leitura (aí releia e pergunte)

## gravar_passo

Grave no mesmo arquivo, mantendo a quebra de linha e o UTF-8 e sem sobrescrever se a nota mudou desde a leitura (aí releia e pergunte); depois baixe de novo e compare com o que pretendia gravar

## criar

Para criar uma nota, confira antes se a pasta já tem um arquivo com o mesmo nome, sem diferença de maiúsculas e minúsculas; se tiver, pare e pergunte, sem trocar o nome sozinho nem sobrescrever. A nota nova é um `.md` em UTF-8 dentro da pasta de destino.

## mover

Para mover, troque a pasta-pai do arquivo (`addParents` com o destino e `removeParents` com a origem), sem copiar nem recriar: o ID fica o mesmo, e os `[[links]]` só pelo nome continuam valendo; um link escrito com o caminho da pasta antiga se corrige como num renomear.

## mover_frase

trocando a pasta-pai do arquivo (`addParents` e `removeParents`), sem copiar nem recriar (os `[[links]]` só pelo nome continuam valendo; um link escrito com o caminho da pasta antiga se busca no vault e se corrige um por um)

## renomear

Renomear fora do Obsidian quebra os `[[links]]`: depois de trocar o nome do arquivo (mesmo ID), busque no vault cada forma do nome antigo (`[[Nome]]`, `[[Nome|apelido]]`, `[[Nome#seção]]`, `![[Nome]]` e a forma com caminho) e corrija uma por uma, mantendo apelido e seção; acerte o `title` e o H1 da própria nota quando eram iguais ao nome antigo. Se a busca do Drive não achar os links, leia as notas das pastas do vault à procura deles ou avise que a lista pode estar incompleta. Liste no resumo as notas cujos links mudaram.

## apagar

Apagar é só mandar para a lixeira do Drive: `files update` com `{"trashed": true}`, um item por vez, conferindo que o item ficou com `trashed = true` antes de dizer que foi. Nunca use `files delete`, que é exclusão definitiva, sem lixeira e sem volta. Uma pasta só vai para a lixeira se o usuário a pediu pelo nome ou se o `CLAUDE.md` manda tirar pasta vazia, e só vazia: antes, liste os filhos dela sem filtro (anexos, arquivos que não são nota e os que começam com ponto contam); com algum, deixe a pasta e diga isso. Depois, busque no vault os `[[links]]` para a nota que saiu e tire-os no mesmo pedido, como menção; em nota protegida ou registro vale a regra da nota: a linha fica e o texto deixa de apontar.

## apagar_frase

vai para a lixeira do Drive, um item por vez, por `files update` com `{"trashed": true}`, nunca por `files delete`

## ponto

Nota concluída: não há o que registrar além da própria nota; guarde-a para o resumo do fim, com o que mudou nela (de onde para onde, o que foi completado).

## duvida_frase

na lista de perguntas do fim da resposta

## duvida_pergunta_frase

Anote na lista de perguntas do fim da resposta, junto com a proposta, a pergunta

## fim

Feche com o resumo no formato do gerente: no Direto, uma linha com o que mudou; num Lote ou numa Reforma, o que mudou nota por nota, o que ficou esperando o usuário e como desfazer cada nota (lixeira ou versão anterior), sem prometer desfazer o pedido inteiro. Pergunta que ficou sem resposta porque a conversa seguiu para outro assunto vira uma linha da nota de pendências, pela skill `butler-pendencias`.

## fim_frase

feche com o resumo no formato do gerente

## conferir

Antes de alterar, veja pela nota de regras se a nota é protegida ou de formato rígido; na dúvida, trate como protegida e mostre antes. Depois de gravar, releia a nota e compare com o que pretendia gravar; um achado estranho não se corrige sozinho: pergunte.

## conferir_frase

veja pela nota de regras se ela é protegida ou de formato rígido (na dúvida, trate como protegida) e se tem achado estranho (frontmatter incompleto, link quebrado, dado que contradiz a nota)

## desfazer

Desfazer é nota por nota: o que foi para a lixeira nesta conversa volta com `files update` e `{"trashed": false}`; de outra conversa, a nota apagada volta pela lixeira do Google Drive, e quem a restaura é o usuário: diga o nome e a pasta de onde ela saiu. Uma edição volta a uma versão anterior do histórico de versões do arquivo no Drive, e antes de voltar mostre a versão atual e a que vai voltar. O Drive só guarda as versões por cerca de 30 dias ou 100 versões: uma edição, ou uma reforma que reescreveu a nota inteira, só volta enquanto a versão anterior ainda estiver guardada. Nota movida ou renomeada volta movendo ou renomeando de novo, com os `[[links]]` corrigidos como num renomear, nota por nota e mostrado antes. "Desfaz a última triagem" é desfazer cada nota daquela triagem: se você não sabe quais notas um pedido passado tocou (foi em outra conversa), diga isso e ofereça procurá-las (na nota de novidades, pela data de modificação) antes de mexer; achadas, liste-as e mostre o que volta. Não existe desfazer de um pedido inteiro: diga quais notas voltam e como.

## aprender

O `CLAUDE.md` e a nota de regras só mudam pelo PC, com o Butler: proponha a regra nova e, com o sim do usuário, grave-a como uma linha `[eu]` da nota de pendências, com o texto exato da regra, para ser aplicada no PC. Nunca edite essas duas notas daqui.

## sensivel

Dado sensível (senha, cartão, documento, token): nunca copie o valor para a resposta, para outra nota nem para um resumo; diga a nota, o tipo do dado e a linha, e pergunte se é sensível de verdade.

## pesquisar

Pesquisa na web vai para um subagente só de leitura, se o ambiente tiver um; sem ele, pesquise na própria conversa e dê a fonte e o grau de confiança de cada afirmação.

## conferir_dados

Antes de trocar o texto de uma nota pelo proposto, compare à mão os números, as datas, os links, os nomes, as ressalvas e os comandos da nota com os da proposta: nenhum pode sumir nem mudar sem o usuário ver.

## conferir_dados_frase

conferida à mão: nenhum número, data, link, nome, ressalva ou comando da nota pode sumir nem mudar sem o usuário ver

## diferencas_frase

o que o passo anterior achou de diferente (dado que sumiu ou que entrou)

## reescrever_frase

grave a nota inteira no mesmo arquivo, mantendo a quebra de linha e o UTF-8 e sem sobrescrever se a nota mudou desde a leitura (aí releia e pergunte)

## modo_direto

não existe aqui: mesmo quando o pedido disser "tria sozinho", "sem confirmar" ou "pode seguir direto", ou uma linha de `## Preferências` da nota de regras pedir, mostre o plano de cada grupo e aplique só com o ok do usuário, porque não há histórico completo para desfazer um lote (a lixeira e as versões do Drive voltam nota por nota).

## sem_historico_frase

Como aqui não há histórico completo (a lixeira e as versões do Drive voltam só nota por nota), mostre

## bastidores

Nas respostas ao usuário, nunca mostre IDs do Drive, chamadas da API nem caminhos internos: diga o que ele pode pedir em palavras ("diga *arquiva a ideia X*", "diga *volta a nota X como estava ontem*").

## lote_frase

Mostre antes o plano, com as notas e o que muda em cada uma, e espere o aval, porque aqui não há histórico completo para desfazer um lote (a lixeira e as versões do Drive voltam nota por nota); depois conduza nota por nota, sem parar entre elas.

## mudanca_de_fora_frase

**Mudança feita por fora** (no Obsidian, em outro aparelho) que você notar ao ler: dê um aviso de uma linha para cada uma

## conferir_depois_frase

releia a nota e compare com o que pretendia gravar; com achado estranho (frontmatter incompleto, link quebrado, dado que contradiz a nota)

## so_no_pc

este pedido se faz no PC, com o plugin.

## fora_do_inbox

Gravar fora do Inbox por decisão sua, mesmo numa nota só, também se mostra antes; um pedido explícito que nomeia a nota e o dado continua sendo o aval (seção 4, "Pedido explícito já é o aval").

## pessoa_padrao_frase

a pessoa padrão declarada na nota de regras (`## Pessoa padrão`)

## depois_do_fim_frase

Depois do resumo

## desfazer_frase

**Como desfazer** cada nota (lixeira ou versão anterior), como na seção "Desfazer", sem prometer desfazer o pedido inteiro.

## desfazer_triagem

Desfazer é nota por nota, como na seção "Desfazer" da skill `butler-gerente`: a nota do Inbox volta da lixeira; a nota de destino volta a uma versão anterior, mostrada antes ao lado da atual (o que o usuário mudou nela depois também se perde: diga isso antes), e a que foi criada do zero vai para a lixeira.

## liberar_sensivel

- Alarme falso de dado sensível: liberar o dado se faz só no PC, com o plugin. Com o usuário dizendo que não é sensível, siga com a nota e, com o sim dele, anote numa linha `[eu]` da nota de pendências qual nota e qual linha liberar, nunca o valor.

## plano_do_grupo_frase

grava sem parada à parte (o plano do grupo da triagem já mostra o item e o destino, e o ok do grupo é o sim)

## fichar_nome_frase

roteiro de destino declarado
