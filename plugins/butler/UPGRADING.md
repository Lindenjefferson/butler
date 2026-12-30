# Histórico do plugin `butler`

O que cada versão entregou e o que muda para quem atualiza. O arquivo vai junto com cada versão instalada: a skill `atualizar` lê o **Ao atualizar** de cada versão pulada, da mais antiga para a mais nova. Termine o pedido em andamento no vault antes de atualizar (a skill `atualizar` confere). As ideias que ainda não viraram versão estão no [roadmap](../../docs/roadmap.md). O que é major, minor e patch está no [`CLAUDE.md`](../../CLAUDE.md).

## 0.15.0 — notas de outro dono e destinos pelo MCP

O Butler convive com um programa que gera notas no vault e que recebe itens por um MCP. Tudo entra por seções novas e opcionais da nota de regras. PR #23.

- **`## Notas de outro dono`:** as notas que outro programa gera, por caminho ou por uma propriedade do frontmatter. A guarda nega a escrita nelas, com ou sem pedido; o `desfazer` as pula; o `renomear` não as move nem reescreve link dentro delas (`links_em_notas_de_outro_dono`); a conferência, a revisão e o `explorar` as pulam.
- **`fim` e aviso do início:** a nota de outro dono que mudou no meio de um pedido é gravada num ponto à parte e não conta como arquivo sem ponto nem como mudança de fora.
- **Destino `mcp <servidor> › <quadro> › <seção>`** em `## Listas para fichar`: a triagem manda os itens para o quadro, com o dono tirado da pessoa da nota (`## Pessoa no MCP`), e só apaga a nota do Inbox quando todos foram aceitos. O garimpo pergunta ao servidor se o link já está lá.
- **`## Estágio pelo MCP`:** o estágio de uma ideia passa a morar no quadro; a `ideia` e o arquivar mudam lá, não no frontmatter.
- **Skills do Muse:** `gerente`, `triagem`, `novidades` e `redigir` gerados com as mesmas regras.
- **Contrato da trava:** o que um programa de fora precisa respeitar para escrever no vault está na docstring de `lib/trava.py`.

**Ao atualizar:** nada muda até a nota de regras declarar uma das seções novas ou um destino `mcp`; o molde do `preparar` mostra a forma. Com destino `mcp`, declare também `## Pessoa no MCP`, senão o item vai sem dono e vale o padrão do servidor, e conecte o servidor nesta máquina (`claude mcp add`) com permissão de escrita. Quem usa o Muse gera os zips de novo (`python portatil/gerar.py --zip <pasta temporária>`) e troca `butler-gerente`, `butler-triagem`, `butler-novidades` e `butler-redigir`.

## 0.14.0 — skills portáteis

As skills `gerente`, `triagem`, `pendencias`, `novidades` e `redigir` ganham uma versão gerada para fora do Claude Code, na pasta `portatil/` do repositório: os mesmos textos, com um adaptador por ambiente (o Muse, que escreve pelo Drive, e o claude.ai, que escreve pelo Vault MCP). O texto do plugin só ganhou comentários de marcação, neutros: o teste os tira e confere que nada mais mudou. Entrou direto na `main`, sem PR.

- **Gerador e marcação:** `python portatil/gerar.py` lê a marcação, aplica o adaptador e grava a saída em `portatil/<ambiente>/`; `--zip <pasta>` empacota uma skill por zip.
- **Referências levadas:** `remover`, `arquivar` e `aprender` do `gerente`; `fichar` e `fundir` da `triagem`.
- **Testes:** `portatil/tests/` confere que a saída versionada está em dia, que cada capacidade existe nos dois adaptadores e que nada de um vault específico entra.

**Ao atualizar:** no plugin, nada muda; nada a fazer pela skill `atualizar`.

O que a portátil faz diferente do PC:

- sempre mostra antes de alterar várias notas e antes de gravar fora do Inbox por decisão própria (um pedido que nomeia a nota e o dado continua valendo como o sim);
- a triagem não tem modo direto;
- o desfazer é nota por nota, inclusive mover e renomear de volta, pela lixeira e pelo histórico de versões do Drive, com o limite de cerca de 30 dias ou 100 versões.

Lista do dono para o Muse e o claude.ai, feita à mão, fora da sessão do PC:

1. Leve para o vault as regras que hoje moram nas skills do Muse, no `CLAUDE.md` ou na nota de regras (pelo PC), ou na seção "Sem o Butler" da nota do vault sobre como usar com IA: as lições aprendidas que a cópia do Muse traz, a regra de apagar só pela lixeira (com o motivo e a regra mestra de, na dúvida, preservar e perguntar) e a seção de sincronização com os quadros.
2. Gere os zips (`python portatil/gerar.py --zip <pasta temporária>`). No Muse, troque `butler-gerente` e `butler-triagem` pelos gerados e instale `butler-pendencias`, `butler-novidades` e `butler-redigir`; `butler-garimpo` e `butler-explorar` do Muse seguem feitos à mão.
3. No claude.ai, envie os cinco zips de `claude-ai` na área de Skills, depois que o Vault MCP estiver no ar.
4. Tire dos arquivos do projeto no claude.ai as cópias soltas de `butler-gerente` e `butler-triagem`.

## 0.13.1 — pergunta solta no estado

- **`fim` e `situacao`:** uma pergunta guardada como texto solto (vinda de um resumo com `"perguntas": ["..."]`) é lida como `{"pergunta": "..."}`, ganha `desde` e sai da lista com `respondidas`, que também aceita texto solto. Antes ela ficava presa para sempre no `situacao`. O item que não é texto nem objeto é descartado.

**Ao atualizar:** nada muda. A pergunta solta que já está no `estado.json` vira objeto no próximo `fim`.

## 0.13.0 — revisão pelo uso real

O que o uso real de um vault mostrou, conferido item a item contra o código. A revisão e os itens estão na spec [`2026-12-02-revisao-do-uso.md`](../../docs/superpowers/specs/2026-12-02-revisao-do-uso.md). PR #15.

- **`fim`:** aceita `--arquivos` e `--rotulo` e grava o ponto antes de soltar a trava (um Direto fecha numa chamada); recusado por `sem_ponto`, devolve o `ponto_pronto`.
- **`ponto`:** devolve em `conferencia` os achados das notas gravadas; o gerente deixa de mandar o `B conferir` antes de cada toque.
- **Uso do script:** `--vault` vale antes ou depois do subcomando; `--resumo` aceita o JSON direto.
- **Rótulo:** `inicio`, `ponto`, `apagar` e `fim` recusam um rótulo com dado sensível (os tipos de `lib/sensivel.py` e CNPJ), antes de gravar qualquer coisa.
- **Guarda:** a negação diz que correção depois do `fim` é pedido novo.
- **`gerente`:** sem "como desfazer" no Direto; o apelido `B` não aparece nas respostas; "Aprender com o uso", trava ocupada e vault sem histórico foram para `references/`.
- **Conferência (M9):** quatro achados novos no toque: `frontmatter_invalido` também por escape inválido entre aspas duplas, `source_repetido`, `trilha_de_garimpo` (fora do Inbox) e `updated_parado` (a nota mudou desde o último ponto e o `updated` não; o `ponto` compara com a versão de antes dele).
- **Links quebrados (M3):** `apagar` devolve em `apontam` os links que ficaram apontando para o que saiu; `fim` devolve `links_quebrados_novos`, os que o pedido deixou (só avisa).
- **Mudanças de fora (M4):** `links_quebrados` e `titulos_diferentes` entram nos avisos do `inicio` e na linha do aviso do início da sessão.
- **`renomear` (M5):** acerta o `title` e o H1 que eram exatamente o nome antigo (`titulo_atualizado`) e aceita uma pasta, que vai inteira, com os links com caminho (`movidos`).
- **Inbox (M15):** subpasta do Inbox que ficou vazia sai junto com a última nota, no `renomear` e no `apagar` (`pastas_removidas`).
- **`revisar` (M11):** `claude_md` confere o `CLAUDE.md` do vault contra a árvore: pastas que ele não cita e caminhos que ele cita e não existem.
- **`arvore` (N2):** subcomando novo, só leitura, com a contagem por pasta e, com `--notas`, os nomes; a revisão e a consulta mostram o `texto` dele em vez de montar a árvore à mão.
- **Aviso do início (N3):** conta os links quebrados do vault de agora (`N links quebrados em M notas`).
- **`triagem` (M1):** plano por grupo de até 10 notas, num formato fixo, aplicado com o "ok"; cada grupo é um pedido, com desfazer próprio; o modo direto, sem plano, só por pedido ou por preferência.
- **`gerente` (M1, M2, S10):** recomendação nunca é aval; "apaga a nota X" e "desfaz a última triagem" entram nos exemplos de pedido explícito; "Aprender com o uso" grava preferência de condução em `## Preferências`, nunca na memória.
- **`remover` e `desfazer` (S10):** seguem sem perguntar quando o pedido nomeia o alvo e não há conflito; linha do registro de links sai a pedido.
- **Preferências (M2):** a nota de regras ganha a seção `## Preferências`, repassada em `regras.preferencias` do `situacao`; o molde a traz vazia.
- **`fichar` e `fundir` (R6):** deixam de ser skills e viram referências da triagem, com o mesmo comportamento.
- **Arquivo de atualização (R4):** o passo sai da triagem; a conferência deixa de calar `titulo_diferente` para nota com o campo `atualiza`.
- **`pedidos --desde` (M14):** traz os pedidos a partir de `hoje`, `ontem` ou um dia, sem o teto de 20; a `consultar` responde "o que eu fiz hoje?" por ele.
- **Perguntas com prazo (M7):** cada pergunta leva `desde`; a que passa de 7 dias sem resposta vira linha `[eu]` da nota de pendências, num ponto do tipo `pergunta`, e o `fim` devolve `viraram_pendencia`.
- **`pendencias` (M7):** marcador `(fazendo)`, item com o `[[link]]` da nota e o que o dono mandar pôr como a fazer.
- **`novidades` (M8):** aceita acréscimo por pedido explícito do dono, para o que já está numa nota do vault.
- **Nota de regras (S4, S9):** seções opcionais `## Pessoa padrão` e `## Fila`, repassadas em `regras.pessoa_padrao` e `regras.fila` do `situacao`; nota nova nasce com a pessoa padrão, e a pergunta do dono fica para quando o conteúdo indicar outra pessoa.
- **`garimpo` (R1, S5, S6, S7, M12, M13):** nota curta, sem pesquisa, para conteúdo pessoal; sem oferta de nota índice; sem pergunta do Firefox (o `assistir.py` devolve `navegador_aberto`); carrossel lido pelo Chrome depois de uma prévia, e `sem_video` nunca vira `falhou`; `ja_no_vault.py --nome` confere o nome da ferramenta no vault e nos descartados; coluna opcional `Leitura` no registro de links.
- **`fila` (S9):** lê o tamanho do lote e os blocos a pular de `## Fila`; um pedido do garimpo por lote.
- **`consultar` (S8):** responde "o que tem no Inbox?", que saiu do garimpo.
- **Removida a skill `ideia-para-inbox` (R3):** nunca foi chamada; a captura por bot foi para "Em espera" no roadmap.
- **Restos do painel (R5):** a seção `## Escritas toleradas do painel` não é mais lida (`regras.toleradas` sai do `situacao`); o `fim` não grava mais `garimpo` nem `colhidos`; as pendências perdem os marcadores `(até …)`, `(lembrar …)` e `(trava)`.
- **`programas` (N1):** inventaria também os plugins, as skills e os MCPs do Claude Code (`inventario_claude.py`), só pelo nome.
- **Diário (N5):** guarda cada negação da guarda e cada erro de uso do `butler.py` (sem o valor de nenhum argumento); `B diario --resumo` conta por tipo. Erro de argumentos passa a sair em JSON, com saída 2.
- **`preparar` (N6, M16):** oferece o molde de dossiê (Status, O que falta, Decisões, Documentos); atalho `.gdoc` não é aberto como arquivo.
- **`atualizar` (M16):** atualiza e confere todos os escopos em que o plugin está instalado.

**Ao atualizar:** nada deixa de ser legível no vault, na nota de regras nem no `estado.json`. `B ponto` seguido de `B fim` continua funcionando. A conferência pode acusar notas que antes passavam (`trilha_de_garimpo`, `source_repetido`, `frontmatter_invalido` por escape, `updated_parado`): corrija a nota ou cale com uma exceção aprendida. O `renomear` passa a mudar o `title` e o H1 quando eram o nome antigo: quem acertava os dois à mão depois dele não precisa mais. Subpasta vazia do Inbox passa a sair sozinha. As respostas só ganharam chaves (`claude_md` no `revisar`; `links_quebrados` e `titulos_diferentes` no `inicio` e no aviso; `apontam` e `pastas_removidas` no `apagar`; `links_quebrados_novos` no `fim`): `estado.json`, nota de regras e histórico antigos continuam legíveis. Quem chama o `butler.py` por fora (um serviço): as respostas do `ponto` e do `fim` ganharam campos, e um `--rotulo` com CPF, CNPJ, senha, cartão ou token passa a sair com 2 e `rotulo_recusado`: mande o rótulo sem o valor. Rótulo que já entrou no histórico com um dado desses continua lá. A triagem passa a esperar o seu "ok" a cada grupo: quem a roda sem ninguém para responder (um serviço, um agendador) pede "tria o Inbox sem confirmar" ou grava essa preferência em `## Preferências`. A nota de regras antiga continua valendo; a seção `## Preferências` é criada na primeira preferência que você aprovar, e uma preferência do vault que tenha ido para a memória do Claude pode ser passada para lá a pedido. Se o `CLAUDE.md` do vault descreve o arquivo `<nota> - atualização.md`, tire essa regra (pelo `butler:gerente`): um arquivo desses que ainda esteja no Inbox passa a parar na conferência. `/butler:fichar` e `/butler:fundir` não existem mais; a porta é a `/butler:triagem`. As perguntas que já estavam no `estado.json` ganham a data do primeiro `fim` depois da atualização e contam os 7 dias a partir dela. A pergunta vencida só vai para a nota de pendências se a nota tiver a seção `## Itens`; sem ela, a pergunta continua na lista. Quem mantém à mão uma nota de tarefas pode pedir ao gerente para passar os itens para as pendências; nada é movido sozinho. O registro de links de antes continua valendo. Para deixar de responder às mesmas perguntas, peça ao Butler, cada um com o seu sim: "declara a pessoa padrão na nota de regras", "guarda o tamanho do lote e os blocos a pular da fila" e "acrescenta a coluna Leitura no registro de links" (as linhas antigas ficam sem a célula). Se o `CLAUDE.md` do vault manda perguntar o dono de cada nota, ou quem está usando a sessão, ele continua valendo: tire a regra de lá para o padrão passar a valer. "O que tem no Inbox?" passa a ser respondido pela `butler:consultar`. Notas do Inbox no formato longo de antes são triadas como sempre. Quem chamava `/butler:ideia-para-inbox` de um serviço passa a pedir "anota isso: …" (a captura rápida do gerente). A seção `## Escritas toleradas do painel` da nota de regras pode sair (o `butler:preparar`, rodado de novo, oferece); se ficar, é ignorada. Linha de pendência com `(até …)`, `(lembrar …)` ou `(trava)` continua valendo como texto. Um leitor de fora do `estado.json` deixa de receber `ultimo_pedido.garimpo` e `ultimo_pedido.colhidos`; a `versao` continua 1. Um erro de argumentos do `butler.py` passa a sair em JSON no stdout, não mais no stderr. Para receber a oferta do molde de dossiê, rode o `butler:preparar` de novo.

## 0.12.1 — Novidades agrupada por nota de destino

A `novidades` agrupava por pasta/assunto; agora o subtítulo é a nota de destino em si (`### [[Nota de destino]]`), com os itens dela embaixo — pedido do dono, pra ficar fácil de ver o que falta ler quando o mesmo destino recebe várias notas triadas.

**Ao atualizar:** nada muda em quem já tem `Sistema/Novidades.md` preenchida no formato antigo (por pasta/assunto) — ela só passa a ser escrita no formato novo dali em diante. Reagrupar o que já está lá é opcional, pelo `butler:gerente`.

## 0.12.0 — skill `novidades`

Dona de `Sistema/Novidades.md` no vault: acumula o que a `triagem` moveu do Inbox para o destino final, agrupado por assunto/pasta, para o dono revisar o conteúdo sem abrir nota por nota. Só sai do item quando o dono avisar que já viu.

- **`novidades`:** consulta direta ("o que é novidade?"), sem preâmbulo do gerente; entrada só pela `triagem`, logo depois de mover cada nota.
- **`triagem`:** novo passo, depois de mover a nota, acrescenta a linha em Novidades com o mesmo resumo de 1 frase já escrito; o arquivo entra no `B ponto` daquela nota.

**Ao atualizar:** vault sem `Sistema/Novidades.md` precisa da nota criada antes da próxima triagem (frontmatter de `Pendências.md`, seção `## Itens` vazia), registrada em `Início.md` e com o caminho em `Sistema/Regras do Butler.md` — pelo `butler:gerente`.

## 0.11.0 — pesquisa num subagente

A pesquisa sai da conversa do vault (pedido do dono, para não encher o contexto). Design em [`2026-11-17-delegar-design.md`](../../docs/superpowers/specs/2026-11-17-delegar-design.md). PR #14.

- **Agente `butler:pesquisador`:**
  - só tem `Read`, `Grep`, `Glob`, `WebSearch` e `WebFetch`, sem ferramenta que grava ou roda comando;
  - lê as notas indicadas e a web e devolve um relatório com fonte e grau de confiança por afirmação;
  - um teste de integridade exige que todo agente do plugin tenha só os campos `name`, `description`, `tools` e `model`, com `tools` dentro dessa lista e `model: opus`.
- **`ideia`:** o "Pesquisar" passa sempre pelo agente.
- **`gerente`:** o relatório é conteúdo de fora. Ele se aplica num pedido novo, com o texto inteiro mostrado antes. Sem o texto inteiro na conversa (depois de uma compactação), não se aplica a partir de um resumo.

**Ao atualizar:** nada muda no vault. A pesquisa da `ideia` passa a rodar num subagente e mostra o texto antes de gravar. Quem chama `/butler:ideia <nota> pesquisar` de fora (botão Pesquisar do painel, bot, modo sem supervisão) perde a gravação automática, por decisão do dono. O relatório é mostrado, e gravar é um pedido seguinte, depois de alguém ver o texto, como no resto do gerente.

## 0.10.0 — revisão geral: guarda mais simples, `apagar` e correções

Vem de uma revisão do plugin inteiro (código, skills, testes e documentação), cada item com o teste que falhava antes.

- **A guarda só confere de quem é o pedido** (decisão do dono): sai a pergunta antes da escrita que deixava uma nota protegida, ou sobrescrita, com menos texto. Nota protegida e perda de informação continuam sendo paradas do `gerente`.
- **`butler.py apagar`:** a única porta para apagar nota. Apaga e grava a saída num ponto; fora do Inbox, só com `--fora-do-inbox`; recusa o arquivo cuja versão o histórico não guarda. O `gerente`, a `triagem` e o `fichar` apontam para ele.
- **Renomear:**
  - não regrava nota que não é UTF-8 (antes os acentos dela se perdiam): ela sai em `links_nao_conferidos`;
  - não troca link dentro de código;
  - não toma o link só com o nome quando outra nota tem esse nome: a nota sai em `links_ambiguos`;
  - lê tudo antes de mover, então um arquivo preso pelo sincronizador interrompe sem nada ter mudado.
- **Pedido e perguntas:**
  - o `inicio` devolve o `rotulo` do pedido retomado, e o `gerente` fecha um pedido que ficou sem `fim` antes de começar outro;
  - o resumo do `fim` aceita `respondidas`, que tira da lista as perguntas já respondidas; o `situacao` mostra as que esperam.
- **Nota de regras:**
  - o prazo de `## Modo sem supervisão` só vale em minutos (`2 h` era lido como 2 minutos);
  - o caminho absoluto de `nuvem` fica inteiro no Linux;
  - um exemplo dentro de bloco de código não é lido como regra.
- **Cópia de conflito:** `Filme (2021).md` deixa de contar (o contador tem um ou dois dígitos), e a exceção aprendida com `copia_conflito` ou `nome_nfd` cala também a revisão, os avisos das mudanças de fora e a preparação.
- **Dado sensível:** pega token de bot do Telegram, chave do OpenRouter, cabeçalho de chave privada e atribuição de `api_key`, `secret` ou `token`.
- **Sessão aberta fora da pasta do vault:** o fim da sessão solta a trava dela em qualquer vault desta máquina.
- **Histórico e configuração:** rótulo de ponto numa linha só; `maquina.json` ilegível é copiado para `maquina.json.ilegivel` antes de ser regravado; a varredura lista cada pasta uma vez; a conferência e o histórico ignoram os mesmos arquivos.

**Ao atualizar:**

- A rede mecânica contra perda de texto saiu: uma escrita que encolhe uma nota protegida não gera mais a pergunta do Claude Code. Quem contava com ela passa a depender só das paradas do `gerente`.
- Um arquivo que passe a casar com os padrões novos de dado sensível fica fora do histórico até sair da nota ou ser liberado; o primeiro pedido depois da atualização avisa em `fora_do_historico`.
- Um prazo de `## Modo sem supervisão` escrito sem `min` deixa de valer: reescreva como `<N> min`.
- Nada muda no `estado.json`: `perguntas` continua igual, só passa a encolher.

## 0.9.0 — skill `redigir`: a forma do texto, para quem lê

Pedido do dono: depois de enxugar várias notas do vault em listas por tema, pediu uma skill de texto com foco em quem lê a nota — mais listas com subitens, menos texto corrido sem tópicos — que as outras skills seguissem e que também atendesse o pedido de melhorar uma nota que já existe.

- **Skill nova `redigir`:** diz a forma do texto de uma nota de formato livre (o que importa primeiro, títulos curtos, mesma ordem de seções entre notas do mesmo tipo, lista com subitens no lugar de parágrafo corrido, item curto de lista temática, fonte como link, sem data de alteração no texto), quando **não** usar lista (passo a passo, tabela, frase de abertura, raciocínio encadeado, citação, nota protegida ou de formato rígido) e como a trilha de garimpo vira texto direto na nota final. Traz dois exemplos de antes e depois.
- **Pedido direto** ("melhora a leitura da nota X", "deixa essa nota mais em tópicos"): é Reforma. A proposta é escrita fora do vault, conferida, mostrada, e só vira nota com o sim. Só a forma muda: o que parecer errado na nota vira pergunta, e renomear, dividir ou unir fica para outro pedido.
- **`conferir_dados.py`, com teste:** compara a nota e a proposta e aponta o link, o wikilink, o número e o trecho de código que sumiram ou que apareceram. É a checagem de "nenhum dado se perde e nenhum aparece" que dá para fazer sem um modelo; nome, frase e ressalva continuam conferidos na leitura.
- **As outras skills apontam para ela, com uma linha cada:** `gerente` (escrever e reestruturar nota de formato livre, e a lista de skills por assunto), `garimpo` (o texto dentro das seções da nota do Inbox; a trilha continua lá), `triagem`, `fichar` e `fundir` (a nota de garimpo que sai do Inbox, ou vira seção, fica na forma final, sem a trilha), `ideia`, `projeto` e `explorar` (o que os subagentes propõem já sai na forma final).

**Ao atualizar:** nada muda nas notas que já existem: nenhuma é reformatada sozinha, só por pedido e com a proposta aprovada. Da próxima triagem em diante, a nota de garimpo que sai do Inbox (movida, fundida ou fichada como seção) perde a trilha da pesquisa ("Vale investigar?", "Confiança geral", as etiquetas de confiança) e guarda os dados e os links; a nota que fica no Inbox continua com a trilha. Se o `CLAUDE.md` do seu vault pedir outra forma de texto, vale ele.

## 0.8.0 — explorar: enxugar e organizar um pedaço já triado

Pedido do dono: o `triagem` só cuida do Inbox; faltava uma rotina para voltar a um pedaço do vault já triado (uma pasta, algumas notas ou um tema), pesquisar mais sobre cada nota e propor como enxugar e organizar.

- **Skill nova `explorar`:** monta o alvo (`scripts/alvo.py`), reassiste as fontes que são listas de vídeos, lança um subagente por grupo de notas para pesquisar e propor, e consolida tudo numa proposta (`scripts/proposta.py`, com teste). A proposta tem itens numerados (juntar notas pequenas em listas por tema, cortar o que sobra, descartar, acrescentar o que a pesquisa trouxe, sempre com fonte e confiança), é mostrada em blocos de até 10, e só o que o usuário aprovar é aplicado, como Reforma do `gerente`. Até o aval, é só leitura; a digital de cada nota detecta mudança no meio do caminho, e o item refeito volta a `pendente` para só se aplicar depois de um novo ok. Sem argumento, lista as propostas pendentes.
- **Chamada pelo `gerente`:** `butler:explorar` entra na lista de skills por assunto (§11).

**Ao atualizar:** nada muda; skill nova.

## 0.7.0 — modo sem supervisão: trava com prazo, perguntas que não se perdem, diário de pedidos

Pedido do dono, na mesma rodada da revisão do Fable (0.6.1): pensando em rodar o Butler sem ninguém no terminal por longos períodos (um serviço de pé, tipo um bot do Duet), pediu para desenhar e construir o que fosse possível dos pontos que mudam "quem decide o quê" sem comprometer "parar pelo risco" — deixando o que precisa mesmo da decisão dele, caso a caso, documentado no [roadmap](../../docs/roadmap.md).

- **Melhoria — perguntas pendentes não se perdem entre pedidos:** o `fim` substituía as `perguntas` do `estado.json` pelas do pedido que terminou agora; as de um pedido anterior, ainda sem resposta, saíam da foto que um painel lê (a nota com a dúvida continuava no Inbox, só não aparecia mais ali). Agora `fim` mantém as perguntas de pedidos anteriores que ainda não foram respondidas, e só as tira quando a nota que elas citam deixa de existir (foi fichada, fundida ou apagada) — vale sempre, não só no modo sem supervisão, porque é uma correção e não uma mudança de política.
- **Melhoria — `## Modo sem supervisão` na nota de regras, com prazo para a trava:** declarando `- trava abandonada depois de: \`<N> min\``, uma trava mais velha que isso é liberada sozinha pelo próprio `inicio`, sem o `--forcar` de um sim — pensado para quando não há ninguém para dar esse sim. Sem a seção (o caso comum, alguém acompanhando), nada muda. A resposta do `inicio` traz `trava_abandonada_por_prazo` quando isso acontece, para constar.
- **Melhoria — diário de pedidos:** `lib/diario.py` grava, na pasta de estado (fora do vault), uma linha por `inicio`, `fim`, trava ocupada, trava abandonada por prazo e `fim` recusado por `sem_ponto` — o que hoje só existe na tela da conversa e se perde sem alguém olhando na hora. Novo comando `B diario [--limite N]`, só leitura.
- **Não entrou:** "pedido explícito já é o aval" (gerente, §4) ainda não distingue canal nem identidade de quem pediu — útil para o dono corrigindo na hora, arriscado num bot onde qualquer mensagem que chega é "o usuário". Isso é desenho de quem pode pedir o quê por qual canal, não dá para decidir sozinho; ficou em "Não triadas" no roadmap para o dono decidir com calma.

**Ao atualizar:** nada muda sozinho para quem não declarar `## Modo sem supervisão` na nota de regras — a trava continua exigindo `--forcar` com um sim, como sempre. As perguntas pendentes passam a acumular automaticamente, sem precisar de nada novo na nota de regras. O diário começa vazio: eventos de antes desta versão não aparecem nele.

## 0.6.1 — `--continuando` evita que a retomada leve o próprio pedido para "mudança de fora"

Pedido do dono: depois da 0.6.0, mandou outra revisão de um agente sem contexto do projeto (Fable), desta vez pensando num uso autônomo (sem alguém no terminal, tipo um bot de pé). Achou um defeito reproduzível e deixou mais pontos (trava sem jeito de saber se quem a pegou ainda está de pé, perguntas pendentes de um pedido somem quando o pedido seguinte termina, nada registra o que falhou fora da conversa) que mudam quem decide o quê — ficaram no [roadmap](../../docs/roadmap.md), em "Não triadas", para o dono decidir antes de entrarem numa versão.

- **Defeito — `inicio` na retomada podia gravar o trabalho do próprio pedido como "mudança de fora":** escrever uma nota e, antes do `B ponto` dela, precisar chamar `inicio` de novo (retomada, por uma compactação da conversa ou um serviço que resume o pedido) fazia essa escrita entrar na varredura de "mudanças de fora" junto com qualquer mudança de fato externa — o git não distingue as duas, e `registrar_fora` rodava para as duas igual. O `B ponto` seguinte não achava mais nada para gravar (a nota já estava num ponto, só do tipo errado) e o `B desfazer --pedido` desse pedido saía com "nenhum ponto com esse pedido": o trabalho ficava preso num ponto que o desfazer do pedido não alcança. Como o git não tem como adivinhar de quem é uma mudança sem ponto, a correção não é automática: `inicio` ganhou `--continuando "<nota>" ...`, para quem está retomando avisar quais notas sem ponto são do próprio pedido. Sem o aviso, a retomada continua varrendo tudo como mudança de fora, exatamente como antes — por isso dois testes que já cobriam essa varredura (edição por fora entre um ponto e a retomada, nota nova por fora durante o pedido) continuam passando sem mudar. `gerente/SKILL.md` já instrui a passar `--continuando` nesse caso.

**Ao atualizar:** nada muda sozinho — o comportamento padrão da retomada é o mesmo de antes. Quem seguir o `gerente/SKILL.md` novo (ou pedir para o Claude reler a skill) passa a usar `--continuando` na hora certa; sem isso, continua como estava, sem regressão.

## 0.6.0 — revisão de fresh-eyes da 0.5.0

Pedido do dono: depois de instalar a 0.5.0, mandou uma revisão de um agente sem contexto do projeto (Fable) olhar o plugin e o uso real do dia no vault de teste. Achou que a própria 0.5.0 tinha furos (ver abaixo) e mais pontos de atrito num dia pesado de `garimpo`. Branch `fix/colheita-so-na-triagem` (mesma do PR anterior, continuada).

- **Defeito — a 0.5.0 não bastava sozinha:** o "Ao atualizar" dela dizia "nada muda", mas a nota de regras e o `CLAUDE.md` de um vault preparado antes da 0.5.0 continuam com o texto antigo da colheita (grava direto, sem Inbox nem triagem) — e "as regras moram no vault" faz uma sessão fiel reproduzir o bug de novo. Esta versão não muda o texto do `preparar`: ele já gera a seção nova (`## Listas para fichar`) para quem preparar um vault do zero. Quem já tinha o vault preparado precisa editar a `CLAUDE.md` e a nota de regras à mão (ou pedir para o Claude fazer), não tem automação para isso ainda.
- **Defeito — `garimpo` grava um ponto por lote, não por nota:** contrariava a regra geral do gerente ("um ponto por nota concluída"). Virou um `B ponto` por nota, logo após escrevê-la; o `B fim` continua sendo um só, no final do lote.
- **Defeito — o status do registro nascia `triado` antes da triagem rodar:** um link que só virou nota no Inbox não foi triado ainda, mas o status dizia que sim, e o registro não conseguia responder "o que ainda está esperando?". O garimpo agora usa o status que a nota do registro definir para esse estado (sugestão: `no Inbox`), com `triado` como nome antigo de fallback para quem não tiver essa distinção.
- **Melhoria — triagem passa a ler subpastas do Inbox e aceita escopo:** "Liste as notas do Inbox" agora é recursivo, e um pedido pode vir com escopo ("tria só `Inbox/Viagens`"). Subpasta dentro do Inbox virou acréscimo (nunca para, nem para criar nem para tirar quando esvaziar) nas regras do gerente — antes, criar qualquer subpasta era parada.
- **Melhoria — `triagem` infere `classificacao` ausente:** nota com cara de garimpo (tem "Vale investigar?") mas sem o campo (de antes da 0.5.0, ou de outra origem) agora entra numa dúvida agrupada no fim, propondo a classificação inferida, em vez de ser sempre tratada como referência comum.
- **Melhoria — `garimpo` ganha formato mais leve pra conteúdo pessoal:** a seção "Aprofundamento" com as quatro etiquetas de confiança agora é opcional quando não há nada de fato pesquisado fora do próprio vídeo (receita, treino, viagem, casa, filme); "Veja também" sem nota relacionada fica só com o título da seção, sem frase de preenchimento; vários vídeos do mesmo assunto no lote passam para formato de lista (não uma seção cheia por vídeo) acima de ~10 itens.
- **Melhoria — `fundir` cita as exceções aprendidas:** uma fusão do mesmo tipo já confirmada antes (`## Exceções aprendidas` na nota de regras) dispensa perguntar nas próximas vezes, o que já era verdade na prática mas não estava escrito na skill.
- **Skill nova `fila`:** conduz uma fila grande de links (ex.: a exportação dos "Salvos" do Instagram, já colada numa nota com blocos por coleção) pelo `garimpo`, lote por lote — acha o próximo lote comparando a fila contra o registro de links (`scripts/fila.py`, com teste), acompanha bloqueio do Instagram, mostra o progresso e oferece uma triagem com escopo de tempos em tempos, para o Inbox não acumular como aconteceu nesse uso real. Pedida pelo dono depois da revisão do Fable, no mesmo pedido.

**Ao atualizar:** veja o primeiro item acima — edite a `CLAUDE.md` e a `Sistema/Regras do Butler.md` do seu vault para tirar a exceção antiga da colheita e declarar `## Listas para fichar` no formato novo (o `fichar`/`garimpo`/`triagem` já aceitam o nome antigo da seção, `## Listas da colheita`, então essa parte não quebra; é só o texto da `CLAUDE.md` que fica desatualizado se não for revisado). Nada mais muda sozinho: pontos por lote já gravados continuam válidos, e o status `triado` de notas que só estão no Inbox (de antes desta versão) só vira `no Inbox` se você pedir para o Claude migrar as linhas.

## 0.5.0 — a colheita virou fichar, com fundir ao lado, e só rodam na triagem

Pedido do dono: um uso real do `garimpo` (vários lotes de links de Reels, num vault de teste) mostrou a skill mesclando conteúdo direto em nota fora do Inbox e rodando a colheita dentro do próprio garimpo, pulando a triagem — um desvio das regras já escritas em "Onde cada nota vai", que o dono pediu para corrigir na raiz. No mesmo pedido, o nome `colheita` se mostrou confuso na prática (o dono achou que a skill fazia outra coisa, reaparecer notas antigas) e só cobria três classificações; virou `fichar`. Ao comparar `fichar` com a fusão de nota do mesmo assunto que a triagem já fazia por conta própria, ficou claro que eram quase a mesma operação com formatos diferentes (lista de uma linha vs. nota por destino) — o dono pediu para separar em duas skills nomeadas, cada uma com seu critério de quando entra: `fichar` para destino já declarado (nunca para), `fundir` para mesmo assunto achado por busca (sempre para). Branch `fix/colheita-so-na-triagem`.

- **`garimpo` nunca mais chama a `fichar` nem grava fora do Inbox.** Toda nota, de qualquer classificação (inclusive filme, viagem e receita), vira nota no Inbox. A classificação do passo 6 passa a ir também no frontmatter da nota, no campo novo `classificacao`.
- **A skill `colheita` virou `fichar`** (pasta, `name` e descrição), chamada pela `triagem`, nota por nota, quando a nota do Inbox tem uma `classificacao` com destino declarado — não precisa mais ser `filme`, `viagem` ou `receita`, qualquer uma que o `CLAUDE.md` do vault declarar vale. O caminho declarado decide o formato: sem `<destino>`, vira uma linha numa lista compartilhada (como antes); com `<destino>` (o caso de `viagem`), vira uma **seção inteira** numa nota por assunto, achada ou criada pelo título — antes virava só uma linha também, o que jogava fora a pesquisa do garimpo para um destino que, na prática, sempre teve nota própria. Nos dois formatos, a nota do Inbox é apagada no fim. Destino ambíguo ou que não existe: a nota segue o destino normal da triagem, com a dúvida anotada para o fim.
- **Skill nova `fundir`:** extraída do passo "nota com o campo de relacionada" da `triagem`, que antes vivia inline nela. Decide, com o usuário (sempre para, por "perda de sentido" — diferente da `fichar`, que nunca para, porque o destino dela já está declarado), se uma nota do Inbox entra como seção nova numa nota já existente do mesmo assunto, achada por busca pelo `garimpo` (campo `relacionada` no frontmatter). Propõe a dúvida durante a triagem; aplica de fato só depois do sim, num pedido de aplicar respostas.
- **A seção da nota de regras virou `## Listas para fichar`;** o título antigo, `## Listas da colheita`, continua funcionando, para não quebrar vault nenhum. A chave que `B situacao` devolve continua `colheita`, e o status do registro de links continua `colhido`, por compatibilidade com quem já lê esses dois campos (ex.: o painel).
- **`gerente`:** a lista de notas apagadas sem parada (seção "Onde parar") ganha a nota do Inbox que a `fichar` acabou de gravar, ao lado do arquivo de atualização do Inbox que já existia.
- **Registro de links:** o status `colhido` só é escrito pela triagem, quando a nota de fato é fichada; o que o garimpo grava para esses links agora é `triado`, como qualquer outro, até a triagem rodar.

**Ao atualizar:** se você já tinha links colhidos direto pelo garimpo (antes desta versão), nada neles muda — essas linhas do registro e esses itens das listas continuam valendo como estão, e a seção `## Listas da colheita` da sua nota de regras não precisa ser renomeada (mas pode, se quiser: `## Listas para fichar` é só o nome novo do mesmo formato). Da próxima triagem em diante, uma nota do Inbox com classificação de destino declarado passa a ser fichada ali, não mais no garimpo — e, se o destino for do tipo `<destino>` (como `viagem`), vira seção inteira em vez de linha, mesmo em listas que já tinham itens só de uma linha de antes (os itens antigos não são reformatados, só os novos). Se você tiver uma rotina (bot, painel) que espera `colhidos` no JSON do `B fim` do garimpo, ela deixa de vir — o campo só aparece agora no `B fim` da triagem.

## 0.4.2 — garimpo sem o motor Gemini

Pedido do dono: o motor Gemini do `garimpo` nunca funcionou para ele, sempre voltando com erro de alta demanda do serviço (HTTP 503).

- **`assistir.py` só tem o motor local:** removidas as flags `--engine` e `--pergunta`; o script sempre roda frames + transcrição WhisperX na máquina, nada vai ao Google. O campo `engine` também saiu do `resultado.json`.
- **`SKILL.md` e `references/instalacao.md` do `garimpo`** não citam mais o motor Gemini nem `GEMINI_API_KEY` como caminho padrão.

**Ao atualizar:** quem já usava `--engine local` não muda nada. Quem usava o motor Gemini (padrão antigo) passa a usar sempre o local — mais lento por vídeo, mas sem depender do Google. Se tinha `GEMINI_API_KEY` só para o garimpo, pode remover do `.env`.

## 0.4.1 — levantamento de programas fora do winget

A skill pessoal `liberar-espaco` foi dividida em três (`liberar-espaco`, `programas-sem-uso` e `desinstalar-limpo`), e o levantamento de programas que a `programas` usava saiu dela. Branch `fix/programas-levantamento`.

- **`programas` passa a usar o `auditar-programas.ps1` da skill `programas-sem-uso`** para o que o winget não vê (chaves Uninstall, portáteis e apps da loja). Antes, apontava para um levantamento da `liberar-espaco` que não existe mais. Sem a skill, a alternativa continua a mesma, agora com as pastas de programas portáteis.

**Ao atualizar:** nada muda.

## 0.4.0 — nuvem conectada no preparar

Pedido do dono, depois de usar uma sessão para vasculhar o PC e a nuvem na mão. Branch `feat/nuvem-conectada`.

- **`preparar` aprende a nuvem conectada (seção 2b):** detecta se o vault vive numa pasta de nuvem sincronizada (Google Drive, OneDrive, Dropbox, iCloud) — ou pergunta direto, sem indício —, confirma com o usuário, pergunta o que fica fora da varredura por privacidade, mapeia as pastas de primeiro nível e propõe uma estrutura. Nunca move nada sozinho: é sempre proposta, e qualquer mudança na nuvem pede confirmação à parte, porque o histórico do Butler não cobre fora do vault.
- **Nota de regras com dois campos novos:** `nuvem` em `## Caminhos` (a raiz da nuvem, caminho absoluto do sistema) e a seção `## Nuvem: pastas fora da varredura` (exclusões de privacidade, uma por linha). Os dois ficam disponíveis a qualquer skill via `situacao`.
- **Rodar de novo** oferece a seção 2b para quem ainda não tem `nuvem` na nota, e confirma a raiz de novo numa máquina nova (a letra de unidade pode mudar entre PC e notebook).

**Ao atualizar:** nada muda para quem não tem nuvem conectada ou não quer o recurso — os dois campos são opcionais, e uma nota de regras sem eles continua legível. Para ganhar o mapeamento, rode o `butler:preparar` de novo (ou peça pra rodar): ele vai oferecer a seção 2b.

## 0.3.0 — aviso do garimpo sobre vídeo no preparar

- **`preparar` avisa de cara sobre o `watch@claude-video`:** antes, quem não instalava o plugin e as ferramentas externas (`yt-dlp`, `ffmpeg` etc.) só descobria a exigência ao tentar usar o `garimpo` num vídeo. Agora o `preparar` diz isso já na primeira conferência do vault (e também ao rodar de novo), apontando `garimpo/references/instalacao.md`. O `garimpo` sem vídeo (links de texto) continua funcionando normalmente sem a instalação.

**Ao atualizar:** nada muda no vault. Rode o `butler:preparar` de novo (ou peça pra rodar) só para ver o aviso; sem isso, nada quebra.

## 0.2.1 — correções da segunda revisão do código da 0.2.0

Do `/code-review` da 0.2.0 já na `main`. Branch `fix/achados-review-2`.

- **Mesmo vault de qualquer subpasta:** o `butler.py` e a guarda das escritas acham o vault pela mesma busca (registrado nesta máquina ou, sem registro, a pasta com a nota de regras). Antes, num vault ainda não preparado aqui, um `inicio` rodado de uma subpasta pegava uma trava que a guarda não reconhecia, e a escrita era negada.
- **Guarda conta palavras, não linhas:** juntar frases ou tirar linha em branco deixa de perguntar; espalhar menos texto em mais linhas passa a perguntar. O NotebookEdit numa nota protegida que apaga ou encolhe uma célula também pergunta.
- **Liberação por pasta de nome hexadecimal:** um valor com cara de digital em `## Liberações de dado sensível` vale também como caminho, e a pasta `a1b2c3d4e5f6/` passa a ser liberada.
- **Sugestão de link nunca aponta para o `CLAUDE.md`.**
- **Dúvida repetida no resumo não duplica:** a mesma pergunta sobre a mesma nota, reescrita sem acento ou com outra pontuação, aparece uma vez só.
- **Link recorrente calável:** uma exceção aprendida com o código `link_quebrado_recorrente` tira aquelas notas da contagem.
- A revisão que pede "mostra a árvore do vault" devolve a árvore completa, nota por nota.

**Ao atualizar:** nada muda.

## 0.2.0 — guarda de escrita e revisão da estrutura

Da segunda opinião sobre o plugin, comparado com outros gerentes de vault (hq, o AGENTS de Alexander Weichart, zettelvault, claudesidian, puma-vault). Branch `feat/guarda-e-revisao`.

- **Guarda de escrita (hook `PreToolUse`):** um Write ou Edit num vault do Butler sem o pedido desta sessão é negado, com o caminho para o `butler:gerente`; com o pedido, a escrita que deixa uma nota protegida (Edit) ou uma nota sobrescrita inteira (Write) com menos linhas pergunta ao usuário antes. Trocar uma linha por outra e acrescentar seguem.
- **`fim` confere o que ficou sem ponto:** arquivo mudado desde o último ponto (fora da `.obsidian`) faz o `fim` sair com 6 e a lista em `sem_ponto`, sem soltar a trava; `--sem-ponto-ok` solta mesmo assim, para o que mudou por fora.
- **`duvida`:** cada dúvida de um Lote é anotada na trava na hora em que aparece, volta na retomada depois de uma compactação e entra sozinha nas `perguntas` do `fim`.
- **Revisão da estrutura:** o `revisar` traz a árvore de pastas, a sugestão de nota parecida para cada link quebrado, os alvos inexistentes citados por três ou mais notas, as possíveis duplicatas (mesmo título ou mesmo `source`) e se o vault usa links em Markdown (o `renomear` também avisa). A rotina `revisar` passou a cobrir "mostra a árvore do vault" e "tem nota fora do lugar?", no lugar de uma skill à parte.
- **Binários liberados por pasta:** em `## Liberações de dado sensível`, um caminho ou glob (`` `Anexos/**` ``) no lugar da digital libera os binários daquela pasta; dado sensível num texto continua só pela digital.
- **`consultar`:** a pergunta que o vault não responde pode virar uma pendência "descobrir".

**Ao atualizar:** nada muda no vault, e a nota de regras e o `estado.json` da 0.1.0 continuam legíveis. Uma sessão aberta num vault do Butler passa a ter as escritas pelo Write e pelo Edit negadas fora de um pedido do gerente: se alguma rotina sua escrevia no vault sem passar por ele, ela agora para e mostra o motivo. Se você tinha uma skill `overview` solta (de um rascunho), retire-a: o pedido agora é da rotina `revisar` do gerente.

## 0.1.0 — primeira versão

Do design aprovado pelo dono (`docs/superpowers/specs/2026-11-06-butler-design.md`), etapas 1 a 8 da ordem de construção.

- **`gerente`:** mede o pedido (Consulta, Direto, Lote, Reforma), roda o preâmbulo (trava, mudanças de fora, histórico), para pelo risco e não pela quantidade, confere a nota antes de tocar, grava um ponto por nota, resume sempre no mesmo formato, aprende proteções e exceções com o sim do usuário e desfaz por frase. Rotinas de revisar, registrar, remover e arquivar.
- **`butler.py`:** histórico git fora do vault e de qualquer pasta sincronizada (nenhum arquivo do git no vault), trava de um pedido por vez com retomada pela mesma sessão, pontos só com os arquivos tocados, desfazer por mescla de três vias (mudança posterior em outro trecho fica), voltar uma nota a uma data, renomear com os wikilinks, `estado.json` versionado para o painel, conferência do toque, revisão do vault e detecção de dado sensível que nunca devolve o valor.
- **Skills:** `preparar`, `triagem`, `pendencias`, `consultar`, `programas` (com `comparar_winget.py`), `projeto`, `ideia`, `atualizar` e o `garimpo`, que veio de uma skill solta e passou a ler e escrever o registro de links, a classificar cada link e a gravar o resultado no `estado.json`. A `colheita`, chamada só pelo garimpo, grava um link de filme, lugar de viagem ou receita direto na lista que a nota de regras declara em `## Listas da colheita`, sem nota no Inbox.
- **Hooks:** aviso de uma linha no início de cada sessão aberta num vault do Butler e trava solta no fim da sessão.

**Ao atualizar:** primeira versão. Rode o `butler:preparar` no vault. Se houver uma skill `garimpo` solta em `~/.claude/skills/garimpo`, retire-a (o `preparar` propõe), para não haver duas respondendo ao mesmo pedido.
