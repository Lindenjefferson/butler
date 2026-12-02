# Revisão do plugin pelo uso real

Base: 61 sessões do Claude Code no vault do autor (do começo do vault até a 0.12.1) e as 94 notas do vault. Cinco agentes leram o histórico e as notas; os achados, com sessão e citação de cada caso, ficaram fora do repositório (têm conteúdo do vault). Este documento junta o que eles acharam numa lista só, com a recomendação de cada item. Os planos de implementação estão em [`../plans/`](../plans/), um por tema: `2026-12-02-uso-<tema>.md`, com o tema da coluna "Plano".

**Números que guiam a lista.** Cerca de 1.300 pedidos ao Claude na pasta do vault; menos de 1 em 5 passou por uma skill do Butler. Subcomandos: `ponto` ~300, `inicio` ~260, `fim` ~230, `conferir` ~45, `revisar` 4, `pedidos` 4, `desfazer` 4, `duvida` 12. Skills mais chamadas: `gerente` 50, `pendencias` 19, `garimpo` 18, `triagem` 9. Nunca chamadas no vault: `explorar` (pelo nome), `redigir`, `programas`, `ideia-para-inbox`. O vault: 424 links do Instagram no registro, 310 notas criadas no Inbox, 325 apagadas; um link em quatro descartado depois de garimpado.

**Legenda.** Esforço P, M, G. **Dono** marca o que muda uma parada ou quem decide o quê: vai para o dono decidir antes de implementar (regra do `CLAUDE.md`). **Defeito** é o plugin não fazer o que o arquivo dele diz.

## Remover

| # | Item | Por quê (uso) | Recomendação | Plano |
|---|---|---|---|---|
| R1 | Oferta da nota índice "Ideias do Instagram" no plano do garimpo | Oferecida em todo plano de lote, nunca aceita | Remover a oferta. P | garimpo |
| R2 | Frase "Para desfazer: …" em todo pedido Direto | Escrita mais de 45 vezes, usada uma; o gerente só a exige em Lote e Reforma | Deixar só em Lote e Reforma, como o texto já diz. P | mecanica |
| R3 | `ideia-para-inbox` | Feita para um bot que não saiu do papel; zero uso | Remover a skill; o item volta pelo roadmap se o bot existir. P. **Dono** | outros |
| R4 | Fluxo do arquivo `<nota> - atualização.md` na triagem | Zero casos; o "Prompt para o ChatGPT" em espera depende dele | Remover o passo e mover o item em espera para Recusado. P. **Dono** | triagem |
| R5 | Restos do painel: escritas toleradas, campos `garimpo`/`colhidos` do `fim`, marcações das pendências sem leitor | O dono deixou o painel; nada lê esses campos | Remover o que só o painel lia, mantendo o `estado.json` legível (o `situacao` usa). M. **Dono** | outros |
| R6 | `fichar` e `fundir` como skills | Só a triagem as chama; o dono não via diferença entre elas | Virar `references/` da triagem: mesmo comportamento, duas skills a menos na lista. P | triagem |

## Simplificar

| # | Item | Por quê (uso) | Recomendação | Plano |
|---|---|---|---|---|
| S1 | Fechar o pedido Direto custa `ponto` + `fim` | ~100 chamadas a mais por trecho; `fim` recusado por `sem_ponto` 9 vezes | `fim` aceita `--arquivos` e `--rotulo` e grava o ponto antes de soltar a trava; recusado por `sem_ponto`, devolve o comando `ponto` pronto. M | mecanica |
| S2 | Erros de uso do `butler.py` | `--vault` antes do subcomando (10x), `--resumo` com JSON lido como caminho (6x), aspas no Git Bash | `--vault` também no parser principal; `--resumo` aceita o JSON direto quando começa com `{`. P. **Defeito** | mecanica |
| S3 | "Conferir antes de tocar" seguido em ~18% dos pedidos | Regra de texto que o modelo pula | O `ponto` roda a conferência das notas que grava e devolve os achados; o texto do gerente perde o passo separado. M | mecanica |
| S4 | Pergunta "de quem é a nota (`pessoa`)?" | Respondida 8 vezes ou mais com o dono na conversa | Pessoa padrão declarada na nota de regras; perguntar só quando o conteúdo indicar outra pessoa. P. **Dono** | garimpo |
| S5 | Pergunta "o Firefox está fechado?" | Perguntada a cada Reel | `assistir.py` confere o processo e só avisa se estiver aberto. P | garimpo |
| S6 | Carrossel do Instagram: "prints ou Chrome?" a cada link | Mesma pergunta 6 vezes, Chrome escolhido sempre; extensão desconectada 4 vezes; carrossel dado como "corrompido" | Chrome por padrão (conferindo a extensão antes), prévia de uma linha antes de ler tudo, prints como plano B; `sem_video` nunca vira `falhou`. Destrava o item "salvos do Instagram" do Backlog. M. **Dono** | garimpo |
| S7 | Nota do garimpo longa demais para conteúdo pessoal | 109 receitas viraram 6 listas de uma linha; narração de Reel cortada em dezenas de notas; nota de 3 KB para vídeo de 17 s, contra a regra do vault | Classificação pessoal (receita, filme, restaurante, casa) nasce curta: título, uma frase, link; sem pesquisa nem narração, salvo pedido. M | garimpo |
| S8 | "Resumo do Inbox" mora no fim do `garimpo` | Pedido mais repetido do vault, carrega 200 linhas sobre vídeo | Passa para a `consultar`. P | garimpo |
| S9 | Perguntas da `fila` a cada conversa; guarda barra entre lotes | Tamanho de lote e coleções a pular perguntados de novo; 7 escritas barradas | Guardar as duas respostas na nota de regras; deixar explícito um `inicio` por lote. P | garimpo |
| S10 | Confirmação depois de pedido explícito que já nomeia a nota | "Confirma apagar a nota X?" depois de "apaga a nota X"; "Aplico o desfazer?" depois de "desfaz"; linha do registro só sai na terceira vez | `remover.md` e `desfazer.md` seguem sem perguntar quando o pedido nomeia o alvo e não há conflito; linha do registro sai a pedido explícito. P. **Dono** | triagem |
| S11 | `gerente/SKILL.md` carregado inteiro por toda skill | 33 compactações de contexto; o sinal do item "Enxugar a skill do gerente" apareceu | "Aprender com o uso" e o detalhe raro vão para `references/`. P | mecanica |
| S12 | O apelido interno `B` aparece nas respostas | "pq é B revisar e n butler:revisar?" | Uma linha no gerente: não mostrar comando interno ao dono. P | mecanica |

## Melhorar

| # | Item | Por quê (uso) | Recomendação | Plano |
|---|---|---|---|---|
| M1 | Triagem move sem o dono confirmar | "eu quero q vc aguarde eu confirmar"; formato do plano refeito 6 vezes; descartes decididos no meio ("salva 2 e 3, descarta 1 e 4") | Modo padrão: plano por grupo de até 10 (`N - Título`, status com emoji e porquê, resumo, destino; recomendação de descarte no fim), aplica ao "ok" e segue ao próximo grupo até o dono mandar parar. Recomendação do Claude nunca conta como aprovação do dono. Sem supervisão continua possível quando o dono pedir. M. **Dono** | triagem |
| M2 | Preferência de condução foi para a memória do Claude | "isso deveria ir para o butler, n?" (3 vezes) | "Aprender com o uso" grava preferência de condução e de apresentação numa seção da nota de regras (`lib/regras.py`), nunca na memória. P | triagem |
| M3 | Apagar e fundir deixam link quebrado | 3 links quebrados hoje no vault (um numa nota protegida); `remover.md` passo 6 diz que o link sai junto | `apagar` devolve quem aponta para a nota e o roteiro limpa; `fim` avisa link quebrado novo. M. **Defeito** | conferencia |
| M4 | Mudança feita no Obsidian exige pedido para consertar | "mexi à mão, confere" 8 vezes; 23 links quebrados num caso | `inicio` lista, nas mudanças de fora, os links que ficaram quebrados e o `title` diferente do nome. P | conferencia |
| M5 | `renomear` incompleto | Título e H1 ficam com o nome antigo; reforma de pastas feita nota por nota | `renomear` atualiza `title` e H1 iguais ao nome antigo e aceita pasta. M | conferencia |
| M6 | Pedido de acompanhamento barrado pela guarda | 23 escritas barradas: "além disso", "na verdade" depois do `fim` | Uma linha no gerente: correção ou acréscimo depois do `fim` é pedido novo, com `inicio`. P | mecanica |
| M7 | Pendências sem estado e sem prazo | O dono criou `Listas/Tarefas` à mão (A fazer/Fazendo); 145 `fim` com a mesma pergunta pendurada; pendência apontando para nota apagada | `pendencias` ganha estado "fazendo"; pergunta aberta há mais de N dias vira pendência e sai da foto; `revisar` acusa pendência com link quebrado. M. **Dono** | pendencias |
| M8 | `novidades` recusa acréscimo direto | Recusou "adiciona na lista de novidades…" e o dono criou outra nota | Aceitar acréscimo por pedido explícito e "já vi tudo". P. **Dono** | pendencias |
| M9 | Checagens que faltam na conferência | YAML inválido (`\T` entre aspas) passou; `source` trocado entre notas do lote (10 casos); trilha de garimpo fora do Inbox (4 notas); `updated` parado (20 notas) | Quatro achados novos na `lib/conferencia.py`, com teste. M | conferencia |
| M10 | Rótulo do pedido leva dado sensível ao histórico | 2 rótulos com um CNPJ por extenso | O rótulo passa pela checagem de `lib/sensivel.py` antes de gravar. P. **Defeito** | mecanica |
| M11 | `CLAUDE.md` do vault atrás da árvore | 5 pastas e notas não descritas, 1 nome errado; editado à mão 45 vezes | `revisar` acusa pasta não citada e caminho citado que não existe. P | conferencia |
| M12 | Garimpo recomenda o que o dono já descartou | "O Agent Reach ja testei e n curti" | `ja_no_vault.py` procura também o nome da ferramenta ou repositório no vault e nas linhas `descartado` do registro. P | garimpo |
| M13 | Registro de links não guarda como o link foi lido | 8 pedidos seguidos procurando carrosséis já lidos | Coluna com o tipo (`reel`/`post`) e o meio de leitura. P | garimpo |
| M14 | "O que fiz hoje?" e "o que mudou ontem?" sem resposta pronta | Pedido 8 vezes ou mais; `consultar` errou o caminho do histórico | `butler.py pedidos --desde <data>`; `consultar` aponta para ele. P | pendencias |
| M15 | Pasta de origem vazia fica para trás | "Inbox/Lazer ta vazio, pode deletar?" | Tirar subpasta vazia do Inbox depois de mover (o que o passo 9 da triagem já pede). P. **Defeito** | conferencia |
| M16 | Atualização do plugin feita à mão; `.gdoc` quebra a leitura | 5 atualizações à mão, dois escopos com versões diferentes; 22 erros lendo `.gdoc` | `atualizar` confere os dois escopos; `preparar` 2b diz que `.gdoc` é atalho, lido só pelo conector. P | outros |

## Novo

| # | Item | Por quê (uso) | Recomendação | Plano |
|---|---|---|---|---|
| N1 | Inventário das ferramentas do Claude Code (plugins, skills, MCPs) | Montado à mão 3 vezes; `programas` oferecida 3 vezes e recusada | Estender a `programas` com a fonte `claude plugin list` e as skills; nada de skill nova. M | outros |
| N2 | Árvore e contagem por pasta, sem a revisão inteira | Pedido 8 vezes ou mais, sempre montado à mão | `butler.py arvore [pasta]`. P | conferencia |
| N3 | Resumo da revisão no aviso do início | `revisar` pedido 4 vezes em ~1.300 pedidos, e os links quebrados cresceram; é o sinal do item em espera | Uma linha no aviso: "N achados novos; diga 'revisa'". Medir o tempo antes. P. **Dono** | conferencia |
| N4 | Nota índice gerada | `Início.md` é o arquivo mais tocado (133 pontos) e tem 2 links quebrados; é o sinal do item em espera | Dono escolhe o formato (Base do Obsidian ou lista gerada pelo script). M. **Dono** | conferencia |
| N5 | Retrospectiva do uso | Pedida 3 vezes ("baseado no nosso uso de hoje…"); esta revisão foi montada à mão | O diário grava também as negações da guarda e os erros de uso do script; `butler.py diario --resumo` conta por tipo. P | outros |
| N6 | Molde de "dossiê vivo" para assunto da vida real | Condomínio foi o maior uso do gerente (14 de 23 chamadas num trecho), sempre empilhando | O `preparar` oferece o molde (Status, O que falta, Decisões, Documentos); o acréscimo atualiza o Status. O molde fica no vault. M | outros |

## Para o dono decidir sem plano de código

- **Captura sem terminal** (Hermes, `claude -p`): travou no primeiro `B inicio`. Junta com o item "pedido explícito sem canal nem identidade" das Não triadas. É desenho de política, G. Recomendação: esperar o dono voltar a usar um canal de fora.
- **Delegar a outra conta**: pedido 7 vezes, 4 delas depois da 0.11.0. Recomendação: tirar de "Em espera" quando o Account Switcher repassar argumentos; até lá, o `butler:pesquisador` cobre a pesquisa.
- **Salvos do Instagram (Backlog)** e a pré-triagem da `fila` por legenda: a fila do dono acabou e não há exportação nova. Recomendação: mover para "Em espera" com o sinal "próxima exportação"; a decisão do carrossel (S6) fica pronta para ela.
- **Modo sem supervisão** (0.7.0): nunca ligado, mas é ele que deixa a fila andar com o dono fora. Recomendação: manter.
- **`explorar` e `redigir`**: nunca chamadas pelo nome, mas o trabalho delas aconteceu à mão (12 pedidos de "explora" e reformas de forma). Recomendação: manter e conferir se a descrição das skills casa com as frases do dono ("da uma passada geral", "enxuga").

## Ordem de execução

Um plano por branch `feat/...` e por PR, cada um com a sua minor, nesta ordem, porque os planos tocam os mesmos arquivos (`butler.py` `cmd_fim` e `main`, `gerente/SKILL.md`, `lib/regras.py`):

1. [`uso-mecanica`](../plans/2026-12-02-uso-mecanica.md): mexe no `fim`, no `ponto`, no parser e move "Aprender com o uso" para `references/aprender.md`, que os outros planos editam depois.
2. [`uso-conferencia`](../plans/2026-12-02-uso-conferencia.md): o `updated_parado` usa a conferência dentro do `ponto` (S3).
3. [`uso-triagem`](../plans/2026-12-02-uso-triagem.md): a seção `## Preferências` da nota de regras entra antes das seções do garimpo.
4. [`uso-pendencias`](../plans/2026-12-02-uso-pendencias.md)
5. [`uso-garimpo`](../plans/2026-12-02-uso-garimpo.md)
6. [`uso-outros`](../plans/2026-12-02-uso-outros.md): por último, porque remove os restos do painel que os anteriores ainda citam.

Antes de cada plano, reler os arquivos que ele toca: o plano foi escrito contra a 0.12.1, e os anteriores terão mudado linhas que ele cita.

## Decisões do dono

Cada plano abre a tarefa com a pergunta exata; aqui vão juntas, com a recomendação. Um "sim a todas as recomendadas" basta para seguir.

| Plano | Item | Pergunta | Recomendado |
|---|---|---|---|
| mecanica | S3 | O `ponto` devolve os achados da conferência depois de gravar, e o passo "conferir antes" sai do texto do gerente? | sim |
| conferencia | N3 | O aviso do início diz quantos links quebrados o vault tem agora? | sim, contagem do momento, sem guardar estado |
| conferencia | N4 | A nota índice passa a ser gerada? Como? | Base do Obsidian; vira plano próprio depois da resposta |
| triagem | R4 | Sai o fluxo do arquivo `- atualização.md`; "Prompt para o ChatGPT" vai para Recusado? | sim |
| triagem | S10 | Pedido que nomeia o alvo dispensa "confirma?" ao apagar, ao desfazer sem conflito e ao tirar linha do registro? | sim às três |
| triagem | M1 | Triagem padrão com plano por grupo de até 10, "ok" aplica só os itens ✅ e segue ao próximo grupo; formato fixo do plano? | sim |
| pendencias | M7 | Pergunta sem resposta há 7 dias vira linha `[eu]` nas pendências? Pendências aceitam tarefa do dono, com `(fazendo)`? | sim às duas, 7 dias fixos |
| pendencias | M8 | Novidades aceita item por pedido explícito, se ele já for nota do vault? | sim |
| garimpo | S4 | Pessoa padrão na nota de regras, sem perguntar? | sim |
| garimpo | S6 | Carrossel pelo Chrome por padrão, com prévia; "salvos do Instagram" vai para Em espera? | sim às duas |
| outros | R3 | Remover a `ideia-para-inbox`? | sim |
| outros | R5 | Tirar do plugin o que só o painel usava? | sim |
