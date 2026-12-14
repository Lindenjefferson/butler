# Adaptador: claude-ai

Para qualquer conversa da conta do claude.ai (o Duet incluído), com o vault alcançado pelas ferramentas do Vault MCP;
os nomes das ferramentas e dos erros são o contrato daquele projeto. Não há script, trava nem histórico git. Cada
seção abaixo é o texto que entra na skill portátil no lugar do que o plugin faz; o texto de cada uma fica numa linha
só, para servir como parágrafo ou como item de lista. As seções que não dependem do ambiente (`ponto`, `fim`,
`conferir`, `sensivel`, `pesquisar`, `conferir_dados`, as formas `_frase` delas, `duvida_frase`,
`duvida_pergunta_frase`, `modo_direto`, `sem_historico_frase`, `lote_frase`, `mudanca_de_fora_frase`,
`conferir_depois_frase`, `so_no_pc`, `fora_do_inbox`, `pessoa_padrao_frase`, `depois_do_fim_frase`, `desfazer_frase`,
`desfazer_triagem`, `liberar_sensivel`, `plano_do_grupo_frase` e `fichar_nome_frase`) são iguais às do adaptador `muse`.

## preambulo

Primeiro, confira se as ferramentas do Vault MCP (`ler_regras`, `ler_nota`, `editar_trecho` e as demais) estão nesta conversa. Sem elas, diga em uma linha que daqui não alcança o vault e ofereça o texto pronto para o usuário anotar depois; nunca grave por outro conector. Com elas, chame `ler_regras` antes de gravar e siga o `CLAUDE.md` e a nota de regras que ela devolve.

## preambulo_frase

`ler_regras` (sem as ferramentas do Vault MCP na conversa, não grave: ofereça o texto pronto)

## regras_frase

na nota de regras que `ler_regras` devolveu

## ler

Leia a nota inteira com `ler_nota` e guarde a `versao` que ela devolve: toda troca de conteúdo exige essa `versao`. Se a resposta for `CAMINHO_AMBIGUO`, há mais de uma nota com esse caminho: pergunte ao usuário qual delas.

## gravar

Edite com `editar_trecho`, mandando a `versao` lida e um trecho exato que aparece uma vez só; `substituir_conteudo` fica para a reforma da nota inteira. `CONFLITO`: a nota mudou desde a leitura; não insista: releia com `ler_nota` e pergunte. `TRECHO_NAO_UNICO`: amplie o trecho até ele aparecer uma vez só. `PROTEGIDA`: a nota só muda pelo PC; diga isso em uma linha. `TRECHO_AUSENTE`: o trecho não está mais na nota; releia com `ler_nota` e pergunte. `CODIFICACAO`: a nota não é UTF-8 e não muda por aqui; pare e diga isso ao usuário. `RECONECTAR`: peça ao usuário para reconectar o Vault MCP, sem gravar por outro caminho. Depois de gravar, releia e compare com o que pretendia gravar.

## gravar_frase

edição gravada com `editar_trecho` e a `versao` lida (em `CONFLITO`, não insista: releia e pergunte)

## gravar_passo

Grave com `editar_trecho` e a `versao` lida (em `CONFLITO`, não insista: releia e pergunte); depois releia com `ler_nota` e compare com o que pretendia gravar

## criar

Crie com `criar_nota`. `JA_EXISTE` é parada: a pasta já tem uma nota com esse nome, e a resposta aponta qual; mostre ao usuário e pergunte, sem trocar o nome sozinho.

## mover

Mova com `mover`: o ID fica o mesmo, e os `[[links]]` só pelo nome continuam valendo; um link escrito com o caminho da pasta antiga se acha com `buscar` e se corrige com `editar_trecho`.

## mover_frase

com `mover` (os `[[links]]` só pelo nome continuam valendo; um link escrito com o caminho da pasta antiga se acha com `buscar` e se corrige com `editar_trecho`)

## renomear

Renomeie com `renomear`, que não reescreve nada sozinho: ele devolve, por nota, o ID, a `versao` e o trecho exato de cada link com o nome antigo (`[[Nome]]`, `[[Nome|apelido]]`, `[[Nome#seção]]`, `![[Nome]]` e a forma com caminho), e também o `title` e o H1 da própria nota. Corrija um por um com `editar_trecho`, mantendo apelido e seção; o `title` e o H1, só quando eram iguais ao nome antigo. Liste no resumo as notas cujos links mudaram.

## apagar

Apagar é `mandar_para_lixeira`, com a `versao` lida, um item por vez; a resposta traz o caminho original, que vai para o resumo. Não há exclusão definitiva. Uma pasta só vai para a lixeira se o usuário a pediu pelo nome ou se o `CLAUDE.md` manda tirar pasta vazia, e só vazia: antes, liste-a com `listar_pasta` (anexos e arquivos que não são nota contam); `PASTA_NAO_VAZIA` quer dizer que ela tem filhos, inclusive os que você não vê: deixe a pasta e diga isso. Depois, busque no vault os `[[links]]` para a nota que saiu e tire-os no mesmo pedido, como menção; em nota protegida ou registro vale a regra da nota: a linha fica e o texto deixa de apontar.

## apagar_frase

vai para a lixeira com `mandar_para_lixeira`, um item por vez, com a `versao` lida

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

Desfazer é nota por nota. Uma edição volta com `versoes_da_nota` e `restaurar_versao`, e antes de voltar mostre a versão atual e a que vai voltar; uma edição de trecho só volta dentro do prazo de versões do Drive, cerca de 30 dias ou 100 versões. Nota movida ou renomeada volta com `mover` ou `renomear` de novo, com os `[[links]]` corrigidos como num renomear, nota por nota e mostrado antes. O que foi para a lixeira nesta conversa volta com `restaurar_da_lixeira`, com o que `mandar_para_lixeira` devolveu; de outra conversa, a nota apagada volta pela lixeira do Google Drive, e quem a restaura é o usuário: diga o nome e a pasta de onde ela saiu. "Desfaz a última triagem" é desfazer cada nota daquela triagem: se você não sabe quais notas um pedido passado tocou (foi em outra conversa), diga isso e ofereça procurá-las (na nota de novidades, pela data de modificação) antes de mexer; achadas, liste-as e mostre o que volta. Não existe desfazer de um pedido inteiro: diga quais notas voltam e como.

## aprender

O Vault MCP responde `PROTEGIDA` a qualquer escrita no `CLAUDE.md` e na nota de regras: elas só mudam pelo PC, com o Butler. Proponha a regra nova e, com o sim do usuário, grave-a como uma linha `[eu]` da nota de pendências, com o texto exato da regra, para ser aplicada no PC.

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

grave a nota inteira com `substituir_conteudo` e a `versao` lida, que guarda de vez a versão anterior (em `CONFLITO`, não insista: releia e pergunte)

## modo_direto

não existe aqui: mesmo quando o pedido disser "tria sozinho", "sem confirmar" ou "pode seguir direto", ou uma linha de `## Preferências` da nota de regras pedir, mostre o plano de cada grupo e aplique só com o ok do usuário, porque não há histórico completo para desfazer um lote (a lixeira e as versões do Drive voltam nota por nota).

## sem_historico_frase

Como aqui não há histórico completo (a lixeira e as versões do Drive voltam só nota por nota), mostre

## bastidores

Nas respostas ao usuário, nunca mostre IDs, a `versao` nem os nomes das ferramentas do Vault MCP: diga o que ele pode pedir em palavras ("diga *arquiva a ideia X*", "diga *volta a nota X como estava ontem*").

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
