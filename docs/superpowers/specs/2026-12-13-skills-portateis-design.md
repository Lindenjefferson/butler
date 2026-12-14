# Skills portáteis — design

As skills do Butler passam a sair em duas formas a partir do mesmo texto: a do plugin, que roda no Claude Code com o `butler.py`, os hooks, a trava e o histórico git, e a **portátil**, que roda onde o plugin inteiro não entra (o Muse, o Claude Duet). A portátil é gerada, nunca escrita à mão.

Status: **caminho escolhido pelo dono** (gerar da mesma fonte, começando pelo `gerente` e pela `triagem`). Este documento espera a aprovação dele.

## Por que

- O dono quer instalar skills do Butler onde não conseguiu instalar o plugin. Hoje há dois lugares assim:
  - **Muse:** tem `gerente`, `triagem`, `garimpo` e `explorar` reescritas à mão como skills personalizadas, escrevendo no vault pela API do Drive. Mantêm o fluxo e as paradas, trocam o lado local (trava, histórico, scripts) por lixeira e histórico de versões do Drive.
  - **Duet:** tem só cópias de `gerente` e `triagem` nos arquivos do projeto; hoje só lê o vault. Vai escrever pelo Vault MCP (projeto `vault-mcp`, desenho em `Projetos/vault-mcp/docs/specs/vault-mcp.md`, ainda esperando aprovação do dono).
- As cópias à mão já divergem do plugin e vão divergir mais a cada versão. Correções do plugin não chegam lá, e erros que o Muse aprendeu (usar `files delete` como lixeira, dizer que assistiu a um Reel quando só leu a legenda) não voltam para o plugin.
- Quase tudo o que essas skills dizem (medir o pedido, paradas, formatos, destino, veredito) independe do ambiente. Só a camada de acesso muda: como ler, gravar, mover, apagar, desfazer e conferir.

## Objetivo

1. Uma fonte só por skill: o `SKILL.md` do plugin continua sendo a fonte de verdade, com os trechos que dependem do ambiente marcados.
2. Um gerador que monta, para cada ambiente, uma pasta de skills prontas para instalar, trocando cada trecho marcado pelo texto do adaptador daquele ambiente.
3. Um adaptador curto por ambiente (`muse` e `claude-ai`, este usado pelo Duet), com a mesma lista de capacidades.
4. Um teste que falha quando a saída gerada não bate com a fonte, ou quando um trecho marcado pede uma capacidade que um adaptador não tem.

## Fora do escopo

- **Bot ou serviço sem ninguém na conversa.** A portátil supõe o dono conversando. O item "Pedido explícito já é o aval sem canal nem identidade" (roadmap, Não triadas) continua lá.
- **Trava e histórico git fora do PC.** A portátil não pega a trava nem grava ponto. O que ela muda no vault entra no histórico no próximo pedido do PC, como mudança de fora (já é assim com o Muse hoje).
- **Skills que dependem da máquina:** `preparar`, `atualizar`, `programas` (winget), `fila` e `projeto` (repositório local, `gh`). Ficam só no plugin.
- **Instalar no Muse e no Duet.** O dono instala; o gerador só entrega a pasta.
- **Sincronizar quadros** (o `vault_board_sync` do Muse): o HomeBoards substitui os quadros do Muse e já tem plano próprio (`homeboards/docs/plans/butler-homeboards.md`). Não entra no plugin.
- **Plano de triagem gravado em arquivo** (sugestão do Muse): com as pastas de ponto invisíveis pelo Vault MCP, não há lugar escondido no vault; fica para depois, se a compactação da conversa virar problema real.

## O que não pode acontecer (antiobjetivos)

- O plugin no PC mudar de comportamento por causa da marcação. O texto que o modelo lê no Claude Code continua dizendo o mesmo; a marcação é invisível ou neutra para ele.
- A portátil prometer o que o ambiente não garante: "diga *desfaz a última triagem*" não existe sem histórico. O "como desfazer" da portátil é o do adaptador, nota por nota, com o prazo real (ver Duet abaixo).
- Uma segunda fonte de comportamento escrita à mão. Se um trecho da portátil precisa dizer outra coisa, ele vira capacidade do adaptador, não uma cópia editada.
- A portátil apagar de verdade. Toda exclusão é lixeira, um item por vez, conferida.

## Restrições

- Regras do repositório (`CLAUDE.md`): fonte única por componente, nada de um vault específico em `plugins/butler/` (o `test_plugin_integrity.py` confere), checagem antes de prompt, teste primeiro, UTF-8 e LF, português do Brasil.
- Contexto no Muse: todas as descrições ficam sempre carregadas, e as skills lá têm hoje de 6 a 19 KB. A portátil deve sair menor que a do plugin, porque perde os trechos só do Claude Code (trava, retomada, saídas do script).
- O Vault MCP é o contrato do Duet (seção 7 de `Projetos/vault-mcp/docs/specs/vault-mcp.md`): `listar_pasta`, `buscar`, `ler_nota`, `ler_regras`, `editar_trecho`, `substituir_conteudo`, `criar_nota`, `criar_pasta`, `mover`, `renomear`, `mandar_para_lixeira`, `restaurar_da_lixeira`, `versoes_da_nota`, `restaurar_versao`; toda troca de conteúdo exige a `versao` lida e recusa com `CONFLITO`; `CLAUDE.md` (em qualquer pasta) e `Sistema/Regras do Butler.md` só de leitura; pastas de ponto invisíveis; erros `FORA_DO_VAULT`, `PROTEGIDA`, `CONFLITO`, `JA_EXISTE`, `NAO_ENCONTRADO`, `TRECHO_NAO_UNICO`, `TIPO_NAO_ACEITO`, `GRANDE_DEMAIS`, `RECONECTAR`, `CAMINHO_AMBIGUO`, `VALIDACAO`, `ERRO_INESPERADO`. Os nomes podem mudar até o dono aprovar aquele desenho: o adaptador `claude-ai` é o único arquivo que muda junto.
- Pelo Duet, `editar_trecho` conta só com o prazo normal de versões do Drive (cerca de 30 dias ou 100 versões); `substituir_conteudo` e `restaurar_versao` marcam a versão anterior para sempre.

## Caminhos avaliados

| Caminho | Ganha | Custa | |
|---|---|---|---|
| **A. Gerar a portátil da mesma fonte** | Fonte única; correções chegam a todos os ambientes ao regerar; as melhorias do Muse entram uma vez | Marcar o texto das skills que escrevem; um gerador e um teste | **Escolhido** |
| B. Pacote portátil escrito à parte, no repositório | Rápido; skills enxutas | Duas fontes do mesmo comportamento, contra a regra do repositório; diverge como as cópias do Muse | Descartado |
| C. Só leitura fora do PC | Quase nenhum código | Não atende o que o Muse já faz (triar, garimpar, mover); o Vault MCP com escrita perde o sentido | Descartado |

## Como funciona

### 1. Marcação na fonte

No `SKILL.md` (e nas `references/` que a portátil leva), o trecho que depende do ambiente fica entre comentários HTML com o nome de uma capacidade:

```markdown
<!-- acesso: ponto -->
**Um ponto por nota concluída:** `B ponto --token <token> ...`
<!-- /acesso -->
```

- No plugin, nada muda: o modelo lê o trecho como hoje; o comentário é neutro.
- Na portátil, o gerador troca o bloco inteiro pelo texto da capacidade `ponto` no adaptador do ambiente. Capacidade com texto vazio no adaptador some (é assim que somem a trava, a retomada e as saídas do script).
- Um bloco `<!-- so-plugin -->…<!-- /so-plugin -->` some na portátil sem substituição, para o que não tem equivalente nem precisa de aviso.
- Caminhos `${CLAUDE_PLUGIN_ROOT}/skills/<x>/references/<y>.md` viram, na portátil, o caminho relativo dentro da pasta gerada.

### 2. Capacidades

A lista é fechada e mora num só lugar (o gerador, com docstring); todo adaptador declara todas. A lista inicial, tirada do que `gerente` e `triagem` usam:

| Capacidade | No plugin | O que a portátil precisa dizer |
|---|---|---|
| `preambulo` | `B inicio`, trava, mudanças de fora | Ler `CLAUDE.md` e a nota de regras antes de gravar; avisar de mudança feita por fora quando o ambiente souber, sem bloquear |
| `ler` | Read | Como ler uma nota e guardar a versão lida |
| `gravar` | Write/Edit + conferir se mudou | Escrita segura: exigir a versão lida, não sobrescrever o que mudou, reler e comparar depois |
| `criar` | Write | Criar sem sobrescrever nome existente |
| `mover` / `renomear` | `B renomear` (reescreve links, `title`, H1) | Mover mantendo o arquivo; ao renomear, corrigir cada link, o `title` e o H1 iguais ao nome antigo. Renomear fora do Obsidian quebra os `[[links]]`: a regra é explícita |
| `apagar` | `B apagar` | Só lixeira, um item por vez, conferindo; nunca exclusão definitiva |
| `ponto` | `B ponto` | Nada a gravar; anotar a nota no resumo |
| `duvida` | `B duvida` | Guardar a dúvida na resposta final (sem estado entre conversas) |
| `fim` | `B fim` | Fechar com o resumo; perguntas sem resposta viram linha na nota de pendências |
| `conferir` | `B conferir` e `conferencia` do ponto | Saber pela nota de regras se a nota é protegida ou rígida; reler depois de gravar e comparar |
| `desfazer` | `references/desfazer.md` | Como voltar cada nota no ambiente (lixeira, versões), com o prazo real |
| `aprender` | gravar na nota de regras | A nota de regras só muda pelo PC: anotar a regra proposta em pendências |
| `sensivel` | o script recusa e nunca imprime o valor | Não copiar valor de dado sensível; avisar o tipo e a nota |
| `pesquisar` | agente `butler:pesquisador` | Subagente só de leitura, se houver; senão, na conversa, com fonte e confiança |
| `conferir_dados` | `conferir_dados.py` da `redigir` | Comparar à mão números, datas, links e nomes entre a nota e a proposta |

O construtor pode juntar, dividir ou acrescentar capacidades ao marcar o texto; a regra é que cada uma descreva uma coisa que o ambiente faz, não um script.

### 3. Adaptadores

Um arquivo por ambiente, fora do que se instala, com uma seção por capacidade:

- **`muse`**: API do Drive, como o Muse já faz hoje (baixar, editar com conferência, preservar CRLF, gravar no mesmo ID, baixar de novo e comparar; mover por `addParents`/`removeParents`; apagar só com `trashed: true`; desfazer pela lixeira e pelo histórico de versões).
- **`claude-ai`** (o Duet e qualquer conversa da conta): as ferramentas do Vault MCP, pelos nomes do contrato. `desfazer` diz que uma edição de trecho só volta dentro do prazo de versões do Drive; `aprender` manda para pendências porque a nota de regras é só leitura ali.

Nenhum adaptador traz regra de um vault: pastas, campos e preferências continuam vindo do `CLAUDE.md` e da nota de regras.

**O que a execução decidiu:**

- **Sempre o modo sem histórico.** A portátil não tem histórico git, então segue o modo sem histórico do plugin: mostra antes de alterar várias notas e antes de gravar fora do Inbox por decisão própria. O pedido explícito que nomeia a nota e o dado continua sendo o aval.
- **Triagem sem modo direto.** A portátil só tria com plano por grupo e o "ok" de cada um.
- **`aprender` vai para as pendências nos dois ambientes**, porque a nota de regras só muda pelo PC.
- **`desfazer` é por nota**, e inclui mover e renomear de volta (e acertar de novo os links, o `title` e o H1).
- **Nomes das capacidades:** o sufixo `_frase` marca a capacidade que entra no meio de uma frase da skill; `_passo`, a que entra como um passo numerado. Os dois adaptadores trazem as duas formas.
- **`desfazer.md` não vai:** o que ele ensina vive na capacidade `desfazer` de cada adaptador. As referências levadas são `remover`, `arquivar` e `aprender` (gerente) e `fichar` e `fundir` (triagem).

### 4. Gerador e saída

- Um script do repositório (fora de `plugins/butler/`, porque não roda no vault) recebe o ambiente e escreve `portatil/<ambiente>/butler-<skill>/SKILL.md` com as `references/` que a skill usa. A descrição do frontmatter é a da fonte, menos os gatilhos que a portátil não atende (seção 5).
- A saída fica versionada no repositório, para o dono pegar a pasta sem rodar nada.
- Um teste (que roda como os outros, sem pytest, e imprime `ALL PASS`) gera de novo num diretório temporário e falha se:
  - a saída versionada difere do que a fonte gera agora;
  - um bloco marcado pede uma capacidade que algum adaptador não declara, ou um adaptador declara capacidade que não existe;
  - sobra na portátil um `B `, um `${CLAUDE_PLUGIN_ROOT}`, um `butler.py` ou um nome de hook;
  - um bloco abre sem fechar.

### 5. Primeira entrega

- `gerente` (com as `references/` de desfazer, remover, arquivar e aprender) e `triagem` (com `fichar` e `fundir`), para `muse` e `claude-ai`.
- **Junto, as skills de que essas duas dependem:** `pendencias`, `novidades` e `redigir`. A triagem grava em Novidades pela regra da `novidades`, o `fim` manda pergunta sem resposta para a nota de pendências pela regra da `pendencias`, e o fichar, o fundir e a nota nova seguem a forma da `redigir`. Portar as três (são texto quase todo, de 38 a 111 linhas) é o que evita escrever o formato dessas notas de novo num adaptador. O `conferir_dados.py` da `redigir` vira a capacidade `conferir_dados`: comparar à mão os números, datas, links e nomes da nota antiga com os da proposta.
- **Pesquisa** (o agente `butler:pesquisador`) vira a capacidade `pesquisar`: um subagente só de leitura, se o ambiente tiver; sem ele, a pesquisa vai na própria conversa, com fonte e grau de confiança por afirmação.
- **`aprender`** entra pela capacidade da tabela: a regra proposta vira linha na nota de pendências, para ser gravada no PC.
- **`revisar` e `registrar`** ficam fora (dependem do script). A portátil diz, em uma linha, que esses pedidos se fazem no PC.
- Depois, numa entrega própria cada: `consultar`, `garimpo` (com a capacidade de assistir a vídeo, que no Muse é o conector do Instagram ou o navegador) e `explorar`.
- **Descrição do frontmatter:** sai da fonte, mas também pode ter trechos marcados. Os gatilhos que a portátil não atende ("revisa se tá tudo ok", "mostra a árvore do vault", `/butler:gerente`, o aviso do início da sessão) saem dela, porque no Muse as descrições ficam sempre carregadas. O teste confere a descrição gerada como confere o corpo.
- **Formato da saída:** pasta `butler-<skill>/` com `SKILL.md` e `references/` nos dois ambientes (os dois aceitam; ver as seções sobre o Muse e o Duet abaixo).
- **Cópias feitas à mão que ficam no Muse** (`garimpo`, `explorar`) até chegar a vez delas: a numeração das seções do `gerente` não muda nesta entrega, para elas continuarem apontando para o lugar certo. O **Ao atualizar** avisa que elas seguem feitas à mão.

### Ordem das entregas

1. **Marcação neutra:** só comentários no texto do plugin, mais o gerador, os adaptadores, a saída e o teste. O plugin no PC não muda; a prova é um teste que tira os comentários e compara com o texto anterior.
2. **Melhorias da seção 6** num PR seguinte, cada uma com a sua linha no `UPGRADING.md`, porque mudam o comportamento no PC.

### 6. Melhorias que vieram do Muse e entram na fonte (valem para o plugin também)

Cada uma passa pelo filtro do repositório (conferida num vault de teste quando der) e entra no texto da skill dona:

- **`gerente`:** quando o dono aponta um problema numa nota, perguntar "corrigir agora ou só registrar?" antes de corrigir.
- **`garimpo`** (quando chegar a vez dele): dizer como viu cada vídeo, se assistiu ou se só leu a legenda e a página.
- **Descrições:** as skills portadas ganham, na descrição, frases que não acionam (por exemplo "só resume, sem guardar" não é garimpo), como o `gerente`, o `pendencias` e o `redigir` já têm.

A triagem nota por nota, com veredito, é preferência do dono e vai para a seção `## Preferências` da nota de regras do vault, não para o plugin. Isso é mudança no vault, feita no PC, com o sim dele.

### 7. Documentos que mudam junto

- `docs/roadmap.md`: o item entra e sai pela versão; a nota em "Recusado" sobre o prompt para o ChatGPT e o Claude mobile ganha uma linha dizendo por que este caso é outro (as mesmas skills, geradas, com um canal de escrita que confere versão e só manda para a lixeira).
- `CLAUDE.md` do repositório: uma linha no mapa ("Skills portáteis: gerador, adaptadores, saída").
- `UPGRADING.md`: seção da versão (minor), com **Ao atualizar**: no plugin nada muda; para o Muse e o Duet, trocar as skills pela pasta gerada.
- `docs/diagramas/`: se a visão geral mostrar onde as skills rodam, ganha a portátil.

## Decidido pelo dono

1. Caminho A: gerar a portátil da mesma fonte.
2. Começar pelo `gerente` e pela `triagem`.
3. O conector do Duet é o Vault MCP próprio, na Vercel (desenho em `Projetos/vault-mcp/docs/specs/vault-mcp.md`, ainda esperando aprovação).

## Escolhas minhas, para o dono conferir

- Marcação por comentário HTML dentro do próprio `SKILL.md`, em vez de arquivos separados por ambiente.
- Saída versionada no repositório, em `portatil/<ambiente>/`.
- O gerador fora de `plugins/butler/`, porque não roda no vault e não precisa ir para quem instala o plugin.
- `pendencias`, `novidades` e `redigir` portadas já na primeira entrega, porque o `gerente` e a `triagem` dependem delas.
- `revisar` e `registrar` fora da primeira entrega; `aprender` dentro, mandando a regra para pendências.
- Marcação neutra num PR e as melhorias vindas do Muse no seguinte.
- A descrição do frontmatter também marcada, para a portátil não prometer o que não faz.
- Prefixo `butler-` no nome das skills portáteis (`butler-gerente`), como o Muse já usa.

## O que o export das skills do Muse mostrou

O texto atual das quatro skills do Muse (exportado para `Projetos/butler-muse-export/`) foi lido como dado. Quatro achados mudam a entrega:

1. **Regras do vault misturadas nas skills.** O `butler-gerente` do Muse traz regras que são do vault, não do plugin, e que a versão gerada não vai ter:
   - as "lições aprendidas" de 08/12 (nota nova entra em `Início.md`, toda nota termina com `## Veja também`, linhas do registro de links nunca saem);
   - a seção de sincronização com os quadros, com nomes de pessoas;
   - a regra de apagar, com a data e o caso de 06/12.

   Antes de trocar as skills do Muse pelas geradas, essas regras vão para o vault, onde a regra do repositório diz que moram: o que vale para toda IA no `CLAUDE.md` ou na nota de regras (pelo PC, com o sim do dono), o que vale só sem o Butler em `Sistema/Como Usar com IA.md`, seção "Sem o Butler", que já tem boa parte. A regra de apagar só pela lixeira, e conferir depois, entra também na capacidade `apagar` dos dois adaptadores, porque não depende do vault. A seção dos quadros sai quando o HomeBoards substituir os quadros do Muse. Isso entra no **Ao atualizar**, com a lista do que muda de lugar.
2. **Promessas sem base.** A cópia do Muse manda dizer "diga *desfaz <rótulo do pedido>*" e afirma que o desfazer "volta só o que aquele pedido mudou". Sem o histórico, nada disso existe. Isso confirma o antiobjetivo: o "como desfazer" da portátil é o da capacidade `desfazer`, nota por nota.
3. **A mecânica do Drive não está no texto.** As skills do Muse não dizem como baixar, gravar no mesmo ID, preservar CRLF ou mover; o Muse faz isso por conta própria (o que o hub resumiu veio de outro arquivo dele, "Butler no Muse"). O adaptador `muse` passa a escrever essa mecânica, a partir daquele resumo e dos comandos que a cópia cita (`drive files update` com `trashed`).
4. **Erro de link no `butler-explorar` do Muse:** "mova no Drive (os links seguem)". Os links seguem num movimento entre pastas, mas não ao renomear. A capacidade `renomear` deixa isso explícito.

## O que o Duet respondeu

- **Aceita skill de verdade, com `references/`.** A saída do Duet sai em pasta, como a do Muse; nada achatado.
- **A skill é da conta do claude.ai, não só do Duet.** O dono envia um `.zip` da pasta na área de Skills das configurações do claude.ai, e ela vale para todas as conversas da conta. Por isso o adaptador se chama `claude-ai` (não `duet`) e a capacidade `preambulo` dele começa conferindo se as ferramentas do Vault MCP estão na conversa. Sem elas, a skill diz em uma linha que não alcança o vault ali e oferece o texto pronto para o dono colar ou anotar depois; nunca tenta outro caminho para escrever (o conector oficial do Drive geraria cópias).
- **Entrega para instalar:** além das pastas versionadas, o gerador faz, sob pedido, um `.zip` por skill numa pasta temporária, fora do repositório, pronto para enviar ao claude.ai ou ao Muse.
- **Roteiro do dono no Ao atualizar:** tirar as cópias soltas de `butler-gerente` e `butler-triagem` dos arquivos do projeto do Duet (só são lidas quando ele as abre e ficam defasadas) e trocar as skills do Muse pelas geradas, depois de levar para o vault as regras do item 1 acima.

## Esperando

Nada dos ambientes. Os nomes do Vault MCP podem mudar até o dono aprovar aquele desenho; só o adaptador `claude-ai` muda junto.

## Perguntas já respondidas pelos ambientes

- ~~Formato do Muse~~ respondido: aceita pasta com `SKILL.md` (frontmatter `name` e `description`) e `references/*.md`, e resolve `references/x.md` contra a pasta do arquivo. Sem teto conhecido; a descrição de toda skill fica sempre no prompt e o corpo só é lido quando a skill é acionada.
- ~~Formato do Duet~~ respondido: skill de verdade, com `references/` (seção acima).
- ~~O texto atual das skills do Muse~~ recebido e lido (seção acima).

## A cargo de quem constrói

- O formato exato dos comentários e o nome do script.
- Em que ordem marcar os trechos e como provar que o texto do plugin não mudou de sentido (por exemplo, um teste que tira os comentários e compara com a versão anterior).
- O texto de cada capacidade nos dois adaptadores, a partir do que o Muse já usa e do contrato do Vault MCP.
